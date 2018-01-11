import re
import gearman
import redis
from pymongo import MongoClient
from common.get_proxy import GetProxyClass
import pickle
import time
import json
from time import sleep
from tatabot.telegram_alarm.telegram_alarm import TelegramAlarm
from common.mongo_get_store import MongoGetStore
import traceback

class DataCollector(object):
    
    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=9)
        self.mongo_obj = MongoGetStore()
        self.proxy_dict = GetProxyClass().getProxy()
        self.req_obj_discover = ""
        self.req_obj_iv = ""
        self.req_obj_kable = ""
        self.req_obj_agent3 = ""
        self.telegram_alarm = TelegramAlarm()
        self.checkLoginObj()
        sleep(3)
    
    def mainCollector(self):
        sleep(4)
        self.checkLoginObj()
        complete_recent_data = {}
        comp_id = ""
        # with open("./newsletter/comp_data.json", "r") as cf:
        with open("./newsletter/track_accounts_map.json", "r") as cf:
            all_comp = json.load(cf)
            
            for comp_name, comp_data in all_comp.items():
                print ">>>>",comp_name
                if comp_data:
                    comp_id = comp_data[0]["id"]
                    data_to_send = {
                                    "company_data" : comp_data,
                                    "req_obj_kable" : pickle.dumps(self.req_obj_kable),
                                    "req_obj_iv" : pickle.dumps(self.req_obj_iv),
                                    "req_obj_discover" : pickle.dumps(self.req_obj_discover),
                                    "req_obj_agent3": pickle.dumps(self.req_obj_agent3),
                                    "socket_id" : "NEWSLETTER",
                                    "channel": "NEWSLETTER",
                                    "timestamp" : str(int(time.time())),
                                    "ppt_found" : False,
                                    "feedback_flag" : False,
                                    "query" : ""
                                    }
        
                    data_dict = self.kableCollector(data_to_send)
                    try:
                        self.gm_client.submit_job(str(self.worker_names["recent_development"]), json.dumps(data_dict), background= True)
                    except Exception as er1:
                        print "Exception in calling recent development", er1


    def checkLoginObj(self):
        login_obj = {}
        if "LOGIN_REQ_OBJECTS" in self.redis_obj.keys():
            login_obj = json.loads(self.redis_obj.get("LOGIN_REQ_OBJECTS"))

            self.req_obj_discover = pickle.loads(self.getPickleDumpsVal(login_obj.get("discover","")))
            self.req_obj_iv = pickle.loads(self.getPickleDumpsVal(login_obj.get("iv","")))
            self.req_obj_kable = pickle.loads(self.getPickleDumpsVal(login_obj.get("kable","")))
            self.req_obj_agent3 = pickle.loads(self.getPickleDumpsVal(login_obj.get("agent3","")))

        self.gm_client.submit_job(str(self.config["login_request"]), json.dumps({}), background= True)


    def kableCollector(self, data_dict):
        summary_dict = {}
        req_obj_kable = pickle.loads(data_dict["req_obj_kable"])
        summary_link = ""
        kable_source = ""
        company_id = ""
        crawl_status = True
        company_dict = data_dict["company_data"]
        headers =  {
                    "Accept":"text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",                    # "Connection":"keep-alive",
                    "Content-Type":	"application/x-www-form-urlencoded",
                    "User-Agent":"Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.36",
                    "X-Requested-With":"XMLHttpRequest"
                    }
        if company_dict:
            company_id = data_dict["company_data"][0]["id"]
            srcs_col_dict = {"sources":["tata_recent_development_collection"],"company_id" : company_id}
            crawl_status = self.mongo_obj.getAvailabilityStatus(srcs_col_dict)

        if data_dict["company_data"] and not crawl_status:
            try:
                print "scrapped kable"
                node_name = company_dict[0]["site_link"]["kable"]    
                summary_link = "https://technology.globaldata.com/ict-client-prospector/Summary?Id="+ str(node_name)
                kable_source = "https://technology.globaldata.com/ict-client-prospector/#/prospectorDetails?q="+str(company_dict[0]["company_name"])+"&n="+str(company_dict[0]["pid"])
                
                try:
                    resp = req_obj_kable.get(summary_link, headers = headers,proxies = self.proxy_dict, timeout=15)
                    if resp:
                        summary_dict = resp.json()
                        # print summary_dict.keys()
                    else:
                        print "data not found on Kable !!!"
                except Exception as e:
                    print "Exception in kable extraction : : ", traceback.format.exc()
                                
            except Exception as e:
                print " Error : : ", traceback.format_exc()
        
        data_dict["summary_link"] = summary_link
        data_dict["kable_source"] = kable_source
        data_dict["kable_json"] = summary_dict
        
        return data_dict


    def getPickleDumpsVal(self, value):
        if not value:
            value = pickle.dumps("")
        return value
    
if __name__ == '__main__':
    obj = DataCollector()
    obj.mainCollector()