import json
import sys
from copy import deepcopy
import traceback
from gearman import GearmanClient,GearmanWorker
import redis

class GeographicAccumulator(object):

    def __init__(self):
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=1)
        self.ttl = 800000
        self.gm_worker = GearmanWorker(["localhost:4730"])
        self.gm_client = GearmanClient(["localhost:4730"])
        self.gm_worker.register_task("tata_geographic_accumulator", self.main )
        self.crawl_link = "_tata_geographic"
        self.call_link = "_tata_tata_geographic"
        print "READY TO RECEIVE"

    def getStoredData(self, key_in_redis):
        redis_data = {
            "geographic" : {},
            "crawler_call" : [],
            "notified_to_with" : {}
        }
        if self.redis_obj.exists(key_in_redis+ self.crawl_link):
            redis_data = json.loads(self.redis_obj.get(key_in_redis+self.crawl_link).decode('utf-8'))
        return redis_data

    def getStoredCall(self, key_in_redis, instant):
        redis_data = {}
        if self.redis_obj.exists(key_in_redis+self.call_link):
            redis_data = json.loads(self.redis_obj.get(key_in_redis+self.call_link))
        return redis_data

    def geoSender(self,instant,redis_data,re_response_to):
        try:
            response = {}
            response["endmost"] = True
            response["redis_data"] = instant["redis_data"]
            response["mongo_status"] = instant["mongo_status"]
            response["company_id"] = instant["company_id"]
            response["company_name"] = instant["company_name"]
            response["timestamp"] = instant["timestamp"]
            response["sources"] = instant["sources"]
            response["module_data"] = redis_data["geographic"]
            response["relevancy_checked"] = instant["relevancy_checked"]
            response["response_to"] = list(re_response_to.values())
            response["user_id"] = instant.get("user_id",'')
            response["email_id"] = instant.get("email_id",'')
            response["coverage_unique_id"] = instant.get("coverage_unique_id",'')
            response["company_coverage"] = instant.get("company_coverage",'')
            response["channel"] = instant.get('channel','')
            print ("------------Call to Geographic Sender------------")
            self.gm_client.submit_job("tata_geographic_sender", json.dumps(response), background= True)
        except Exception as e:
            print (traceback.format_exc())

    def main(self, gjob, gdata):
        print "inside Accumulator"
        instant = json.loads(gdata.data)
        key_in_redis = str(instant["company_data"][0]["id"])
        crawler_name = instant.get("crawler_name","receiver")
        print "received for ", crawler_name
        response_to = self.getStoredCall(key_in_redis,instant)
        redis_data = self.getStoredData(key_in_redis)
        if crawler_name in ["receiver"]:
            instant["receiver_to_accumulator"] = True
            response_to[instant["unique_id"]] = instant
        if crawler_name not in ["receiver"]:
            redis_data["geographic"].update({crawler_name : instant.get('module_data',{})})
            redis_data["crawler_call"].append(crawler_name)
        if crawler_name in ["receiver"] and instant["unique_id"] not in redis_data["notified_to_with"]:
            redis_data["notified_to_with"][instant["unique_id"]] = []
        rule_primary = bool(redis_data["crawler_call"])
        if rule_primary:
            re_response_to = {}
            unique_id_send = []
            endmost = False
            for unique_id,queued_instant in response_to.items():
                rule_ping = bool(set(redis_data["crawler_call"]).difference(set(redis_data["notified_to_with"].get(unique_id,[]))))
                rule_all = bool(len(list(set(queued_instant["sources"])-set(redis_data["crawler_call"]))) == 0)
                if rule_ping: redis_data["notified_to_with"][unique_id] = redis_data["crawler_call"]
                if rule_ping and rule_all:
                    print ("READY TO SEND ON :",unique_id)
                    endmost = True
                    unique_id_send.append(unique_id)
                    re_response_to[unique_id] = queued_instant["response_to"][0]
                elif not rule_ping and rule_all:
                    print ("ALREADY SENT ON :",unique_id)
                    unique_id_send.append(unique_id)
            if endmost:
                self.geoSender(queued_instant,redis_data,re_response_to)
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
    GeographicAccumulator().gm_worker.work()
