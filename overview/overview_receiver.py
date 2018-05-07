import requests
import json
import gearman
from socketIO_client import SocketIO
import time
from time import sleep
from common.get_proxy import GetProxyClass
import traceback
from copy import deepcopy
from common.mongo_get_store import MongoGetStore
from common.crawl_status_provider import retreiveCrawlStatus
from common.platform_redis import PlatfromCacheDb

class OverviewReceiver():
    def __init__(self):

        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.mongo_obj = MongoGetStore()
        self.cache_obj = PlatfromCacheDb()
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["overview"]), self.overviewReceiver )
        self.source_names = self.config["overview_sources"]


    def overviewReceiver(self, gjob, gdata):

        data_dict = json.loads(gdata.data)
        print "overview crawler called"
        company_id = ""
        company_dict = data_dict["company_data"]
        timestamp = data_dict["timestamp"]
        socket_id = data_dict["socket_id"]
        unique_id = socket_id + "_" + str(timestamp)
        data_dict["unique_id"] = unique_id
        data_dict[unique_id] = {}
        data_dict["stored_data"] = []
        crawl_status_list = []
        skip_sender_call = False

        if company_dict:
            company_id = company_dict[0]["id"]

        # { "company_data": old_format, "replica": replica, "company_id" : company_id}
        try:
            data_dict["platform_redis_data"] = self.cache_obj.getTabData("overview", company_id)
            if data_dict["platform_redis_data"]:
                crawl_status_list = data_dict["platform_redis_data"]["crawled_timestamp_dict"].values()

            if not data_dict["platform_redis_data"] or any(crawl_status_list):
                req_obj = { "collection_name": self.config["overview_collection"],  "company_id": company_id }
                records = self.mongo_obj.getCompanyData(req_obj)

                data_dict["stored_data"] = records
                for source in self.source_names:
                    for record in records:
                        if source in record.get("source_name", ""):
                            data_dict[unique_id][source] = record["company_data"]
                            data_dict[unique_id][source+"_crawled_timestamp"] = record["crawled_timestamp"]
                            crawl_status = retreiveCrawlStatus(record, source, "overview")
                            data_dict[unique_id][source+"_crawl_status"] = crawl_status
                            crawl_status_list.append(crawl_status)
                            break
                    else:
                        crawl_status_list.append(True)
        except Exception as e:
            print "Exception in overview receiver", e
        if (any(crawl_status_list) or not crawl_status_list) and not data_dict.get("feedback_flag", False):
            data_dict_crawler = deepcopy(data_dict)
            skip_sender_call = True
            data_dict_crawler["platform_redis_data"] = {}
            self.gm_client.submit_job(str(self.worker_names["overview_kable"]), json.dumps(data_dict_crawler), background= True)
            self.gm_client.submit_job(str(self.worker_names["overview_iv"]), json.dumps(data_dict_crawler), background= True)
            self.gm_client.submit_job(str(self.worker_names["overview_wikipedia"]), json.dumps(data_dict_crawler), background= True)
            self.gm_client.submit_job(str(self.worker_names["overview_bloomberg"]), json.dumps(data_dict_crawler), background= True)
            self.gm_client.submit_job(str(self.worker_names["overview_ask_search"]), json.dumps(data_dict_crawler), background= True)
            self.gm_client.submit_job(str(self.worker_names["overview_pivotal"]), json.dumps(data_dict_crawler), background= True)
            self.gm_client.submit_job(str(self.worker_names["overview_zaubacorp"]), json.dumps(data_dict_crawler), background= True)
            self.gm_client.submit_job(str(self.worker_names["overview_reuters"]), json.dumps(data_dict_crawler), background= True)
            self.gm_client.submit_job(str(self.worker_names["overview_economic_times"]), json.dumps(data_dict_crawler), background= True)
            print ":::-----CALL TO CRAWLERS------::::"

        if data_dict[unique_id] or data_dict["platform_redis_data"]:
            data_dict_sender = deepcopy(data_dict)
            data_dict_sender[unique_id]["fresh_data_keys"] = []
            data_dict_sender["bypass_crawler"] = True
            data_dict_sender["skip_call"] = skip_sender_call
            self.gm_client.submit_job(str(self.worker_names["overview_sender"]), json.dumps(data_dict_sender), background= True)
            print ":::-----CALL TO SENDER------::::"

        return json.dumps({})



if __name__ == '__main__':
    OverviewReceiver().gm_worker.work()
