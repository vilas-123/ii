import json
import redis
import gearman
import traceback

class RecentAccumulator(object):
    def __init__(self):
        self.ttl = 800000
        with open("./web/config.json") as filename: self.config = json.load(filename)
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=1)
        self.total_sources = self.config["recent_sources"]
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task("tata_recent_development_accumulator", self.recentAccumulator )
        self.crawl_link = "_tata_recent_development"
        self.call_link = "_tata_recent_development_calls"

    def getRedisData(self, key_in_redis):
        redis_data = {"data" : {}}
        if self.redis_obj.exists(key_in_redis+self.crawl_link):
            redis_data = json.loads(self.redis_obj.get(key_in_redis+self.crawl_link))
        return redis_data

    def getStoredData(self, key_in_redis):
        redis_data = {
            "recent_development": [],
            "intent_data":{},
            "crawled_timestamp_dict":{},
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
        
    def recentSender(self,instant,redis_data,re_response_to):
        response = {}
        response["endmost"] = True
        response["company_id"] = instant["company_id"]
        response["company_name"] = instant["company_name"]
        response["recent_development"] = instant["recent_development"]
        response["recent_development"]["module_data"] = {
            "data": redis_data["recent_development"],
            "intent_data":redis_data["intent_data"]
        }
        response["response_to"] = re_response_to.values()
        response["sources"] = list(set(redis_data['crawler_call']))
        # print "BEFORE :",json.dumps(response["recent_development"]["crawled_timestamp_dict"],indent =4)
        response["recent_development"]["crawled_timestamp_dict"].update(redis_data["crawled_timestamp_dict"])
        print "------------Call to Sender------------"
        # print "AFTER :",json.dumps(response["recent_development"]["crawled_timestamp_dict"],indent =4)
        self.gm_client.submit_job("tata_recent_sender", json.dumps(response), background= True)

    def recentAccumulator(self, gjob, gdata):
        print "inside recentAccumulator"
        instant = json.loads(gdata.data)
        key_in_redis = instant["company_id"]
        crawler_name = instant.get("source_name","receiver")
        unique_id = instant["unique_id"]
        module_name = instant["module_name"]
        if crawler_name in ["receiver"]:
            instant["receiver_to_accumulator"] = True
        response_to = self.getStoredCall(key_in_redis, unique_id, instant)
        redis_data = self.getStoredData(key_in_redis)
        print "company_name :",instant["company_name"] ,":>>",unique_id, " : received for ", crawler_name
        if crawler_name not in ["receiver"]:
            if instant["data"]: redis_data["recent_development"].extend(filter(None, instant["data"]))
            if crawler_name not in redis_data["crawler_call"] :redis_data["crawler_call"].append(crawler_name)
            redis_data["crawled_timestamp_dict"].update({crawler_name:instant["crawled_timestamp"]})
        if "intent_data" in instant:
            redis_data["intent_data"] = instant["intent_data"]
        
        if unique_id not in redis_data["notified_to_with"]:
            redis_data["notified_to_with"][unique_id] = []
        rule_primary = bool(redis_data["crawler_call"])
        if rule_primary:
            re_response_to = {}
            unique_id_send = []
            endmost = False
            for unique_id,queued_instant in response_to.items():
                rule_ping = bool(set(redis_data["crawler_call"]).difference(set(redis_data["notified_to_with"].get(unique_id,[]))))
                rule_all = bool(len(list(set(queued_instant["sources"])-set(redis_data['crawler_call']))) == 0)
                if rule_ping: redis_data["notified_to_with"][unique_id] = redis_data["crawler_call"]
                if rule_ping and rule_all:
                    print "READY TO SEND ON :",unique_id
                    endmost = True
                    unique_id_send.append(unique_id)
                    re_response_to[unique_id] = queued_instant
                elif not rule_ping and rule_all:
                    print "ALREADY SENT ON :",unique_id
                    unique_id_send.append(unique_id)
            if endmost:
                self.recentSender(instant,redis_data,re_response_to)
            for each in unique_id_send:
                if each in response_to: del response_to[each]
        if not response_to:
            self.redis_obj.delete(key_in_redis+self.call_link)
        else:
            self.redis_obj.setex(key_in_redis+self.call_link, self.ttl, json.dumps(response_to))
        self.redis_obj.setex(key_in_redis+ self.crawl_link, self.ttl, json.dumps(redis_data))
        print "DONE WITH JOB"
        return ""

if __name__ == '__main__':
    print "working ....."
    RecentAccumulator().gm_worker.work()
