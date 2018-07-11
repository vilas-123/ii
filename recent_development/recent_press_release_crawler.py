#!/usr/bin/env python
import re
import json
import time
import datetime
import traceback
# from urlparse import urlparse

import nltk
import gearman
import requests
from bs4 import BeautifulSoup
from tqdm import tqdm
from dateutil.parser import parse
from gensim.summarization import summarize

from common.get_proxy import GetProxyClass
from recent_development.clf_news import Classifier
from recent_development.keymodification import KeyModification
from recent_development.news_heading_relevancy import NewsHeadingRelevancy
from recent_development.press_release_url_validator import UrlValidator


class Extractor(object):
    def __init__(self):
        print "\n Inside Company website News Crawler : "
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.gm_client = gearman.GearmanClient([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker = gearman.GearmanWorker([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker.register_task(str(self.worker_names["recent_development_press_release"]), self.run)
        self.keymodification = KeyModification()
        self.url_validator_obj = UrlValidator()
        self.classifer_obj = Classifier()
        self.output_news = {}
        self.timeout = 5
        self.proxy_dict = GetProxyClass().getProxy()

    # def htmlSink(self, link):
    #     rFlag = True
    #     html = ""
    #     hostname = ""
    #     if urlparse(link).scheme == '':
    #         hostname = urlparse("http://"+link).hostname
    #         if not hostname:
    #             hostname = urlparse("https://"+link).hostname
    #             link = "https://"+link
    #         else:
    #             link = "http://"+link
    #     else:
    #         hostname = urlparse(link).hostname
    #     req_html = ""
    #     
    #     try:
    #         req_html = requests.get(link, proxies=self.proxy_dict, timeout=7)
    #     except Exception:
    #         rFlag = False
    #     if not rFlag:
    #         hostname = ""
    #     elif req_html:
    #         html = req_html.text
    #         html = re.sub(re.compile("\n|\t|\r"), "", html).lower()
    #     return html, hostname
    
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
    

    def requestHandler(self,url, snippet_call = False):
        snippet = ""
        hostname = url.split("//")[-1].split("/")[0].split('?')[0].split(':')[0]
        if url.startswith("http:") or url.startswith("https:"):
            try:
                response = requests.get(url, proxies=self.proxy_dict, timeout= 7)
            except Exception:
                response = ""
        else:
            t1_link,t2_link  = "http://"+url,"https://"+url
            try:
                response = requests.get(t1_link, proxies=self.proxy_dict, timeout= 7)
            except requests.exceptions.InvalidURL:
                hostname,snippet,response = self.requestHandler(t2_link, snippet_call)
            except requests.exceptions.Timeout:
                hostname,snippet,response = self.requestHandler(t2_link, snippet_call)   
            except Exception:
                response = ""
        try:
            if response:
                response = response.text
                response = re.sub(re.compile("\n|\t|\r"), "", response).lower()
        except Exception:
            response = ""
                
        if snippet_call:
            if response and not snippet:
                try:
                    snippet = summarize(response, ratio=0.01)
                    if snippet:
                        snippet = re.sub('[^A-Za-z0-9,]+', ' ', BeautifulSoup(snippet,"lxml").text)
                        snippet = self.charExtractor(150,snippet)
                except Exception:
                    snippet = ""
        
        return hostname,snippet,response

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
            # soup_a_tags = [each for each in soup_a_tags if each.has_attr("href") and each.get("href") != "#"]
            soup_a_tags = filter(lambda each: each.has_attr("href") and each.get("href") != "#" ,soup_a_tags )
            # ----------------All text-------------------------------
            soup_text = soup.find_all(text=True)
            soup_text = map(lambda x: x.encode('ascii', 'ignore').strip(), soup_text)

        except Exception:
             print "\n Error in NewPageClean : ", traceback.format_exc()
        return soup_a_tags, soup_text

    # ----------------Matching a and text lines------------------------------
    
    def matchTextLogic(self, soup_a_tags, soup_text, url, hostname,news_list,last_crawl_date,html):
        news_date = ""
        news_heading = ""
        news_link = ""
        # ------------------Match the text and a tag text---------------------
        try:
            
            for index in range(len(soup_a_tags)):
                for j in range(len(soup_text)):
                    if soup_a_tags[index].get_text() and soup_a_tags[index].get_text().strip().encode("utf-8") == soup_text[j].encode("utf-8") and len(soup_text[j].split(" ")) > 4 and soup_a_tags[index].has_attr("href") and soup_a_tags[index].get("href") != "#":
                        news_heading = re.sub('\"', "", soup_a_tags[index].get_text().strip())
                        # if urlparse(soup_a_tags[i].get("href")).hostname is None:
                        #     news_link = hostname + soup_a_tags[i].get("href")
                        # else:
                        #     news_link = soup_a_tags[i].get("href")
                        if soup_a_tags[index].get("href").split("//")[-1].split("/")[0].split('?')[0].split(':')[0].find(".") > 0:
                            news_link = soup_a_tags[index].get("href")
                        else: news_link = hostname + soup_a_tags[index].get("href")
			try:
                                if news_link and news_link[-4:] in [".pdf"]: 
					news_link =""
					continue
                        except Exception:
                                news_link = ""
				continue

                        if news_link and j > 1 and not news_date:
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
                                            news_date = (datetime.date.today() - datetime.timedelta(days=365))
                                        break
                            except Exception:
                                continue
                                
                        if news_link and news_heading and news_date and news_date > last_crawl_date and self.classifer_obj.test(news_heading)[0] == "news" and len(str(news_date.year)) == 4:
                            _,snippet,_ = self.requestHandler(news_link.encode("utf-8"),True)
                            news_dict = {
                                "heading": news_heading,
                                "link": news_link,
                                "date": news_date.strftime('%d/%m/%Y'),
                                # "hostname": hostname,
                                # "page_url": url,
                                "snippet" : snippet
                            }
                            if news_dict not in news_list :
                                news_list.append(news_dict)
        except Exception:
                print "\n Error in matchTextLogic : ", traceback.format_exc()
	except :
		print traceback.format_exc()
    
    # def getSnippet(self,link,hostname,page_url):
    #     response = ""
    #     try:
    #         hit_by = link if link.startswith("http") else "https://"+link
    #         rqst = requests.get(hit_by, proxies = self.proxy_dict, timeout = 10).text
    #         response = summarize(rqst, ratio=0.01)
    #     except Exception as e:
    #         print "Skipped link :",link,e
    #     if not response and hostname and not link.startswith("http") and not link.startswith("www"):
    #         try:
    #             hit_by = hostname+link if hostname.startswith("http") else "https://"+hostname+link
    #             rqst = requests.get(hit_by, proxies = self.proxy_dict, timeout = 10).text
    #             response = summarize(rqst, ratio=0.01)
    #             link = hostname+link
    #         except Exception as e:
    #             print "Skipped hostname:",hostname,e
    #     if response:
    #         response = BeautifulSoup(response,"lxml").text
    #     elif not link.startswith("http") or link.startswith("www"):
    #         link = page_url
    #     return response[:150],link
    # def selectedNews(self, news_list, press_release_last_crawl):
    #     selected_news = []
    #     try:
    #         if press_release_last_crawl:
    #             last_crawl_date = datetime.date.fromtimestamp(press_release_last_crawl)
    #         else:
    #             last_crawl_date = (datetime.date.today() - datetime.timedelta(days=365))
    # 
    #         for n_dict in news_list:
    #             try:
    #                 n_date = parse(n_dict["date"]).date() if "date" in n_dict and n_dict["date"] else ""
    #             except Exception:
    #                 n_date = ""
    #         
    # 
    #             if n_date and n_date > last_crawl_date and "heading" in n_dict and n_dict["heading"] and "link" in n_dict and n_dict["link"]:
    #                 n_dict["date"] = n_date.strftime('%d/%m/%Y')
    #                 n_dict["snippet"], n_dict["link"] = self.getSnippet(n_dict["link"], n_dict["hostname"], n_dict["page_url"])
    #                 selected_news.append(n_dict)
    #     except Exception:
    #         print traceback.format_exc()
    #     return selected_news

    def run(self, gjob, gdata):
        print "call received ....."
        url_dict = {}
        data_dict = json.loads(gdata.data)
        data_dict["data"] = {}
        data_dict["crawler_type"] = "recent_development"
        data_dict["crawler_name"] = "press_release"
        data_dict["fresh_data"] = False
        company_dict = data_dict["company_data"]
        news_list = []
        press_release_news_data = []
        unique_id = data_dict["unique_id"]
        press_release_last_crawl = data_dict[unique_id].get("press_release_last_crawl", 0)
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
            data_dict["fresh_data"] = True
            self.url_validator_obj.getData(company_name, check_url, stripped_check_url,url_dict)
            for url, details in url_dict.items():
                # html, hostname = self.htmlSink(url.encode("utf-8"))
		try:
			if url and url.strip()[-4:] in [".pdf"]:
				continue
                except Exception:
			continue

                hostname,_,html = self.requestHandler(url.encode("utf-8"),False)
                if html:
                    soup_a_tags, soup_text = self.newsPageClean(html)
                    if soup_a_tags and soup_text:
                        self.matchTextLogic(soup_a_tags, soup_text, url, hostname,news_list,last_crawl_date,html)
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
        data_dict["data"] = news_list
        data_dict[unique_id]["crawled_timestamp_dict"] = {"press_release": time.time() if data_dict["data"] else press_release_last_crawl}
	print "accumulator call sent..." 
        self.gm_client.submit_job(str(self.worker_names["recent_development_accumulator"]), data=json.dumps(data_dict), background=True, wait_until_complete=False)
        return json.dumps({})


if __name__ == "__main__":
    eone = Extractor()
    eone.gm_worker.work()
