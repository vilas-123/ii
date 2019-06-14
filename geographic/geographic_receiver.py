import json
import gearman
import time
import traceback
from geographic.common import getCountryDetails
from socketIO_client import SocketIO
socketIO = SocketIO('localhost', 9054, transports=['websocket'])


class GeographicReceiver():
    def __init__(self):
        with open("./web/config.json") as filename: self.config = json.load(filename)
        self.source_names = ["kable", "excel", "ask", "craft"]
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task("tata_geographic", self.geo_interface )
        self.gm_worker.register_task("tata_geographic_address", self.address_interface )
        self.relevancy_checked = 1
        self.recrawl_threshold = 2592000
        print "Waiting for request..."

    def log_traceback(self,ex):
        alert = {
            "alert": " :: GEOGRAPHIC RECEIVER ERROR :: ",
            "recipients" : ["vishwvir@lightinfosys.com"]
        }
        alert["alert"] = alert["alert"] + str(ex)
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
            self.log_traceback(traceback.format_exc())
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
                "module_name" : 'geographic',
                "mongo_status" : False,
                "crawl_status_list" : [],
                "receiver_to_sender_source":[],
                "no_record_sources" : [],
                "sources" : self.source_names,
                "company_data" : instant["company_data"],
                "response_to" : [instant],
                "relevancy_checked" : self.relevancy_checked,
                "timestamp": instant["timestamp"]
            })
            diary["company_id"] = instant["company_data"][0]["id"]
            diary["company_name"] = instant["company_data"][0]["company_name"]
            diary["unique_id"] = str(instant["socket_id"]) +"_"+ str(instant["timestamp"])
            diary["user_id"] = instant.get("user_id",'')
            diary["email_id"] = instant.get("email_id",'')
            diary["coverage_unique_id"] = instant.get("coverage_unique_id",'')
            diary["company_coverage"] = instant.get('company_coverage','')
            diary["channel"] = instant.get('channel','')
            print ("Request : ", diary["company_name"])
        except Exception as e:
            self.log_traceback(traceback.format_exc())

    def confirm_crawl(self,diary):
        crawl = True
        try:
            diary_ = {
                "module_name" : diary["module_name"],
                "operation" : "redis_crawl_status",
                "company_id" : diary["company_id"],
                "company_name" : diary["company_name"],
                "sub_write_operation" : False
            }
            crawl = json.loads(self.gm_client.submit_job('redis_handler', json.dumps(diary_),background = False).result)
        except Exception as e:
            self.log_traceback(traceback.format_exc())
            crawl = True
        return crawl

    def set_crawl_status(self,diary):
        try:
            diary_ = {
                "module_name" : diary["module_name"],
                "operation" : "redis_crawl_status",
                "company_id" : diary["company_id"],
                "company_name" : diary["company_name"],
                "sub_write_operation" : True
            }
            self.gm_client.submit_job('redis_handler', json.dumps(diary_),background = True)
        except Exception as e:
            self.log_traceback(traceback.format_exc())

    def redis_interface(self,diary):
        redis_key = diary["company_id"] + "_" + diary["module_name"]
        crawl_status_list = True
        try:
            diary["redis_data"] = json.loads(self.gm_client.submit_job('redis_reader',
                    json.dumps({"operation":"getTabData","redis_key":redis_key}),
                    background = False).result)
            if diary["redis_data"]:
                crawl_status_list = all(list(map(lambda v : self.retreiveCrawlStatus(v), diary["redis_data"]["crawled_timestamp_dict"].values())))
            diary["crawl_status_list"].append(crawl_status_list)
        except Exception as e:
            self.log_traceback(traceback.format_exc())

    def mongo_interface(self, diary):
        sources = []
        relevancy_checked = []
        diary["redis_data"] = {}
        crawled_timestamp_dict = {}
        crawl_status_list = True
        try:
            mongo_status = json.loads(self.gm_client.submit_job('mongo_reader', json.dumps({
                "operation":"getCrawledTimestamp",
                "collection_name" : "tata_geographic_collection",                       #Important
                "company_id": diary["company_id"]}),background = False).result)
            if mongo_status:
                map(lambda d: (sources.append(d["source_name"]),
                               relevancy_checked.append( False if d.get("relevancy_checked",0) == self.relevancy_checked else True),
                               crawled_timestamp_dict.update({d["source_name"]:d["crawled_timestamp"]}))
                ,mongo_status)
                if any(relevancy_checked): #very Important dont remove
                    diary["crawl_status_list"].append(True)
                    print ("RELEVENCY CHECK FAILED")
                crawl_status_list = all(list(map(lambda v : self.retreiveCrawlStatus(v), crawled_timestamp_dict.values())))
                diary["mongo_status"] = True
        except Exception as e:
            self.log_traceback(traceback.format_exc())
        diary["crawl_status_list"].append(crawl_status_list)
        diary["no_record_sources"] = list(set(self.source_names).difference(set(sources)))

    def crawler_interface(self,diary):
        for each_worker in self.source_names:
            self.gm_client.submit_job("tata_geographic_"+ each_worker, json.dumps(diary), background= True)
        print ":::-----CALL TO CRAWLERS------::::"

    def accumulator_interface(self,diary):
        diary["crawler_name"] = "receiver"
        self.gm_client.submit_job("tata_geographic_accumulator", json.dumps(diary), background= True)
        print ":::-----RECEIVER TO ACCUMULATOR------::::"

    def sender_interface(self,diary):
        diary["receiver_to_sender_call"] = True
        diary["skip_receiver_to_sender_call"] = diary.get("skip_receiver_to_sender_call",False)
        self.gm_client.submit_job("tata_geographic_sender", json.dumps(diary), background= True)
        print ":::-----CALL TO SENDER------::::"

    def geo_interface(self, gjob, gdata):
        data_dict = json.loads(gdata.data)

        try:
            diary = {}
            self.receptionist(data_dict, diary)
            self.redis_interface(diary)
            if any(diary["crawl_status_list"]):
                diary["crawl_status_list"] = []
                self.mongo_interface(diary)
        except Exception as e:
            print "Exception in Geo receiver", e

        if (any(diary["crawl_status_list"]) or diary["no_record_sources"]) and not data_dict.get("feedback_flag", False):
            diary["skip_receiver_to_sender_call"] = True
            if self.confirm_crawl(diary):
                self.crawler_interface(diary)
                self.set_crawl_status(diary)
            self.accumulator_interface(diary)

        if diary["redis_data"] or diary["mongo_status"]:
            self.sender_interface(diary)

        return json.dumps({})

    def address_interface(self, gjob, gdata):
        data_dict = json.loads(gdata.data)
        country_code = data_dict.get("country_code", "")
        company_id = data_dict.get("company_id", "")
        sId = data_dict.get("socket_id", "")
        response = {}
        if country_code and company_id:
            try:
                redis_key = company_id + "_" + "geographic"
                country_name = getCountryDetails(country_code).get('country')
                print ":::-----CALL FOR------::::",company_id,':::: country ::::',country_name
                address_details = json.loads(self.gm_client.submit_job('redis_reader',
                    json.dumps({"operation":"getTabData","redis_key":redis_key}),
                    background = False).result)
                address_details = address_details.get('geo_address_data',{}).get(country_code,{})
                for Key, Value in address_details.iteritems():
                    response[Key.title()] = "<br>".join(Value)
            except Exception:
                print traceback.format_exc()
        elif not company_id:
            print "Invalid Company...\n"
        else :
            print "Invalid country_code...\n"
        if response:
            data_for_ui = {"sId":data_dict.get("sId", ""), "address_details":response}
        else:
            data_for_ui = {}
        socketIO.emit('get_address_details', json.dumps(data_for_ui))
        print ":::-----Data Sent------::::"
        return json.dumps({})

if __name__ == '__main__':
    GeographicReceiver().gm_worker.work()
