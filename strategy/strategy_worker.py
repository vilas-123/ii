import json
import pdb
import sys
import gearman
# from copy import deepcopy
import pickle
from socketIO_client import SocketIO
import time
from time import sleep
import traceback
from common.mongo_get_store import MongoGetStore
from strategy.ScrapEdgar import ScrapEdgar

socketIO = SocketIO('localhost', 8054, transports=['websocket'])
# socketIO = SocketIO('localhost', 8054)

class SocketConnection(object):
    def connect(self):
        socketIO.emit('authenticate', {'token': 'bot'})

    def disconnect(self):
        socketIO.disconnect()
        
class OverviewStrategyCaller():
    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        with open("./web/ui_config.json") as ui_file:
            self.ui_config = json.load(ui_file)
        self.mongo_obj = MongoGetStore()

        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.scrapedgar = ScrapEdgar()
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker.register_task(str(self.worker_names["strategy"]), self.getStrategyMain)
        
        with open("./strategy/pid.json") as pidfile:
            self.json_dict = json.load(pidfile)
        
    def getStrategyMain(self, gearman_job, gearman_data):
        data_Visualize_dict = []
        try:
            print "inside main ..........."
            page_number = ""
            company_name = ""
            json_data = json.loads(gearman_data.data)
            mongo_company_name = ""
            ppt_found_flag = json_data.get("ppt_found", False)
            if len(json_data["company_data"]) >= 0:
                if "stripped_name" in json_data["company_data"][0]: mongo_company_name = json_data["company_data"][0]["stripped_name"]

            # self.login()
            data_Visualize_dict = self.mongo_obj.getCompanyData({ "collection_name" : self.config["strategy_collection"], "company_name" : mongo_company_name})
            # print "\n inside main...", json.dumps(json_data, indent = 4)
            
            if not data_Visualize_dict:
                if "company_data" in json_data:
                    company_dict = json_data["company_data"]
                    # if company_dict and company_dict[0]:
                    #     company_id = str(company_dict[0]['pid']).lower().strip()
                    company_name = str(company_dict[0]['company_name']).strip()
                    
                    data_Visualize_dict = self.scrapedgar.extract_tags(company_name)
                    # try:
                    #     key_found = filter(lambda key: company_id in self.json_dict[key], self.json_dict.keys())
                    #     if key_found:
                    #         print "./data/" + str(key_found[0]) +".json"
                    #         with open("./data/" + str(key_found[0]) +".json", "r") as dj:
                    #             data_Visualize_dict = json.load(dj)
                    # except Exception , e:
                    #     print "File not found for strategy",e
                    if data_Visualize_dict:
                        self.mongo_obj.storeCompanyData({ "collection_name" : self.config["strategy_collection"], "company_name" : mongo_company_name, "company_data" : data_Visualize_dict})
                    print data_Visualize_dict
                   
            if not ppt_found_flag: 
                data_for_ppt = {
                            "data" : data_Visualize_dict,
                            "ppt_name" : json_data["timestamp"],
                            "tab_label" : "strategy",
                            "channel" : json_data["channel"],
                            "socket_id" : json_data["socket_id"],
                            "req_obj_kable" : json_data["req_obj_kable"],
                            "req_obj_iv" : json_data["req_obj_iv"],
                            "req_obj_discover" : json_data["req_obj_discover"]
                            }
                self.gm_client.submit_job(str(self.worker_names["tata_ppt"]), json.dumps(data_for_ppt), background= True)
            
            if data_Visualize_dict:
                if json_data["channel"] in ["SFB"]:
                    return json.dumps(data_Visualize_dict)
                else:
                    socketIO.emit('tata_strategy', {'strategy_data': data_Visualize_dict, "sId" : json_data["socket_id"]})
            else:
                return json.dumps(data_Visualize_dict)
        except Exception as e:
            print "\n Error in Strategy main : ", traceback.format_exc()
        print "Response send"
        return json.dumps(data_Visualize_dict)
        
        
if __name__ == '__main__':
    print "waiting for request:\n"
    # try:
        # SocketConnection().connect()
    OverviewStrategyCaller().gm_worker.work()
    # except:
        # pass
        # SocketConnection().disconnect()
            

