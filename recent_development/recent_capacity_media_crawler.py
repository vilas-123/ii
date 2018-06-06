import re
import json
import time
import datetime
import traceback

import gearman
import requests
from unidecode import unidecode
from dateutil.parser import parse

from common.get_proxy import GetProxyClass
from common.mongo_get_store import MongoGetStore
from recent_development.keymodification import KeyModification
from recent_development.news_heading_relevancy import NewsHeadingRelevancy


class CapacityMediaCrawler():

    def __init__(self):
        print "\n Inside CapacityMediaCrawler"
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.mongo_obj = MongoGetStore()
        self.keymodification = KeyModification()
        self.gm_client = gearman.GearmanClient([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker = gearman.GearmanWorker([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker.register_task(str(self.worker_names["recent_development_capacity_media"]), self.main)
        self.proxy_dict = GetProxyClass().getProxy()

        self.request_header = {
            "Content-Type": "application/json",
            "Host": "search.euromoneyapi.com",
            "Origin": "http://www.capacitymedia.com",
            "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.36"
        }

        self.search_url = "http://search.euromoneyapi.com/api/Search"
        self.base_url = "http://www.capacitymedia.com/Article/"

    def getNews(self, company, last_crawl_date):
        result = []
        today = datetime.date.today()
        try:
            payload = {
            "facets": [{"name": "dates", "options": ["last week"]}],
            "from": 0,
            "site": "capacity_magazine",
            "size": 25,
            "subscription": "NotLoggedIn",
            "suggester": True,
            "term": company
            }
            res = requests.post(self.search_url, headers=self.request_header,proxies = self.proxy_dict,data=json.dumps(payload),timeout = 5)
            if res.status_code == 200:
                today = datetime.date.today()
                res = res.json()
                res = res.get("hits", {})
                res = res.get("results", [])

                for item in res:
                    try:
                        snippet = item.get("snippet", {})
                        fields = item.get("fields", {})
                        add_flag = False
                        if fields:
                            date = fields.get("dates", [])
                            if date:
                                try:
                                    date = parse(date[0]).date()
                                    if last_crawl_date < date <= today:
                                        add_flag = True
                                except Exception:
                                    print 'Date not found'
    
                        if snippet:
                            title = snippet.get("title", [])[0]
                            title = title.replace("'\'", " ")
                            title = unidecode(title)
    
                            url_title = re.sub(r"[^\w\s]+", "", title)
                            url_title = re.sub(r"\s+", " ", url_title)
                            url_title = url_title.strip()
                            url_title = url_title.replace(" ", "-")
                            article_id = item["id"]
                            news_url = self.base_url + article_id + "/" + url_title
                            item["url"] = news_url
    
                            summary = snippet.get("description", [])[0]
    
                        if add_flag:
                            date = date.strftime('%d/%m/%Y')
                            result.append({"heading": title, "date": date, "link": news_url, "snippet": summary})
                    except Exception:
                        print traceback.format_exc()
                
        except Exception:
            print "\n error in getNews : ", traceback.format_exc()
        return result

    def main(self, gjob, gdata):
        news_list = []
        try:
            # import pdb; pdb.set_trace()
            print "request received for : "
            data_dict = json.loads(gdata.data)
            data_dict["data"] = {}
            data_dict["crawler_type"] = "recent_development"
            data_dict["crawler_name"] = "capacity_media"
            data_dict["fresh_data"] = False
            unique_id = data_dict["unique_id"]
            company_dict = data_dict["company_data"]

            last_crawl_timestamp = int(data_dict.get('capacity_media_last_crawl', 0))
            try:
                last_crawl_date = datetime.date.fromtimestamp(last_crawl_timestamp)
            except ValueError:
                # converting from milliseconds to seconds
                last_crawl_date = datetime.date.fromtimestamp(last_crawl_timestamp/1000)


            if company_dict:
                company_name = company_dict[0]["stripped_name"]
                stripped_comp_name = company_dict[0]['stripped_name']
            try:
                news_list = self.getNews(company_name, last_crawl_date)
                try:
                    data_dict["data"] = news_list
                    print ">>before count :", len(news_list)

                    news_list = map(
                            lambda d: self.keymodification.changeKeys(d, "capacity_media", time.time()),
                            NewsHeadingRelevancy().main(news_list, company_name, stripped_comp_name)
                    )

                    print ">>After count :", len(news_list)
                except Exception:
                    print "ERROR in News Selection algorithm", traceback.format_exc()

            except Exception:
                print "\n Error in capacitymedia crawler : ", traceback.format_exc()

        except Exception:
            print "\n Error in main : ", traceback.format_exc()

        data_dict["data"] = news_list
        data_dict['capacity_media_last_crawl'] = time.time() if news_list else last_crawl_timestamp
        data_dict["fresh_data"] = True if news_list else False
        data_dict[unique_id]["crawled_timestamp_dict"] = {"capacity_media": time.time() if data_dict["data"] else last_crawl_timestamp}
        self.gm_client.submit_job(str(self.worker_names["recent_development_accumulator"]), data=json.dumps(data_dict), background=True)
        return json.dumps({})


if __name__ == '__main__':
    CapacityMediaCrawler() .gm_worker.work()
