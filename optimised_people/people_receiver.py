import json
import gearman
import traceback
from common.mongo_get_store import MongoGetStore
from common.platform_redis import PlatfromCacheDb
from common.crawl_status_provider import retreiveCrawlStatus


class KeyPeople(object):
    def __init__(self):
        self.cache_obj = PlatfromCacheDb()
        # with open("./web/config.json") as filename:  json.load(filename)
        self.mongo_obj = MongoGetStore()
        self.gm_client = gearman.GearmanClient([ str(self.mongo_obj.config["gearmanip"]) + ":" + str(self.mongo_obj.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.mongo_obj.config["gearmanip"]) + ":" + str(self.mongo_obj.config["gearmanport"]) ])
        self.gm_worker.register_task("tata_people",self.people_inteface)
        self.sources = ["discover",
                        "kable",
                        "insideview",
                        "agent3",
                        "zaubacorp",
                        "bloomberg",
                        "economics_times",
                        "official_website"]
        print "ready to receive ..."
        
    def receptionist(self,instant,diary):
        try:
            if "req_obj_kable" in instant: del instant["req_obj_kable"]
            if "req_obj_iv" in instant: del instant["req_obj_iv"]
            if "req_obj_discover" in instant: del instant["req_obj_discover"]
            if "req_obj_agent3" in instant: del instant["req_obj_agent3"]
            instant["unique_id"] = str(instant["socket_id"]) +"_"+ str(instant["timestamp"])
            instant["sources"] = self.sources
            diary.update({
                "module_name" : "people",
                "crawl_status_list" : [],
                "no_record_sources" : [],
                "sources" : self.sources,
                "response_to" : [instant]
            })
            diary["company_id"] = instant["company_data"][0]["id"]
            diary["company_name"] = instant["company_data"][0]["company_name"]
            diary["stripped_url"] = instant["company_data"][0]["stripped_url"]
            diary["company_url"] = instant["company_data"][0]["company_url"]
            diary["stripped_country"] = instant["company_data"][0]["stripped_country"]
            diary["ticker"] = instant["company_data"][0]["ticker"]
            diary["pid"] = instant["company_data"][0].get("pid","")
            diary["site_link"] = instant["company_data"][0]["site_link"]
            diary["stripped_name"] = instant["company_data"][0]["stripped_name"]
            diary["unique_id"] = str(instant["socket_id"]) +"_"+ str(instant["timestamp"])
            print "Request : ", diary["company_name"]
        except Exception:
            print traceback.format_exc()
    
    def jsonCorrector(self, company_data):
        output = company_data
        try:
            if isinstance(company_data, list):
                return company_data
            else:
                output = self.jsonCorrector(company_data["company_data"])
        except Exception:
            print traceback.format_exc()
        return output
            
    def confirm_crawl_status(self,diary):
        crawl = True
        try:
            diary_ = {
                "module_name" : "people",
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
                "module_name" : "people",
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
            diary["people"] = {}
            diary["people"] = {
                "redis_data" : self.cache_obj.getTabData("people", diary["company_id"]),
                "stored_data" : {},
                "module_data" : {}
            }
            if diary["people"]["redis_data"]:
                diary["crawl_status_list"].extend(diary["people"]["redis_data"]["crawled_timestamp_dict"].values())
            else:diary["crawl_status_list"].append(True)
        except Exception:
            print traceback.format_exc()
            
    def mongo_interface(self,diary):
        try:
            diary["crawl_status_list"] = []
            diary["people"]["redis_data"] = {}
            diary["people"]["stored_data"] = self.mongo_obj.getAllPeopleData({
                "collection_name" : self.mongo_obj.config["people_collection"],
                "company_id" : diary["company_id"],
                })
            diary["stored_sources"] = map(lambda d: d["source_name"],diary["people"]["stored_data"])
            diary["no_record_sources"].extend(list(set(self.sources).difference(set(diary["stored_sources"]))))
            map(lambda d: self.sender_format(diary,d) , diary["people"]["stored_data"])
        except Exception:
            print traceback.format_exc()
            
    def sender_format(self,diary,record):
        source = record["source_name"]
        if not isinstance(record["company_data"], list):
            record["company_data"] = self.jsonCorrector(record["company_data"])
            record["company_name"] = diary["company_name"]
            record["company_id"] = diary["company_id"]
            self.mongo_obj.storeCompanyDataWithSource(record)
        diary["people"]["module_data"].setdefault(source,{}).update({
            "company_data" : record["company_data"],
            "source_link" : record["source_link"],
            "crawled_timestamp" : record["crawled_timestamp"]
        })
        if source in self.sources :
            diary["crawl_status_list"].append(retreiveCrawlStatus(record, source, "people"))
    
    def crawler_interface(self,diary):
        map(lambda crawler : self.gm_client.submit_job("tata_people_"+crawler, json.dumps(diary), background= True),self.sources)
        print ":::-----CALL TO CRAWLER------::::"
    
    def accumulator_interface(self,diary):
        self.gm_client.submit_job("tata_people_accumulator", json.dumps(diary), background= True)
        print ":::-----CALL TO ACCUMULATOR------::::"
    
    def sender_interface(self,diary):
        self.gm_client.submit_job("people_sender", json.dumps(diary), background= True)
        print ":::-----CALL TO SENDER------::::"
    
    def people_inteface(self, _,gd):
        print "in people_inteface worker"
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
        if (diary["people"]["redis_data"] or diary["people"]["stored_data"]):
            if diary.get("crawl_accumulator_call",False): diary["skip_receiver_to_sender"] = True
            else:diary["skip_receiver_to_sender"] = False
            diary["receiver_to_sender"] = True
            if "crawl_accumulator_call" in diary: del diary["crawl_accumulator_call"]
            self.sender_interface(diary)
        del instant
        return ""


if __name__ == '__main__':
    try:
        KeyPeople().gm_worker.work()
    except Exception:
        print traceback.format_exc()
