import json
import gearman
import requests
import pickle
import traceback
import re
import time,datetime
from copy import deepcopy
from people.traverse_tree import TraverseTree
from people.constructTree import ConstructTree
from bs4 import BeautifulSoup
from common.mongo_get_store import MongoGetStore
from common.platform_redis import PlatfromCacheDb
from socketIO_client import SocketIO
socketIO = SocketIO('localhost', 8054, transports=['websocket'])


class SocketConnection(object):
    def connect(self):
        socketIO.emit('authenticate', {'token': 'bot'})

    def disconnect(self):
        socketIO.disconnect()

class KeyPeople(object):
    def __init__(self):
        self.net_threshold = -5
        self.send_to_aws = False
        self.tree_obj = ConstructTree()
        self.traverse_tree_obj = TraverseTree()
        self.cache_obj = PlatfromCacheDb()
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as filename:
            self.worker_config = json.load(filename)
        self.mongo_obj = MongoGetStore()
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_config["people"]),self.getKeyPeople)

    def createSourceWiseData(self, db_data):
        output = {}
        try:
            for item in db_data:
                output[item["source_name"]] = item
                item.update({"fresh_data" : False})
        except Exception:
            print "ERROR in createSourceWiseData\n",traceback.format_exc()
        return output
    
    def getRecrawlFlagRedis(self, redis_data):
        Flag = False
        try:
            if "crawled_timestamp_dict" in redis_data:
                for source, last_crawl_time in redis_data["crawled_timestamp_dict"].iteritems():
                    # time_now = int(time.time())
                    # time_diff = datetime.timedelta(seconds = time_now - last_crawl_time)
                    # time_diff = time_diff.days
                    # if time_diff > 15:
                    if last_crawl_time:
                        Flag = True
                        break
        except Exception:
            print "ERROR in getRecrawlFlag\n",traceback.format_exc()
        return Flag

    def getRecrawlFlagMongo(self, mongo_data):
        Flag = False
        try:
            for item in mongo_data:
                last_crawl_time = item["crawled_timestamp"]
                # last_crawl_time = 1501686234 #epoch time of 2nd August, 2017
                time_now = int(time.time())
                time_diff = datetime.timedelta(seconds = time_now - last_crawl_time)
                time_diff = time_diff.days
                if time_diff > 15:
                    Flag = True
                    break
        except Exception:
            print "ERROR in getRecrawlFlagMongo",traceback.format_exc()
        return Flag

    def getKeyPeople(self, gearman_job, job):
        discover_url = ""
        iv_url = ""
        kable_url = ""
        discover_session = ""
        iv_session = ""
        kable_session = ""
        ecotimes_session = ""
        print "in getKeyPeople worker run"
        data_dict = json.loads(job.data)
        print "*"*30
        print json.dumps(data_dict, indent = 4)
        print "*"*30
        mongo_recrawl_flag = False
        try:
            company_dict = []
            country_code = ""
            ticker = ""
            socket_id = data_dict["socket_id"]
            if "company_data" in data_dict and data_dict["company_data"]:
                company_dict = data_dict["company_data"]
                
            company_id = company_dict[0]["id"]
            redis_data = self.cache_obj.getTabData("people", company_id)
            redis_recrawl_flag = self.getRecrawlFlagRedis(redis_data)
            
            
            if "req_obj_discover" in data_dict:
                discover_session = pickle.loads(data_dict["req_obj_discover"])
            if "req_obj_kable" in data_dict:
                kable_session = pickle.loads(data_dict["req_obj_kable"])
            if "req_obj_agent3" in data_dict:
                agent3_session = pickle.loads(data_dict["req_obj_agent3"])
            if "req_obj_agent3" in data_dict:
                agent3_session = pickle.loads(data_dict["req_obj_agent3"])
            
            if company_dict:
                if "stripped_country" in company_dict[0] and company_dict[0]["stripped_country"]:
                    country_code = company_dict[0]["stripped_country"]

                if "ticker" in company_dict[0] and company_dict[0]["ticker"]:
                    ticker = company_dict[0]["ticker"]

                if "discover" in company_dict[0]["site_link"]:
                    discover_url = company_dict[0]["site_link"]["discover"]
                # if "iv" in company_dict[0]["site_link"]:
                #     iv_url = company_dict[0]["site_link"]["iv"]
                if "kable" in company_dict[0]["site_link"]:
                    kable_url = company_dict[0]["site_link"]["kable"]
                    
                if "company_name" in company_dict[0]:
                    company_name = company_dict[0]["company_name"]
                    
                ppt_found_flag = data_dict.get("ppt_found", False)
                total_calls = self.getTotalCalls(country_code,ticker, discover_url, discover_session, kable_url, kable_session, agent3_session ,ecotimes_session,company_name )
                data_to_send = {
                        "company_dict" : company_dict,
                        "socket_id": socket_id,
                        "timestamp" : data_dict["timestamp"],
                        "total_calls": total_calls,
                        "channel": data_dict["channel"],
                        "ppt_found" : ppt_found_flag,
                        "ppt_flag" : data_dict.get("ppt_flag", False),
                        "worker_data" : data_dict
                    }
                unique_id = str(socket_id) + "_" + str(data_dict["timestamp"])
                #---- get all source data from mongo start ----
                # if not redis_data or redis_recrawl_flag:
                db_data = {}
                db_data_source = ""
                source_list = []
                if redis_data:
                    if "company_data" in redis_data and "source_list" in redis_data["company_data"]:
                        source_list = redis_data["company_data"]["source_list"]
                    db_data = redis_data
                    db_data_source = "redis"
                    data_to_sender = deepcopy(data_to_send)
                    data_to_sender.update({
                        "unique_id" : unique_id,
                        unique_id : db_data,
                        "from_db" : True,
                        "call_from": "receiver",
                        "db_data_source" : db_data_source
                    })
                    print "call sent to ",str(self.worker_config["people_sender"])," got data from redis","\n"
                    self.gm_client.submit_job(str(self.worker_config["people_sender"]), json.dumps(data_to_sender), background= True)
                if not db_data:
                    db_data = self.mongo_obj.getAllPeopleData({
                        "collection_name" : self.config["people_collection"],
                        "company_id" : company_dict[0]["id"],
                        })
                if db_data and db_data_source != "redis":
                    db_data_source = "mongo"
                    source_list = []
                    for i in db_data:
                        source_list.append(i["source_name"])
                    sourcewise_dict = self.createSourceWiseData(db_data)
                    mongo_recrawl_flag = self.getRecrawlFlagMongo(db_data)
                    data_to_sender = deepcopy(data_to_send)
                    data_to_sender.update({
                        "unique_id" : unique_id,
                        unique_id : sourcewise_dict,
                        "from_db" : True,
                        "call_from": "receiver",
                        "db_data_source" : db_data_source
                    })
                    data_to_send.update({"db_data" : sourcewise_dict})
                    print "call sent to ",str(self.worker_config["people_sender"])," got data from mongo","\n"
                    self.gm_client.submit_job(str(self.worker_config["people_sender"]), json.dumps(data_to_sender), background= True)
                #---- get all source data from mongo end ----
                if redis_recrawl_flag or mongo_recrawl_flag or not db_data or (len(source_list) < total_calls): 
                    print "submitting request to insideview"
                    self.gm_client.submit_job(str(self.worker_config["people_insideview"]), json.dumps(data_to_send), background = True)
                    if country_code == "IN":
                        print "submitting request to zauba"
                        self.gm_client.submit_job(str(self.worker_config["people_zauba"]), json.dumps(data_to_send), background = True)
                    
                    if country_code and ticker:
                        print "submitting request to bloomberg"
                        self.gm_client.submit_job(str(self.worker_config["people_bloomberg"]), json.dumps(data_to_send), background = True)
    
                    if discover_url and discover_session:
                        print "submitting request to discover"
                        data_to_send["session"] = pickle.dumps(discover_session)
                        self.gm_client.submit_job(str(self.worker_config["people_discover"]), json.dumps(data_to_send), background = True)
                    
                    if kable_url and kable_session:
                        print "submitting request to kable"
                        data_to_send["session"] =  pickle.dumps(kable_session)
                        self.gm_client.submit_job(str(self.worker_config["people_kable"]), json.dumps(data_to_send), background = True)

                    if agent3_session:
                        print "submitting request to agent 3"
                        data_to_send["session"] =  pickle.dumps(agent3_session)
                        self.gm_client.submit_job(str(self.worker_config["people_agent3"]), json.dumps(data_to_send), background = True)
                    if company_name:
                        print "submitting request to people_ecotimes"
                        data_to_send["session"] =  pickle.dumps(ecotimes_session)
                        self.gm_client.submit_job(str(self.worker_config["people_ecotimes"]), json.dumps(data_to_send), background = True)
                        
        except Exception:
            print "Error in getKey People:\n", traceback.format_exc()
        return json.dumps({})

    def getTotalCalls(self,country_code,ticker, discover_url, discover_session, kable_url, kable_session, agent3_session , ecotimes_session,company_name):
        counter = 1 #iv call is fixed
        if country_code == "IN":
            counter +=1
        if country_code and ticker:
            counter +=1
        if discover_url and discover_session:
            counter +=1
        if kable_url and kable_session:
            counter +=1
        if agent3_session:
            counter +=1
        if company_name:
            counter +=1
        return counter

        

if __name__ == '__main__':
    try:
        SocketConnection().connect()
        KeyPeople().gm_worker.work()
    except Exception:
        print traceback.format_exc()
        SocketConnection().disconnect()

