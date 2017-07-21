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

    def getStrategyMain(self, gearman_job, gearman_data):
        data_Visualize_dict = []
        try:
            print "inside main ..........."
            page_number = ""
            company_name = ""
            data_Visualize_dict_from_mongo = ""
            clean_data = {}
            crawled_time = ""
            json_data = json.loads(gearman_data.data)
            mongo_company_name = ""
            ppt_found_flag = json_data.get("ppt_found", False)
            if len(json_data["company_data"]) >= 0:
                if "stripped_name" in json_data["company_data"][0]: mongo_company_name = json_data["company_data"][0]["stripped_name"]

            # self.login()
            data_Visualize_dict = self.mongo_obj.getCompanyData({ "collection_name" : self.config["strategy_collection"], "company_name" : mongo_company_name})
            # print "\n inside main...", json.dumps(json_data, indent = 4)
            if data_Visualize_dict:
                data_Visualize_dict_from_mongo = data_Visualize_dict[0]["company_data"]
                clean_data, replica = self.getTranformedData(data_Visualize_dict_from_mongo)
            else:
                # get company returns result for different sources, source for strategy is singular so expecting one result each time
                if "company_data" in json_data:
                    company_dict = json_data["company_data"]
                    # if company_dict and company_dict[0]:
                    #     company_id = str(company_dict[0]['pid']).lower().strip()
                    company_name = str(company_dict[0]['company_name']).strip()
                    crawled_time = int(time.time())
                    data_Visualize_dict = self.scrapedgar.extract_tags(company_name)
                    if data_Visualize_dict:
                        clean_data, replica = self.getTranformedData(data_Visualize_dict)
                    # try:
                    #     key_found = filter(lambda key: company_id in self.json_dict[key], self.json_dict.keys())
                    #     if key_found:
                    #         print "./data/" + str(key_found[0]) +".json"
                    #         with open("./data/" + str(key_found[0]) +".json", "r") as dj:
                    #             data_Visualize_dict = json.load(dj)
                    # except Exception , e:
                    #     print "File not found for strategy",e
                    if data_Visualize_dict:
                        self.mongo_obj.storeCompanyData({ "collection_name" : self.config["strategy_collection"], "company_name" : mongo_company_name, "company_data" : data_Visualize_dict,"crawled_timestamp":crawled_time,"source_name":"SEC"})
                    print data_Visualize_dict

            if not ppt_found_flag:
                data_for_ppt = {
                            "data" : clean_data,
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
                    return json.dumps(clean_data)
                else:
                    if data_Visualize_dict_from_mongo:
                        crawled_time =json_data["timestamp"]
                        data_Visualize_dict = data_Visualize_dict_from_mongo
                    strategy_data = {"company_name" : mongo_company_name,
                                     "company_data" : clean_data,
                                     "crawled_timestamp":crawled_time,
                                     "source_name":"SEC",
                                     "replica":replica}
                    socketIO.emit('tata_strategy', {'strategy_data': strategy_data, "sId" : json_data["socket_id"]})
            elif json_data["channel"] not in ["SFB"]:
                socketIO.emit('tata_strategy', {'strategy_data': {}, "sId" : json_data["socket_id"]})
            else:
                return json.dumps(clean_data)
        except Exception as e:
            print "\n Error in Strategy main : ", traceback.format_exc()
        print "Response send"
        return json.dumps(clean_data)


if __name__ == '__main__':
    print "waiting for request:\n"
    # try:
        # SocketConnection().connect()
    OverviewStrategyCaller().gm_worker.work()
    # except:
        # pass
        # SocketConnection().disconnect()
