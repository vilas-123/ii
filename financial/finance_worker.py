import json, os, time
import gearman,pickle
import traceback
from socketIO_client import SocketIO
from copy import deepcopy
from common.mongo_get_store import MongoGetStore
from common.get_proxy import GetProxyClass
from common.platform_redis import PlatfromCacheDb
import threading
from common.crawl_status_provider import retreiveCrawlStatus

socketIO = SocketIO('localhost', 8054, transports=['websocket'])

class SocketConnection(object):
    def connect(self):
        socketIO.emit('authenticate', {'token': 'bot'})

    def disconnect(self):
        socketIO.disconnect()


class PriorityCallandCheck(object):
    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        # company_json = {}
        self.mongo_obj = MongoGetStore()
        self.cache_obj = PlatfromCacheDb()
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["finance"]), self.run )
        self.source_names = ["yahoo","kable", "craft"]


    def parallelCrawling(self, company_dict, req_obj_iv_pkl, req_obj_kable_pkl, mongo_company_name, time_stamp, ppt_found_flag, channel, socket_id, company_id, mongo_data, original_company_name, data_dict,mongo_flag, duns_id):
        print "in parallelCrawling"
        company_json = {}
        company_json['ticker'] = ""
        company_json['company_name'] = ""
        company_json['pid'] = ""
        if "ticker" in company_dict[0] and company_dict[0]["ticker"]:
            company_json['ticker'] = company_dict[0]["ticker"].split(",")
        if "company_name" in company_dict[0] and company_dict[0]["company_name"]:
            company_json["company_name"] = company_dict[0]["company_name"]
        if "pid" in company_dict[0] and company_dict[0]["pid"]:
            company_json["pid"] = company_dict[0]["pid"]
        if "iv" in company_dict[0]["site_link"] and company_dict[0]["site_link"]["iv"]:
            company_json['inside_view_url'] = company_dict[0]["site_link"]["iv"]
        else:
            company_json['inside_view_url'] = ""
        if "kable" in company_dict[0]["site_link"] and company_dict[0]["site_link"]["kable"]:
            company_json['kable_url'] = company_dict[0]["site_link"]["kable"]
        else:
            company_json['kable_url'] = ""

        # sendData = {"company_json" : company_json, "mongo_company_name" : mongo_company_name, "req_obj_kable_pkl" :req_obj_kable_pkl, "timestamp" : time_stamp, "ppt_found_flag": ppt_found_flag, "channel": channel, "socket_id":socket_id, "company_id": company_id , "mongo_data" : mongo_data, "original_company_name" : original_company_name}
        data_dict['duns'] = duns_id
        data_dict["company_json"] = company_json
        data_dict["mongo_company_name" ] =  mongo_company_name
        data_dict["req_obj_kable_pkl" ] = pickle.dumps(req_obj_kable_pkl)
        data_dict["timestamp" ] =  time_stamp
        data_dict["ppt_found_flag"] =  ppt_found_flag
        data_dict["channel"] =  channel
        data_dict["socket_id"] = socket_id
        data_dict["company_id"] =  company_id
        data_dict["mongo_data" ] =  mongo_data
        data_dict["original_company_name" ] =  original_company_name
        data_dict["recrawling" ] =  False
        data_dict["crawl_sources"] = data_dict.get("crawl_sources",[])
        time1 = 0
        skip_sender_call = False
        # for doc in mongo_data:
        #     if doc["crawled_timestamp"] > time:
        #         time1 = doc["crawled_timestamp"]
        # print "time--------",float(time.time()) - float(time1)
        # if time1 and float(time.time()) - float(time1) > 5260000.0:
        #     data_dict["recrawling" ] =  True
        if data_dict["crawl_sources"]: data_dict["recrawling" ] =  True
        if (data_dict["recrawling"] or not mongo_data) and not data_dict.get("feedback_flag", False):
            data_to_send = deepcopy(data_dict)
            skip_sender_call = True
            # data_to_send["mongo_data"] = []
            print "step 2"
            self.gm_client.submit_job(str(self.worker_names["yahooCrawl"]), json.dumps(data_dict), background= True)
            print "step 3"
            self.gm_client.submit_job(str(self.worker_names["kableCrawl"]), json.dumps(data_dict), background= True)
            print "step 4"
            self.gm_client.submit_job(str(self.worker_names["pivotalCrawl"]), json.dumps(data_dict), background= True)
            print "step 5"
            self.gm_client.submit_job(str(self.worker_names["craftCrawl"]), json.dumps(data_dict), background= True)
        if mongo_flag :
            data_dict["recrawling"] = False
            data_dict["skip_sender_call"] = skip_sender_call
            print "Data Found In DataBase"
            self.gm_client.submit_job(str(self.worker_names["finance_sender"]), json.dumps(data_dict), background= True)


    def run(self, gearman_job, gearman_data):
        print "in run"

        try:
            mongo_data = []
            data_dict =  json.loads(gearman_data.data)
            time_stamp = data_dict['timestamp']
            req_obj_iv_pkl = data_dict["req_obj_iv"]
            req_obj_kable_pkl = pickle.loads(data_dict["req_obj_kable"])
            company_dict = data_dict["company_data"]
            ppt_found_flag = data_dict.get("ppt_found", False)
            channel = data_dict["channel"]
            socket_id = data_dict["socket_id"]
            # company_id = company_dict["company_id"]
            company_id = company_dict[0]["id"]
            duns_id = company_dict[0].get("duns", "")
            mongo_company_name = ""
            original_company_name = company_dict[0]["company_name"]
            mongo_flag = False
            redis_dict = {}

            if len(company_dict) >= 0:
                if "stripped_name" in company_dict[0]: mongo_company_name = company_dict[0]["stripped_name"]
            # company_dict = [
            # 				{
            # 					"city": "minato-ku",
            # 					"stripped_country": "JP",
            # 					"company_url": "oracle.com/jp",
            # 					"country": "japan",
            # 					"pid": "1624",
            # 					"site_link": {
            # 						"kable": "oracle_corporation_japan",
            # 						"iv": "https://my.insideview.com/iv/companyinfo.do?methodToCall=overview&id=814073&searchString=oracle&searchIndex=13&pageIndex=0"
            # 					},
            # 					"stripped_name": "oracle corporation",
            # 					"company_name": "oracle corporation japan",
            # 					"address": "2-5-8 kita-aoyama,minato-ku,tokyo,japan",
            # 					"result_page": 1,
            # 					"search_term": "oracle",
            # 					"ticker": "4716, 4716.tyo, 4716:tyo, tyo.4716, tyo:4716",
            # 					"id": 0
            # 				}
            # 			]
            redis_dict["redis_data"] = self.cache_obj.getTabData("finance", company_id)
            flow_status = False
            if redis_dict["redis_data"]:
                print "redis data found"
                crawl_status_list = redis_dict["redis_data"]["crawled_timestamp_dict"].values()
                print redis_dict["redis_data"]["crawled_timestamp_dict"], crawl_status_list
                print "ppt_found_flag : ",ppt_found_flag
                if not any(crawl_status_list) :
                    flow_status = True
            # if not ppt_found_flag:
            #     flow_status = False

            if flow_status:
                print "redis data found"
                redis_dict["socket_id"] = socket_id
                redis_dict["redis_flag"] = True
                redis_dict["worker_data"] = data_dict
                redis_dict["skip_sender_call"] = False
                self.gm_client.submit_job(str(self.worker_names["finance_sender"]), json.dumps(redis_dict), background= True)
            else:
                print "redis data not found"
                mongo_data = self.mongo_obj.getCompanyData({ "collection_name" : self.config["finance_collection"], "company_id" : company_id})
                data_dict["crawl_sources"] = []
                if mongo_data:
                    mongo_flag = True
                    for source in self.source_names:
                        for record in mongo_data:
                            if source in record.get("source_name", []):
                                crawl_status = retreiveCrawlStatus(record, source, "finance")
                                if crawl_status: data_dict["crawl_sources"].append(source)
                                break
                        else:
                            data_dict["crawl_sources"].append(source)

                self.parallelCrawling(company_dict, req_obj_iv_pkl, req_obj_kable_pkl, mongo_company_name, time_stamp, ppt_found_flag, channel, socket_id, company_id, mongo_data, original_company_name, data_dict,mongo_flag, duns_id)

        except Exception as e:
            print "Exception in financial worker run : ", traceback.format_exc()
            print traceback.format_exc()
            socketIO.emit('tata_finance', {'finance': {} , 'sId': data_dict["socket_id"] })
        return ""

if __name__=='__main__':
    print "waiting for request:\n"
    try:
        # SocketConnection().connect()
        obj = PriorityCallandCheck()
        obj.gm_worker.work()
    except Exception as e:
        print e
