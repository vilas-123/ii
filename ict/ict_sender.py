import requests
import json
import sys
import pprint
import gearman
import traceback
from ict.ict_data_transformation import IctDataTransformation
from common.mongo_get_store import MongoGetStore
import os
import pickle
from ict.dataToDisplay import DisplayData
from socketIO_client import SocketIO
socketIO = SocketIO('localhost', 8054, transports=['websocket'])
from common.get_proxy import GetProxyClass
import re
import time


class SocketConnection(object):
    def connect(self):
        socketIO.emit('authenticate', {'token': 'bot'})

    def disconnect(self):
        socketIO.disconnect()

class IctSender(object):

    def __init__(self):
        print "\nInside ICT Sender Worker....."
        self.gm_worker = gearman.GearmanWorker(["localhost:4730"])
        with open("./common/worker_name.config", "r") as cj:
            self.worker_names = json.load(cj)
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.mongo_obj = MongoGetStore()
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["ict_sender"]), self.main)
        self.proxy_dict = GetProxyClass().getProxy()


    def createSubReplica(self, key_name, source_name):
        try:
            sub_replica = {"upvote" : 0, "downvote" : 0, "id" : "", "net_result" : 0}
            broken_key_list = key_name.split("@#@")
            sub_replica["upvote"] = int(broken_key_list[1].split("upvote:")[1])
            sub_replica["downvote"] = int(broken_key_list[2].split("downvote:")[1])
            sub_replica["net_result"] = int(broken_key_list[3].split("net_result:")[1])
            sub_replica["id"] = broken_key_list[4].split("id:")[1]
            sub_replica["source_name"] = source_name
            sub_replica["tab_name"] = "ict"
        except Exception as e:
            print "\n Error in createSubReplica : ", traceback.format_exc()
        return sub_replica

    def cleanData(self, input_dict, source_name):
        try:
            replica_dict = {}
            data_Visualize_dict = {}
            for key in input_dict:
                replica_dict[key.split("@#@")[0]] = self.createSubReplica(key, source_name)
                data_Visualize_dict = input_dict[re.search(r"ict@#@upvote:[0-9]+@#@downvote:[0-9]+@#@net_result:[0-9\-]+@#@id:[0-9\.]+_kable", key).group()]
        except Exception as e:
            print "\n Error in cleanData", traceback.format_exc()
        return  data_Visualize_dict, replica_dict

    def main(self, job, gearman_job):
        print "working................"
        try:

            json_data = json.loads(gearman_job.data)
            print json.dumps(json_data,indent =2)
            ####################
            unique_id = json_data["unique_id"]
            #add sort and merge logic here
            json_data = json_data[unique_id]["kable"]
            ####################
            ppt_found_flag = json_data.get("ppt_found", False)
            data_Visualize_dict, replica_dict  = self.cleanData(json_data["data"]["company_data"], json_data["data"]["source_name"])
            # {"results" : data_Visualize_dict}
            #print "\n data inside main...", json.dumps(json_data, indent = 4)

            bot_data_dict = {"timestamp": json_data["timestamp"],
                    "socket_id": json_data["socket_id"],
                    "query": json_data.get("query",""),
                    "company_name": json_data["company_data"][0]["company_name"] if json_data["company_data"] else "" ,
                    "tab_name": "ict",
                    "company_dict": json_data["company_data"]}


            if len(json_data["company_data"]) >= 0:
                if "stripped_name" in json_data["company_data"][0]: mongo_company_name = json_data["company_data"][0]["stripped_name"]
                if "company_name" in json_data["company_data"][0]: original_company_name = json_data["company_data"][0]["company_name"]
                if "id" in json_data["company_data"][0]: comp_id = str(json_data["company_data"][0]["id"])
            # print json.dumps(json_data, indent = 4)
            ppt_found_flag = json_data.get("ppt_found", False)
            if not ppt_found_flag and not "ppt_flag" in json_data:
                data_for_ppt = {
                            "data" : data_Visualize_dict,
                            "company_data": json_data.get("company_data",[]),
                            "ppt_name" : json_data["timestamp"],
                            "tab_label" : "ict",
                            "channel" : json_data["channel"],
                            "socket_id" : json_data["socket_id"],
                            "req_obj_kable" : json_data["req_obj_kable"],
                            "req_obj_iv" : json_data["req_obj_iv"],
                            "req_obj_discover" : json_data["req_obj_discover"]
                            }
                self.gm_client.submit_job(str(self.worker_names["tata_ppt"]), json.dumps(data_for_ppt), background= True)

            if data_Visualize_dict:
                print "Response sent"
                if json_data["channel"] in ["SFB"]:
                    # return json.dumps(data_Visualize_dict)
                    if "ppt_flag" in json_data:
                        socketIOBot = SocketIO('localhost', 8077, transports=['websocket'])
                        bot_data_dict["data"] = data_Visualize_dict
                        socketIOBot.emit('platform_tab_data_bot', bot_data_dict)
                        del socketIOBot
                else:
                    # print json.dumps(data_Visualize_dict["kable"], indent = 4)
                    # ui_data = {"company_data" : {}, "company_name" : "", "crawled_timestamp" : "", "source_name" : "", "replica" : {}}
                    ui_data = {"company_id": str(json_data["company_data"][0]["id"]),
                               "company_data" : data_Visualize_dict,
                               "company_name" : json_data["data"]["company_name"],
                               "crawled_timestamp" : json_data["data"]["crawled_timestamp"],
                               "source_name" : json_data["data"]["source_name"], "replica" : {"company_data" : replica_dict}}
                    # print json.dumps({'ict_data': ui_data, "sId" : json_data["socket_id"]},indent =4)
                    # raw_input("--------")
                    socketIO.emit('tata_ict', {'ict_data': ui_data, "sId" : json_data["socket_id"]})
            elif json_data["channel"] not in ["SFB"]:
                print "\n inside blank response : ", data_Visualize_dict
                socketIO.emit('tata_ict', {'ict_data': data_Visualize_dict, "sId" : json_data["socket_id"]})
            else:
                # return json.dumps(data_Visualize_dict)
                if "ppt_flag" in json_data:
                    socketIOBot = SocketIO('localhost', 8077, transports=['websocket'])
                    bot_data_dict["data"] = data_Visualize_dict
                    socketIOBot.emit('platform_tab_data_bot', bot_data_dict)
                    del socketIOBot
        except Exception as e:
            print "\n Error in ICT sender main  : ", traceback.format_exc()
        return json.dumps({})

if __name__ == "__main__":
    IctSender().gm_worker.work()
