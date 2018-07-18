import json
import gearman
import traceback
import re
from pymongo import MongoClient
from common.platform_redis import PlatfromCacheDb
import redis
from copy import deepcopy
import time
from socketIO_client import SocketIO
socketIO = SocketIO('localhost', 9054, transports=['websocket'])

class TaskForce():
    def __init__(self):
        print("TaskForce RECIVER Listining.............!!!")
        # with open("../web/config.json") as filename: self.config = json.load(filename)
        with open("./web/config.json") as filename: self.config = json.load(filename)
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task("tata_taskforce", self.main )
        self.client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        self.taskforce_collection = self.client["tata_company_data"]["tata_taskforce"]
        self.cache_obj = PlatfromCacheDb()
        self.ttl = 800000
        
        
    def taskforceMongoDataByKey(self,region,industry):
        try:
            query = {};result= []
            if region and industry:                
                query = {'$and':[{"region": region.lower().strip()},{"industry": industry.lower().strip()}]}
            if query:
                cursor = self.taskforce_collection.find(query, {"_id" : 0})
                result = [document for document in cursor]                
                if len(result)>0:result=result[0]
        except Exception as e:
            print "ERROR in Mongo query : \n", traceback.format_exc()
        return result
          
    def main(self, gm_job, gm_data):
        try:
            data_dict = json.loads(gm_data.data)
            document = {}
            socket_id = data_dict.get("socket_id",'')
            unique_id = data_dict.get("unique_id","")
            channel = data_dict.get("channel",'')          
            ppt_found_flag = data_dict.get("ppt_found", False)
            feedback_flag = data_dict.get("feedback_flag", False)
            if feedback_flag: ppt_found_flag = False
            company_data = data_dict.get("company_data", [])
            update_flag  = False
            company_id = ""; company_name = ""
            if company_data:
                company_name = company_data[0]["company_name"]
                company_id = company_data[0]["id"]    
            
            task_force_data = data_dict.get('data',{})
            region = task_force_data.get('hq_region','')
            industry = task_force_data.get('industry','')
            # industry = 'Automotive Manufacturing'
            
            timestamp = str(time.time()).split(".")[0]
            crawled_timestamp_dict = {}
            data_dict["platform_redis_data"] = self.cache_obj.getTabData("taskforce", company_id)
            if not data_dict["platform_redis_data"] and region and industry :
                document = self.taskforceMongoDataByKey(region,industry)
                replica = deepcopy(document)
                crawled_timestamp_dict["excel"] = timestamp
                print ('------- Data from Mongo -------')
            elif data_dict["platform_redis_data"]:
                document = data_dict["platform_redis_data"]["company_data"]
                replica = data_dict["platform_redis_data"]["replica"]
                company_id = data_dict["platform_redis_data"]["company_id"]
                print ('------- Data from Redis -------')
            self.cache_obj.storeTabData("taskforce", company_id, document, replica, crawled_timestamp_dict)  
                           
            data_status = False
            if document: data_status = True
            if not ppt_found_flag and not "ppt_flag" in data_dict:
                data_for_ppt = {
                    "data" : document,
                    "company_data": data_dict.get("company_data",[]),
                    "ppt_name" : data_dict["timestamp"],
                    "tab_label" : "taskforce",
                    "channel" : channel,
                    "socket_id" : socket_id,
                    "feedback_flag" : data_dict.get("feedback_flag", False),
                    "update_flag" : False,
                    "query_details": data_dict.get("query_details",{})
                    }
                self.gm_client.submit_job("tata_ppt", json.dumps(data_for_ppt), background= True)
                
            if data_dict["channel"] in ["SFB","sfb_online"] :
                bot_data_dict = {"timestamp": data_dict["timestamp"],
                    "socket_id": socket_id,
                    "query": data_dict.get("query",''),
                    "company_name": company_name,
                    "data": document,
                    "replica_data": replica,
                    "company_id": company_id,
                    "tab_name": "taskforce",
                    "company_dict": company_data,
                    "channel" : channel
                }   
                if "ppt_flag" in data_dict: 
                    socketIO.emit('platform_tab_data_bot', bot_data_dict)
                print ('------- Socket emmited to Bot -------')
                
            elif data_dict["channel"] not in ["SFB","sfb_online"]:
                socketIO.emit('tata_taskforce_data_to_node',{
                    "company_data" : document,
                    "replica" : {"company_data": replica, "company_name" : company_name } ,
                    "company_name": company_name,
                    "crawled_timestamp" : timestamp,
                    "source_name" : "excel",
                    "sId" : socket_id,
                    "company_id":company_id
                })
                print ('------- Socket emmited to UI -------')               
        except Exception as e:
            print traceback.format_exc()
        return json.dumps({})

if __name__ == '__main__':
    TaskForce().gm_worker.work()
    # TaskForce().main('',{'data':{'region':'india','industry':'Automotive Manufacturing'}})
