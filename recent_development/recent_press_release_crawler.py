#!/usr/bin/env python
from common.mongo_get_store import MongoGetStore
import re
import sys
import json
import time
import gearman
import requests
import datetime
import traceback
#import dryscrape
from bs4 import BeautifulSoup
from urlparse import urlparse
from htmllib import HTMLParser
from recent_development.press_release_url_validator import UrlValidator
# from news_validator import NewsValidator
from dateutil.parser import parse
from recent_development.clf_news import Classifier
from common.get_proxy import GetProxyClass
from recent_development.relevant_checker import *
from recent_development.news_heading_relevancy import NewsHeadingRelevancy

class Extractor(object):
    def __init__(self):
        print "\n Inside Company website News Crawler : "
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["recent_development_press_release"]), self.run)
        # self.gm_worker.register_task("recent_company_news_crawler", self.run)
        self.mongo_obj = MongoGetStore()
        #self.get_date_obj = GetDate()
        self.url_validator_obj = UrlValidator()
        self.classifer_obj = Classifier()
        self.output_news={}
        self.timeout = 5
        self.proxy_dict = GetProxyClass().getProxy()

    def htmlSink(self, link):
        #session = dryscrape.Session()
        #print(session.complete_url(link))
        
        rFlag = True
        html = ""
        hostname = ""
        #Hostname Present or not
        if urlparse(link).scheme == '':
            
            hostname = urlparse("http://"+link).hostname
            if not hostname:
                hostname = urlparse("https://"+link).hostname
                link = "https://"+link
            else:
                link = "http://"+link
                
        else:
            hostname = urlparse(link).hostname

        #session.set_timeout(self.timeout)#
        req_html = ""
        try:
            #session.visit(link)
            #print(session.status_code())
            # print "link====>>", link
            req_html = requests.get(link, proxies = self.proxy_dict, timeout = 10)

            print(req_html.status_code)
        except Exception as e:
            rflag = False
            #print "\n Error in HtmlSink : ", traceback.format_exc()
        #-------------------------------Cleaning html----------------------------
        if not rFlag:
            html = ""
            hostname = ""
        elif req_html:
            html = req_html.text
            html = re.sub(re.compile("\n|\t|\r"),"",html).lower()
        return (html, hostname)

    #-----------------------------Cleaning the webpage--------------------------------------
    def newsPageClean(self, html):
        try:
            soup_a_tags = [] # all a tags
            soup_text = [] # all text list
            
            #--------------Cleaning html---------------------
            html = re.sub(re.compile("<!--.*?-->"), "", html)
            html.strip().encode('utf-8')
            soup = BeautifulSoup(html,"html.parser")
            
            for i in soup(["script", "option", "select", "nav", "iframe", "style", "input", "link", "noscript", "footer"]):
                i.decompose()
            #-------------------finding a tag----------------------------
            soup_a_tags = soup.find_all("a")
            soup_a_tags = [each for each in soup_a_tags if each.has_attr("href") and each.get("href") != "#"]
            #-----------------All text-------------------------------
            soup_text = soup.find_all(text = True)
            soup_text = map(lambda x : x.encode('ascii','ignore').strip(), soup_text)

        except Exception as e:
             print "\n Error in NewPageClean : ", traceback.format_exc()
        return soup_a_tags, soup_text

    #-----------------Matching a and text lines------------------------------
    def matchTextLogic(self, soup_a_tags, soup_text, url, hostname):
        rFlag = True
        matched_text = []
        matched_a_text = []
        count_dict = {}

        news_list = []
        news_date = ""
        news_heading = ""
        news_link = ""

        #-------------------Match the text and a tag text---------------------
        
        try:            
            for i in range(len(soup_a_tags)):
                for j in range(len(soup_text)):
                # for j in range(len([z for z in soup_text if z])):    
                    if soup_a_tags[i].get_text() and soup_a_tags[i].get_text().strip().encode("utf-8") == soup_text[j].encode("utf-8") and len(soup_text[j].split(" ")) >4 and  soup_a_tags[i].has_attr("href") and soup_a_tags[i].get("href") != "#":
                        # print soup_a_tags[i]
                        news_heading = re.sub('\"',"",soup_a_tags[i].get_text().strip())
                        if urlparse(soup_a_tags[i].get("href")).hostname == None:
                            news_link = hostname + soup_a_tags[i].get("href")
                        else:
                            news_link = soup_a_tags[i].get("href")
                        news_dict = {}
                        if j > 1:
                            for x in range(j-2, j+3):
                                news_date = ""
                                try:
                                    news_date = parse(soup_text[x])

                                except Exception as e:
                                    continue

                                if news_date:
                                    if news_date > datetime.datetime.today():
                                        news_date = datetime.datetime(datetime.datetime.today().year -1, news_date.month , news_date.day)
                                    break
                        
                        if news_link and news_heading:
                            # print(news_heading)
                            if self.classifer_obj.test(news_heading)[0] == "news":
                                if not bool(news_date):
                                    news_dict = { "heading" : news_heading, "link" : news_link, "date" : news_date}
                                else:
                                    if len(str(news_date.year))==4:
                                        news_dict = { "heading" : news_heading, "link" : news_link, "date" : news_date.strftime('%d/%m/%Y')}
                                news_list.append(news_dict)
            # print "News_list ---------------> ", news_list
        except Exception as e:
                print "\n Error in matchTextLogic : ", traceback.format_exc()
        return news_list

    def formatChanger(self, news_list):
        try:
            data_dict = {}
            today = datetime.date.today()
            for dict_element in news_list:
                list_element = ""
                if "date" in dict_element and dict_element["date"] and len(dict_element["date"].split("/")) == 3:
                    someday = datetime.date(int(dict_element["date"].split("/")[2]), int(dict_element["date"].split("/")[1]),int(dict_element["date"].split("/")[0]))
                    diff = today - someday
                    if diff.days < 30:
                        if dict_element["date"].split("/")[2].strip() not in data_dict:
                            data_dict[dict_element["date"].split("/")[2].strip()] = []
                        list_element = dict_element["heading"] + "| (" + dict_element["date"] + ") Source : " + dict_element["link"]
                        data_dict[dict_element["date"].split("/")[2].strip()].append(list_element)
                elif "heading" in dict_element and dict_element["heading"] and "link" in dict_element and dict_element["link"]:
                    if str(datetime.datetime.now().year) not in data_dict:
                        data_dict[str(datetime.datetime.now().year)] = []
                    list_element = dict_element["heading"] + "| Source : " + dict_element["link"]
                    data_dict[str(datetime.datetime.now().year)].append(list_element)
        except Exception as e:
           print "heading : ", dict_element["heading"]
           # print "date : ", final_date
           print "link : ", dict_element["link"]
           print "\n error in format changer : ", traceback.format_exc()
        return data_dict


    def run(self, gjob, gdata):
        try:
            url_dict = {}
            data_dict = json.loads(gdata.data)
            data_dict["data"] = {}
            data_dict["crawler_type"] = "recent_development"
            data_dict["crawler_name"] = "press_release"
            data_dict["fresh_data"] = False
            company_dict = data_dict["company_data"]
            news_list = []
            press_release_news_data = {}
            unique_id = data_dict["unique_id"]
            data_from_mongo = data_dict[unique_id].get("press_release_news_data", {})
            crawl_status = data_dict[unique_id].get("press_release_crawl_status", True)
            if company_dict:
                company_name = company_dict[0]["stripped_name"]
                stripped_comp_name = company_dict[0]['stripped_name']
                company_id = company_dict[0]["id"]
            if "company_url" in company_dict[0]:
                check_url = company_dict[0]["company_url"]
                check_url = check_url.split("/")[0]
            if "stripped_url" in company_dict[0]:
                stripped_check_url = company_dict[0]["stripped_url"]
                stripped_check_url = stripped_check_url.split("/")[0]

            else:
                stripped_check_url = check_url
            if crawl_status:
                try:
                    st = time.time()
                    data_dict["fresh_data"] = True
                    url_dict = self.url_validator_obj.main(company_name, check_url, stripped_check_url)
                    news_list = []
                    for counter, url in enumerate(url_dict.keys()):
                        print "\n url : ", url
                        html, hostname = self.htmlSink(url.encode("utf-8"))
                        if html:
                            
                            soup_a_tags, soup_text = self.newsPageClean(html)
                            # if soup_a_tags and len(soup_a_tags) < 100 and soup_text and len(soup_text) < 5000:
                            if soup_a_tags and soup_text :
                                news_list.extend(self.matchTextLogic(soup_a_tags, soup_text, url, hostname))
                                news_list = [ dict(t) for t in set([tuple(d.items()) for d in news_list]) ]
                        if len(news_list) >= 15 or counter > 5:
                            break
                    data_dict["data"] = self.formatChanger(news_list)
                    print "\n Total time taken for crawling : ", time.time() - st
                except Exception as e:
                    print "\n Error in recent dev from company website crawling : ",traceback.format_exc()
                    data_dict["data"] = press_release_news_data
            else:
                data_dict["data"] = data_from_mongo
            try:
                # print json.dumps(data_dict["data"], indent = 4)
                # print len(data_dict["data"])
                # data_dict["data"] = filterNews(data_dict["data"], company_name)
                print ">>Before", company_name, stripped_comp_name
                print json.dumps(data_dict["data"], indent = 4)
                if "data" in data_dict and data_dict["data"]:
                    for key, value  in data_dict["data"].iteritems():
                        data_dict["data"][key] = NewsHeadingRelevancy().main(value,company_name, stripped_comp_name )
                # print json.dumps(data_dict["data"], indent = 4)
                print ">>After"
                print json.dumps(data_dict["data"], indent = 4)
                # print len(data_dict["data"])
                
            except Exception:
                print "ERROR in News Selection algorithm", traceback.format_exc()
        except Exception as e:
            print "\n Error in  run : ", traceback.format_exc()
        self.gm_client.submit_job(str(self.worker_names["recent_development_accumulator"]), data = json.dumps(data_dict), background = True, wait_until_complete = False)
        return json.dumps({})



