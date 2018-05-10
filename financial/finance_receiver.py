import json
import gearman
import traceback
from copy import deepcopy

from common.mongo_get_store import MongoGetStore
from common.platform_redis import PlatfromCacheDb
from common.crawl_status_provider import retreiveCrawlStatus



class FinanceReceiver(object):
    def __init__(self):
        self.mongo_obj = MongoGetStore()
        self.cache_obj = PlatfromCacheDb()
        with open("./web/config.json") as filename: self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names: self.worker_names = json.load(worker_names)
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["finance"]), self.run )
            
    def getCompanyJson(self,company_dict):
        company_json  = {
            
            'ticker' : company_dict[0]["ticker"].split(",") if "ticker" in company_dict[0] and company_dict[0]["ticker"] else [],
            "company_name" : company_dict[0]["company_name"],
            "pid" : company_dict[0]["pid"] if "pid" in company_dict[0] and company_dict[0]["pid"] else "",
            'kable_url' : company_dict[0]["site_link"]["kable"]  if "kable" in company_dict[0]["site_link"] and company_dict[0]["site_link"]["kable"] else ""
        }
        
        return company_json
    
    def run(self, gearman_job, gearman_data):
        try:
            print "call Received ... "
            data_dict =  json.loads(gearman_data.data)
            company_dict = data_dict["company_data"]
            unique_id = data_dict["socket_id"] + "_" + str(data_dict["timestamp"])
            data_dict["unique_id"] = unique_id
            crawl_sources = []
            data_dict[unique_id] = {}
            crawl_status_list = []
            skip_receiver_to_sender = False
            data_dict["finance_sources"] = ["pivotal","craft","yahoo","kable"]
            
            if company_dict:
                company_id = company_dict[0]["id"]
                data_dict['duns'] = company_dict[0].get("duns", "")
                data_dict["company_json"] = self.getCompanyJson(company_dict)

                data_dict["platform_redis_data"] = self.cache_obj.getTabData("finance", company_id)    
                if data_dict["platform_redis_data"]:
                    print "redis data found"
                    crawl_status_list.append(any(data_dict["platform_redis_data"]["crawled_timestamp_dict"].values()))

                if not data_dict["platform_redis_data"] or any(crawl_status_list):
                    data_dict["platform_redis_data"] = {}
                    mongo_data = self.mongo_obj.getCompanyData({ "collection_name" : self.config["finance_collection"], "company_id" : company_id})
                    data_dict["stored_data"] = mongo_data
                    if mongo_data:
                        print "mongo data found"
                        crawl_sources.extend(list(set(self.config["finance_sources"]).difference(set(map(lambda d: d["source_name"],mongo_data)))))
                        data_dict[unique_id]["data"] = {}
                        for record in mongo_data:
                            source = record["source_name"]
                            data_dict[unique_id]["data"][source] = record["company_data"]
                            # data_dict[unique_id]["data"][source]["currency"] = record["currency"]
                            # data_dict[unique_id]["data"][source]["format"] = record["format"]
                            data_dict[unique_id]["data"][source]["source_link"] = record["source_link"]
                            data_dict[unique_id]["data"][source]["crawled_timestamp"] = record["crawled_timestamp"]
                            crawl_status = retreiveCrawlStatus(record, source, "finance")
                            data_dict[unique_id][source+"_crawl_status"] = crawl_status
                            crawl_status_list.append(crawl_status)
                            
                
                if (any(crawl_status_list) or not crawl_status_list or crawl_sources) and not data_dict.get("feedback_flag", False):
                    data_dict_crawler = deepcopy(data_dict)
                    skip_receiver_to_sender = True
                    self.gm_client.submit_job("finance_yahooCrawl", json.dumps(data_dict_crawler), background= True)
                    self.gm_client.submit_job("finance_kableCrawl", json.dumps(data_dict_crawler), background= True)
                    self.gm_client.submit_job("finance_pivotalCrawl", json.dumps(data_dict_crawler), background= True)
                    self.gm_client.submit_job("finance_craftCrawl", json.dumps(data_dict_crawler), background= True)
                    del data_dict_crawler
                    print ":::-----CALL TO CRAWLERS------::::"
                    
                if data_dict[unique_id] or data_dict["platform_redis_data"]:
                    data_dict_sender = deepcopy(data_dict)
                    data_dict_sender["skip_receiver_to_sender"] = skip_receiver_to_sender
                    data_dict_sender[unique_id]["fresh_data_keys"] = []
                    data_dict_sender["bypass_crawler"] = True
                    self.gm_client.submit_job("finance_sender", json.dumps(data_dict_sender), background= True)
                    print ":::-----CALL TO SENDER------::::"
                    del data_dict_sender
                del data_dict
            
            
        except Exception as e:
            print "Exception in financial worker run : ", traceback.format_exc()
        return ""
        
if __name__=='__main__':
    try:
        obj = FinanceReceiver().gm_worker.work()
    except Exception as e:
        print e
    print "waiting for request:\n"
