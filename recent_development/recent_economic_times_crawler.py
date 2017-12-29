import json
import traceback
import requests
from bs4 import BeautifulSoup
from itertools import takewhile
import gearman
import requests
import datetime
import datetime as DT
import urllib2,cookielib
from urllib import urlopen
from common.mongo_get_store import MongoGetStore
from common.get_proxy import GetProxyClass
from unidecode import unidecode
from recent_development.relevant_checker import *
from recent_development.news_heading_relevancy import NewsHeadingRelevancy

class Economic(object):
    
    def __init__(self):
        print "\n Inside EconimictimesCrawler "
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.mongo_obj = MongoGetStore()
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["recent_development_economic_times"]), self.main)
        self.proxy_dict = GetProxyClass().getProxy()
    
    def crawlData(self,item):
        content_dict={}
        news_list=[]
        if item:
            anchor2 = item.find("a")
            href_url2 = anchor2["href"]
            news_url="https://economictimes.indiatimes.com"+href_url2
            heading_data2 = item.find('h3')
            heading =heading_data2.text.lower()
            heading = unidecode(heading)
            found_date = item.find("time").text
            if found_date:
                raw_date = found_date.split(",")
                if len(raw_date) == 2:
                    raw_date = raw_date[0]
                else:
                    raw = raw_date[0:2]
                    raw_date =' '.join(raw)
                #print raw_date
                news_day = datetime.datetime.strptime(raw_date.strip(),'%d %b %Y')
                today = datetime.datetime.today()
                final_news_date = datetime.datetime.strptime(raw_date.strip(),'%d %b %Y').strftime('%d/%m/%Y')
                # print final_news_date
                diff= today-news_day
                # print diff
                if diff.days < 30:
                    # raw_input(">>>>")
                    content_dict = { "date": final_news_date, "heading" : heading.capitalize(), "link" : news_url }
                # news_list.append(content_dict2)
                    return(content_dict)
    
    def getNews(self,company):
        #comp = "tcs"
        print company
        company=company.replace(" ", "-")
        data_list = []
        try:
            News_dict = {}
            news_list1 = []
            news_list2 = []
            
            header={ "authority":"economictimes.indiatimes.com",
                    "accept-language":"en-GB,en-US;q=0.8,en;q=0.6",
                    "user-agent":"Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/60.0.3112.78 Safari/537.36x-requested-with:XMLHttpRequest"
                    }
           
            url ="https://economictimes.indiatimes.com/topic/"+company+"/news"
            get_data  = urllib2.Request(url,headers=header)
            page = urllib2.urlopen(get_data)
            data = page.read()
            # print data
            if data:
                new_soup = BeautifulSoup(data, "lxml")
                # print new_soup
                new = new_soup.find("li", attrs={'id':"news"})
                if new:
                    news_data = new.findAll("div", attrs={'class':"clr flt topicstry"})
                    # all_data = n.findAll("div",attrs={'class':"flr topicstry"})
                    for element in news_data:
                        # print element
                        content_dict1 = self.crawlData(element)
                        # print content_dict1
    #-------------------add Validator----------------------
                        news_list1.append(content_dict1)
                        format2=element.nextSibling
                        content_dict2 = self.crawlData(format2)
    #----------------------add validdator
                        news_list2.append(content_dict2)
                   
                    data_list = filter(None, news_list1) + filter(None, news_list2)
                    # data_list = sorted(final_list , reverse=True)
                    # print json.dumps(data_list,indent=4)
                    print "Data Received"
                    
                else:
                    print "No data Found"
            #print news_list           
        except Exception as error:
            print "error in getNews",traceback.format_exc(), error
        return data_list
            
    def formatChanger(self, news_list):
        try:
            data_dict = {}
            if news_list:
                for dict_element in news_list:
                    if dict_element:
                        element = ""
                        try:
                            final_news_date = dict_element["date"]
                        except Exception as e:
                            final_news_date = ""
                        if "heading" in dict_element and dict_element["heading"] and "link" in dict_element and dict_element["link"]:
                                    if final_news_date:
                                        if final_news_date.split("/")[-1].strip() not in data_dict:
                                            data_dict[str(final_news_date.split("/")[-1].strip())] = []
                                        element = dict_element["heading"] + " (" + final_news_date + ") Source : " + dict_element["link"]
                                        if element:
                                            data_dict[str(final_news_date.split("/")[-1].strip())].append(element)
                                    else:
                                        element = dict_element["heading"] + " Source : " + dict_element["link"]
                                        now = datetime.datetime.now()
                                        year = now.year
                                        if element:
                                            data_dict[year].append(element)
        except Exception as e:
            print "\n error in format changer : ", traceback.format_exc()
        return data_dict

    def main(self, gjob, gdata):
        try:
            data_dict = json.loads(gdata.data)
            data_dict["data"] = {}
            data_dict["crawler_type"] = "recent_development"
            data_dict["crawler_name"] = "economics_times"
            data_dict["fresh_data"] = False
            company_dict = data_dict["company_data"]
            news_dict = {}
            economictimes_data= {}
            unique_id = data_dict["unique_id"]
            data_from_mongo = data_dict[unique_id].get("economics_times", {})
            crawl_status = data_dict[unique_id].get("economic_times_crawl_status", True)

            if company_dict:
                company_name = company_dict[0]["stripped_name"]
                stripped_comp_name = company_dict[0]['stripped_name']
                company_id = company_dict[0]["id"]
            if crawl_status:
                data_dict["fresh_data"] = True
                try:
                    news_list = self.getNews(company_name)
                    economictimes_data = self.formatChanger(news_list)
                    try:
                        # economictimes_data = filterNews(economictimes_data, company_name)
                        print ">>b4"
                        print json.dumps(economictimes_data, indent = 4)
                        if economictimes_data:
                            for key, value  in economictimes_data.iteritems():
                                economictimes_data[key] = NewsHeadingRelevancy().main(value,company_name, stripped_comp_name )
                        print "after"
                        print json.dumps(economictimes_data, indent = 4)
                        # economictimes_data = NewsHeadingRelevancy.main(economictimes_data,company_name, stripped_comp_name )
                    except Exception:
                        print "ERROR in News Selection algorithm", traceback.format_exc()
                except Exception as e:
                    print "\n Error in economictimes crawler : ", traceback.format_exc()
                data_dict["data"] = economictimes_data
            else:
                data_dict["data"] = data_from_mongo
        except Exception as e:
            print "\n Error in main : ", traceback.format_exc()
        
        self.gm_client.submit_job(str(self.worker_names["recent_development_accumulator"]), data=json.dumps(data_dict), background = True, wait_until_complete=False)
        print "request submitted to accumulator"
        return json.dumps({})

if __name__ == '__main__':
    #Economic().getNews()
    Economic().gm_worker.work()