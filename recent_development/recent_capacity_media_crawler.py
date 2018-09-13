import re
import json
import time
import datetime
import traceback
import gearman
import requests

from unidecode import unidecode

from dateutil.parser import parse
from common.mongo_get_store import MongoGetStore
from recent_development.keymodification import KeyModification
from recent_development.news_heading_relevancy import NewsHeadingRelevancy
from common.network_IO_requests import Helper

class CapacityMediaCrawler(Helper):

    def __init__(self):
        super(CapacityMediaCrawler, self).__init__()
        print "\n Inside CapacityMediaCrawler"
        with open("./web/config.json") as filename:
            self.config = json.load(filename)

        self.mongo_obj = MongoGetStore()
        self.keymodification = KeyModification()
        self.gm_client = gearman.GearmanClient([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker = gearman.GearmanWorker([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker.register_task("tata_recent_development_capacity_media", self.main)
    
    def dateChecker(self,date,last_crawl_date):
        try:
            add_flag = False
            today = datetime.date.today()
            date  = str(date)
            if len(date) > 10:
                date  = date[:10]
                date  = datetime.datetime.fromtimestamp(int(date)).date()
                if last_crawl_date < date <= today:
                    add_flag = True
    
        except Exception:
            date = today
            print "\n error in make_news_dict : ", traceback.format_exc()
        return add_flag,date
    
    
    def make_news_dict(self,res,last_crawl_date):
        try:
            news_dict = {}
            date = re.search(r'/Date\((\d+)\)/', res.get('Date', ''))
            if date.groups():
                date = date.groups()[0]
            else:
                date = ''
            if date:
                add_flag,date = self.dateChecker(date,last_crawl_date)
                if add_flag:
                    news_dict = {
                                'date': date.strftime("%d/%m/%Y"),
                                'heading': res.get('Title', ''),
                                'link': 'https://www.capacitymedia.com' + res.get('ArticleUrl', ''),
                                'snippet': res.get('Extract', '')
                                }
        except Exception:
            news_dict = {}
            print "\n error in make_news_dict : ", traceback.format_exc()
        return news_dict

    def getNews(self, company_name, last_crawl_date):
        try:
            headers = {
                "Host": "www.capacitymedia.com",
                "User-Agent": "Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:60.0) Gecko/20100101 Firefox/60.0",
                "Accept": "*/*",
                "Accept-Language": "en-GB,en;q=0.5",
                "Accept-Encoding": "gzip, deflate, br",
                "Origin": "https://www.capacitymedia.com",
                "Referer": "https://www.capacitymedia.com/search/{}".format(company_name),
                "DNT": "1",
                "Connection": "keep-alive",
                "Pragma": "no-cache",
                "Cache-Control": "no-cache"
            }    
            url = "https://www.capacitymedia.com/searchresults?itemsperpage=20&articleType=7&keyword={}&regionId=0".format(company_name)
            hostname, status_code, link_content = self.requestHandler("capacity_media", url, timeout=15, headers=headers, type_json=True)
            res = link_content['SearchResults']
            news_list = [self.make_news_dict(i,last_crawl_date) for i in res]
        except Exception:
            news_list = []
            print "\n error in getNews : ", traceback.format_exc()
        return news_list

    def main(self, gjob, gdata):
        news_list = []
        try:
            print "request received"
            data_dict = json.loads(gdata.data)
            data_dict["source_name"] = "capacity_media"
            company_dict = data_dict["company_data"]

            last_crawl_timestamp = int(data_dict["recent_development"]["crawled_timestamp_dict"].get("capacity_media",0))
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
        data_dict["crawled_timestamp"] = int(time.time()) if data_dict["data"] else last_crawl_timestamp
        print ":::::-----CALL TO ACCUMULATOR-----:::::"
        self.gm_client.submit_job("tata_recent_development_accumulator", data=json.dumps(data_dict), background=True)
        return json.dumps({})


if __name__ == '__main__':
    CapacityMediaCrawler() .gm_worker.work()
