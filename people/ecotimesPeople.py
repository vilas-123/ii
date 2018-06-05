import json
import re
import traceback
import requests
from bs4 import BeautifulSoup
from itertools import takewhile
import pickle
from copy import deepcopy
import time,datetime
from common.get_proxy import GetProxyClass
from common.mongo_get_store import MongoGetStore
from gearman import GearmanWorker, GearmanClient

class GetEcoTimesData(object):
    def __init__(self):
        self.source_name = "economics_times"
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.mongo_obj = MongoGetStore()
        self.proxy_dict = GetProxyClass().getProxy()
        self.gm_client = GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["people_ecotimes"]),self.getKeyPeople)
        
        
    def getOverview(self, gearman_data):
        try:
            key_people_link = ""
            crawl_flag = True
            channel = gearman_data.get("channel","")
            socket_id = gearman_data["socket_id"]
            company_dict = gearman_data["company_dict"]
            company_name = company_dict[0]["company_name"]
            output = {
                "company_id": company_dict[0]["id"],
                "source_name" : self.source_name,
                "company_name" : company_name,
                "source_link" : [ 
                    "https://economictimes.indiatimes.com"
                ],
                "company_data" : [],
                "crawled_timestamp" : int(datetime.datetime.utcnow().strftime("%s")),
                "worker_data" : gearman_data.get("worker_data", {})
            }
            db_data = []
            if "db_data" in gearman_data and self.source_name in gearman_data["db_data"]:
                db_data = gearman_data["db_data"][self.source_name]
            if db_data:
                output = db_data
                print "Got data from ", self.config["people_collection"]
                last_crawl_time = output["crawled_timestamp"]
                time_now = int(time.time())
                time_diff = datetime.timedelta(seconds = time_now - last_crawl_time)
                time_diff = time_diff.days
                if time_diff <= 15:
                    crawl_flag = False
                    print " not going to crawl...\n"
            if crawl_flag:
                print "getting data.."
    
        except Exception as e:
            print "\n Error in getCompanyUrl : ", traceback.format_exc()
        try:
            html_data  = requests.get("https://economictimes.indiatimes.com/topic/"+company_name , proxies = self.proxy_dict, timeout = 15)
            if html_data.status_code == 200:
                html_page_data = html_data.content
            soup = BeautifulSoup(html_page_data, "lxml")
            get_link = soup.find("a", href=re.compile("infocompanymanagement"))
            if get_link:
                key_people_link =  "https://economictimes.indiatimes.com/"+get_link['href']
        except Exception as e:
                print "\n Error in getCompanyUrl : ", traceback.format_exc()
        return key_people_link , company_name
    
    
    def getKeyPeople(self , gjob, gdata):
        gearman_data = json.loads(gdata.data) 
        final_list = []
        key_people_page = ""
        key_people = ""
        dict_data_key_people = {}

        key_people_link , comp= self.getOverview(gearman_data)
        company_dict = gearman_data.get("company_dict", [])
        stripped_comp_name = ""
        company_id = ""
        company_name = ""
        total_calls = gearman_data.get("total_calls", "")
        ppt_found_flag = gearman_data.get("ppt_found", False)
        ppt_flag = gearman_data.get("ppt_flag", False)
        time_stamp = gearman_data.get("timestamp", "")
        socket_id = gearman_data["socket_id"]
        channel = gearman_data.get("channel","")
        crawl_flag = True
        
        if company_dict:
            stripped_comp_name = company_dict[0].get("stripped_name", "")
            company_name = company_dict[0].get("company_name", "")
            company_id = company_dict[0].get("id", "")
        output = {
                "company_id": company_dict[0]["id"],
                "source_name" : self.source_name,
                "company_name" : company_name,
                "source_link" : [],
                "company_data" : [],
                "crawled_timestamp" : int(datetime.datetime.utcnow().strftime("%s")),
                "worker_data" : gearman_data.get("worker_data", {})
            }
        try:
            if key_people_link:
                key_people  = requests.get(key_people_link , proxies = self.proxy_dict, timeout = 15)
                output["source_link"] = [key_people_link]
            if key_people and key_people.status_code == 200:
                key_people_page = key_people.content
                soup_key_people = BeautifulSoup(key_people_page, "lxml")
                table = soup_key_people.find("table", { "class" : "tblData" })
                for row in table.findAll("tr")[3:]:
                    cells = row.findAll("td")
                    if len(cells) == 2:
                        temp_dict = {"person_name":cells[0].text , "person_position":cells[1].text}
                        final_list.append(temp_dict)
            dict_data_key_people =  {"company_name":comp ,"comp_url":key_people_link , "data":final_list }
            data = self.dataFormater(dict_data_key_people) if dict_data_key_people else {}
        except Exception as e:
                print "\n Error in getCompanyUrl : ", traceback.format_exc()
        print json.dumps(data , indent = 6)
        try:
            output["company_data"] = data
            output["collection_name"] = self.config["people_collection"]
            data_to_send = {
                    "socket_id": socket_id,
                    "timestamp": time_stamp,
                    "data": output,
                    "total_calls": total_calls,
                    "channel" : channel,
                    "ppt_found" : ppt_found_flag,
                    "ppt_flag": ppt_flag,
                    "fresh_data" : crawl_flag,
                    "company_dict" : company_dict
                } 
            
            data_to_send['query'] = gearman_data.get("query","")                       
            if "company_coverage" in gearman_data:
                data_to_send['company_coverage'] = gearman_data.get('company_coverage',False)
                data_to_send['source_file_name'] = gearman_data.get("source_file_name","")
            print "SENT DATA TO ACCUMULATOR"
            self.gm_client.submit_job(str(self.worker_names["people_accumulator"]), json.dumps(data_to_send), background = True)
        except Exception as e:
                print "\n Error in getCompanyUrl : ", traceback.format_exc()   
        return json.dumps({})
    
    def dataFormater(self, dict_data_key_people):
        print dict_data_key_people , "dict_data_key_people"
        null = ""
        true = ""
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
                        "web_id" : "",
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
                        "geography": ""
                    }
                output.append(data)   
            for item in output:
                    item["cxo"] = False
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
                print output
        except Exception:
            print "ERROR in start() : \n",traceback.format_exc()
        return output
    
    
if __name__ == '__main__':
    obj = GetEcoTimesData()
    print "waiting for call..."
    GetEcoTimesData().gm_worker.work()


    
    
    
