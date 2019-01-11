import json
import redis
import gearman
from copy import deepcopy

class SearchListAccumulator(object):

    def __init__(self, ):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["search_list_accumulator"]), self.searchListAccumulator)
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=1)
        self.all_calls_data = {}
        self.ttl = 800000
        self.total_sources = self.config["search_list_sources"]
        self.crawl_link = "_name_resolution"
        self.call_link = "_name_resolution_calls"

    def searchListAccumulator(self, gjob, gdata):
        try:
            json_data = json.loads(gdata.data)
            response_to_keys = []
            crawler_name = json_data["crawler_name"]
            print "RECIEVED FROM :",crawler_name
            timestamp = json_data["timestamp"]
            socket_id = json_data["uId"]
            unique_id  = json_data["unique_id"]

            if crawler_name in ["receiver"]:
                self.redis_obj.setex(unique_id + self.call_link, self.ttl, json.dumps(json_data))

            if crawler_name not in ["receiver"]:
                company_name = json_data["companies_list"][0]["company_name"]
                print "RECEIVED FOR :",company_name
                key_in_redis_ = company_name+self.crawl_link
                redis_data = self.getAccountData(key_in_redis_)
                redis_data["crawler_call"].append(crawler_name)
                #json_data["search_resources"] format {source_name:sfdc_name:[]}
                crawler_data = {crawler_name : []}
                for cr_name,cr_data in json_data["search_resources"].items():
                    for sf_name,sf_data in cr_data.items():
                        crawler_data[crawler_name].extend(sf_data)
                # crawler_data = dict(map(lambda (c_name,c_data): (c_name,c_data.values() if c_data else []), json_data["search_resources"].items()))
                redis_data["data"].update(crawler_data)
                print "SOURCE SEARCH TERM COUNT : ", len(crawler_data[crawler_name])
                print "SEARCH TERM COUNT : ", sum(map(lambda d: len(d),redis_data["data"].values()))
                print "REMAINING : ",(list(set(self.total_sources)-set(redis_data["crawler_call"])))
                self.redis_obj.setex(key_in_redis_, self.ttl, json.dumps(redis_data))

            complete_crawl = self.getCrawlKeys()
            pending_job = self.getStoredCallData()

            print "CURRENT COMPLETE CRAWL FOR :", len(complete_crawl)
            print "CURRENT PENDING JOB :", len(pending_job)
            
            if complete_crawl:
                response_to = []
                for redis_key ,queued_instant in pending_job.items():
                    crawl_companies = [company["company_name"]+self.crawl_link for company in queued_instant["companies_list"]]
                    rule_all = all(map(lambda c: c in complete_crawl,list(set(crawl_companies))))
                    if rule_all:
                        queued_instant["search_resources"] = self.getAccountsData(crawl_companies,queued_instant)
                        response_to.append(queued_instant)
                        response_to_keys.append(redis_key)
                if response_to:
                    self.gm_client.submit_job(str(self.worker_names["finalizer"]), json.dumps(response_to), background= True)
                    print ":::-----CALL TO SENDER------::::"
                    self.delete_completed_job(response_to_keys)
        except Exception as e:
            print "Exception in SearchListAccumulator\n",e
        print "DONE WITH THE JOB \n"
        return json.dumps({})

    def getAccountData(self, key_in_redis):
        redis_data = {
                    "crawler_call":[],
                    "data":{}
                    }
        if self.redis_obj.exists(key_in_redis):
            redis_data = json.loads(self.redis_obj.get(key_in_redis))
        return redis_data

    def getAccountsData(self,companies_to_crawl_names,queued_instant):
        account_data = {}
        for company_name_ in companies_to_crawl_names:
            redis_data = json.loads(self.redis_obj.get(company_name_))
            company_name =  company_name_.replace("_name_resolution","")
            account_data[company_name] = redis_data["data"]
        return account_data

    def getCrawlKeys(self):
        crawl_keys = self.redis_obj.keys(pattern = "*_name_resolution")
        complete_crawl = []
        if crawl_keys:
            for each_key in crawl_keys:
                redis_data = json.loads(self.redis_obj.get(each_key))
                if bool(len(list(set(self.total_sources)-set(redis_data["crawler_call"]))) == 0):
                    complete_crawl.append(each_key)
        return complete_crawl

    def getStoredCallData(self):
        stored_call_data = self.redis_obj.keys(pattern = "*_name_resolution_calls")
        pending_job = {}
        for each_key in stored_call_data:
            redis_data = json.loads(self.redis_obj.get(each_key))
            pending_job[each_key] = redis_data
        return pending_job

    def delete_completed_job(self,response_to_keys):
        for each_key in response_to_keys:
            self.redis_obj.delete(each_key)

if __name__ == '__main__':
    obj = SearchListAccumulator()
    print "search list SearchListAccumulator listening..."
    obj.gm_worker.work()