if __name__== "__main__":
    eone = Extractor()
    eone.gm_worker.work()



      #
        #                     #matched_text.append(j)
        #                     #matched_a_text.append(i)
        #
        #
        # #------------------------News Text and href link dict---------------------------
        # #st=time.time()
        # for i, j in zip(matched_a_text, matched_text):
        #     if soup_a_tags[i].has_attr("href") and soup_a_tags[i].get("href")!="#":
        #         if urlparse(soup_a_tags[i].get("href")).hostname == None:
        #             #news_dict[soup_text[j]]=hostname+soup_a_tags[i].get("href").encode("utf-8")
        #             news_pre_list.append((soup_text[j], hostname + soup_a_tags[i].get("href").encode("ascii","ignore")))
        #         else:
        #             #news_dict[soup_text[j]]=soup_a_tags[i].get("href").encode("utf-8")
        #             news_pre_list.append([soup_text[j], soup_a_tags[i].get("href").encode("ascii","ignore")])
        #
        # #print(time.time()-st)
        # #raw_input("--News Text and href link dict---")
        #
        #  #------------------------News Text and count dict---------------------------
        # #st=time.time()
        # count_dict = Counter([i[0] for i in news_pre_list])
        # for i in count_dict:
        #     if count_dict[i] == 1:
        #         temp = []
        #         temp.append(i[1])
        #         news_dict[i[0]] = temp
        # #print(time.time()-st)
        # #raw_input("--News Text and count dict---")
        #
        #
        #  # ------------------Finding date in news_dict--------------
        # #st=time.time()
        # scrapdate = dict()
        # for i in news_pre_list:
        #     for j in range(len(soup_text)):
        #         if i[0] == soup_text[j]:
        #             try:
        #                 scrapdate[i[0]]=[soup_text[j-2],soup_text[j-1],soup_text[j],soup_text[j+1],soup_text[j+2]]
        #             except IndexError as i:
        #                 scrapdate[i[0]]=[soup_text[j]]
        #
        # #print(time.time()-st)
        # #raw_input("--textlines above and down---")
        #
        # #st=time.time()
        # for i in scrapdate.keys():
        #     dateNoneCount=0
        #     try:
        #         for x in scrapdate[i]:
        #             newsdate=dateparser.parse(x,date_formats=['%d %b %Y','%d %B %Y','%b %d %Y','%B %d %Y','%Y %d %b','%Y %d %B'])
        #             dateNoneCount=dateNoneCount+1
        #             if newsdate!=None:
        #                 news_dict[i].append(str(newsdate.date()))
        #                 break
        #             #--------------Check auto destruct-------------------
        #             if dateNoneCount>=4:
        #                 for z in range(len(soup_text)):
        #                     if i == soup_text[z]:
        #                         try:
        #                             newsdatex=dateparser.parse(soup_text[z-3],date_formats=['%d %b %Y','%d %B %Y','%b %d %Y','%B %d %Y','%Y %d %b','%Y %d %B'])
        #                             newsdatey=dateparser.parse(soup_text[z+3],date_formats=['%d %b %Y','%d %B %Y','%b %d %Y','%B %d %Y','%Y %d %b','%Y %d %B'])
        #                             if newsdatex !=None:
        #                                 news_dict[i].append(str(newsdatex.date()))
        #                             if newsdatey !=None:
        #                                 news_dict[i].append(str(newsdatey.date()))
        #                             elif newsdatex==None and newsdatey==None:
        #                                 pass
        #                         except IndexError as i:
        #                             pass
        #




        #----------------count logic--------------------
                                # if soup_a_tags[i].get_text() not in count_dict:
                        #     count_dict[soup_a_tags[i].get_text()] = 0
                        # count_dict[soup_a_tags[i].get_text()] += 1
                        #if condition in count_dict and count_dict[news_heading] == 1
                        #count duplicates removal
            # for news_element_dict in tmp_news_list:
            #     if news_element_dict["heading"] in count_dict and count_dict[news_element_dict["heading"]] == 1:
            #         news_list.append(news_element_dict)
            # print tmp_news_list
            # raw_input("-----------")


         #-----------request logic
           # if session.status_code()!=200:
            #     req_html=requests.get(link,verify=True)
            #     if req_html.status_code==200:
            #         reqFlag=True

            # if reqFlag:
            #     html=req_html.text


        #-------------Date logic#print "\n Error in Date Logic: ", traceback.format_exc()
        #news_date2=self.get_date_obj.dateFinder(soup_text[x])
        #if news_date2[0] and news_date2[0]["date"]:
            #print news_date2[0]
            #news_date=parse(news_date2[0]["date"]["$eq"])
