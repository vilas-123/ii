import json
import pdb
import sys
from copy import deepcopy
import traceback
import gearman
import redis
import re
from common.mongo_get_store import MongoGetStore
from socketIO_client import SocketIO
socketIO = SocketIO('localhost', 8054, transports=['websocket'])


class SWOTSender(object):

    def __init__(self):
        print "sender----------"
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
            
        self.mongo_obj = MongoGetStore()
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=12)
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["swot_sender"]), self.swotSender )
     
    def sendSWOT(self, timestamp, kable_source, summary_link, socket_id, mongo_compnay_name, data_dict, req_obj_dict, ppt_found_flag, company_id):
        swot_json = {}
        swot_db = False
        mongo_result = self.getDataFromMongoSwot(mongo_compnay_name, self.config["swot_collection"], company_id)
        if not mongo_result:
            print "\n\t\t Function called for extractiion swot data from sources."
            swot_json = self.swot_obj.scrapSWOTKable(self.summary_dict, summary_link, kable_source)
            swot_json = self.getSummerizedSwot(deepcopy(swot_json))
            old_swot = deepcopy(swot_json)
            new_swot = self.swotConversion(swot_json, timestamp)
            replica_swot, final_swot, old_swot = self.mergeSwot(new_swot)
        else:
            swot_db = True
            new_swot = mongo_result
            replica_swot, final_swot, old_swot = self.mergeSwot(new_swot)

        if all(len(value)==0 for value in old_swot["swot"].values()):
           old_swot = {}

        if not ppt_found_flag:
            data_for_ppt = {
                    "data" : old_swot,
                    "ppt_name" : data_dict["timestamp"],
                    "tab_label" : "swot",
                    "channel" : req_obj_dict["channel"],
                    "socket_id" : socket_id,
                    "req_obj_kable" : req_obj_dict["req_obj_kable"],
                    "req_obj_iv" : req_obj_dict["req_obj_iv"],
                    "req_obj_discover" : req_obj_dict["req_obj_discover"]
                    }
            self.gm_client.submit_job(str(self.worker_names["tata_ppt"]), json.dumps(data_for_ppt), background= True)

        if old_swot and not all(len(value)==0 for value in old_swot["swot"].values()):
            if data_dict["channel"] not in ["SFB"]:
                socketIO.emit('tata_swot', {'swot_data': {"company_data" : old_swot},
                            "replica" : {"company_data": replica_swot, "company_name" : mongo_compnay_name },
                            "company_name": mongo_compnay_name,
                            "crawled_timestamp" : timestamp,
                            "source_name" : "kable",
                            "sId" : socket_id})
            if not swot_db:
                self.mongo_obj.storeCompanyData({ "crawled_timestamp": timestamp, "collection_name" : self.config["swot_collection"],
                                                 "company_name" : mongo_compnay_name, "company_data" : final_swot,
                                                 "company_id" : company_id,
                                                 "source_name" : "kable"})
        elif data_dict["channel"] not in ["SFB"]:
            socketIO.emit('tata_swot', {"company_data" : {}, "sId" : socket_id})

        return old_swot    
        
    def swotSender(self, gjob, gdata):
        data_dict = json.loads(gdata.data)
        # copy paste emit logic
        print data_dict
        unique_id = data_dict["unique_id"]
        swot_format = json.load(open("./swot/swot_analysis.json", "r"))
        swot_json = data_dict[unique_id].get("kable", swot_format)
        ppt_found_flag = data_dict.get("ppt_found", False)
        company_dict = data_dict["company_data"]
        timestamp = data_dict["timestamp"]
        socket_id = data_dict["socket_id"]
        bot_data_dict = {}
        company_name , company_id = "" , ""
        if company_dict:
            company_name = company_dict[0]["company_name"]
            company_id = company_dict[0]["id"]
        
        if data_dict["fresh_data"]:
            swot_json = self.swotConversion(swot_json, timestamp)
        
        replica_swot, final_swot, old_swot = self.mergeSwot(swot_json)
        
        if not ppt_found_flag and not "ppt_flag" in data_dict:
            if all(len(value)==0 for value in old_swot["swot"].values()):
                old_swot = {}
           
            data_for_ppt = {
                    "data" : old_swot,
                    "company_data": company_dict,
                    "ppt_name" : data_dict["timestamp"],
                    "tab_label" : "swot",
                    "channel" : data_dict["channel"],
                    "socket_id" : data_dict["socket_id"],
                    "req_obj_kable" : data_dict["req_obj_kable"],
                    "req_obj_iv" : data_dict["req_obj_iv"],
                    "req_obj_discover" : data_dict["req_obj_discover"]
                    }
            self.gm_client.submit_job(str(self.worker_names["tata_ppt"]), json.dumps(data_for_ppt), background= True)

        if old_swot and not all(len(value)==0 for value in old_swot["swot"].values()):
            if data_dict["channel"] not in ["SFB"]:
                socketIO.emit('tata_swot', {'swot_data': {"company_data" : old_swot},
                            "replica" : {"company_data": replica_swot, "company_name" : company_name },
                            "company_name": company_name,
                            "crawled_timestamp" : timestamp,
                            "source_name" : "kable",
                            "sId" : socket_id})
            if data_dict["fresh_data"]:
                self.mongo_obj.storeCompanyData({ "crawled_timestamp": timestamp, "collection_name" : self.config["swot_collection"],
                                                 "company_name" : company_name, "company_data" : final_swot,
                                                 "company_id" : company_id,
                                                 "source_name" : data_dict["crawler_name"] })
        elif data_dict["channel"] not in ["SFB"]:
            socketIO.emit('tata_swot', {"company_data" : {}, "sId" : socket_id})
        
        if data_dict["channel"] in ["SFB"] and "classifier" in data_dict and data_dict["classifier"] in ["swot"]:
            if "ppt_flag" in data_dict:
                bot_data_dict = {"timestamp": data_dict["timestamp"],
                        "socket_id": data_dict["socket_id"],
                        "query": data_dict["query"],
                        "company_name": company_name,
                        "data": old_swot,
                        "tab_name": "swot",
                        "company_dict": company_dict }
                socketIOBot = SocketIO('localhost', 8077, transports=['websocket'])
                socketIOBot.emit('platform_tab_data_bot', bot_data_dict)
                del socketIOBot
            
            # return json.dumps(old_swot)
            
            
        return json.dumps({})
    
    
    def swotConversion(self, swot_json, timestamp):
        swot_replica = deepcopy(swot_json)
        i = 0
        if "swot" in swot_json:
            for k, v in swot_json["swot"].items():
                i+=1
                del swot_json["swot"][k]
                k = k+"@#@upvote:0@#@downvote:0@#@net_result:0@#@id:"+str(timestamp)+"_"+str(i)
                swot_json["swot"][k] = v

        if "summary" in swot_json:
            i+=1
            summary_value = swot_json["summary"]
            del swot_json["summary"]
            k = "summary"+"@#@upvote:0@#@downvote:0@#@net_result:0@#@id:"+str(timestamp)+"_"+str(i)
            swot_json[k] = summary_value
        return swot_json

    def mergeSwot(self, new_swot):
        replica_swot = deepcopy(new_swot)
        old_swot = deepcopy(new_swot)

        # @#@upvote:0@#@downvote:0@#@net_result:0@#@id:
        for key, val in replica_swot["swot"].items():
            id_val, down_vote, net_result, upvote = self.getParameter(key)
            del replica_swot["swot"][key]
            del old_swot["swot"][key]
            key = re.sub(r"@#@upvote.*$", "", key)
            replica_swot["swot"][key] = {  "id" : id_val,
                                            "downvote": down_vote,
                                            "net_result" : net_result,
                                            "upvote": upvote,
                                            "source_name": "kable",
                                            "tab_name": "swot",
                                            "source_link": "".join(replica_swot["source_link"])}
            old_swot["swot"][key] = val

        return replica_swot, new_swot, old_swot
    
    
    def getParameter(self, return_key):

        id_val = ""
        down_vote = ""
        net_result = ""
        upvote = ""
        try:
            splitted_val = return_key.split("@#@")
            id_val = splitted_val[4].split(":")[-1]
            down_vote = int(splitted_val[2].split(":")[-1])
            net_result = int(splitted_val[3].split(":")[-1])
            upvote = int(splitted_val[1].split(":")[-1])
        except:
            pass
        return id_val, down_vote, net_result, upvote


if __name__ == '__main__':
    SWOTSender().gm_worker.work()
    