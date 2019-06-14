import json
import redis
from gearman import GearmanClient, GearmanWorker

class ICPAccumulator(object):
    def __init__(self):
        self.ttl = 8000   #2.22 hours
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=1)
        self.gm_client = GearmanClient(["localhost:4730"])
        self.gm_worker = GearmanWorker(["localhost:4730"])
        self.gm_worker.register_task("icp_prediction_accumulator", self.icpAccumulator)
        print ("ready to receive ...")
        self.crawl_link = "_icp_prediction"
        self.call_link = "_icp_prediction_calls"
        self.permit = [
            "blended_intent",
            "vendor_data"
        ]

    def getStoredData(self, key_in_redis):
        redis_data = {
            "icp_prediction": {},
            "crawler_call" : [],
            "notified_to_with" : {},
            "notified_endmost":{}
        }
        if self.redis_obj.exists(key_in_redis+ self.crawl_link):
            redis_data = json.loads(self.redis_obj.get(key_in_redis+self.crawl_link))
        return redis_data

    def getStoredCall(self, key_in_redis, instant):
        redis_data = {}
        if self.redis_obj.exists(key_in_redis+self.call_link):
            redis_data = json.loads(self.redis_obj.get(key_in_redis+self.call_link))
        return redis_data

    def icpSender(self,instant,redis_data,re_response_to,endmost,skip_emit):
        response = {}
        response["accumulator_endmost"] = endmost
        response["skip_emit"] = skip_emit
        response["company_id"] = instant["company_id"]
        response["company_name"] = instant["company_name"]
        response["sfdc_id"] = instant["sfdc_id"]
        response["sfdc_name"] = instant["sfdc_name"]
        response["coverage_task"] = instant["coverage_task"]
        response["coverage_unique_id"] = instant["coverage_unique_id"]
        response["user_id"] = instant["user_id"]
        response["email_id"] = instant["email_id"]
        response["icp_prediction"] = instant["icp_prediction"]
        response["icp_prediction"].update(redis_data["icp_prediction"])
        response["response_to"] = re_response_to.values()
        response["sources"] = list(set(redis_data['crawler_call']))
        response["widget"] = ["product_propensity_grid","overview_header","mql_data","contracts_info","blended_intent", "vendor_data", "logo_path"] if endmost else ["mql_data","contracts_info","blended_intent", "vendor_data", "logo_path"]
        print "------------Call to Sender------------"
        self.gm_client.submit_job("icp_prediction_sender", json.dumps(response), background= True)

    def icpAccumulator(self, gjob, gdata):
        print "inside icpAccumulator"
        instant = json.loads(gdata.data)
        key_in_redis = str(instant["company_data"][0]["id"]) + "__" + str(instant["company_data"][0]["SFAccounts_Id"])
        crawler_name = instant.get("source_name","receiver")
        print "received for ", crawler_name
        module_name = instant["module_name"]
        response_to = self.getStoredCall(key_in_redis,instant)
        redis_data = self.getStoredData(key_in_redis)
        if crawler_name in ["receiver"]:
            # if instant["inessential"]: instant["sources"] = list(set(instant["sources"])-set(instant["inessential"]))
            response_to[instant["unique_id"]] = instant
        if crawler_name not in ["receiver"]:
            redis_data["icp_prediction"].update({crawler_name : instant["source_data"]})
            redis_data["crawler_call"].append(crawler_name)
        if crawler_name in ["receiver"] and instant["unique_id"] not in redis_data["notified_to_with"]:
            redis_data["notified_to_with"][instant["unique_id"]] = []
        rule_primary = bool(redis_data["crawler_call"])
        if rule_primary:
            re_response_to = {}
            unique_id_send = []
            endmost = False
            intermediate_permit = False
            skip_emit = False
            for unique_id,queued_instant in response_to.items():
                rule_ping = bool(set(redis_data["crawler_call"]).difference(set(redis_data["notified_to_with"].get(unique_id,[]))))
                rule_permit = [
                    bool(len(list(set(queued_instant["sources"]) - set(redis_data['crawler_call']))) == 0),
                    bool(len(list(set(queued_instant["sources"]) - set(queued_instant["inessential"]).union(set(redis_data['crawler_call'])))) == 0)
                ]
                intermediate_permit = bool(len(list(set(self.permit)-set(redis_data['crawler_call']))) == 0 and len(list(set(self.permit)-set(redis_data["notified_to_with"][unique_id]))) != 0)
                if rule_ping: redis_data["notified_to_with"][unique_id] = redis_data["crawler_call"]
                if rule_ping and all(rule_permit):
                    print "(FINAL)READY SEND ON :",unique_id
                    endmost = True
                    re_response_to[unique_id] = dict(queued_instant)
                    unique_id_send.append(unique_id)
                    if redis_data["notified_endmost"].get(unique_id):skip_emit = True
                elif rule_ping and any(rule_permit):
                    print "READY TO SEND ON :",unique_id
                    endmost = True
                    re_response_to[unique_id] = dict(queued_instant)
                    redis_data["notified_endmost"][unique_id] = True
                elif rule_ping and intermediate_permit:
                    print "INTERMEDIATE PERMIT :",unique_id
                    re_response_to[unique_id] = dict(queued_instant)
                elif not rule_ping and all(rule_permit):
                    print "ALREADY SENT ON :",unique_id
                    unique_id_send.append(unique_id)
            if endmost or intermediate_permit:
                self.icpSender(instant,redis_data,re_response_to,endmost,skip_emit)
            for each in unique_id_send:
                if each in response_to: del response_to[each]
        if not response_to:
            self.redis_obj.delete(key_in_redis+self.call_link)
        else:
            self.redis_obj.setex(key_in_redis+self.call_link, self.ttl, json.dumps(response_to))
        self.redis_obj.setex(key_in_redis+ self.crawl_link, self.ttl, json.dumps(redis_data))
        print "DONE WITH THE JOB"
        return json.dumps({})



if __name__ == '__main__':
    print "working ....."
    ICPAccumulator().gm_worker.work()