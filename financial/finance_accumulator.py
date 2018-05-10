import json
import redis
import gearman
import sys
from copy import deepcopy
import traceback
    
class FinanceAccumulator(object):
    def __init__(self):
        self.ttl = 80000
        with open("./web/config.json") as filename: self.config = json.load(filename)
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=1)
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task("finance_accumulator", self.financeAccumulator )
    
    def getRedisData(self, key_in_redis):
        redis_data = {}
        if self.redis_obj.exists(key_in_redis+"_tata_finance"):
            redis_data = json.loads(self.redis_obj.get(key_in_redis+"_tata_finance"))
        return redis_data
            
    def financeAccumulator(self, gjob, gdata):
        print "inside financeAccumulator"
        instant = json.loads(gdata.data)
        data = instant["data"]
        crawler_name = instant["crawler_name"]
        unique_id = instant["unique_id"]
        redis_data = self.getRedisData(unique_id)
        redis_data[crawler_name] = data
        instant[unique_id]["data"] = redis_data
        total_sources = instant["finance_sources"]
        print "unique_id : ",unique_id, " :: Crawler Name : ",crawler_name
        if len(list(set(total_sources)-set(redis_data.keys()))) == 0:
            instant["endmost"] = True
            self.gm_client.submit_job("finance_sender", json.dumps(instant), background= True)
            print ":::-------ALL-------->>>"
            self.redis_obj.delete(unique_id+"_tata_finance")
        else:
            instant["endmost"] = False
            self.gm_client.submit_job("finance_sender", json.dumps(instant), background= True)
            print ":::------------------>>>"
            self.redis_obj.setex(unique_id+"_tata_finance", self.ttl, json.dumps(redis_data))
            
        return ""
        
    

if __name__ == '__main__':
    print "working ....."
    FinanceAccumulator().gm_worker.work()
