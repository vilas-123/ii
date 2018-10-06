import json
import time
import traceback
from python3_gearman import GearmanClient,GearmanWorker

class SWOTSTRReceiver(object):
    def __init__(self):
        self.source_names = {
            "swot" : ["mbaskool","annual_report","kable"],
            "strategy" : ["annual_report"]
        }
        self.recrawl_threshold = 2592000
        self.gm_client = GearmanClient(["localhost:4730"])
        self.gm_worker = GearmanWorker(["localhost:4730"])
        self.gm_worker.register_task("swot_strategy",self.interface)
        self.relevancy_checked = 1
        print ("ready to receive ...")

    def log_traceback(self,ex,ex_traceback = None):
        alert = {
            "alert": " :: SWOT_STRATEGY RECEIVER ERROR :: ",
            "recipients" : ["vishwvir@lightinfosys.com"]
        }
        if ex_traceback is None:
            ex_traceback = ex.__traceback__
        alert["alert"] = alert["alert"] + "".join(traceback.format_exception(ex.__class__, ex, ex_traceback))
        self.gm_client.submit_job("alert_about_issues", json.dumps(alert), background= True)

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

    def receptionist(self, instant, diary):
        try:
            if "req_obj_kable" in instant: del instant["req_obj_kable"]
            if "req_obj_iv" in instant: del instant["req_obj_iv"]
            if "req_obj_discover" in instant: del instant["req_obj_discover"]
            if "req_obj_agent3" in instant: del instant["req_obj_agent3"]
            instant["unique_id"] = str(instant["socket_id"]) +"_"+ str(instant["timestamp"])
            instant["sources"] = self.source_names
            diary.update({
                "module_name" : "swot_strategy",
                "crawl_status_list" : [],
                "receiver_to_sender_source":[],
                "no_record_sources" : {},
                "sources" : self.source_names,
                "company_data" : instant["company_data"],
                "response_to" : [instant],
                "relevancy_checked" : self.relevancy_checked,
                "timestamp": instant["timestamp"]
            })
            diary["company_id"] = instant["company_data"][0]["id"]
            diary["company_name"] = instant["company_data"][0]["company_name"]
            diary["unique_id"] = str(instant["socket_id"]) +"_"+ str(instant["timestamp"])
            print ("Request : ", diary["company_name"])
        except Exception as e:
            self.log_traceback(e)
            print (e)

    def confirm_crawl_status(self,diary):
        crawl = True
        try:
            diary_ = {
                "module_name" : "swot_strategy",
                "operation" : "redis_crawl_status",
                "company_id" : diary["company_id"],
                "company_name" : diary["company_name"],
                "sub_write_operation" : False
            }
            crawl = json.loads(self.gm_client.submit_job('redis_handler', json.dumps(diary_),background = False).result)
        except Exception as e:
            self.log_traceback(e)
            crawl = True
            print (e)
        return crawl

    def set_crawl_status(self,diary):
        try:
            diary_ = {
                "module_name" : "swot_strategy",
                "operation" : "redis_crawl_status",
                "company_id" : diary["company_id"],
                "company_name" : diary["company_name"],
                "sub_write_operation" : True
            }
            self.gm_client.submit_job('redis_handler', json.dumps(diary_),background = True)
        except Exception as e:
            self.log_traceback(e)
            print (e)

    def redis_interface(self,diary,module):
        redis_key = diary["company_id"] + "_" + module
        crawl_status_list = True
        try:
            diary[module] = {
                "redis_data" : json.loads(self.gm_client.submit_job('redis_reader',
                    json.dumps({"operation":"getTabData","redis_key":redis_key}),
                    background = False).result),
                "mongo_status" : False,
            }
            if diary[module]["redis_data"]:
                crawl_status_list = all(list(map(lambda v : self.retreiveCrawlStatus(v), diary[module]["redis_data"]["crawled_timestamp_dict"].values())))
            diary["crawl_status_list"].append(crawl_status_list)
        except Exception as e:
            self.log_traceback(e)
            print (e)

    def mongo_interface(self,diary,module):
        try:
            crawl_status_list = True
            diary["crawl_status_list"] = []
            diary[module]["redis_data"] = {}
            mongo_status = json.loads(self.gm_client.submit_job('mongo_reader', json.dumps({
                "operation":"getSSCrawledTimestamp",
                "collection_name" : module + "_collection",                       #Important
                "company_id": diary["company_id"]}),background = False).result)
            diary[module]["stored_sources"] = list(mongo_status.get("crawled_timestamp_dict",{}).keys())
            if mongo_status:
                diary[module]["crawled_timestamp_dict"] = mongo_status.get("crawled_timestamp_dict",{})
                if self.relevancy_checked != int(mongo_status["relevancy_checked"]): #very Important dont remove
                    diary["crawl_status_list"].append(True)
                    print ("RELEVENCY CHECK FAILED")
                crawl_status_list = all(list(map(lambda v : self.retreiveCrawlStatus(v), mongo_status.get("crawled_timestamp_dict",{}).values())))
                diary[module]["mongo_status"] = True
            diary["crawl_status_list"].append(crawl_status_list)
            diary["no_record_sources"][module] = list(set(self.source_names[module]).difference(set(diary[module]["stored_sources"])))
        except Exception as e:
            self.log_traceback(e)
            print (e)


    def crawler_interface(self,diary):
        for crawler in set(sum(self.source_names.values(),[])):
            self.gm_client.submit_job("ss_"+crawler+"_crawler", json.dumps(diary), background= True)
        print (":::-----CALL TO CRAWLER------::::")

    def accumulator_interface(self,diary):
        self.gm_client.submit_job("ss_accumulator", json.dumps(diary), background= True)
        print (":::-----CALL TO ACCUMULATOR------::::")

    def sender_interface(self,instant,diary):
        diary["receiver_to_sender"] = True
        if diary.get("crawl_accumulator_call",False):
            diary["skip_receiver_to_sender"] = True
            del diary["crawl_accumulator_call"]
        if instant.get("feedback_flag", False):
            diary["feedback"] = True
        for s in self.source_names:
            if s in diary["receiver_to_sender_source"]:
                self.gm_client.submit_job(s+"_sender", json.dumps(diary), background= True)
                print (":::-----CALL TO SENDER------::::",s)

    def interface(self,_,g_d):
        print ("call received ...")
        instant = json.loads(g_d.data)
        diary = {}
        self.receptionist(instant,diary)
        for module in list(self.source_names.keys()):
            self.redis_interface(diary,module)
        print ("REDIS STATUS :",diary["crawl_status_list"])
        if any(diary["crawl_status_list"]):
            diary["crawl_status_list"] = []
            for module in list(self.source_names.keys()):
                self.mongo_interface(diary,module)
        for module in list(self.source_names.keys()):
            if (diary[module]["redis_data"] or diary[module]["mongo_status"]):
                diary["receiver_to_sender_source"].append(module)
        print ("DATA FOR :",diary["receiver_to_sender_source"])
        if (any(diary["crawl_status_list"]) or sum(list(diary["no_record_sources"].values()),[])) and not instant.get("feedback_flag", False):
            diary["crawl_accumulator_call"] = True
            if self.confirm_crawl_status(diary):
                self.crawler_interface(diary)
                self.set_crawl_status(diary)
            else:
                self.accumulator_interface(diary)
        if diary["receiver_to_sender_source"]:
            self.sender_interface(instant,diary)

        return ""

if __name__ == '__main__':
    SWOTSTRReceiver().gm_worker.work()
