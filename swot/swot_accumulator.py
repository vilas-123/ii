import json
import pdb
import sys
from copy import deepcopy
import traceback
import gearman
import redis

class SWOTAccumulator(object):
    
    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=1)
        self.all_calls_data = {}
        self.total_sources = self.config["swot_sources"]
        self.ttl = 800000
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["swot_accumulator"]), self.swotAccumulator )
        
        
    def swotAccumulator(self, gjob, gdata):
        print "inside accumulator"
        data_dict = json.loads(gdata.data)
        data = data_dict["data"]
        crawler_type = data_dict["crawler_type"]
        crawler_name = data_dict["crawler_name"]
        print crawler_name
        fresh_data = data_dict["fresh_data"]
        timestamp = data_dict["timestamp"]
        socket_id = data_dict["socket_id"]
        unique_id = data_dict["unique_id"]
        
        redis_data = self.getRedisData(unique_id)
        
        if unique_id not in self.all_calls_data:
            self.all_calls_data = redis_data
            
        if unique_id not in redis_data:
            redis_data[unique_id] = { "fresh_data_keys" : []}
        if unique_id not in self.all_calls_data:
            self.all_calls_data[unique_id] = { "fresh_data_keys" : []}
            
        if fresh_data:
            if crawler_name not in self.all_calls_data[unique_id]["fresh_data_keys"]:
                self.all_calls_data[unique_id]["fresh_data_keys"].append(crawler_name)
            if crawler_name not in redis_data[unique_id]["fresh_data_keys"]:
                redis_data[unique_id]["fresh_data_keys"].append(crawler_name)
                                                                       
        redis_data[unique_id][crawler_name] = data
        self.all_calls_data[unique_id][crawler_name] = data
        
        # if len(list(set(self.total_sources)-set(self.all_calls_data[unique_id]))) == 0:
        # if len(self.all_calls_data[unique_id].keys()) == self.total_sources:
        data_dict[unique_id] = deepcopy(self.all_calls_data[unique_id])
        data_dict["unique_id"] = unique_id
        
        if len(list(set(self.total_sources)-set(self.all_calls_data[unique_id]))) == 0:
            print ":::------ALL------>>>"
            data_dict["endmost"] = True
            self.gm_client.submit_job(str(self.worker_names["swot_sender"]), json.dumps(data_dict), background= True)
            del self.all_calls_data[unique_id]
        else:
            data_dict["endmost"] = False
            self.gm_client.submit_job(str(self.worker_names["swot_sender"]), json.dumps(data_dict), background= True)
            print ":::--------------->>>"

            
        self.redis_obj.setex("tata_swot", self.ttl, json.dumps(redis_data))
        
        return json.dumps({})
    
    def getRedisData(self, key_in_redis):
        redis_data = {}
        if self.redis_obj.exists("tata_swot"):
            redis_data = json.loads(self.redis_obj.get("tata_swot"))
            
        return redis_data
    
    def redisData(self, key_in_redis, crawler_type, data):
        
        if self.redis_obj.exists("tata_swot"):
            redis_data = json.loads(self.redis_obj.get("tata_swot"))
            if key_in_redis in redis_data and crawler_type in redis_data[key_in_redis]:
                pass
            elif key_in_redis in redis_data and crawler_type not in redis_data[key_in_redis]:
                redis_data[key_in_redis][crawler_type] = data
                self.redis_obj.setex(key_in_redis, self.ttl, json.dumps(redis_data))
        else:
            pass
        
        return redis_data

if __name__ == '__main__':
    SWOTAccumulator().gm_worker.work()
    