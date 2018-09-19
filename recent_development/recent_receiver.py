import json
import traceback

import gearman

from common.crawl_status_provider import retreiveCrawlStatus
from common.mongo_get_store import MongoGetStore
from common.platform_redis import PlatfromCacheDb


class RecentDevelopmentReceiver():
    def __init__(self):
        self.mongo_obj = MongoGetStore()
        self.cache_obj = PlatfromCacheDb()
        self.gm_client = gearman.GearmanClient([ str(self.mongo_obj.config["gearmanip"]) + ":" + str(self.mongo_obj.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.mongo_obj.config["gearmanip"]) + ":" + str(self.mongo_obj.config["gearmanport"]) ])
        self.source_names = ["bloomberg",
                        "kable",
                        "prnews",
                        "agent3",
                        "press_release",
                        "capacity_media",
                        "telecoms",
                        "telecompaper",
                        "nojitter",
                        "money_control",
                        "hindu_news"]
        self.gm_worker.register_task("tata_recent_development", self.recent_development_inteface)
        print "ready to receive ..."

    def receptionist(self, instant, diary):
        try:
            if "req_obj_kable" in instant: del instant["req_obj_kable"]
            if "req_obj_iv" in instant: del instant["req_obj_iv"]
            if "req_obj_discover" in instant: del instant["req_obj_discover"]
            if "req_obj_agent3" in instant: del instant["req_obj_agent3"]
            instant["unique_id"] = str(instant["socket_id"]) +"_"+ str(instant["timestamp"])
            instant["sources"] = self.source_names
            diary.update({
                "module_name" : "recent_development",
                "crawl_status_list" : [],
                "no_record_sources" : [],
                "sources" : self.source_names,
                "response_to" : [instant]
            })
            diary["company_id"] = instant["company_data"][0]["id"]
            diary["company_name"] = instant["company_data"][0]["company_name"]
            diary["company_data"] = instant["company_data"]
            diary["unique_id"] = str(instant["socket_id"]) +"_"+ str(instant["timestamp"])
            print "Request : ", diary["company_name"]
        except Exception:
            print traceback.format_exc()

    def confirm_crawl_status(self,diary):
        crawl = True
        try:
            diary_ = {
                "module_name" : "recent_development",
                "operation" : "redis_crawl_status",
                "company_id" : diary["company_id"],
                "company_name" : diary["company_name"],
                "sub_write_operation" : False
            }
            crawl = json.loads(self.gm_client.submit_job('redis_handler', json.dumps(diary_)).result)
            del diary_
        except Exception:
            print traceback.format_exc()
            crawl = True
        return crawl
    
    def set_crawl_status(self,diary):
        try:
            diary_ = {
                "module_name" : "recent_development",
                "operation" : "redis_crawl_status",
                "company_id" : diary["company_id"],
                "company_name" : diary["company_name"],
                "sub_write_operation" : True
            }
            self.gm_client.submit_job('redis_handler', json.dumps(diary_),background = True)
            del diary_
        except Exception:
            print traceback.format_exc()

    
    def redis_interface(self,diary):
        try:
            diary["recent_development"] = {
                "redis_data" : self.cache_obj.getTabData("recent_development", diary["company_id"]),
                "stored_data" : {},
                "module_data" : {},
                "crawled_timestamp_dict" : {}
            }
            if diary["recent_development"]["redis_data"]:
                diary["crawl_status_list"].extend(diary["recent_development"]["redis_data"]["crawled_timestamp_dict"].values())
            else:diary["crawl_status_list"].append(True)
        except Exception:
            print traceback.format_exc()

    def mongo_interface(self,diary):
        try:
            diary["crawl_status_list"] = []
            diary["recent_development"]["redis_data"] = {}
            diary["recent_development"]["stored_data"] = self.mongo_obj.getCompanyData({"collection_name": self.mongo_obj.config["recent_development_collection"], "company_id": diary["company_id"] })
            if diary["recent_development"]["stored_data"]:
                diary["recent_development"]["stored_data"] = diary["recent_development"]["stored_data"][0]
            else: diary["recent_development"]["stored_data"] = {}
            diary["stored_sources"] = diary["recent_development"]["stored_data"].get("crawled_timestamp_dict",{}).keys()
            diary["no_record_sources"].extend(list(set(self.source_names).difference(set(diary["stored_sources"]))))
            self.sender_format(diary,diary["recent_development"]["stored_data"])
        except Exception:
            print traceback.format_exc()

    def sender_format(self,diary,record):
        tmp_crawl_status = []
        if record:
            diary["recent_development"]["module_data"]["data"] = record["company_data"].get("data",[])
            diary["recent_development"]["module_data"]["intent_data"] = record["company_data"].get("intent_data",{})
            diary["recent_development"]["crawled_timestamp_dict"] = dict(map(lambda (k,v):(k,int(v)),record.get("crawled_timestamp_dict",{}).items()))
            for source in self.source_names:
                tmp_crawl_status.append(retreiveCrawlStatus({"crawled_timestamp": record.get("crawled_timestamp_dict",{}).get(source, 0)}, source, "recent_development"))
        else:tmp_crawl_status.append(True)
        diary["crawl_status_list"].append(all(tmp_crawl_status))
        

    def crawler_interface(self,diary):
        map(lambda crawler : self.gm_client.submit_job("tata_recent_development_"+crawler, json.dumps(diary), background= True),self.source_names)
        print ":::-----CALL TO CRAWLER------::::"
    
    def accumulator_interface(self,diary):
        self.gm_client.submit_job("tata_recent_development_accumulator", json.dumps(diary), background= True)
        print ":::-----CALL TO ACCUMULATOR------::::"
    
    def sender_interface(self,diary):
        self.gm_client.submit_job("tata_recent_sender", json.dumps(diary), background= True)
        print ":::-----CALL TO SENDER------::::"
    
    def recent_development_inteface(self, _,gd):
        print "in recent_development_interface worker"
        instant = json.loads(gd.data)
        diary = {}
        self.receptionist(instant,diary)
        self.redis_interface(diary)
        if any(diary["crawl_status_list"]): self.mongo_interface(diary)
        if (any(diary["crawl_status_list"]) or diary["no_record_sources"]) and not instant.get("feedback_flag", False):
            diary["crawl_accumulator_call"] = True
            if self.confirm_crawl_status(diary):
                self.crawler_interface(diary)
                self.set_crawl_status(diary)
            else:
                self.accumulator_interface(diary)
        if (diary["recent_development"]["redis_data"] or diary["recent_development"]["stored_data"]):
            if diary.get("crawl_accumulator_call",False): diary["skip_receiver_to_sender"] = True
            else:diary["skip_receiver_to_sender"] = False
            diary["receiver_to_sender"] = True
            if "crawl_accumulator_call" in diary: del diary["crawl_accumulator_call"]
            self.sender_interface(diary)
        del instant
        return ""

if __name__ == '__main__':
    RecentDevelopmentReceiver().gm_worker.work()
