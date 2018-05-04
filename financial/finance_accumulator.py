import json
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
        self.total_sources = self.config["finance_sources"]
        self.ttl = 80000
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["finance_accumulator"]), self.financeAccumulator )
    
    def getRedisData(self, key_in_redis):
        redis_data = {}
        if self.redis_obj.exists(key_in_redis+"_tata_finance"):
            redis_data = json.loads(self.redis_obj.get(key_in_redis+"_tata_finance"))
        return redis_data
            
    def financeAccumulator(self, gjob, gdata):
        print "inside financeAccumulator"
        data_dict = json.loads(gdata.data)
        data = data_dict["data"]
        crawler_name = data_dict["crawler_name"]
        unique_id = data_dict["unique_id"]
        redis_data = self.getRedisData(unique_id)
        redis_data[crawler_name] = data
        print "unique_id : ",unique_id, " :: Crawler Name : ",crawler_name
        if len(list(set(self.total_sources)-set(redis_data.keys()))) == 0:
            data_dict["endmost"] = True
            self.gm_client.submit_job(str(self.worker_names["finance_sender"]), json.dumps(data_dict), background= True)
            print ":::-------ALL-------->>>"
            self.redis_obj.delete(unique_id+"_tata_finance")
        else:
            data_dict["endmost"] = False
            self.gm_client.submit_job(str(self.worker_names["finance_sender"]), json.dumps(data_dict), background= True)
            print ":::------------------>>>"
            self.redis_obj.setex(unique_id+"_tata_finance", self.ttl, json.dumps(redis_data))
            
        return ""
        
    

if __name__ == '__main__':
    print "working ....."
    FinanceAccumulator().gm_worker.work()
