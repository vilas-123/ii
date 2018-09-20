import gearman
import json
import time
import traceback
import redis
from tatabot.extractor.company_identifier import CompanyIdentifier
from tatabot.telegram_alarm.telegram_alarm import TelegramAlarm
import os
from socketIO_client import SocketIO
socketIO = SocketIO('localhost', 9054, transports=['websocket'])

class Runner(object):
    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.comp_extractor_obj = CompanyIdentifier()
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.config["chat_worker"]),self.run)
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=9)
        self.ttl = 88000
        self.telegram_alarm = TelegramAlarm()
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
        print "in chat_worker run"
        json_data =  json.loads(job.data)
        #print json_data
        socket_ID = json_data["uId"]
        company_suggestions = json_data.get("company_suggestions",False)
        self.writeChatLog(json_data)
        json_data["returnResult"] = returnResult = {"returnvalue":[],"sessionId":socket_ID, "select_req" : False}
        json_data["returnvalue"] = returnvalue = []
        json_data["results"] = []
        companies_list = []
        try:
            if "_id" not in json_data:
                if not company_suggestions:
                    if str(json_data["channel"]).lower() == "ui":
                        companies_list = sum(self.comp_extractor_obj.getCompany(json_data["query"], "ui").values(),[])
                    #test
                    elif json_data["channel"] in ["SFB","sfb_online"]:
                        company_name = json_data["company_name"]

                    json_data["companies_list"] = companies_list
                    self.gm_client.submit_job(str(self.worker_names["search_list_provider"]), json.dumps(json_data), background= True)

                elif company_suggestions:
                    company_options = []
                    if "url_id" in json_data:
                        company_options = json.loads(self.redis_obj.get(json_data["url_id"])) if json_data["url_id"] in self.redis_obj.keys() else []
                    else:
                        company_options = json.loads(self.redis_obj.get(json_data["uId"])) if json_data["uId"] in self.redis_obj.keys() else []
                    if company_options:
                        resolved_company_name = json_data.get("resolved_company_name","")
                        returnvalue = map(lambda x:dict(company_name=x["company_name"], _id=str(x["id"]), city=x["city"], country=x["country"], resolved_company_name=resolved_company_name, SFAccounts_Name=x.get("SFAccounts_Name",""), site_link=x["site_link"]), company_options)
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

if __name__ == '__main__':
    run_obj = Runner()
    run_obj.gm_worker.work()
