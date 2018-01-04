from bs4 import BeautifulSoup
import requests
import datetime as DT
import traceback
import json
import re
from unidecode import unidecode
from fuzzywuzzy import fuzz
import gearman
import time
from dateutil.parser import parse
from datetime import datetime, timedelta
import gearman
from common.mongo_get_store import MongoGetStore
from common.get_proxy import GetProxyClass
from recent_development.relevant_checker import *
from recent_development.news_heading_relevancy import NewsHeadingRelevancy

class  Telecompaper(object):
    def __init__(self):
        print "\n Inside TelecompaperCrawler"
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.mongo_obj = MongoGetStore()
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["recent_development_telecompaper"]), self.main)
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
        return m[s]
    
    def getData(self,company):
        try:
            print company
            company = company.replace(" ","-")
            content_dict = {}
            news_list = []
            old_date = datetime.now() - timedelta(days=7)
            old_date1 =old_date.strftime('%d/%m/%Y')
            today = str(DT.date.today())
            today_date_secnd =  time.mktime(time.strptime(today, "%Y-%m-%d"))
            week_second = 2592000
            if company:
                url = "https://www.telecompaper.com/search/index.aspx?search="+company
                response_data = requests.get(url)
                html_data = response_data.content
                soup = BeautifulSoup( html_data, "lxml")
                data = soup.find('div',attrs={"class":"index_group"})
                tables = data.findAll("table",attrs={"class":"details_rows"})
                for element in tables:
                    td = element.find('td')
                    heading_data = td.find('h3')
                    para = td.find('p')
                    para = para.text
                    heading = heading_data.text.lower().lstrip().rstrip()
                    heading = unidecode(heading)
                    # print type(heading)
                    link_data = heading_data.find('a')
                    link = link_data['href']
                    date_data = td.find('span')
                    date_elements = date_data.text.lstrip()
                    raw_date = date_elements.split('|')
                    date1 = raw_date[0]
                    raw = date1.split(" ")
                    date2= self.month_string_to_number(raw[1])
                    raw[1] = raw[0]
                    raw[0] = str(date2)
                    changedate = " ".join(raw)
                    new_date = parse(changedate)
                    date = new_date.strftime('%d/%m/%Y')
                    all_date_secnd = time.mktime(time.strptime(date, "%d/%m/%Y"))
                    
                    if today_date_secnd-all_date_secnd <= week_second:
                        content_dict = {"date": date,"heading": heading,"link":link}
                        #----------add Validator
                        news_list.append(content_dict)
                print json.dumps(news_list,indent= 3)
            return news_list
        except Exception as e:
            print "Error",e
 
    def main(self, gjob, gdata):
        try:
            data_dict = json.loads(gdata.data)
            data_dict["data"] = {}
            data_dict["crawler_type"] = "recent_development"
            data_dict["crawler_name"] = "telecompaper"
            data_dict["fresh_data"] = False
            company_dict = data_dict["company_data"]
            news_dict = {}
            telecompaperdata= {}
            unique_id = data_dict["unique_id"]
            data_from_mongo = data_dict[unique_id].get("telecompaper", {})
            crawl_status = data_dict[unique_id].get("telecompaper_crawl_status", True)
            if company_dict:
                company_name = company_dict[0]["stripped_name"]
                stripped_comp_name = company_dict[0]['stripped_name']
                company_id = company_dict[0]["id"]
            if crawl_status:
                data_dict["fresh_data"] = True
                try:
                    news_list = self.getData(company_name)
                    telecompaperdata = self.formatChanger(news_list)
                except Exception as e:
                    print "\n Error in telecompaper crawler : ", traceback.format_exc()
                data_dict["data"] = telecompaperdata
            else:
                data_dict["data"] = data_from_mongo
            try:
                # pass
                # data_dict["data"] = filterNews(data_dict["data"], company_name)
                print ">>B4"
                print json.dumps(data_dict["data"], indent = 4)
                if "data" in data_dict and data_dict["data"]:
                    for key, value  in data_dict["data"].iteritems():
                        data_dict["data"][key] = NewsHeadingRelevancy().main(value,company_name, stripped_comp_name )
                print ">>After"
                print json.dumps(data_dict["data"], indent = 4)    
                # data_dict["data"] = NewsHeadingRelevancy.main(data_dict["data"],company_name, stripped_comp_name )
            except Exception:
                print "ERROR in News Selection algorithm", traceback.format_exc()
        except Exception as e:
            print "\n Error in main : ", traceback.format_exc()
        self.gm_client.submit_job(str(self.worker_names["recent_development_accumulator"]), data=json.dumps(data_dict), background = True, wait_until_complete=False)
        return json.dumps({})     

if __name__ == '__main__':
    # company_name = raw_input("Enter company Name")
    # Telecompaper().getData(company_name)
    Telecompaper().gm_worker.work()