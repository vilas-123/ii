import json
import gearman
import traceback
from common.mongo_get_store import MongoGetStore
from common.crawl_status_provider import retreiveCrawlStatus
from common.platform_redis import PlatfromCacheDb

class OverviewReceiver():
    def __init__(self):

        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        self.mongo_obj = MongoGetStore()
        self.cache_obj = PlatfromCacheDb()
        self.relevancy_checked = 1
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task("tata_overview", self.overviewReceiver )
        self.source_names = ["kable", "iv", "wikipedia", "bloomberg", "ask_search","pivotal", "zaubacorp", "reuters","economics_times","sfdc"]
        print "LOADED"

    def receptionist(self,instant,diary):
        try:
            if "req_obj_kable" in instant: del instant["req_obj_kable"]
            if "req_obj_iv" in instant: del instant["req_obj_iv"]
            if "req_obj_discover" in instant: del instant["req_obj_discover"]
            if "req_obj_agent3" in instant: del instant["req_obj_agent3"]
            instant["sources"] = self.source_names
            instant["relevancy_checked"] = self.relevancy_checked
            diary.update({
                "module_name" : "overview",
                "crawl_status_list" : [],
                "crawl_sources" : [],
                "redis_data_status_list":[],
                'operation': 'redis_crawl_status',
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
            instant[module]["data"] = {}
            instant[module]["redis_data"] = {}
            instant[module]["stored_data"] = self.mongo_obj.getCompanyData({"collection_name": self.config[module+"_collection"],  "company_id": diary["company_id"] })
            diary["crawl_sources"].extend(list(set(self.source_names).difference(set(map(lambda d: d["source_name"],instant[module]["stored_data"])))))
            map(lambda d: self.sender_format(instant,diary,module,d) , instant[module]["stored_data"])

        except Exception:
            print traceback.format_exc()

    def sender_format(self,instant,diary,module,record):
        source = record["source_name"]
        instant[module]["data"][source] = record["company_data"]
        instant[module]["data"][source]["crawled_timestamp"] = record["crawled_timestamp"]
        diary["crawl_status_list"].append(retreiveCrawlStatus(record, source, module))
        if self.relevancy_checked != int(record.get("relevancy_checked",0)): #very Important dont remove
            diary["crawl_status_list"].append(True)
            print ("RELEVENCY CHECK FAILED")

    def crawler_interface(self, instant, diary):
        diary["skip_receiver_to_sender"] = True
        self.gm_client.submit_job("tata_overview_kable", json.dumps(instant), background= True)
        self.gm_client.submit_job("tata_overview_iv", json.dumps(instant), background= True)
        self.gm_client.submit_job("tata_overview_wikipedia", json.dumps(instant), background= True)
        self.gm_client.submit_job("tata_overview_bloomberg", json.dumps(instant), background= True)
        self.gm_client.submit_job("tata_overview_ask_search", json.dumps(instant), background= True)
        self.gm_client.submit_job("tata_overview_pivotal", json.dumps(instant), background= True)
        self.gm_client.submit_job("tata_overview_zaubacorp", json.dumps(instant), background= True)
        self.gm_client.submit_job("tata_overview_reuters", json.dumps(instant), background= True)
        self.gm_client.submit_job("tata_overview_economic_times", json.dumps(instant), background= True)
        self.gm_client.submit_job("tata_sfdc", json.dumps(instant), background= True)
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
        self.gm_client.submit_job("tata_overview_accumulator", json.dumps(instant), background= True)
        print ":::-----CALL TO ACCUMULATOR------::::"

    def sender_interface(self,instant,diary):
        instant["receiver_to_sender"] = True
        instant["skip_receiver_to_sender"] = diary.get("skip_receiver_to_sender",False)
        if "overview" in diary["receiver_to_sender_source"]:
            instant.update({
                    "redis_data": instant["overview"]["redis_data"],
                    "data": instant["overview"]["data"],
                    "stored_data": instant["overview"]["stored_data"]
                    })
            self.gm_client.submit_job("tata_overview_sender", json.dumps(instant), background = True)
        print ":::-----CALL TO SENDER------::::"

    def overviewReceiver(self, gjob, gdata):
        print "job received ...."
        instant = json.loads(gdata.data)
        diary = {}
        module = "overview"
        if "unique_id" not in instant:    
            unique_id = instant["socket_id"] + "_" + str(instant["timestamp"])
            instant["unique_id"] = unique_id
        self.receptionist(instant,diary)
        self.redis_interface(instant, diary, module)

        if any(diary["crawl_status_list"]):
            diary["crawl_status_list"] = []
            self.mongo_interface(instant, diary, module)

        if (instant[module]["redis_data"] or instant[module]["stored_data"]):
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
    OverviewReceiver().gm_worker.work()
