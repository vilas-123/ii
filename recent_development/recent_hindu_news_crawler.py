from bs4 import BeautifulSoup
import requests
import datetime as DT
import traceback
import json
import re
import gearman
import time
from dateutil.parser import parse
from common.mongo_get_store import MongoGetStore
from common.get_proxy import GetProxyClass
from recent_development.relevant_checker import *
from recent_development.news_heading_relevancy import NewsHeadingRelevancy

class  HinduNews(object):
    def __init__(self):
        print "\n Inside HinduNewsCrawler"
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.mongo_obj = MongoGetStore()
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["recent_development_hindu_news"]), self.main)
        self.proxy_dict = GetProxyClass().getProxy()
    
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
    
    def month_string_to_number(self,string):
        try:
            if string and (len(string) >= 3):
                m = {
                     'jan': 1,
                     'feb': 2,
                     'mar': 3,
                     'apr':4,
                     'may':5,
                     'jun':6,
                     'jul':7,
                     'aug':8,
                     'sep':9,
                     'oct':10,
                     'nov':11,
                     'dec':12
                    }
            s = string.strip()[:3].lower()
            month_num = m[s] if s in m else ""
        except Exception as e:
            print "Error",e
        return month_num
    
    def getData(self,company):
        company = company.replace(" ","-")
        content_dict = {}
        news_list = []
        try:
            today = str(DT.date.today())
            today_date_secnd =  time.mktime(time.strptime(today, "%Y-%m-%d"))
            month_second = 2592000  
            url = "http://www.firstpost.com/tag/"+company
            # import pdb;pdb.set_trace()
            response_data = requests.get(url)
            # print response_data
            try:
                html_data = response_data.content
                soup = BeautifulSoup( html_data, "lxml")
                data = soup.find('ul',attrs={'class':"articles-list"})
                for item in data.findAll('li'):
                    anchor = item.find('a', attrs={'class':"list-item-link"})
                    link = anchor["href"]
                    headingClass = anchor.find('p',attrs={'class':"list-title"})
                    heading = headingClass.text
                    heading = heading.encode('utf-8').lower()
                    dateData = anchor.find('p',attrs={'class':"text-muted"})
                    dataofDate=dateData.text
                    listDate1 = dataofDate.split(" ")
                    # listDate2 = listDate1.split(" ")
                    month = self.month_string_to_number(listDate1[0])
                    listDate1[0] = str(month)
                    changedate = parse(" ".join(listDate1))
                    date = changedate.strftime('%d/%m/%Y')
                    all_date_secnd = time.mktime(time.strptime(date, "%d/%m/%Y"))
                    diff = today_date_secnd-all_date_secnd
                    # print diff
                    if diff <= month_second:
                       content_dict = {"date": date,"heading": heading.capitalize(),"link":link}
                       news_list.append(content_dict)
                print json.dumps(news_list,indent = 3)
            except Exception as e:
                print "Error in connection",e
        except Exception as e:
            print "Error",e
        return news_list
    
    def main(self, gjob, gdata):
       try:
           data_dict = json.loads(gdata.data)
           data_dict["data"] = {}
           data_dict["crawler_type"] = "recent_development"
           data_dict["crawler_name"] = "hindu_news"
           data_dict["fresh_data"] = False
           company_dict = data_dict["company_data"]
           news_dict = {}
           hindunews_data= {}
           unique_id = data_dict["unique_id"]
           data_from_mongo = data_dict[unique_id].get("hindu_news", {})
           crawl_status = data_dict[unique_id].get("hindu_news_crawl_status", True)
           if company_dict:
                company_name = company_dict[0]["stripped_name"]
                company_id = company_dict[0]["id"]
                site_link = company_dict[0]["site_link"]
                stripped_comp_name = company_dict[0]['stripped_name']
                # import pdb;pdb.set_trace()
           if crawl_status:
               data_dict["fresh_data"] = True
               try:
                    news_list = self.getData(company_name)
                    hindunews_data = self.formatChanger(news_list)
                    try:
                        print ">>b4"
                        print json.dumps(hindunews_data, indent = 4)
                        if hindunews_data:
                            for key, value  in hindunews_data.iteritems():
                                hindunews_data[key] = NewsHeadingRelevancy().main(value,company_name, stripped_comp_name )
                        # hindunews_data = NewsHeadingRelevancy.main(nasdaq_data,company_name, stripped_comp_name )
                        print ">>After"
                        print json.dumps(hindunews_data, indent = 4)
                    except Exception:
                        print "ERROR in News Selection algorithm", traceback.format_exc()
               except Exception as e:
                   print "\n Error in telecompaper crawler : ", traceback.format_exc()
               data_dict["data"] = hindunews_data
           else:
               data_dict["data"] = data_from_mongo
       except Exception as e:
           print "\n Error in main : ", traceback.format_exc()
       self.gm_client.submit_job(str(self.worker_names["recent_development_accumulator"]), data=json.dumps(data_dict), background = True, wait_until_complete=False)
       return json.dumps({})     

if __name__ == '__main__':
    # company_name = raw_input("Enter Company Name")
    # HinduNews().getData(company_name)
    HinduNews().gm_worker.work()