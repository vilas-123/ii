import json
import redis
import traceback
from gearman import GearmanClient,GearmanWorker
    
class SSAccumulator(object):
    def __init__(self):
        self.ttl = 80000
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=1)
        self.gm_worker = GearmanWorker(["localhost:4730"])
        self.gm_client = GearmanClient(["localhost:4730"])
        self.gm_worker.register_task("ss_accumulator", self.ssAccumulator )
        self.crawl_link = "_tata_swot_strategy"
        self.call_link = "_tata_swot_strategy_calls"
        print ("LOADED")
        
    def getRedisData(self, key_in_redis):
        redis_data = {"data" : {}}
        if self.redis_obj.exists(key_in_redis+self.crawl_link):
            redis_data = json.loads(self.redis_obj.get(key_in_redis+self.crawl_link))
        return redis_data

    def getStoredData(self, key_in_redis):
        redis_data = {
            "swot" : {},
            "strategy": {},
            "crawler_call" : [],
            "notified_to_with" : {}
        }
        if self.redis_obj.exists(key_in_redis+ self.crawl_link):
            redis_data = json.loads(self.redis_obj.get(key_in_redis+self.crawl_link))
        return redis_data

    def getStoredCall(self, key_in_redis, unique_id, instant):
        redis_data = {}
        if self.redis_obj.exists(key_in_redis+self.call_link):
            redis_data = json.loads(self.redis_obj.get(key_in_redis+self.call_link))
        redis_data[unique_id] = instant["response_to"][0]
        return redis_data
    
    def swotSender(self,instant,redis_data,re_response_to):
        try:
            response = {}
            response["endmost"] = True
            response["swot"] = instant["swot"]
            response["company_id"] = instant["company_id"]
            response["company_name"] = instant["company_name"]
            response["timestamp"] = instant["timestamp"]
            response["sources"] = instant["sources"]
            response["swot"]["module_data"] = redis_data["swot"]
            response["relevancy_checked"] = instant["relevancy_checked"]
            response["swot"]["crawled_timestamp_dict"] = dict(map(lambda s: (s[0],s[1]["crawled_timestamp"]),redis_data["swot"].items()))
            response["response_to"] = list(re_response_to.values())
            print ("------------Call to Swot Sender------------")
            self.gm_client.submit_job("swot_sender", json.dumps(response), background= True)
        except Exception as e:
            print (traceback.format_exc())
    
    def strategySender(self,instant,redis_data,re_response_to):
        try:
            response = {}
            response["endmost"] = True
            response["timestamp"] = instant["timestamp"]
            response["strategy"] = instant["strategy"]
            response["company_id"] = instant["company_id"]
            response["company_name"] = instant["company_name"]
            response["sources"] = instant["sources"]
            response["strategy"]["module_data"] = redis_data["strategy"]
            response["relevancy_checked"] = instant["relevancy_checked"]
            response["strategy"]["crawled_timestamp_dict"] = dict(map(lambda s: (s[0],s[1]["crawled_timestamp"]),redis_data["strategy"].items()))
            response["response_to"] = list(re_response_to.values())
            print ("------------Call to Strategy Sender------------")
            self.gm_client.submit_job("strategy_sender", json.dumps(response), background= True)
        except Exception as e:
            print (traceback.format_exc())
    
    def ssAccumulator(self, gjob, gdata):
        print ("inside ssAccumulator")
        instant = json.loads(gdata.data)
        company_data = instant["company_data"]
        unique_id = instant["unique_id"]
        key_in_redis = instant["company_id"]
        crawler_name = instant.get("crawler_name","receiver")
        print (json.dumps({
            "Name" : instant["company_name"],
            "Id" : key_in_redis,
            "unique_id" :  unique_id,
            "crawler_name":crawler_name
        },indent =2))
        response_to = self.getStoredCall(key_in_redis, unique_id, instant)
        redis_data = self.getStoredData(key_in_redis)
        if crawler_name not in ["receiver"]:
            if crawler_name in ["annual_report"]:
                redis_data["strategy"]["annual_report"] = {
                    "strategy": instant["module_data"]["strategy"],
                    "crawled_timestamp" : instant["module_data"]["crawled_timestamp"]
                }
                redis_data["swot"]["annual_report"] = {
                    "swot": instant["module_data"]["swot"],
                    "crawled_timestamp" : instant["module_data"]["crawled_timestamp"]
                }
            else:  redis_data[instant["module_name"]].update({crawler_name : instant["module_data"]})
            redis_data["crawler_call"].append(crawler_name)
        if unique_id not in redis_data["notified_to_with"]:
            redis_data["notified_to_with"][unique_id] = []
        rule_primary = bool(redis_data["crawler_call"])
        if rule_primary:
            re_response_to = {}
            unique_id_send = []
            endmost = False
            for unique_id,queued_instant in response_to.items():
                rule_ping = bool(set(redis_data["crawler_call"]).difference(set(redis_data["notified_to_with"].get(unique_id,[]))))
                sources = sum(list(queued_instant["sources"].values()),[])
                rule_all = bool(len(list(set(sources)-set(redis_data["crawler_call"]))) == 0)
                if rule_ping: redis_data["notified_to_with"][unique_id] = redis_data["crawler_call"]
                if rule_ping and rule_all:
                    print ("READY TO SEND ON :",unique_id)
                    endmost = True
                    unique_id_send.append(unique_id)
                    re_response_to[unique_id] = queued_instant
                elif not rule_ping and rule_all:
                    print ("ALREADY SENT ON :",unique_id)
                    unique_id_send.append(unique_id)
            if endmost:
                self.swotSender(instant,redis_data,re_response_to)
                self.strategySender(instant,redis_data,re_response_to)
            for each in unique_id_send:
                if each in response_to: del response_to[each]
        if not response_to:
            self.redis_obj.delete(key_in_redis+self.call_link)
        else:
            self.redis_obj.setex(key_in_redis+self.call_link, self.ttl, json.dumps(response_to))
        self.redis_obj.setex(key_in_redis+ self.crawl_link, self.ttl, json.dumps(redis_data))
        print ("DONE WITH JOB")
        return ""
    
if __name__ == '__main__':
    SSAccumulator().gm_worker.work()
 
