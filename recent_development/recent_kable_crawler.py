import json
import time
import traceback
import datetime

import gearman

from common.mongo_get_store import MongoGetStore
# from recent_development.extract_source import GetSource
from recent_development.keymodification import KeyModification
from recent_development.news_heading_relevancy import NewsHeadingRelevancy


class RectDevKableCrawler():

    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.mongo_obj = MongoGetStore()
        self.keymodification = KeyModification()
        # self.extract_source_obj = GetSource()
        self.month_to_int = {
            'january': 1, 'february': 2, 'march': 3, 'april': 4, 'may': 5,
            'june': 6, 'july': 7, 'august': 8, 'september': 9, 'october': 10,
            'november': 11, 'december': 12
        }

        self.gm_client = gearman.GearmanClient([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker = gearman.GearmanWorker([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker.register_task(str(self.worker_names["recent_development_kable"]), self.extractRecentDevelopmentKable)

    def filter_news(self, news_list, kable_last_crawl,source_link):
        to_date = datetime.date.today()

        if kable_last_crawl:
            try:
                from_date = datetime.date.fromtimestamp(kable_last_crawl)
            except ValueError:
                # converting from milliseconds to seconds
                from_date = datetime.date.fromtimestamp(kable_last_crawl/1000)
        else:
            from_date = datetime.date.today() - datetime.timedelta(days=365)

        data = []
        for news in news_list:
            try:
                ind = news['Description'].find(',')
                day = 1
                month = news['Description'][:ind].split()[1].lower()
                if month in self.month_to_int:
                    month = self.month_to_int[month]
                else : continue
                year = int(news['Year'])
                news['date'] = datetime.date(year, month, day)
                if from_date < news['date'] < to_date:
                    news['date'] = news['date'].strftime('%d/%m/%Y')
                    news.pop('Year')
                    news.update({"heading":news['Description'], "link" :source_link,"snippet":""})
                    data.append(news)
            except Exception:
                print traceback.format_exc()
                continue

        return data

    def extractRecentDevelopmentKable(self, gjob, gdata):
        data_dict = json.loads(gdata.data)
        recent_development_data = []
        data_dict["data"] = {}
        data_dict["crawler_type"] = "recent_development"
        data_dict["crawler_name"] = "kable"
        company_dict = data_dict["company_data"]
        company_name = ""
        unique_id = data_dict["unique_id"]
        kable_last_crawl = data_dict[unique_id].get("kable_last_crawl", 0)
        summary_link, kable_source, kable_json = "", "", {}
        try:
            try:
                job_request = self.gm_client.submit_job(str(self.worker_names["kable_source_caller"]), json.dumps(data_dict), poll_timeout=30)
                if job_request.complete and job_request.result:
                    sc_resp = json.loads(job_request.result)
                    kable_source = sc_resp["kable_source"]
                    kable_json = sc_resp["kable_json"]
                    summary_link = sc_resp["summary_link"]
            except Exception:
                print "EXCEPTION DURING VARIABLE INITIALISATION : "
                print traceback.format_exc()
            if company_dict:
                company_name = company_dict[0]["company_name"]
                stripped_company_name = company_dict[0]["stripped_name"]

            selected_years = [str(datetime.datetime.utcnow().year)] if kable_last_crawl else [str(datetime.datetime.utcnow().year),str(datetime.datetime.utcnow().year -1)]

            if "History" in kable_json and kable_json["History"]:
                map(lambda n: recent_development_data.append(n) if "Year" in n and n["Year"] in selected_years else {},kable_json["History"])

                # recent_development_data = self.extract_source_obj.getSourceRDeve(kable_source, recent_development_data, company_name, summary_link)


            recent_development_data = self.filter_news(recent_development_data, kable_last_crawl,kable_source)
            try:
                print ">>before count :", len(recent_development_data)
                recent_development_data = map(
                        lambda d: self.keymodification.changeKeys(d, "kable", time.time()),
                        filter(None,NewsHeadingRelevancy().main(recent_development_data, company_name, stripped_company_name))
                )
                print ">>After count :", len(recent_development_data)
            except Exception:
                recent_development_data = []
                print "ERROR in News Selection algorithm", traceback.format_exc()
        except Exception as e:
            print "EXCEPTION in Kable ",traceback.format_exc()

        data_dict['data'] = recent_development_data
        data_dict["fresh_data"] = True if "data" in data_dict and data_dict["data"] else False
        data_dict[unique_id]["crawled_timestamp_dict"] = {"kable": time.time() if data_dict["data"] else kable_last_crawl}

        self.gm_client.submit_job(str(self.worker_names["recent_development_accumulator"]), data=json.dumps(data_dict), background=True)
        return json.dumps({})


if __name__ == '__main__':
    print "waiting for request:\n"
    RectDevKableCrawler().gm_worker.work()
