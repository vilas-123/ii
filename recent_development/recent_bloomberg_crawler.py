import datetime
import json
import time
import traceback

import gearman
from dateutil.parser import parse

from common.bloombergCompanyInfo import BloombergCrawl
from common.mongo_get_store import MongoGetStore
from recent_development.keymodification import KeyModification
from recent_development.news_heading_relevancy import NewsHeadingRelevancy


class RectDevBlmbergCrawler():

    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.mongo_obj = MongoGetStore()
        self.blmbrg_obj = BloombergCrawl()
        self.keymodification = KeyModification()
        self.gm_client = gearman.GearmanClient([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker = gearman.GearmanWorker([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker.register_task(str(self.worker_names["recent_development_bloomberg"]), self.extractBlmbrg)

    def addBlmbrgData(self,  blmbrg_data, last_crawl_date):
        all_appended_news = []
        blmbrg_recent = []

        today = datetime.date.today()

        try:
            for news in blmbrg_data:
                # import pdb; pdb.set_trace()
                if "source_link" in news:
                    continue

                try:
                    news_date = parse(news['date']).date()
                except ValueError:
                    if 'ago' in news['date']:
                        news_date = datetime.date.today()
                    else:
                        continue

                if "link" in news and news["link"]:
                    link = news["link"]
                else:
                    link = "bloomberg"

                if last_crawl_date < news_date <= today:
                    if "headline" in news and news["headline"] and news["headline"] not in all_appended_news:
                        news_date = news_date.strftime('%d/%m/%Y')
                        string = {"heading": news["headline"], "date": news_date, "link": link, "snippet": ""}
                        blmbrg_recent.append(string)
                        all_appended_news.append(news["headline"])
        except Exception:
            print traceback.format_exc()
        return blmbrg_recent

    def extractBlmbrg(self, gjob, gdata):
        print "request received for : "
        data_dict = json.loads(gdata.data)
        data_dict["data"] = {}
        data_dict["crawler_type"] = "recent_development"
        data_dict["crawler_name"] = "bloomberg"
        # data_dict["fresh_data"] = False
        company_dict = data_dict["company_data"]
        unique_id = data_dict["unique_id"]
        ticker_list = []
        blmbrg_data = {}

        last_crawl_timestamp = int(data_dict.get('bloomberg_last_crawl', 0))
        try:
            last_crawl_date = datetime.date.fromtimestamp(last_crawl_timestamp)
        except ValueError:
            # converting from milliseconds to seconds
            last_crawl_date = datetime.date.fromtimestamp(last_crawl_timestamp/1000)

        if company_dict:
            stripped_comp_name = company_dict[0]['stripped_name']
            company_name = company_dict[0]["company_name"]
            print company_name
            ticker_list.extend(company_dict[0]["ticker"].split(","))
            ticker_list = list(set(ticker_list))

        # data_dict["fresh_data"] = True
        try:
            print "ticker_list ", ticker_list
            for news_type in ["company_news", "press_releases"]:
                data_found = False
                for each in ticker_list:
                    each = each.strip()
                    blmbrg_intermediate_data = self.blmbrg_obj.run(company_name, each, "US", type=news_type)
                    if len(blmbrg_intermediate_data) > 1:
                        print "data found in bloomberg"
                        data_found = True
                        break
                if data_found:
                    blmbrg_data = self.addBlmbrgData(blmbrg_intermediate_data, last_crawl_date)
                    break
        except Exception as e:
            print e
        data_dict["data"] = blmbrg_data
        # import pdb; pdb.set_trace()
        try:
            print ">>before count :", len(blmbrg_data)
            blmbrg_data = map(
                    lambda d: self.keymodification.changeKeys(d, "bloomberg", time.time()),
                    NewsHeadingRelevancy().main(blmbrg_data, company_name, stripped_comp_name)
            )

            print ">>After count :", len(blmbrg_data)
            print blmbrg_data
        except Exception:
            print "ERROR in News Selection algorithm", traceback.format_exc()

        data_dict["data"] = blmbrg_data
        data_dict["fresh_data"] = True if blmbrg_data else False
        data_dict[unique_id]["crawled_timestamp_dict"] = {"bloomberg": time.time() if data_dict["data"] else last_crawl_timestamp}

        self.gm_client.submit_job(str(self.worker_names["recent_development_accumulator"]), data=json.dumps(data_dict), background=True, wait_until_complete=False)
        return json.dumps({})


if __name__ == '__main__':
    print "waiting for request:\n"
    robj = RectDevBlmbergCrawler()
    robj.gm_worker.work()
