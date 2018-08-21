import json
import redis
import gearman
from copy import deepcopy

class IctAccumulator(object):
    def __init__(self):
        self.ttl = 800000
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=1)
        self.gm_worker = gearman.GearmanWorker([str(self.config["gearmanip"])+":" + str(self.config["gearmanport"])])
        self.gm_client = gearman.GearmanClient([str(self.config["gearmanip"])+":" + str(self.config["gearmanport"])])
        self.gm_worker.register_task("ict_accumulator", self.ICTAccumulator )
        self.crawl_link = "_tata_ict"
        self.call_link = "_tata_ict_calls"
        

    def getStoredData(self, key_in_redis):
        redis_data = {
            "ict": {},
            "crawler_call" : [],
            "notified_to_with" : {}
        }
        if self.redis_obj.exists(key_in_redis+ self.crawl_link):
            redis_data = json.loads(self.redis_obj.get(key_in_redis+self.crawl_link))
        return redis_data

    def getSetCall(self, key_in_redis, unique_id, instant):
        redis_data = {}
        if self.redis_obj.exists(key_in_redis+self.call_link):
            redis_data = json.loads(self.redis_obj.get(key_in_redis+self.call_link))
        redis_data[unique_id] = instant
        self.redis_obj.setex(key_in_redis+self.call_link, self.ttl, json.dumps(redis_data))
        return redis_data

    def ictSender(self, queued_instant):
        self.gm_client.submit_job("ict_sender", json.dumps(queued_instant), background= True)
        print "----------------SENDER---------------->"
    
    def ICTAccumulator(self, gjob, gdata):
        print "inside ictAccumulator"
        instant = json.loads(gdata.data)
        module_name="ict"
        endmost = False
        key_in_redis = instant["company_data"][0]["id"]
        crawler_name = instant["crawler_name"]
        unique_id = instant["unique_id"]
        if instant["crawler_name"] in ["receiver"]:
            instant["receiver_to_accumulator"] = True
        response_to = self.getSetCall(key_in_redis, unique_id, instant)
        redis_data = self.getStoredData(key_in_redis)
        print unique_id, " : received for ", crawler_name

        try:
            if instant["crawler_name"] not in ["receiver"]:
                redis_data["ict"].update({crawler_name : instant["data"]})
                redis_data["crawler_call"].append(crawler_name)

            if unique_id not in redis_data["notified_to_with"]:
                redis_data["notified_to_with"][unique_id] = []

            rule_primary = bool(redis_data["crawler_call"])
            rule_ict_all = bool(len(list(set(instant["sources"])-set(redis_data['crawler_call']))) == 0)
    
            if rule_primary:
                crawled_all_data_flag = {}                           
                for unique_id,queued_instant in response_to.items():
                    rule_ping = bool(set(redis_data["crawler_call"]).difference(set(redis_data["notified_to_with"].get(unique_id,[]))))
                    crawled_all_data_flag[str(queued_instant['socket_id'])] = deepcopy({k:v for k,v in queued_instant.items() if k not in ['redis_data','module_data','stored_data','ict']})           
                    if rule_ping: redis_data["notified_to_with"][unique_id] = redis_data["crawler_call"]
                    if rule_ping and rule_ict_all: endmost = True
                if endmost:
                    queued_instant["endmost"]=endmost
                    queued_instant["redis_data"] = deepcopy(queued_instant[module_name]["redis_data"])
                    queued_instant["stored_data"] = deepcopy(queued_instant[module_name]["stored_data"])
                    queued_instant["data"] = deepcopy(redis_data[module_name])
                    queued_instant[module_name] = {}
                    queued_instant["grouped_socket_id"] = crawled_all_data_flag
                    self.ictSender(queued_instant)
                if rule_ict_all:self.redis_obj.delete(key_in_redis+self.call_link)
                instant = {}
                self.redis_obj.setex(key_in_redis+ self.crawl_link, self.ttl, json.dumps(redis_data))
                print "DONE WITH JOB"
                if queued_instant.get("endmost",False):print "---------------ALL----------------"
        except Exception as e :
            print "Error in ICT Accumulator", traceback.format_exc()
        return json.dumps({})


if __name__ == '__main__':
    print "working ....."
    IctAccumulator().gm_worker.work()
