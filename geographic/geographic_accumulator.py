import json
import sys
from copy import deepcopy
import traceback
import gearman
import redis

class GeographicAccumulator(object):
    
    def __init__(self):
        with open("./web/config.json") as filename: self.config = json.load(filename)
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=1)
        self.all_calls_data = {}
        self.total_sources =["kable", "excel", "ask", "craft"]
        self.ttl = 800000
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task("tata_geographic_accumulator", self.main )

        
    def getStoredData(self, key_in_redis,module):
        redis_data = { "crawler_call" : [],"notified_to_with" : {}}
        redis_data[module] = {}
        if self.redis_obj.exists(key_in_redis+"_tata_"+module):
            redis_data = json.loads(self.redis_obj.get(key_in_redis+"_tata_"+module))
        return redis_data
    
    def getSetCall(self,key_in_redis,unique_id,instant,module):
        redis_data = {}
        if self.redis_obj.exists(key_in_redis+"_tata_"+module+"_calls"):
            redis_data = json.loads(self.redis_obj.get(key_in_redis+"_tata_"+module+"_calls"))
        redis_data[unique_id] = instant
        self.redis_obj.setex(key_in_redis+"_tata_"+module+"_calls", self.ttl, json.dumps(redis_data))
        return redis_data
        
    def main(self, gjob, gdata):
        try:
            data_dict = json.loads(gdata.data)
            crawler_name = data_dict.get("crawler_name",'')
            fresh_data = data_dict.get("fresh_data",{})
            unique_id = data_dict.get("socket_id",'') + "_" + str(data_dict.get("timestamp",0))
            module_name = data_dict.get('module_name','unknown')
            print "received for ", crawler_name
            
            key_in_redis = data_dict["company_data"][0]["id"] if data_dict["company_data"] else ''
            response_to = self.getSetCall(key_in_redis,unique_id,data_dict,module_name)
            redis_data = self.getStoredData(key_in_redis,module_name)
            if crawler_name != 'receiver':  
                redis_data[module_name].update({crawler_name : data_dict.get('module_data',{})})
                redis_data["crawler_call"].append(data_dict["crawler_name"])
                
            if unique_id not in redis_data["notified_to_with"]: redis_data["notified_to_with"][unique_id] = []
            
            rule_primary = bool(redis_data["crawler_call"])
            rule_all = bool(len(list(set(data_dict["sources"])-set(redis_data["crawler_call"]))) == 0)    
            rule_any = bool(set(data_dict["sources"]).intersection(set(redis_data["crawler_call"])))        
            
            if rule_primary:
                crawled_all_data_flag = {}
                endmost = False
                for unique_id,queued_instant in response_to.items():
                    rule_ping = bool(set(redis_data["crawler_call"]).difference(set(redis_data["notified_to_with"].get(unique_id,[]))))
                    crawled_all_data_flag[str(queued_instant['socket_id'])] = deepcopy({k:v for k,v in queued_instant.items() if k not in ['redis_data','module_data','stored_data','geographic']})
                    
                    if rule_ping: redis_data["notified_to_with"][unique_id] = redis_data["crawler_call"]
                    # if rule_ping and rule_all: queued_instant["endmost"] = True
                    if rule_ping and rule_all: endmost = True
                        # self.gm_client.submit_job("tata_geographic_sender", json.dumps(queued_instant), background= True)
                        # print "---------------ALL----------------"
                if endmost:
                    queued_instant["endmost"] = True
                    queued_instant["redis_data"] = deepcopy(queued_instant[module_name]["redis_data"])
                    queued_instant["stored_data"] = deepcopy(queued_instant[module_name]["stored_data"])
                    queued_instant["module_data"] = deepcopy(redis_data[module_name])
                    queued_instant[module_name] = {}
                    queued_instant["grouped_socket_id"] = crawled_all_data_flag
                    self.gm_client.submit_job("tata_geographic_sender", json.dumps(queued_instant), background= True)
                    print ":::-----CALL TO SENDER------::::"
                   
                if rule_all : self.redis_obj.delete(key_in_redis+"_tata_"+module_name+"_calls")
                del data_dict
                self.redis_obj.setex(key_in_redis+"_tata_"+module_name, self.ttl, json.dumps(redis_data))
                print "DONE WITH JOB"
                if queued_instant.get("endmost",False):print "---------------ALL----------------"
        except Exception as e:
            print e
        return json.dumps({})
    
if __name__ == '__main__':
    print "Waiting for request..."
    GeographicAccumulator().gm_worker.work()
    