import json
import redis
import traceback
from gearman import GearmanWorker

class Helper(object):
    
    def __init__(self):
        super(Helper, self).__init__()
        self.ttl_crawl_status = 3600
        with open("./web/config.json") as filename: self.config = json.load(filename)
        self.redis_crawl_status = redis.StrictRedis(host='localhost', port=6379, db=3)
        self.gm_worker = GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task("redis_handler", self.interface)
        
    def get_crawl_status(self,diary):
        try:
            diary["redis_data"] = []
            if self.redis_crawl_status.exists(diary["company_id"] + "_tab_crawl_status"):
                diary["redis_data"] = json.loads(self.redis_crawl_status.get(diary["company_id"] +"_tab_crawl_status"))
        except Exception:
            print traceback.format_exc()
            
    def set_crawl_status(self,diary):
        try:
            self.redis_crawl_status.setex(diary["company_id"]+"_tab_crawl_status", self.ttl_crawl_status, json.dumps(diary["redis_data"]))
        except Exception:
            print traceback.format_exc()
        return ""


class RedisHandler(Helper):
    def __init__(self):
        super(RedisHandler,self).__init__()
        self.mapper = {
            "redis_crawl_status" : self.crawl_redis_interface
        }
        
    def crawl_redis_interface(self,instant):
        response = True
        self.get_crawl_status(instant)
        print "CALL RECEIVED FOR : ",instant["company_name"]
        if instant["module_name"] not in instant["redis_data"]:
            instant["redis_data"].append(instant["module_name"])
            response = True
        else: response = False
        if instant.get("sub_write_operation"):
            self.set_crawl_status(instant)
        print "CRAWL STATUS : ",response
        return response
    
    def interface(self,_,gd):
        try:
            instant = json.loads(gd.data)
            response = self.mapper[instant["operation"]](instant)
            print "DONE WITH " + str(instant["operation"]) + " JOB."
        except Exception:
            print traceback.format_exc()
        return json.dumps(response)
    

    
if __name__ == '__main__':
    RedisHandler().gm_worker.work()    
    
    