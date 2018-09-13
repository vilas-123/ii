import re
import json
import time
import datetime
import traceback

import gearman
from bs4 import BeautifulSoup
from dateutil.parser import parse
from gensim.summarization import summarize
from common.network_IO_requests import Helper
from common.bloombergCompanyInfo import BloombergCrawl
from common.get_proxy import GetProxyClass
from common.mongo_get_store import MongoGetStore
from recent_development.keymodification import KeyModification
from recent_development.news_heading_relevancy import NewsHeadingRelevancy
from concurrent.futures import ThreadPoolExecutor, as_completed


class RectDevBlmbergCrawler(Helper):

    def __init__(self):
        super(RectDevBlmbergCrawler, self).__init__()
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        self.proxy_dict = GetProxyClass().getProxy()
        self.mongo_obj = MongoGetStore()
        self.blmbrg_obj = BloombergCrawl()
        self.keymodification = KeyModification()
        self.gm_client = gearman.GearmanClient([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker = gearman.GearmanWorker([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker.register_task("tata_recent_development_bloomberg", self.extractBlmbrg)

    def getSnippet(self, link):
        response = ""
        try:
            ind = link.find('?')
            if ind != -1:
                hit_by = link[:ind]
            else:
                hit_by = link
            hostname, request_status, rqst = self.requestHandler("bloomberg", hit_by, timeout=10)
            # rqst = requests.get(hit_by, proxies=self.proxy_dict, timeout=10
            
            soup = BeautifulSoup(rqst, 'html.parser')
            if 'transcript' in soup.text:
                content = soup.text
                content = re.sub(r'\\n', ' ', content)
                content = re.sub(r'\\r', ' ', content)
                content = ' '.join(content.split())
                start_ind = content.index('transcript')
                end_ind = content[start_ind:].index('}')
                content = content[start_ind: start_ind + end_ind]
                ind = content.index(':')
                content = content[ind+1:].lower()
                if len(content.split("\n")) > 1:
                    response = summarize(content, ratio=0.01)
                    if response and len(response) < 100:
                        response = summarize(content, ratio=0.05)
                        response = response[:150]

                    if response and len(response) < 100:
                        response = summarize(content, ratio=0.15)
                        response = response[:150]

            else:
                body = BeautifulSoup(rqst, 'html.parser')
                paras = body.findAll('p')
                paras = [i.text for i in paras]
                paras = ' '.join(paras)
                response = summarize(paras, ratio=0.01)
                if response and len(response) < 100:
                    response = summarize(paras, ratio=0.05)
                    response = response[:150]

                if response and len(response) < 100:
                    response = summarize(paras, ratio=0.15)
                    response = response[:150]
        except Exception:
            print traceback.format_exc()
        return response

    def fetchData(self, news, last_crawl_date):
        all_appended_news = []
        string = {}
        try:
            today = datetime.date.today()
            try:
                news_date = parse(news['date']).date()
            except ValueError:
                if 'ago' in news['date']:
                    news_date = datetime.date.today()

            if "link" in news and news["link"]:
                link = news["link"]
            else:
                link = "bloomberg"

            if news_date and last_crawl_date < news_date <= today:
                if "headline" in news and news["headline"] and news["headline"] not in all_appended_news:
                    news_date = news_date.strftime('%d/%m/%Y')
                    snippet = self.getSnippet(link)
                    string = {"heading": news["headline"], "date": news_date, "link": link, "snippet": snippet}
                    all_appended_news.append(news["headline"])
        except Exception:
            print traceback.format_exc()
        return string

    def addBlmbrgData(self,  blmbrg_data, last_crawl_date):
        try:
            with ThreadPoolExecutor(16) as pool:
                futures = [pool.submit(self.fetchData, news, last_crawl_date) for news in blmbrg_data if not "source_link" in news]
                blmbrg_recent = [r.result() for r in as_completed(futures)]
        except Exception:
            print traceback.format_exc()
        return blmbrg_recent

    def extractBlmbrg(self, gjob, gdata):
        data_dict = json.loads(gdata.data)
        data_dict["source_name"] = "bloomberg"
        blmbrg_intermediate_data = []
        company_dict = data_dict["company_data"]
        ticker_list = []
        blmbrg_data = []
        last_crawl_timestamp = int(data_dict["recent_development"]["crawled_timestamp_dict"].get("bloomberg",0))
        try:
            last_crawl_date = datetime.date.fromtimestamp(last_crawl_timestamp)
        except ValueError:
            last_crawl_date = datetime.date.fromtimestamp(last_crawl_timestamp/1000)

        if company_dict:
            stripped_comp_name = company_dict[0]['stripped_name']
            company_name = company_dict[0]["company_name"]
            ticker_list.extend(company_dict[0]["ticker"].split(","))
            ticker_list = list(set(ticker_list))

        try:
            for news_type in ["company_news", "press_releases"]:
                data_found = False
                # with ThreadPoolExecutor(16) as pool:
                #     futures = [pool.submit(self.blmbrg_obj.run, company_name, each.strip(), "US", type=news_type) for each in ticker_list]
                #     blmbrg_intermediate_data = [r.result() for r in as_completed(futures)]
                #     blmbrg_intermediate_data = sum(blmbrg_intermediate_data, [])
                blmbrg_intermediate_data = [self.blmbrg_obj.run(company_name, each.strip(), "US", type=news_type) for each in ticker_list]
                blmbrg_intermediate_data = sum(blmbrg_intermediate_data, [])

                blmbrg_intermediate_data = filter(lambda x: len(x) > 1, blmbrg_intermediate_data)
                if blmbrg_intermediate_data:
                    blmbrg_data = self.addBlmbrgData(blmbrg_intermediate_data, last_crawl_date)
                    break

        except Exception:
            print traceback.format_exc()
        try:
            print ">>before count :", len(blmbrg_data)
            blmbrg_data = map(
                    lambda d: self.keymodification.changeKeys(d, "bloomberg", time.time()),
                    NewsHeadingRelevancy().main(blmbrg_data, company_name, stripped_comp_name)
            )
            print ">>After count :", len(blmbrg_data)

        except Exception:
            print "ERROR in News Selection algorithm", traceback.format_exc()
        data_dict["data"] = blmbrg_data
        data_dict["crawled_timestamp"] = int(time.time()) if data_dict["data"] else last_crawl_timestamp
        print ":::::-----CALL TO ACCUMULATOR-----:::::"
        self.gm_client.submit_job("tata_recent_development_accumulator", data=json.dumps(data_dict), background=True, wait_until_complete=False) 
        return json.dumps({})


if __name__ == '__main__':
    print "waiting for request:\n"
    robj = RectDevBlmbergCrawler()
    robj.gm_worker.work()
