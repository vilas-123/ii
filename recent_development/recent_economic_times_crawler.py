import json
import traceback
import requests
from bs4 import BeautifulSoup
from itertools import takewhile
import gearman
import requests
import datetime
import datetime as DT
from common.mongo_get_store import MongoGetStore
from common.get_proxy import GetProxyClass
from recent_development.relevant_checker import *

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
    
    def getNews(self,company):
        #comp = "tcs"
        news_list =[]
        news_dict = {}
        print "crawling >>>>>>>>>>>>>>>>>>>>>",company
        get_data  = requests.get("https://economictimes.indiatimes.com/topic/"+company)
        if get_data.status_code == 200:
            get_news_data = get_data.content
        new_soup = BeautifulSoup(get_news_data, "lxml")
        try:
            data_soup = new_soup.find("div", attrs={'class':"links tac"})
            if data_soup:
                link = data_soup.find("a")["href"]
                news_data  = requests.get("https://economictimes.indiatimes.com/"+link)
                #print news_data
                if news_data.status_code:
                    news_page = news_data.content
                news_soup = BeautifulSoup(news_page, "lxml")
                data = news_soup.find("div", attrs={'class':"all"})
                class_list = ["headingText","storyDate"]
                if data:
                    all_data = data.findAll("div", attrs={'class':"headingText"})
                    for heading_data in all_data:
                        link = heading_data.find("a")
                        span = heading_data.find('span')
                        span.decompose()
                        heading = heading_data.text
                        # print "heading>>>>>>>",heading
                        if link:
                            news_link= link["href"]
                            #print news_link
                            final_link = "https://economictimes.indiatimes.com/"+news_link
                            news_date= heading_data.nextSibling.text
                            #print date
                        else:
                            link_class = heading_data.nextSibling
                            final_link = link_class["href"]
                            #print">>>>>>>>>>>>>>>>>",final_link
                            news_date = link_class.nextSibling.text
                        if news_date:
                            raw_date = news_date.split(",")
                        if len(raw_date) == 2:
                            raw_date = raw_date[0]
                        else:
                            raw = raw_date[0:2]
                            raw_date =' '.join(raw)
                        #print raw_date
                        final_news_date = datetime.datetime.strptime(raw_date.strip(),'%d %b %Y').strftime('%m/%d/%Y')
                        #print final_news_date
                        today = DT.date.today()
                        week_ago = today-DT.timedelta(days = 7)
                        last_date =week_ago.strftime('%m/%d/%Y')
                        if last_date <= final_news_date:
                            news_dict = {"date":final_news_date, "heading" : heading.capitalize(), "link" : final_link }
                            news_list.append(news_dict)
                            print json.dumps(news_dict,indent = 3)
            #print news_list           
        except Exception as error:
            print "error in getNews",traceback.format_exc()
        return news_list
    
    def formatChanger(self, news_list):
        try:
            data_dict = {}
            for dict_element in news_list:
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
            print "heading : ", dict_element["heading"]
            print "date : ", final_news_date
            print "link : ", dict_element["link"]
            print "\n error in format changer : ", traceback.format_exc()
        return data_dict

    def main(self, gjob, gdata):
        
        try:
            data_dict = json.loads(gdata.data)
            data_dict["data"] = {}
            data_dict["crawler_type"] = "recent_development"
            data_dict["crawler_name"] = "economic_times"
            data_dict["fresh_data"] = False
            company_dict = data_dict["company_data"]
            news_dict = {}
            economictimes_data= {}
            unique_id = data_dict["unique_id"]
            data_from_mongo = data_dict[unique_id].get("economic_times", {})
            crawl_status = data_dict[unique_id].get("economic_times_crawl_status", True)

            if company_dict:
                company_name = company_dict[0]["stripped_name"]
                company_id = company_dict[0]["id"]
            if crawl_status:
                data_dict["fresh_data"] = True
                try:
                    news_list = self.getNews(company_name)
                    economictimes_data = self.formatChanger(news_list)
                    try:
                        economictimes_data = filterNews(economictimes_data, company_name)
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
        return json.dumps({})

if __name__ == '__main__':
    #Economic().getNews()
    Economic().gm_worker.work()