import re
import gearman
import redis
from pymongo import MongoClient
from common.get_proxy import GetProxyClass
import pickle
import time
import traceback
import json
from time import sleep
from tatabot.telegram_alarm.telegram_alarm import TelegramAlarm
from common.mongo_get_store import MongoGetStore

class NewsLetterCreator(object):
    
    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task("newsletter", self.mainCreater )
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=14)
        self.mongo_obj = MongoGetStore()
        self.proxy_dict = GetProxyClass().getProxy()
        self.req_obj_discover = ""
        self.req_obj_iv = ""
        self.req_obj_kable = ""
        self.req_obj_agent3 = ""
        self.telegram_alarm = TelegramAlarm()
        with open("./newsletter/comp_data.json", "r") as cf:
            self.all_comp = json.load(cf)
        
    
    def mainCreater(self, gjob, gdata):
        import pdb
        pdb.set_trace()
        try:
            json_data = json.loads(gdata.data)
            recent_data = json_data["company_data"]
            company_name = json_data["company_name"]
            crawler_calls = json_data["crawler_calls"]
            bypass_crawler = json_data["bypass_crawler"]
            all_received_sources = json_data["all_received_sources"]
            
            print "crawler_calls: ", crawler_calls, "\n bypass_crawler: ", bypass_crawler, "\n all_received_sources:", all_received_sources

            redis_data = self.redis_obj.get("NEWSLETTER")
            if redis_data:
                redis_data = json.loads(redis_data)
            else:
                redis_data = {}
            if (not ( bypass_crawler and crawler_calls)) or (len(all_received_sources) == len(self.config["recent_sources"])):
                if company_name not in redis_data:
                    redis_data[company_name] = {}
                redis_data[company_name]["recent_data"] = recent_data
                
                self.redis_obj.setex("NEWSLETTER", 360, json.dumps(redis_data))
                if len(redis_data.keys()) == len(self.all_comp.keys()):
                    print "All data captured"
        except Exception as er2:
            print er2, traceback.format_exc()
        # print json.dumps(redis_data, indent = 4)
        return json.dumps({})

    
if __name__ == '__main__':
    obj = NewsLetterCreator()
    print "Working.."
    obj.gm_worker.work()