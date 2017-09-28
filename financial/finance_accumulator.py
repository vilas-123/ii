import json
import pdb
import redis
import gearman
import sys
from copy import deepcopy
import traceback

class FinanceAccumulator(object):
    
    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
            
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=1)
        self.all_calls_data = {}
        self.total_sources = 3
        self.ttl = 80000
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["finance_accumulator"]), self.financeAccumulator )
        self.mandetary_sources = ["yahoo","kable"]
        self.dependent_sources = ["pivotal"]
        
        
    def financeAccumulator(self, gjob, gdata):
        print "inside financeAccumulator"       
        data_dict = json.loads(gdata.data)
        data = data_dict["data"]
        crawler_type = data_dict["crawler_type"]
        crawler_name = data_dict["crawler_name"]
        fresh_data = data_dict["fresh_data"]
        timestamp = data_dict["timestamp"]
        socket_id = data_dict["socket_id"]
        unique_id = str(socket_id) + "_" + str(timestamp)
        redis_data = self.getRedisData(unique_id)
        can_emit = False
        print "Call Received for ",crawler_name    
        if unique_id not in self.all_calls_data: self.all_calls_data = redis_data
        if unique_id not in redis_data: redis_data[unique_id] = { "fresh_data_keys" : []}
        if unique_id not in self.all_calls_data:  self.all_calls_data[unique_id] = { "fresh_data_keys" : []}
        # if "submited" not in redis_data[unique_id]: redis_data[unique_id]["submited"] = False
        # if "submited" not in self.all_calls_data[unique_id]:  self.all_calls_data[unique_id]["submited"] = False
        
        if fresh_data and data:
            if crawler_name not in self.all_calls_data[unique_id]["fresh_data_keys"]:
                self.all_calls_data[unique_id]["fresh_data_keys"].append(crawler_name)
            if crawler_name not in redis_data[unique_id]["fresh_data_keys"]:
                redis_data[unique_id]["fresh_data_keys"].append(crawler_name)
        try :
            # if isinstance(data,list):
            #     for sources_data in data:
            #         source_name = sources_data["source_name"][0] if sources_data["source_name"] else crawler_name
            #         redis_data[unique_id][source_name] = sources_data
            #         self.all_calls_data[unique_id][source_name] = sources_data
            # else:
            redis_data[unique_id][crawler_name] = data
            self.all_calls_data[unique_id][crawler_name] = data
            if filter(lambda key : key in self.dependent_sources,self.all_calls_data[unique_id].keys()) and filter(lambda key : key in self.mandetary_sources,self.all_calls_data[unique_id].keys()):
                can_emit = True
                
            if (len(list(set(self.all_calls_data[unique_id].keys())-set(["fresh_data_keys","submited"]))) <= self.total_sources) and can_emit: #or not fresh_data:
                data_dict[unique_id] = deepcopy(self.all_calls_data[unique_id])
                data_dict["unique_id"] = unique_id
                data_dict["source_data"] = {
                    "kable": self.all_calls_data[unique_id].get("kable",{}),
                    "yahoo" : self.all_calls_data[unique_id].get("yahoo",{}),
                    "pivotal" : self.all_calls_data[unique_id].get("pivotal",{})
                }
                self.gm_client.submit_job(str(self.worker_names["finance_sender"]), json.dumps(data_dict), background= True)
                print "::::------------->>>"
        except Exception as e:
            print "Exception in Finance Accumulator :" , e
            data_dict[unique_id] = deepcopy(self.all_calls_data[unique_id])
            data_dict["unique_id"] = unique_id
            data_dict["source_data"] = {
                "kable": self.all_calls_data[unique_id].get("kable",{}),
                "yahoo" : self.all_calls_data[unique_id].get("yahoo",{}),
                "pivotal" : self.all_calls_data[unique_id].get("yahoo",{})
            }
            self.gm_client.submit_job(str(self.worker_names["finance_sender"]), json.dumps(data_dict), background= True)
            print "::::----ON ERROR-------->>"
            # if not self.all_calls_data[unique_id]["submited"] :
            #     self.gm_client.submit_job(str(self.worker_names["finance_sender"]), json.dumps(data_dict), background= True)
            #     self.all_calls_data[unique_id]["submited"] = True
            #     redis_data[unique_id]["submited"] = True
            #     print " >> Request Forwarded while Error >> "
        self.redis_obj.setex("tata_finance", self.ttl, json.dumps(redis_data))
        # if (len(list(set(self.all_calls_data[unique_id].keys())-set(["fresh_data_keys","submited"]))) <= self.total_sources):
        #     del self.
        return json.dumps({})
    
    def getRedisData(self, key_in_redis):
        redis_data = {}
        if self.redis_obj.exists("tata_finance"):
            redis_data = json.loads(self.redis_obj.get("tata_finance"))
        return redis_data

if __name__ == '__main__':
    print "working ....."
    FinanceAccumulator().gm_worker.work()