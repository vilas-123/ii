import json
import gearman
import time
import traceback
from common.mongo_get_store import MongoGetStore
from common.platform_redis import PlatfromCacheDb


class GeographicReceiver():
    def __init__(self):
        with open("./web/config.json") as filename: self.config = json.load(filename)
        self.mongo_obj = MongoGetStore()
        self.cache_obj = PlatfromCacheDb()
        self.source_names = ["kable", "excel", "ask", "craft"]
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task("tata_geographic", self.main )
        self.relevancy_checked = 1
        self.recrawl_threshold = 2592000
        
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
    
    
    def confirm_crawl(self,instant,diary):
        try:
            crawl = json.loads(self.gm_client.submit_job('redis_handler', json.dumps(diary)).result)
        except Exception:
            print traceback.format_exc()
            crawl = True
        return crawl
    
    def receptionist(self,instant,diary,module,source_names):        
        instant[module] = {"redis_data" : {},"stored_data" : {},"module_data" : {}}        
        instant["module_name"] =  module
        instant["sources"] = source_names
        instant["relevancy_checked"] = self.relevancy_checked
        diary["module_name"] =  module
        diary["crawl_status_list"] = []
        diary["crawl_sources"] =  []
        diary["redis_data_status_list"] = []
        diary["receiver_to_sender_source"] = []
        diary["operation"] = "redis_crawl_status"
        print "Request : ", diary["company_name"]
        # return instant,diary
            
    def redis_interface(self,instant,diary,module):
        try:
            instant["geographic_address_data"] = self.cache_obj.getTabData("geographic_address_details",diary["company_id"]).get('company_data',{})
            instant[module]["redis_data"]= self.cache_obj.getTabData(module, diary["company_id"])
            if instant[module]["redis_data"]:
                diary["crawl_status_list"].extend(instant[module]["redis_data"]["crawled_timestamp_dict"].values())
            else:diary["crawl_status_list"].append(True)            
        except Exception:
            print traceback.format_exc()
            
        # return instant,diary

    def mongo_interface(self,instant,diary,module,source_names):
        try:
            instant[module]["redis_data"] = {}
            instant[module]["stored_data"] = self.mongo_obj.getCompanyData({"collection_name": self.config[module+"_collection"],  "company_id": diary["company_id"] })
            diary["crawl_sources"].extend(list(set(source_names).difference(set(map(lambda d: d["source_name"],instant[module]["stored_data"])))))
            map(lambda d: self.sender_format(instant,diary,module,d) , instant[module]["stored_data"])
            instant[module]["stored_data"] = instant[module]["module_data"]
        except Exception:
            print traceback.format_exc()
            
        # return instant,diary
    
    def sender_format(self,instant,diary,module,record):
        source = record["source_name"]
        instant[module]["module_data"][source] = {'source_link': record.get('source_link',[]),'country_list':record.get('company_data',{}),'location_info':record.get('location_info',{})}                       
        instant[module]["module_data"][source]["crawled_timestamp"] = record["crawled_timestamp"]
        if self.relevancy_checked != int(record.get("relevancy_checked",0)): #very Important dont remove
            diary["crawl_status_list"].append(True)
        if source == "analyst" : diary["crawl_status_list"].append(False)
        else:
            diary["crawl_status_list"].append(self.retreiveCrawlStatus(record.get("crawled_timestamp","0")))

    def set_crawl_status(self,instant,diary):
        diary["sub_write_operation"] = True
        try:
            self.gm_client.submit_job('redis_handler', json.dumps(diary),background = True)
            del diary["sub_write_operation"]
        except Exception:
            print traceback.format_exc()
    
    def main(self, gjob, gdata):
        data_dict = json.loads(gdata.data)
        company_dict = data_dict.get("company_data",{})
        unique_id = str(data_dict.get("socket_id",'')) + "_" + str(data_dict.get("timestamp",0))
        data_dict["unique_id"] = unique_id
        data_dict[unique_id] = {}
        data_dict["stored_data"] = []
        crawl_status_list = []
        skip_call = False
        if company_dict:
            company_id = company_dict[0]["id"]
            company_name = company_dict[0]["company_name"]
        else: company_id,company_name = '',''
        
        try: 
            module = 'geographic'            
            diary = {"company_id": company_id ,"company_name": company_name}
            self.receptionist(data_dict,diary,module,self.source_names)
            self.redis_interface(data_dict,diary,module)
            if any(diary["crawl_status_list"]):
                diary["crawl_status_list"] = []
                self.mongo_interface(data_dict,diary,module,self.source_names)        
        except Exception as e:
            print "Exception in Geo receiver", e
        
        if (any(diary["crawl_status_list"]) or diary["crawl_sources"]) and not data_dict.get("feedback_flag", False):
            diary["skip_receiver_to_sender_call"] = True
            if self.confirm_crawl(data_dict,diary): 
                for each_worker in self.source_names:
                    self.gm_client.submit_job("tata_geographic_"+ each_worker, json.dumps(data_dict), background= True)                
                print ":::-----CALL TO CRAWLERS------::::"
                self.set_crawl_status(data_dict,diary)
            else :
                data_dict["crawler_name"] = "receiver"
                self.gm_client.submit_job("tata_geographic_accumulator", json.dumps(data_dict), background= True)
                print ":::-----CALL TO ACCUMULATOR------::::"
        
        if data_dict[module]["redis_data"] or data_dict[module]["stored_data"] :
            if data_dict[module]["redis_data"] : data_dict["crawler_name"] = "redis_data"
            else : data_dict["crawler_name"] = "stored_data"
            data_dict["receiver_to_sender_call"] = True
            data_dict["skip_receiver_to_sender_call"] = diary.get("skip_receiver_to_sender_call",False)
            data_dict["redis_data"] = data_dict[module]["redis_data"]
            data_dict["module_data"] = data_dict[module]["module_data"]
            data_dict["stored_data"] = data_dict[module]["stored_data"]
            data_dict[module] = {}
            # del data_dict[module]
            self.gm_client.submit_job("tata_geographic_sender", json.dumps(data_dict), background= True)
            print ":::-----CALL TO SENDER------::::"
        
        return json.dumps({})

if __name__ == '__main__':
    print "Waiting for request..."
    GeographicReceiver().gm_worker.work()
