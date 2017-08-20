import json
import pdb
import sys
import gearman
import time
# import copy
from copy import deepcopy
import pickle
from socketIO_client import SocketIO
import time
from time import sleep
import traceback
from common.mongo_get_store import MongoGetStore
from strategy.ScrapEdgar import ScrapEdgar

socketIO = SocketIO('localhost', 8054, transports=['websocket'])


class StrategySender():
    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        with open("./web/ui_config.json") as ui_file:
            self.ui_config = json.load(ui_file)
        self.mongo_obj = MongoGetStore()
        self.scrapedgar = ScrapEdgar()
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker.register_task(str(self.worker_names["strategy_sender"]), self.strategySender)

        with open("./strategy/pid.json") as pidfile:
            self.json_dict = json.load(pidfile)


    def strategySender(self, gearman_job, gearman_data):
        try:
            data_dict = json.loads(gearman_data.data)
            page_number = ""
            company_name = ""
            clean_data = {}
            company_name = ""
            channel = data_dict["channel"]
            unique_id = data_dict["unique_id"]
            strategy_json = data_dict[unique_id].get("sec", { "data" : [], "source_link" : [] })
            ppt_found_flag = data_dict .get("ppt_found", False)
            crawled_time = data_dict["timestamp"]
            bot_data_dict = {}
            
            if data_dict["company_data"]:
                company_name = data_dict["company_data"][0]["company_name"]
                company_id = data_dict["company_data"][0]["id"]

            # if data_dict["fresh_data"]:
            #     strategy_data = strategy_json[0]["company_data"]
            clean_data, replica = self.getTranformedData(strategy_json)
           
            if data_dict["fresh_data"]:
                self.mongo_obj.storeCompanyData({ "collection_name" : self.config["strategy_collection"],
                                                 "company_name" : company_name,
                                                 "company_data" : strategy_json,
                                                 "crawled_timestamp":crawled_time,
                                                 "company_id" : company_id,
                                                 "source_name": "sec"})

            if not ppt_found_flag and not "ppt_flag" in data_dict:
                data_for_ppt = {
                            "data" : clean_data,
                            "company_data": data_dict.get("company_data",[]),
                            "ppt_name" : data_dict["timestamp"],
                            "tab_label" : "strategy",
                            "channel" : data_dict["channel"],
                            "socket_id" : data_dict["socket_id"],
                            "req_obj_kable" : data_dict["req_obj_kable"],
                            "req_obj_iv" : data_dict["req_obj_iv"],
                            "req_obj_discover" : data_dict["req_obj_discover"]
                            }
                self.gm_client.submit_job(str(self.worker_names["tata_ppt"]), json.dumps(data_for_ppt), background= True)

            if clean_data:
                
                crawled_time = data_dict["timestamp"]
                    
                strategy_data_dct = {"company_name" : company_name,
                                 "company_data" : clean_data,
                                 "crawled_timestamp": crawled_time,
                                 "source_name": "sec",
                                 "replica": replica
                                 }
                socketIO.emit('tata_strategy', {'strategy_data': strategy_data_dct, "sId" : data_dict["socket_id"]})
                    
            elif data_dict["channel"] not in ["SFB"]:
                socketIO.emit('tata_strategy', {'strategy_data': {}, "sId" : data_dict["socket_id"]})
                
            if data_dict["channel"] in ["SFB"]:
                if "ppt_flag" in data_dict:
                    bot_data_dict = {"timestamp": data_dict["timestamp"],
                        "socket_id": data_dict["socket_id"],
                        "query": data_dict["query"],
                        "company_name": company_name,
                        "data": clean_data,
                        "tab_name": "strategy",
                        "company_dict": data_dict["company_data"] }
                    socketIOBot = SocketIO('localhost', 8077, transports=['websocket'])
                    socketIOBot.emit('platform_tab_data_bot', bot_data_dict)
                    del socketIOBot
                
        except Exception as e:
            print "\n Error in Strategy main : ", traceback.format_exc()
        print "Response send"
        
        return json.dumps(clean_data)
    
    
    def getTranformedData(self,record):
        record_0 = deepcopy(record)
        replica =  {
            "id" : "",
            "downvote": 0,
            "net_result" : 0,
            "upvote": 0,
            "source_name": "",
            "source_link": "",
            "tab_name":"strategy"
            }
        replica_dict = {}
        result = {}
        print record_0
        strategy_data = record_0["data"]
        source_link = record_0["source_link"]
        for data in strategy_data:
             temp_replica = deepcopy(replica)
             text = data["text"]
             #first value is always the text not the key:value pair
             list_of_values = text.split("@#@")
             data["text"] = list_of_values[0]
             key_value_list = text.split("@#@")[1:]
             temp_replica["upvote"] =  int(key_value_list[0].split(":")[1])
             temp_replica["downvote"] = int(key_value_list[1].split(":")[1] )
             temp_replica["net_result"] = int(key_value_list[2].split(":")[1])
             temp_replica["id"] = key_value_list[3].split(":")[1]
             temp_replica["source_name"] = "SEC"
             temp_replica["source_link"] = source_link
             replica_dict[data["text"]] = temp_replica
        result = record_0
        return result,replica_dict




if __name__ == '__main__':
    StrategySender().gm_worker.work()
  
