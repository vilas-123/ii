import datetime
import re
import json
import time
import traceback

import gearman
import requests
from bs4 import BeautifulSoup
from dateutil.parser import parse
from gensim.summarization import summarize

from common.bloombergCompanyInfo import BloombergCrawl
from common.get_proxy import GetProxyClass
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
        self.proxy_dict = GetProxyClass().getProxy()

    def getSnippet(self, link):
        response = ""
        try:
            # hit_by = link if link.startswith("http") else "https://" + link
            ind = link.find('?')
            if ind != -1:
                hit_by = link[:ind]
            else:
                hit_by = link
            rqst = requests.get(hit_by, proxies=self.proxy_dict, timeout=10)
            soup = BeautifulSoup(rqst.text, 'html.parser')
            if 'transcript' in soup.text:
                content = soup.text
                content = re.sub(r'\\n', ' ', content)
                content = re.sub(r'\\r', ' ', content)
                content = ' '.join(content.split())
                start_ind = content.index('transcript')
                end_ind = content[start_ind:].index('}')
                content = content[start_ind: start_ind + end_ind]
                ind = content.index(':')
                content = content[ind+2:].lower()
                response = summarize(content, ratio=0.01)
                if len(response) < 100:
                    response = summarize(content, ratio=0.05)
                if len(response) < 100:
                    response = summarize(content, ratio=0.15)
            else:
                body = BeautifulSoup(rqst.content, 'html.parser')
                paras = body.findAll('p')
                paras = [i.text for i in paras]
                paras = ' '.join(paras)
                response = summarize(paras, ratio=0.01)
                if len(response) < 100:
                    response = summarize(paras, ratio=0.05)
                if len(response) < 100:
                    response = summarize(paras, ratio=0.15)
        except Exception as e:
            print "Skipped link :", link, e

        return response[:150]

    def addBlmbrgData(self,  blmbrg_data, last_crawl_date):
        all_appended_news = []
        blmbrg_recent = []

        today = datetime.date.today()

        try:
            for news in blmbrg_data:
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
                        snippet = self.getSnippet(link)
                        string = {"heading": news["headline"], "date": news_date, "link": link, "snippet": snippet}
                        blmbrg_recent.append(string)
                        all_appended_news.append(news["headline"])
        except Exception:
            print traceback.format_exc()
        return blmbrg_recent

    def extractBlmbrg(self, gjob, gdata):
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
            ticker_list.extend(company_dict[0]["ticker"].split(","))
            ticker_list = list(set(ticker_list))

        # data_dict["fresh_data"] = True
        try:
            for news_type in ["company_news", "press_releases"]:
                data_found = False
                for each in ticker_list:
                    each = each.strip()
                    blmbrg_intermediate_data = self.blmbrg_obj.run(company_name, each, "US", type=news_type)
                    if len(blmbrg_intermediate_data) > 1:
                        data_found = True
                        break
                if data_found:
                    blmbrg_data = self.addBlmbrgData(blmbrg_intermediate_data, last_crawl_date)
                    break
        except Exception as e:
            print traceback.format_exc()
        data_dict["data"] = blmbrg_data
        try:
            print ">>before count :", len(blmbrg_data)
            blmbrg_data = map(
                    lambda d: self.keymodification.changeKeys(d, "bloomberg", time.time()),
                    NewsHeadingRelevancy().main(blmbrg_data, company_name, stripped_comp_name)
            )

            print ">>After count :", len(blmbrg_data)
            from pprint import pprint
            pprint(blmbrg_data)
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
