import json
import re
import traceback
import requests
from bs4 import BeautifulSoup
from itertools import takewhile
import pickle
from copy import deepcopy
import time,datetime
from helper.cleaner import Cleaner
from common.get_proxy import GetProxyClass
from gearman import GearmanWorker, GearmanClient

class GetEcoTimesData(object):
    def __init__(self):
        self.source_name = "economics_times"
        with open("./web/config.json") as filename: self.config = json.load(filename)
        self.proxy_dict = GetProxyClass().getProxy()
        self.gm_client = GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker = GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker.register_task("tata_people_economics_times",self.getKeyPeople)
        self.cln_obj = Cleaner()        
        
    def getLink(self, company_name):
        key_people_link = ""
        try:
            company_name_search = self.getPeopleLink(company_name)
            if company_name_search:
                html_data  = requests.get("https://economictimes.indiatimes.com/topic/"+company_name_search , proxies = self.proxy_dict, timeout = 15)
                html_page_data = ""
                if html_data.status_code == 200: html_page_data = html_data.content
                if not html_page_data:
                    html_data  = requests.get("https://economictimes.indiatimes.com/topic/"+company_name_search , proxies = self.proxy_dict, timeout = 30)
                    if html_data.status_code == 200: html_page_data = html_data.content
                if html_page_data:
                    soup = BeautifulSoup(html_page_data, "lxml")
                    get_link = soup.find("a", href=re.compile("infocompanymanagement"))
                    if get_link: key_people_link =  "https://economictimes.indiatimes.com/"+get_link['href']
        except Exception as e:
                print "\n Error in getCompanyUrl : ", traceback.format_exc()
        return key_people_link
    
    def getPeopleLink(self,company_name):
        try:
            company_search_name = ""
            fullform_company_name = self.cln_obj.synonymsMatch(company_name)
            stripped_name = self.cln_obj.synonymsMatch(company_name, True)
            params = {
                "ticker": str(stripped_name),
                "matchCompanyName": "true",
                "dvr": "true",
                "idr": "true",
                "trust": "true",
                "mcx": "true",
                "mf": "true",
                "nps": "true",
                "insideet": "true",
                "detail": "false",
                "forex": "false",
                "index": "true",
                "mecklai": "true",
                "etf": "true",
                "nonList": "true",
                "pagesize": 40,
                "language": "",
                "outputtype": "json",
                "callback": "searchResultCallback"
            }
            req = requests.get("https://etsearch.indiatimes.com/etspeeds/ethome.ep?",params =params, proxies = self.proxy_dict, timeout = 15)
            test_str = ""
            if req.status_code == 200: test_str = req.text
            if test_str:
                matches = re.search(r'^searchResultCallback\((?P<search_results>.+?)\)$', test_str)
                search_results = filter(lambda d: isinstance(d,dict) and "tagSeoName" in d and "tagName" in d,json.loads(matches.groupdict()['search_results']))
                extact_name_match = []
                stripped_name_match = []
                for index,each in enumerate(search_results):
                    search_name = each["tagName"]
                    if search_name:
                        fulform_search_name = self.cln_obj.synonymsMatch(search_name)
                        stripped_search_name = self.cln_obj.synonymsMatch(search_name, True)
                        if (fullform_company_name == fulform_search_name) or (company_name == search_name):
                            extact_name_match.append(index)
                            break
                        elif(stripped_name == stripped_search_name):
                            stripped_name_match.append(index)
                if extact_name_match:
                    company_search_name = search_results[extact_name_match[0]]["tagSeoName"]
                elif stripped_name_match:
                    company_search_name = search_results[stripped_name_match[0]]["tagSeoName"]
        except Exception as e:
            print e
        return company_search_name
    
    def getKeyPeople(self , gjob, gdata):
        print "call received...."
        gearman_data = json.loads(gdata.data)
        final_list = []
        key_people_page = ""
        key_people = ""
        gearman_data["source_name"] =  self.source_name
        comp = gearman_data["company_name"]
        company_id = gearman_data["company_id"]
        print "company_name : ",comp
        output = {
            "company_id": company_id,
            "source_name" : self.source_name,
            "company_name" : comp,
            "source_link" : [],
            "company_data" : [],
            "crawled_timestamp" : int(datetime.datetime.utcnow().strftime("%s"))
        }
        try:
            key_people_link = self.getLink(comp)
            if key_people_link:
                key_people  = requests.get(key_people_link , proxies = self.proxy_dict, timeout = 30)
            if key_people and key_people.status_code == 200:
                key_people_page = key_people.content
                soup_key_people = BeautifulSoup(key_people_page, "lxml")
                table = soup_key_people.find("table", { "class" : "tblData" })
                for row in table.findAll("tr")[3:]:
                    try:
                        cells = row.findAll("td")
                        if len(cells) == 2:
                            temp_dict = {"person_name":cells[0].text , "person_position":cells[1].text}
                            final_list.append(temp_dict)
                    except Exception as e:
                        print e
            dict_data_key_people =  {"company_name":comp ,"comp_url":key_people_link , "data":final_list }
            data = self.dataFormater(dict_data_key_people) if final_list else []
            output["company_data"] = data
            if final_list: output["source_link"] = [key_people_link]
            print "Count ::",len(output["company_data"])
        except Exception as e:
            print "\n Error in getCompanyUrl : ", traceback.format_exc()
        gearman_data["data"] = output
        print "SENT DATA TO ACCUMULATOR"
        self.gm_client.submit_job("tata_people_accumulator", json.dumps(gearman_data), background = True)
        return ""
    
    def dataFormater(self, dict_data_key_people):
        counter = 0
        output = []
        try:
            source_url = dict_data_key_people["comp_url"]
            company_name = dict_data_key_people["company_name"]
            for key_people in dict_data_key_people["data"]:
                counter += 1
                data = {
                    "city": "", 
                    "reportsToId": None, 
                    "title": key_people["person_position"], 
                    "country": "", 
                    "id": 0,
                    "web_id" : 0,
                    "twitterHandle": "", 
                    "email": "", 
                    "linkedInUrl": "", 
                    "contact": "", 
                    "image_url": "", 
                    "country_code": "", 
                    "address": "", 
                    "department": "People", 
                    "fullName": key_people["person_name"] + "@#@upvote:0@#@downvote:0@#@net_result:0@#@id:" + str(int(time.time())) + "_" + self.source_name + "_" + str(counter), 
                    "cxo" : False,
                    "children": [],
                    "no_of_children" : 0,
                    "geography": "",
                    "source_link" : source_url
                    }
                output.append(data)   
            if output:
                root_dict = {
                    "city": "", 
                    "reportsToId": None, 
                    "title": "", 
                    "country": "", 
                    # "id": 1,
                    "twitterHandle": "", 
                    "email": "", 
                    "linkedInUrl": "", 
                    "contact": "", 
                    "image_url": "", 
                    "country_code": "", 
                    "address": "", 
                    "department": "", 
                    "fullName": company_name, 
                    "root": True,
                    "source": "",
                    "cxo" : False,
                    "children": [], 
                    "geography": ""
                }
                output.insert(0, root_dict)
        except Exception:
            print "ERROR: \n",traceback.format_exc()
        return output
    
    
if __name__ == '__main__':
    obj = GetEcoTimesData()
    print "waiting for call..."
    GetEcoTimesData().gm_worker.work()
    # while True:
    #     company_name = raw_input("company_name : ")
    #     obj.getKeyPeople(company_name)

    
    
    
