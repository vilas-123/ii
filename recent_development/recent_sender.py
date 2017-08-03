import json
import pdb
import re
import sys
from copy import deepcopy
import traceback
import gearman
import redis
from recent_development.extract_source import GetSource
from common.mongo_get_store import MongoGetStore
from recent_development.extract_source import GetSource
from socketIO_client import SocketIO
socketIO = SocketIO('localhost', 8054, transports=['websocket'])

class RecentDevSender(object):

    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.extract_source_obj = GetSource()
        self.threshold = -5
        self.mongo_obj = MongoGetStore()
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=12)
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["recent_sender"]), self.recentDevSender )
        
        
    def recentDevSender(self, gjob, gdata):
        try:
            data_dict = json.loads(gdata.data)
            # copy paste emit logic
            channel = data_dict["channel"]
            unique_id = data_dict["unique_id"]
            recent_json = data_dict[unique_id]
            ppt_found_flag = data_dict.get("ppt_found", False)
            company_dict = data_dict["company_data"]
            kable_source = data_dict["kable_source"]
            summary_link = data_dict["summary_link"]
            timestamp = data_dict["timestamp"]
            socket_id = data_dict["socket_id"]
            fresh_data_keys = list(set(deepcopy(data_dict[unique_id]["fresh_data_keys"])))
            del data_dict[unique_id]["fresh_data_keys"]
            
            if company_dict:
                company_name = company_dict[0]["company_name"]
                company_id = company_dict[0]["id"]
            
            print "fresh_data_keys", fresh_data_keys
            if fresh_data_keys:
                for sk, sv in recent_json.items():
                    if sk in fresh_data_keys and sk != "bloomberg":
                        sv = self.extract_source_obj.getSource(kable_source, sv, company_name, summary_link)
                        
                    recent_json[sk] = self.recentConversion(sv, timestamp)

            final_json, replica_json = self.mergeRecent(recent_json)
            recent_development = self.intoOldRecent(final_json)
    
            if not ppt_found_flag:
                data_for_ppt = {
                    "data" : recent_development,
                    "ppt_name" : data_dict["timestamp"],
                    "tab_label" : "recent_development",
                    "channel" : data_dict["channel"],
                    "socket_id" : data_dict["socket_id"],
                    "req_obj_kable" : data_dict["req_obj_kable"],
                    "req_obj_iv" : data_dict["req_obj_iv"],
                    "req_obj_discover" : data_dict["req_obj_discover"]
                    }
                self.gm_client.submit_job(str(self.worker_names["tata_ppt"]), json.dumps(data_for_ppt), background= True)
            bot_data_dict = {"timestamp": data_dict["timestamp"],
                        "socket_id": data_dict["socket_id"],
                        "query": data_dict["query"],
                        "company_name": company_name,
                        "data": recent_development,
                        "tab_name": "recent_development",
                        "company_dict": company_dict }
                
    
            if any(len(val)>0  for k, val in recent_development.iteritems()):
                if channel in ["SFB"]:
                    # return json.dumps(recent_development)
                    socketIOBot = SocketIO('localhost', 8077, transports=['websocket'])
                        
                    socketIOBot.emit('platform_tab_data_bot', bot_data_dict)
                    del socketIOBot
                else:
                    socketIO.emit('tata_recent_development', {'recent_development_data': { "company_data" : recent_development},
                                                            "replica": {"company_data": replica_json, "company_name" : company_name },
                                                            "company_name": company_name,
                                                            "crawled_timestamp" : timestamp,
                                                            "source_name" : "kable",
                                                            "sId" : socket_id})
                if fresh_data_keys:
                    for nk, nv in recent_json.items():
                        if nk in fresh_data_keys:
                            self.mongo_obj.storeCompanyData({ "collection_name" : self.config["recent_development_collection"],
                                                     "crawled_timestamp" : timestamp, "source_name" : nk,
                                                     "company_name" : company_name, "company_data" : nv,
                                                     "company_id": company_id
                                                     })
    
            elif channel not in ["SFB"]:
                socketIO.emit('tata_recent_development', {'recent_development_data': {}, "sId" : socket_id})
            else:
                # return json.dumps(recent_development)
                socketIOBot = SocketIO('localhost', 8077, transports=['websocket'])
                        
                socketIOBot.emit('platform_tab_data_bot', bot_data_dict)
                del socketIOBot
        except Exception as e:
            print e
        return json.dumps({})
    
    
    
    def dataMerger(self, recent_json):
        final_dict = {}
        kable_data = recent_json.get("kable", {})
        iv_data = recent_json.get("iv", {})
        bloomberg_data = recent_json.get("bloomberg", {})
        try:
            for key in set().union(kable_data, iv_data, bloomberg_data):
                if key in kable_data: final_dict.setdefault(key, []).extend(kable_data[key])
                if key in iv_data: final_dict.setdefault(key, []).extend(iv_data[key])
                if key in bloomberg_data: final_dict.setdefault(key, []).extend(bloomberg_data[key])

            for year in final_dict:
                history_list = list(set(final_dict[year]))
                history_list.sort()
                final_dict[year] = history_list

        except:
            print traceback.format_exc()

        if len(final_dict.keys()) > 1:
            for years in sorted(final_dict.keys(), reverse = True)[1:]:
                del final_dict[years]

        return final_dict
    
    def intoOldRecent(self, recent_development):
        old_recent = {}
        for year, info_list in recent_development.items():
            for each in info_list:
                
                each = re.sub(r"@#@upvote.*$", "", each)
                if year not in old_recent:
                    old_recent[year] = [each]
                elif year in old_recent:
                    old_recent[year].append(each)
        # print json.dumps(old_recent, indent = 4)

        return old_recent
    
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

    def mergeRecent(self, recent_json):
        final_json = {}
        
        for sk, sv in recent_json.items():
            for year, news_data in sv.items():
                for news in news_data:
                    id_val, down_vote, net_result, upvote = self.getParameter(news)
                    if net_result > self.threshold:
                        if year not in final_json:
                            final_json[year] = []
                        final_json[year].append(news)
                    
        replica_json = self.replicaJson(final_json)
        return final_json, replica_json
            


    def replicaJson(self, recent_data):
        # print "before replica", recent_data
        replica_json = {}

        i = 0
        for year, news_list in recent_data.items():

            for each in news_list:
                i+=1
                id_val = ""
                down_vote = ""
                net_result = ""
                upvote = ""
                try:
                    splitted_val = each.split("@#@")
                    data_val = splitted_val[0]
                    id_val = splitted_val[4].split(":")[-1]
                    down_vote = int(splitted_val[2].split(":")[-1])
                    net_result = int(splitted_val[3].split(":")[-1])
                    upvote = int(splitted_val[1].split(":")[-1])
                except:
                    continue

                dct = {
                    "upvote" : upvote,
                    "downvote" : down_vote,
                    "source_name" : "kable",
                    "source_link" : "kable.com",
                    "id" : id_val ,
                    "tab_name": "recent_development",
                    "net_result" : net_result
                }

                replica_json[str(i-1)] = dct
        # print json.dumps(replica_json, indent = 4)
        return replica_json

    def recentConversion(self, recent_development, timestamp):
        new_data = {}
        i = 0
        for year, info_list in recent_development.items():

            for each in info_list:
                i+=1
                if "@#@net_result" not in each:
                    each = each+"@#@upvote:0@#@downvote:0@#@net_result:0@#@id:"+str(timestamp)+"_"+str(i)
                if year not in new_data:
                    new_data[year] = [each]
                elif year in new_data:
                    new_data[year].append(each)
        
        return new_data
    
    
    
if __name__ == '__main__':
    
    RecentDevSender().gm_worker.work()


    