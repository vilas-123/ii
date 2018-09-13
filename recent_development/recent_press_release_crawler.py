#!/usr/bin/env python
import re
import json
import time
import datetime
import traceback
# from urlparse import urlparse

import nltk
import gearman
from bs4 import BeautifulSoup
from dateutil.parser import parse
from gensim.summarization import summarize
from multiprocessing import Process,Manager
from common.get_proxy import GetProxyClass

from common.network_IO_requests import Helper
from recent_development.clf_news import Classifier
from recent_development.keymodification import KeyModification
from recent_development.news_heading_relevancy import NewsHeadingRelevancy
from recent_development.press_release_url_validator import UrlValidator

class Extractor(Helper):
    def __init__(self):
        super(Extractor, self).__init__()
        print "\n Inside Company website News Crawler : "
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        self.gm_client = gearman.GearmanClient([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker = gearman.GearmanWorker([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker.register_task("tata_recent_development_press_release", self.run)
        self.keymodification = KeyModification()
        self.url_validator_obj = UrlValidator()
        self.proxy_dict = GetProxyClass().getProxy()
        self.classifer_obj = Classifier()
        self.output_news = {}
        self.timeout = 5
        self.manager = Manager()

    def charExtractor(self,number,str1):
        token = nltk.tokenize.wordpunct_tokenize(str1)
        sentence = list(map(len,token))
        sumchar = 0
        output = []

        if number==0:
            return "".join(output)
        if number > len(str1.replace(" ","")):
            return str1

        else:
            for i in range(len(sentence)):
                sumchar += sentence[i]
                if sumchar == number or sumchar > number:
                    output = token[:i+1]
                    break

        return " ".join(output)

    # --------------------Cleaning the webpage------------------
    def newsPageClean(self, html):
        try:
            soup_a_tags = []  # all a tags
            soup_text = []  # all text list

            # -------------Cleaning html---------------------
            html = re.sub(re.compile("<!--.*?-->"), "", html)
            html.strip().encode('utf-8')

            soup = BeautifulSoup(html, "html.parser")

            for i in soup(["script", "option", "select", "nav", "iframe", "style", "input", "link", "noscript", "footer"]):
                i.decompose()
            # ------------------finding a tag----------------------------
            soup_a_tags = soup.find_all("a")
            soup_a_tags = filter(lambda each: each.has_attr("href") and each.get("href") != "#" ,soup_a_tags )
            # ----------------All text-------------------------------
            soup_text = soup.find_all(text=True)
            soup_text = map(lambda x: x.encode('ascii', 'ignore').strip(), soup_text)

        except Exception:
             print "\n Error in NewPageClean : ", traceback.format_exc()
        return soup_a_tags, soup_text

    # ----------------Matching a and text lines------------------------------
    def matchTextLogic(self, url,news_list,last_crawl_date):
        snippet = ""
        hostname, request_status, html = self.requestHandler("press_release",url.encode("utf-8"),timeout=20)
        if html:
            soup_a_tags, soup_text = self.newsPageClean(html)
            if not bool(soup_a_tags and soup_text): return ""
            news_date = ""
            news_heading = ""
            news_link = ""
            # ------------------Match the text and a tag text---------------------
            try:
                for index in range(len(soup_a_tags)):
                    for j in range(len(soup_text)):
                        if soup_a_tags[index].get_text() and soup_a_tags[index].get_text().strip().encode("utf-8") == soup_text[j].encode("utf-8") and len(soup_text[j].split(" ")) > 4 and soup_a_tags[index].has_attr("href") and soup_a_tags[index].get("href") != "#":
                            news_heading = re.sub('\"', "", soup_a_tags[index].get_text().strip())
                            if soup_a_tags[index].get("href").split("//")[-1].split("/")[0].split('?')[0].split(':')[0].find(".") > 0 and bool(soup_a_tags[index].get("href").startswith("www.") or soup_a_tags[index].get("href").startswith("http")):
                                news_link = soup_a_tags[index].get("href")
                            else: news_link = hostname  + ( "" if hostname.endswith("/") else "/" ) + soup_a_tags[index].get("href")
                            try:
                                if news_link and news_link[-4:] in [".pdf"]:
                                    news_link =""
                                    continue
                            except Exception:
                                    news_link = ""
                                    continue
                            if j > 1 and not news_date:
                                try:
                                    for x in range(j-2, j+3):
                                        news_date = ""
                                        try:
                                            if not soup_text[x]:
                                                continue
                                            news_date = parse(soup_text[x]).date()
                                        except Exception as e:
                                            continue
                                        if news_date:
                                            if news_date > datetime.date.today():
                                                news_date = ""
                                                continue
                                            else:
                                                break
                                except Exception:
                                    pass

                            if news_link and news_heading and news_date and news_date > last_crawl_date and self.classifer_obj.test(news_heading)[0] == "news" and len(str(news_date.year)) == 4:
                                hostname,request_status, response = self.requestHandler("press_release", news_link.encode("utf-8"), timeout=10)
                                if response:
                                    try:
                                        snippet = summarize(response, ratio=0.01)
                                        if snippet:
                                            snippet = re.sub('[^A-Za-z0-9,]+', ' ', BeautifulSoup(snippet,"lxml").text)
                                            snippet = self.charExtractor(150,snippet)
                                    except Exception:
                                        snippet = ""
                                news_dict = {
                                    "heading": news_heading,
                                    "link": news_link,
                                    "date": news_date.strftime('%d/%m/%Y'),
                                    "snippet" : snippet
                                }
                                if news_dict not in news_list :
                                    news_list.append(news_dict)
            except Exception:
                print "\n Error in matchTextLogic : ", traceback.format_exc()

    def run(self, gjob, gdata):
        print "call received ....."
        url_dict = {}
        instant = json.loads(gdata.data)
        instant["source_name"] = "press_release"
        company_dict = instant["company_data"]
        news_list = self.manager.list()
        press_release_last_crawl = int(instant["recent_development"]["crawled_timestamp_dict"].get("press_release",0))
        if company_dict:
            company_name = company_dict[0]["stripped_name"]
            print "company_name :",company_name
            stripped_comp_name = company_dict[0]['stripped_name']
            if "company_url" in company_dict[0]:
                check_url = company_dict[0]["company_url"]
                check_url = check_url.split("/")[0]
            if "stripped_url" in company_dict[0]:
                stripped_check_url = company_dict[0]["stripped_url"]
                stripped_check_url = stripped_check_url.split("/")[0]
            else:
                stripped_check_url = check_url
        if press_release_last_crawl:
            last_crawl_date = datetime.date.fromtimestamp(press_release_last_crawl)
        else:
            last_crawl_date = (datetime.date.today() - datetime.timedelta(days=365))
        try:
            self.url_validator_obj.getData(company_name, check_url, stripped_check_url,url_dict)
            for url, details in url_dict.items():
                self.processCreater( url,news_list,last_crawl_date)
        except Exception:
            print "\n Error in recent dev from company website crawling : "
            print traceback.format_exc()
        try:
            # press_release_news_data = self.selectedNews(news_list, press_release_last_crawl)

            print ">>Before count :", len(news_list)
            news_list = map(
                    lambda d: self.keymodification.changeKeys(d, "press_release", time.time()),
                    NewsHeadingRelevancy().main(news_list, company_name, stripped_comp_name)
            )
            print ">>After count :", len(news_list)
        except Exception:
            print "ERROR in News Selection algorithm", traceback.format_exc()
        instant["data"] = list(news_list)
        instant["crawled_timestamp"] = int(time.time()) if instant["data"] else press_release_last_crawl
        print ":::::-----CALL TO ACCUMULATOR-----:::::"
        self.gm_client.submit_job("tata_recent_development_accumulator", data=json.dumps(instant), background=True, wait_until_complete=False)
        return json.dumps({})


    def processCreater(self, url, news_list,last_crawl_date):
        stat_time = time.time()
        try:
            action_process = Process(target=self.matchTextLogic, args = (url,news_list,last_crawl_date))
            action_process.start()
            action_process.join(timeout=60)
        except Exception:
            print traceback.format_exc()
        try:
            # We terminate the process.
            action_process.terminate()
        except Exception:
            print traceback.format_exc()
        print "Excecution Time in Seconds : ", int(time.time() - stat_time)


if __name__ == "__main__":
    eone = Extractor()
    eone.gm_worker.work()
