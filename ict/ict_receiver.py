import json
import gearman
import time
import traceback
from common.mongo_get_store import MongoGetStore
from common.platform_redis import PlatfromCacheDb

class ICTReceiver():
    def __init__(self):

        with open("./web/config.json") as filename:self.config = json.load(filename)
        self.mongo_obj = MongoGetStore()
        self.relevancy_checked = 1
        self.recrawl_threshold = 2592000
        self.cache_obj = PlatfromCacheDb()
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task("tata_ict", self.ictReceiver )
        self.source_names = self.config["ict_sources"]

    def retreiveCrawlStatus(self,last_crawled_time):
        crawl_status = True
        current_time = int(time.time())
        try:
            if last_crawled_time:
                last_crawled_time = repr(float(str(last_crawled_time)))
                last_crawled_time = last_crawled_time.split(".")[0]
                if len(last_crawled_time)>10:
                    last_crawled_time = last_crawled_time[:10]
                last_crawled_time = int(last_crawled_time)
                if current_time-last_crawled_time < self.recrawl_threshold:
                    crawl_status = False
        except Exception as e:
            self.log_traceback(e)
            print (e)
        return crawl_status
    
    def receptionist(self,instant,diary):
        try:
            if "req_obj_kable" in instant: del instant["req_obj_kable"]
            if "req_obj_iv" in instant: del instant["req_obj_iv"]
            if "req_obj_discover" in instant: del instant["req_obj_discover"]
            if "req_obj_agent3" in instant: del instant["req_obj_agent3"]
            instant["sources"] = self.source_names
            instant["relevancy_checked"] = self.relevancy_checked
            diary.update({
                "module_name" : "ict",
                "crawl_status_list" : [],
                "crawl_sources" : [],
                "redis_data_status_list":[],
                "operation": "redis_crawl_status",
                "relevancy_checked" : self.relevancy_checked,
                "receiver_to_sender_source":[]
            })
            diary["company_id"] = instant["company_data"][0]["id"]
            diary["company_name"] = instant["company_data"][0]["company_name"]
            print "Request : ", diary["company_name"]
        except Exception:
            print traceback.format_exc()

    def redis_interface(self, instant, diary, module):
        try:
            instant[module] = {}
            instant[module] = {
                "redis_data" : self.cache_obj.getTabData(module, diary["company_id"]),
                "stored_data" : {},
                "data" : {}
            }
            if instant[module]["redis_data"]:
                diary["crawl_status_list"].extend(instant[module]["redis_data"]["crawled_timestamp_dict"].values())
            else:diary["crawl_status_list"].append(True)

        except Exception:
            print traceback.format_exc()

    def mongo_interface(self, instant, diary, module):
        try:
            instant["kable_excel_data"] = False
            instant["data_from_mongo"] = False
            instant[module]["data"] = {}
            instant[module]["redis_data"] = {}
            instant[module]["stored_data"] = {}
            result = []
            result = list( self.mongo_obj.getCompanyData({"collection_name": self.config[module+"_collection"],  "company_id": diary["company_id"] }))
            diary["crawl_sources"].extend(list(set(self.source_names).difference(set(map(lambda d: d["source_name"],result)))))
            if result:
                instant["data_from_mongo"] = True
                for records in result:
                    if self.relevancy_checked != int(records.get("relevancy_checked",0)): #very Important dont remove
                        diary["crawl_status_list"].append(True)
                    #source = records["source_name"]
                    diary["crawl_status_list"].append(self.retreiveCrawlStatus(records.get("crawled_timestamp", "0")))
                    
                    #diary["crawl_status_list"].append(retreiveCrawlStatus(records, source, module))
        except Exception:
            print traceback.format_exc()

    def crawler_interface(self, instant, diary):
        diary["skip_receiver_to_sender"] = True
        self.gm_client.submit_job("ict_kable", json.dumps(instant), background= True)
        self.gm_client.submit_job("ict_pivotal", json.dumps(instant), background= True)
        print ":::-----CALL TO CRAWLER------::::"

    def confirm_crawl_status(self,instant,diary):
        crawl = True
        try:
            crawl = json.loads(self.gm_client.submit_job('redis_handler', json.dumps(diary)).result)
        except Exception:
            print traceback.format_exc()
            crawl = True
        return crawl

    def set_crawl_status(self,instant,diary):
        diary["sub_write_operation"] = True
        try:
            self.gm_client.submit_job('redis_handler', json.dumps(diary),background = True)
            del diary["sub_write_operation"]
        except Exception:
            print traceback.format_exc()

    def accumulator_interface(self,instant,diary):
        instant["crawler_name"] = "receiver"
        diary["skip_receiver_to_sender"] = True
        self.gm_client.submit_job("ict_accumulator", json.dumps(instant), background= True)
        print ":::-----CALL TO ACCUMULATOR------::::"

    def sender_interface(self,instant,diary):
        instant["receiver_to_sender"] = True
        instant["skip_receiver_to_sender"] = diary.get("skip_receiver_to_sender",False)
        if "ict" in diary["receiver_to_sender_source"]:
            instant.update({
                    "redis_data": instant["ict"]["redis_data"],
                    "data": instant["ict"]["data"],
                    "stored_data": instant["ict"]["stored_data"]
                    })
            self.gm_client.submit_job("ict_sender", json.dumps(instant), background= True)
        print ":::-----CALL TO SENDER------::::"

    def ictReceiver(self, gjob, gdata):
        instant = json.loads(gdata.data)
        diary = {}
        module = "ict"
        unique_id = instant["socket_id"] + "_" + str(instant["timestamp"])
        instant["unique_id"] = unique_id
        company_id = ""
        self.receptionist(instant,diary)
        self.redis_interface(instant, diary, module)

        if any(diary["crawl_status_list"]):
            diary["crawl_status_list"] = []
            self.mongo_interface(instant, diary, module)
            
        if (instant[module]["redis_data"] or instant["data_from_mongo"]) and not (any(diary["crawl_status_list"]) or diary["crawl_sources"]) and not instant.get("feedback_flag", False):
            diary["receiver_to_sender_source"].append(module)
        else:
            diary["receiver_to_sender_source"] = []

        if (any(diary["crawl_status_list"]) or diary["crawl_sources"]) and not instant.get("feedback_flag", False):
            if self.confirm_crawl_status(instant, diary):
                self.crawler_interface(instant, diary)
                self.set_crawl_status(instant, diary)
            else:
                self.accumulator_interface(instant,diary)

        if diary["receiver_to_sender_source"]:
            self.sender_interface(instant,diary)

        return ""

if __name__ == '__main__':
    print "ICT Receiver"
    ICTReceiver().gm_worker.work()
