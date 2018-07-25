import gearman
import json
import requests
import time
# from common.kable import kableCall
# from common.discover import discoverCall
# from common.iv import ivCall
import traceback
import redis
import pycountry
import re
from helper.filter import merger, mergeCaller, vascodafrog, specialMerger
from helper.multijob import Multitasker
from common.mongo_get_store import MongoGetStore
from common.get_proxy import GetProxyClass
import pickle
# from common.pivotal import Pivotal
# from getCompanyName import CompanyName
from tatabot.worker.set_default_company import SetDefaultCompany
from tatabot.extractor.company_identifier import CompanyIdentifier
import os
from fuzzywuzzy.fuzz import ratio as similarity_ratio
from helper.cleaner import Cleaner
from pymongo import MongoClient
from socketIO_client import SocketIO
import base64
from tatabot.extractor.company_identifier import CompanyIdentifier
from socketIO_client import SocketIO
socketIO = SocketIO('localhost', 9054, transports=['websocket'])
from tatabot.telegram_alarm.telegram_alarm import TelegramAlarm

class Runner(object):
    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.comp_extractor_obj = CompanyIdentifier()
        # self.com_name = CompanyName()
        self.mongo_obj = MongoGetStore()
        self.headers = {
           'authorization': "Basic Y2xpZW50dGF0YTE6VGF0YUNvbW1zKiE=",
           'cache-control': "no-cache"
           }
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.config["chat_worker"]),self.run)

        self.sites_to_search = ["kable", "iv", "discover"]
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=9)
        self.cln_obj = Cleaner()
        self.ttl = 88000
        self.req_obj_discover = ""
        self.req_obj_iv = ""
        self.req_obj_kable = ""
        self.req_obj_agent3 = ""
        self.telegram_alarm = TelegramAlarm()
        self.checkLoginObj()

        print "waiting for call..."


    def telegramAlert(self,error):
        error_dict = {"worker_name" : str(self.config["chat_worker"]), "error_desc" : str(error)}
        if self.config["production_server"] : self.telegram_alarm.telegramAlert(error_dict)

    def writeChatLog(self, json_data):
        try:
            today = time.strftime("%d%m%Y")
            if not os.path.exists("logs/" + today):
                os.makedirs("logs/" + today)
            # filename =
            remote_ip = ""
            print json_data.keys()
            if "remote_ip" in json_data:
                remote_ip = json_data["remote_ip"]
            if os.path.exists("logs/"+ today +"/querylog.txt"):
                fs = open("logs/"+ today+"/querylog.txt", "a")
            else:
                fs = open("logs/"+ today+ "/querylog.txt", "w+")
            if "query" in json_data and "uId" in json_data and json_data["query"] and json_data["uId"]:
                log_data = {"socket_id":json_data["uId"], "query":json_data["query"], "ip":remote_ip}
                stringtowrite = json.dumps(log_data)
                fs.write(stringtowrite.encode("utf-8")+"\n")
                fs.write("\n")
                fs.close()
        except Exception as e:
            print "Exception occurred", e
            self.telegramAlert(e)
            print traceback.format_exc()


    def run(self, gearman_job, job):
        self.checkLoginObj()
        print "in chat_worker run"
        json_data =  json.loads(job.data)
        #print json_data
        socket_ID = json_data["uId"]
        company_suggestions = json_data.get("company_suggestions",False)
        self.writeChatLog(json_data)
        json_data["returnResult"] = returnResult = {"returnvalue":[],"sessionId":socket_ID, "select_req" : False}
        json_data["returnvalue"] = returnvalue = []
        json_data["results"] = results = []
        company_name = ""
        req_obj = {
                    "req_obj_kable" : pickle.dumps(self.req_obj_kable),
                    "req_obj_iv" : pickle.dumps(self.req_obj_iv),
                    "req_obj_discover" : pickle.dumps(self.req_obj_discover),
                    "req_obj_agent3": pickle.dumps(self.req_obj_agent3)
        }
        json_data["req_objects"] = req_obj
        try:
            if "_id" not in json_data:
                if not company_suggestions:
                    if str(json_data["channel"]).lower() == "ui":
                        # cleaned_query = re.sub(' +',' ', re.sub('[^A-Za-z0-9 &\-]', '', json_data["query"]))
                        company_name = self.comp_extractor_obj.getCompany(json_data["query"], "ui")
                    elif json_data["channel"] in ["SFB","sfb_online"]:
                        company_name = json_data["company_name"]
                    company_name = list(filter(None,company_name))
                    json_data["company_name"] = company_name
                    self.gm_client.submit_job(str(self.worker_names["search_list_provider"]), json.dumps(json_data), background= True)

                elif company_suggestions:
                    company_options = []
                    if "url_id" in json_data:
                        company_options = json.loads(self.redis_obj.get(json_data["url_id"])) if json_data["url_id"] in self.redis_obj.keys() else []
                    else:
                        company_options = json.loads(self.redis_obj.get(json_data["uId"])) if json_data["uId"] in self.redis_obj.keys() else []
                    if company_options:
                        resolved_company_name = json_data.get("resolved_company_name","")
                        returnvalue  = map(lambda x:dict(company_name = str(x["company_name"]), _id = str(x["id"]), city = str(x["city"]), country = str(x["country"]), resolved_company_name = resolved_company_name  ), company_options)
                        remaining_companies = filter(lambda each_dict: each_dict["_id"] != json_data['company_id'],returnvalue)
                        current_comp = [i for i in returnvalue if i not in remaining_companies]
                        remaining_companies = current_comp + remaining_companies
                        if str(json_data["channel"]) == "Calendar":
                            returnResult["returnvalue"] = company_options
                        else:
                            returnResult["returnvalue"] = remaining_companies
                    json_data["returnResult"] = returnResult
                    self.gm_client.submit_job(str(self.worker_names["finalizer"]), json.dumps(json_data), background= True)

            else:
                json_data["comp_select_from_list"] = True
                self.gm_client.submit_job(str(self.worker_names["finalizer"]), json.dumps(json_data), background= True)

            # print json.dumps(returnResult)
        except Exception as e:
            print traceback.format_exc()
            self.telegramAlert(e)


        return json.dumps(returnResult)

    def getPickleDumpsVal(self, value):
        if not value:
            value = pickle.dumps("")
        return value

    def checkLoginObj(self):
        login_obj = {}
        if "LOGIN_REQ_OBJECTS" in self.redis_obj.keys():
            login_obj = json.loads(self.redis_obj.get("LOGIN_REQ_OBJECTS"))

            self.req_obj_discover = pickle.loads(self.getPickleDumpsVal(login_obj.get("discover","")))
            self.req_obj_iv = pickle.loads(self.getPickleDumpsVal(login_obj.get("iv","")))
            self.req_obj_kable = pickle.loads(self.getPickleDumpsVal(login_obj.get("kable","")))
            self.req_obj_agent3 = pickle.loads(self.getPickleDumpsVal(login_obj.get("agent3","")))

        self.gm_client.submit_job(str(self.config["login_request"]), json.dumps({}), background= True)


if __name__ == '__main__':
    run_obj = Runner()
    run_obj.gm_worker.work()
