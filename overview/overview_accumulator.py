import json
import redis
import gearman
import traceback
    
class OverviewAccumulator(object):
    def __init__(self):
        self.ttl = 800000
        with open("./web/config.json") as filename: self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names: self.worker_names = json.load(worker_names)
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=1)
        self.total_sources = self.config["overview_sources"]
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["overview_accumulator"]), self.overviewAccumulator )
    
    def getRedisData(self, key_in_redis):
        redis_data = { "fresh_data_keys" : []}
        if self.redis_obj.exists(key_in_redis+"_tata_overview_development"):
            redis_data = json.loads(self.redis_obj.get(key_in_redis+"_tata_overview_development"))
        return redis_data
    
            
    def overviewAccumulator(self, gjob, gdata):
        print "inside overviewAccumulator"
        instant = json.loads(gdata.data)
        data = instant["data"]
        crawler_name = instant["crawler_name"]
        unique_id = instant["socket_id"] + "_" + str(instant["timestamp"])
        instant["unique_id"] = unique_id
        redis_data = self.getRedisData(unique_id)
        if instant["fresh_data"] and crawler_name not in redis_data["fresh_data_keys"]:
            redis_data["fresh_data_keys"].append(crawler_name)
        redis_data[crawler_name] = data
        instant[unique_id] = redis_data
        print unique_id, " : received for ", crawler_name 
        print "call/s waiting for :: ", set(self.total_sources).difference(set(redis_data))
        if len(list(set(self.total_sources)-set(redis_data))) == 0:
            print ":::-------ALL------->>>"
            instant["endmost"] = True
            self.gm_client.submit_job(str(self.worker_names["overview_sender"]), json.dumps(instant), background= True)
            self.redis_obj.delete(unique_id+"_tata_overview_development")
        else:
            instant["endmost"] = False
            self.gm_client.submit_job(str(self.worker_names["overview_sender"]), json.dumps(instant), background= True)
            print ":::----------------->>>"
            self.redis_obj.setex(unique_id+"_tata_overview_development", self.ttl, json.dumps(redis_data))
        return ""
        
    

if __name__ == '__main__':
    print "working ....."
    OverviewAccumulator().gm_worker.work()

