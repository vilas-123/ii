import json
import pdb
import sys
from copy import deepcopy
import traceback
import gearman
import redis

class RecentAccumulator(object):

    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=1)
        self.all_calls_data = self.getRedisData()
        self.total_sources = self.config["recent_sources"]
        self.ttl = 800000
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["recent_development_accumulator"]), self.recentAccumulator )


    def recentAccumulator(self, gjob, gdata):
        
        data_dict = json.loads(gdata.data)
        data = data_dict["data"]
        crawler_name = data_dict["crawler_name"]
        timestamp = data_dict["timestamp"]
        socket_id = data_dict["socket_id"]
        unique_id = data_dict["unique_id"]
        print unique_id, " : received for ", crawler_name 
        if unique_id not in self.all_calls_data:  self.all_calls_data[unique_id] = {"data" : {},"intent_data":{},"crawled_timestamp_dict":{}}

        self.all_calls_data[unique_id]["data"][crawler_name] = filter(None,data)
        self.all_calls_data[unique_id]["crawled_timestamp_dict"].update(data_dict[unique_id]["crawled_timestamp_dict"])

        if "intent_data" in data_dict:
            self.all_calls_data[unique_id]["intent_data"] = data_dict["intent_data"]

        data_dict[unique_id] = deepcopy(self.all_calls_data[unique_id])
        
        print "call/s waiting for :: ", set(self.total_sources).difference(set(self.all_calls_data[unique_id]["data"]))
        if len(list(set(self.total_sources)-set(self.all_calls_data[unique_id]["data"].keys()))) == 0:
            print ":::--------ALL------->>>"
            data_dict[unique_id]["data"] = filter(None,sum(self.all_calls_data[unique_id]["data"].values(),[]))
            data_dict["endmost"] = True
            print unique_id, " : Consolidated data :",len(data_dict[unique_id]["data"])
            self.gm_client.submit_job(str(self.worker_names["recent_sender"]), json.dumps(data_dict), background= True)
            del self.all_calls_data[unique_id]
        # else:
        #     data_dict["endmost"] = False
        #     self.gm_client.submit_job(str(self.worker_names["recent_sender"]), json.dumps(data_dict), background= True)
        #     print ":::------------------>>>"
        # #
        self.redis_obj.setex("tata_recent", self.ttl, json.dumps(self.all_calls_data))

        return json.dumps({})

    def getRedisData(self):
        redis_data = {}
        if self.redis_obj.exists("tata_recent"):
            redis_data = json.loads(self.redis_obj.get("tata_recent"))

        return redis_data



if __name__ == '__main__':
    RecentAccumulator().gm_worker.work()
