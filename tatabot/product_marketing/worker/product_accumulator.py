###########################################
import json
import redis
import gearman
import traceback
from copy import deepcopy
###########################################

class Accumulator(object):
    def __init__(self):
        try:
            self.accumulator = {}
            with open("./web/config.json") as filename: self.config = json.load(filename)
            with open("./common/worker_name.config") as worker_names: self.worker_names = json.load(worker_names)
            self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=1)
            self.ttl = 7200
            self.redis_key = "tata_product_accumulator"
            self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
            self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
            self.gm_worker.register_task(str(self.worker_names["product_accumulator"]), self.interface)
        except Exception:
            print "EXCEPTION :",traceback.format_exc()
        print "Waiting for requests on {} ........".format(str(self.worker_names["product_accumulator"]))

    
    def interface(self,g_j,g_d):
        instant = json.loads(g_d.data)
        accumulate_id = instant["accumulate_id"]
        threads = instant["threads"]
        source_name = instant["source_name"]
        response =  instant["response"] 
        print "CALL RECEIVED FOR ----{0}---WITH {1} THREADS".format(source_name,threads)
        redis_data = self.getRedisData(accumulate_id)
        self.accumulator.setdefault(accumulate_id, redis_data)["product_response"].append({"source_name":source_name,"response":response})
        if len(self.accumulator[accumulate_id]["product_response"]) == threads:
            instant.update(deepcopy(self.accumulator[accumulate_id]))
            [instant.pop(k) for k in ["source_name","threads","accumulate_id","response"] if instant.has_key(k)]
            self.gm_client.submit_job(str(self.worker_names["product_responder"]),json.dumps(instant),background = True)
            print "\n\nALL ------- {}".format(accumulate_id)
            del self.accumulator[accumulate_id]
        self.setRedisData(deepcopy(self.accumulator.get(accumulate_id,{})),accumulate_id)
        return ""
    
    def getRedisData(self, key_in_redis):
        redis_data = {"product_response":[]}
        try:
            if self.redis_obj.exists(self.redis_key):
                redis_data_temp = json.loads(self.redis_obj.get(self.redis_key))
                redis_data =  redis_data_temp[key_in_redis] if key_in_redis in redis_data_temp and redis_data_temp[key_in_redis] else redis_data
        except Exception:
            print "Exception in getRedisData"
        return redis_data
    
    def setRedisData(self,redis_data,key_in_redis):
        try:
            redis_data_temp = {}
            if self.redis_obj.exists(self.redis_key):
                redis_data_temp = json.loads(self.redis_obj.get(self.redis_key))
            redis_data_temp[key_in_redis] = redis_data
            self.redis_obj.setex(self.redis_key, self.ttl, json.dumps(redis_data_temp))
        except Exception:
            print "Exception in setRedisData",traceback.format_exc()
        
        
if __name__ == '__main__':
    Accumulator().gm_worker.work()
        