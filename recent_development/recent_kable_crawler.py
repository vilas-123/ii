import json
import time
import datetime
import traceback

import gearman

from common.mongo_get_store import MongoGetStore
from common.network_IO_requests import Helper
from recent_development.keymodification import KeyModification
from recent_development.news_heading_relevancy import NewsHeadingRelevancy


class RectDevKableCrawler(Helper):

    def __init__(self):
        super(RectDevKableCrawler, self).__init__()
        self.mongo_obj = MongoGetStore()
        self.keymodification = KeyModification()
        self.month_to_int = {
            'january': 1, 'february': 2, 'march': 3, 'april': 4, 'may': 5,
            'june': 6, 'july': 7, 'august': 8, 'september': 9, 'october': 10,
            'november': 11, 'december': 12
        }
        self.gm_client = gearman.GearmanClient([str(self.mongo_obj.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker = gearman.GearmanWorker([str(self.mongo_obj.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker.register_task("tata_recent_development_kable", self.kableInterface)
        print "ready to receive ..."

    def filter_news(self, news_list, kable_last_crawl, source_link):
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
                if month in self.month_to_int: month = self.month_to_int[month]
                else: continue
                year = int(news['Year'])
                date_ = datetime.date(year, month, day)
                if from_date < date_ < to_date:
                    news['date'] = date_.strftime('%d/%m/%Y')
                    news.pop('Year')
                    news.update({
                        "heading": news['Description'],
                        "link": source_link,
                        "snippet": ""
                    })
                    data.append(news)
            except Exception:
                print traceback.format_exc()
        return data

    def receptionist(self, instant, diary):
        try:
            instant["module_name"] = "recent_development"
            instant["source_name"] = "kable"
            site_link = instant["company_data"][0]["site_link"].get("kable", "")
            company_name = str(instant["company_data"][0]["company_name"])
            pid = str(instant["company_data"][0].get("pid", ""))
            source_link = ''
            url = ''
            if site_link:
                source_link = "https://technology.globaldata.com/ict-client-prospector/#/prospectorDetails?q=" + company_name + "&n=" + pid
                url = "https://technology.globaldata.com/ict-client-prospector/Summary?Id=" + site_link
            diary.update({
                "data": [],
                "company_name": instant["company_data"][0]["company_name"],
                "company_id": instant["company_data"][0]["id"],
                "source_link":  source_link,
                "url": url
            })
        except Exception:
            print traceback.format_exc()

    def recentScrap(self, instant, diary, response_json):
        recent_development_data = []
        try:
            stripped_company_name = instant["company_data"][0]["stripped_name"]
            company_name = instant["company_data"][0]["company_name"]
            unique_id = instant["unique_id"]
            kable_source = diary["source_link"]
            selected_years = [str(datetime.datetime.utcnow().year)] if diary["kable_last_crawl"] else [str(datetime.datetime.utcnow().year),str(datetime.datetime.utcnow().year -1)]
            try:
                if "History" in response_json and response_json["History"]:
                    # map(lambda n: recent_development_data.append(n) if "Year" in n and n["Year"] in selected_years else {},response_json["History"])
                    response_json["History"] = filter(lambda n: "Year" in n and n["Year"] in selected_years ,response_json["History"])
                    recent_development_data = self.filter_news(response_json["History"], diary["kable_last_crawl"],kable_source)
            except Exception as e:
                print e

            print ">>before count :", len(recent_development_data)
            recent_development_data = map(
                    lambda d: self.keymodification.changeKeys(d, "kable", time.time()),
                    filter(None,NewsHeadingRelevancy().main(recent_development_data, company_name, stripped_company_name))
            )
            print ">>After count :", len(recent_development_data)
        except Exception:
            recent_development_data = []
            print "ERROR in News Selection algorithm", traceback.format_exc()
        diary['data'] = recent_development_data

    def checkDate(self, crawled_data):
        for each in crawled_data:
            if "date" in each and isinstance(each["date"], datetime.date):
                each["date"] = datetime.datetime.strftime(each["date"],"%d/%m/%Y")
        return crawled_data

    def dumpJson(self, diary, response_json):
        try:
            response_json["company_name"] = diary["company_name"]
            response_json["company_id"] = diary["company_id"]
            response_json["source_name"] = "kable"
            response_json["crawled_timestamp"] = int(self.current_milli_time())
            response_json["History"] = self.checkDate(response_json['History'])
            self.mongo_obj.storeFinanceData(response_json, "kable_crawl_data")
        except Exception:
            print traceback.format_exc()

    def kableInterface(self, gjob, gdata):
        print "call received"
        instant = json.loads(gdata.data)
        diary = {}
        diary["kable_last_crawl"] = int(instant["recent_development"]["crawled_timestamp_dict"].get("kable",0))
        self.receptionist(instant, diary)
        hostname, response_status, response_json = self.requestHandler("kable", diary["url"], 15, {}, True, True) if diary["url"] else ("", 500, {})
        self.recentScrap(instant, diary, response_json)
        if diary["data"]: self.dumpJson(diary, response_json)
        instant["data"] = diary["data"]
        instant["crawled_timestamp"] = int(time.time()) if instant["data"] else diary["kable_last_crawl"]
        self.gm_client.submit_job("tata_recent_development_accumulator", data=json.dumps(instant), background=True)
        print "call sent to accumulator...."
        return ""


if __name__ == '__main__':
    RectDevKableCrawler().gm_worker.work()
