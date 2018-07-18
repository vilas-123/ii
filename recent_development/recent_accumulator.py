import json
import redis
import gearman
import traceback
    
class RecentAccumulator(object):
    def __init__(self):
        self.ttl = 800000
        with open("./web/config.json") as filename: self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names: self.worker_names = json.load(worker_names)
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=1)
        self.total_sources = self.config["recent_sources"]
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["recent_development_accumulator"]), self.recentAccumulator )
    
    def getRedisData(self, key_in_redis):
        redis_data = {"data" : {},"intent_data":{},"crawled_timestamp_dict":{}}
        if self.redis_obj.exists(key_in_redis+"_tata_recent_development"):
            redis_data = json.loads(self.redis_obj.get(key_in_redis+"_tata_recent_development"))
        return redis_data
    
            
    def recentAccumulator(self, gjob, gdata):
        print "inside recentAccumulator"
        instant = json.loads(gdata.data)
        data = instant["data"]
        crawler_name = instant["crawler_name"]
        unique_id = instant["unique_id"]
        redis_data = self.getRedisData(unique_id)
        redis_data["data"][crawler_name] = filter(None,data)
        if "intent_data" in instant:
            redis_data["intent_data"] = instant["intent_data"]
        redis_data["crawled_timestamp_dict"].update(instant[unique_id]["crawled_timestamp_dict"])
        print unique_id, " : received for ", crawler_name 
        print "call/s waiting for :: ", set(self.total_sources).difference(set(redis_data["data"]))
        if len(list(set(self.total_sources)-set(redis_data["data"].keys()))) == 0:
            instant["endmost"] = True
            instant[unique_id]["data"] = filter(None,sum(redis_data["data"].values(),[]))
            instant[unique_id]["intent_data"] = redis_data["intent_data"]
            instant[unique_id]["crawled_timestamp_dict"] = redis_data["crawled_timestamp_dict"]
            self.gm_client.submit_job(str(self.worker_names["recent_sender"]), json.dumps(instant), background= True)
            print unique_id, " : Consolidated data :",len(instant[unique_id]["data"])
            print ":::-------ALL-------->>>"
            self.redis_obj.delete(unique_id+"_tata_recent_development")
        else:
            self.redis_obj.setex(unique_id+"_tata_recent_development", self.ttl, json.dumps(redis_data))
        return ""
        
if __name__ == '__main__':
    print "working ....."
    RecentAccumulator().gm_worker.work()

