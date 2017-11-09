import json
from copy import deepcopy
import traceback
import gearman
import time
from common.crawl_status_provider import retreiveCrawlStatus
from common.mongo_get_store import MongoGetStore
from common.platform_redis import PlatfromCacheDb

class SWOTReceiver(object):
    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.mongo_obj = MongoGetStore()
        self.cache_obj = PlatfromCacheDb()  
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["swot"]), self.swotReceiver )
        self.source_names = ["kable","annual_report_swot"]
        
    def swotReceiver(self, gjob, gdata):
        print "call received ..."
        data_dict = json.loads(gdata.data)
        company_id = ""
        company_dict = data_dict["company_data"]
        timestamp = data_dict["timestamp"]
        socket_id = data_dict["socket_id"]
        
        unique_id = socket_id + "_" + str(timestamp)
        data_dict["unique_id"] = unique_id
        data_dict[unique_id] = {}
        data_dict["stored_data"] = []
        crawl_status_list = []
        temp_dict = {"crawler_status" : False , "source_name" : "swot"}
        if company_dict:
            company_id = company_dict[0]["id"]
        try:
            data_dict["platform_redis_data"] = self.cache_obj.getTabData("swot", company_id)
            if data_dict["platform_redis_data"]:
                crawl_status_list = data_dict["platform_redis_data"]["crawled_timestamp_dict"].values()
                
            if not data_dict["platform_redis_data"] or any(crawl_status_list):
                req_obj = { "collection_name": self.config["swot_collection"],  "company_id": company_id }
                records = self.mongo_obj.getCompanyData(req_obj)
                
                data_dict["stored_data"] = records
                for source in self.source_names:
                    for record in records:
                        if source in record.get("source_name", ""):
                            data_dict[unique_id][source] = record["company_data"]
                            data_dict[unique_id][source+"_crawled_timestamp"] = record["crawled_timestamp"]
                            crawl_status = retreiveCrawlStatus(record, source, "swot")
                            data_dict[unique_id][source+"_crawl_status"] = crawl_status
                            crawl_status_list.append(crawl_status)
                            break
                    else:
                        crawl_status_list.append(True)

        except Exception as e:
            print "Exception in swot receiver", e
        if (any(crawl_status_list) or not crawl_status_list) and not data_dict.get("feedback_flag", False):
            data_dict_crawler = deepcopy(data_dict)
            data_dict_crawler["platform_redis_data"] = {}
            data_dict_crawler["crawler_status"] = True
            data_dict_crawler["source_name"] = "swot"
            data_dict_crawler["platform_redis_data"] = {}
            self.gm_client.submit_job(str(self.worker_names["swot_kable"]), json.dumps(data_dict_crawler), background= True)
            print ":::-----CALL TO CRAWLER------::::"
            self.gm_client.submit_job(str(self.worker_names["strategy_annual_report_crawl"]), json.dumps(data_dict_crawler), background= True)
            print ":::-----CALL TO STRATEGY PRE ACCUMULATOR------::::"
            self.gm_client.submit_job(str(self.worker_names["swot_mbaskool"]), json.dumps(data_dict_crawler), background= True)
            
        if data_dict[unique_id] or data_dict["platform_redis_data"]:
            data_dict_sender = deepcopy(data_dict)
            data_dict_sender[unique_id]["fresh_data_keys"] = []
            data_dict_sender["bypass_crawler"] = True
            self.gm_client.submit_job(str(self.worker_names["swot_sender"]), json.dumps(data_dict_sender), background= True)
            print ":::-----CALL TO SENDER------::::"
            data_dict_sender["crawler_status"] = False
            data_dict_sender["source_name"] = "swot"            
            self.gm_client.submit_job(str(self.worker_names["strategy_annual_report_crawl"]), json.dumps(data_dict_sender), background= True)
            print ":::-----CALL TO STRATEGY PRE ACCUMULATOR------::::"
        
        return json.dumps({})
    
    
if __name__ == '__main__':
    SWOTReceiver().gm_worker.work()

    