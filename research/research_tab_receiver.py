import requests
import json
import gearman
from socketIO_client import SocketIO
import time
from time import sleep
from copy import deepcopy
from common.get_proxy import GetProxyClass
import traceback
from common.mongo_get_store import MongoGetStore
from common.crawl_status_provider import retreiveCrawlStatus
from common.platform_redis import PlatfromCacheDb


class ResearchTabReceiver(object):
    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.source_names = self.config["research_product_sources"]
        self.mongo_obj = MongoGetStore()
        self.cache_obj = PlatfromCacheDb()
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        # self.gm_worker.register_task(str(self.worker_names["recent_development"]), self.recentDevelopmentReceiver )
        self.gm_worker.register_task("research_tab_reciever", self.researchTabReceiver)
        # self.mongo_collections = ["money_control_company_data", "smc_company_data"]
        self.total_sources = ["moneycontrol", "smc"]

    def researchTabReceiver(self, gjob, gdata):
        try:
            data_dict = json.loads(gdata.data)

            company_dict = data_dict["company_data"]
            timestamp = data_dict["timestamp"]
            socket_id = data_dict["socket_id"]
            unique_id = socket_id + "_" + str(timestamp)
            data_dict["unique_id"] = unique_id
            data_dict[unique_id] = {}
            data_dict["stored_data"] = []
            crawl_status_list = []

            if company_dict:
                company_id = company_dict[0]["id"]
            try:

                data_dict["platform_redis_data"] = self.cache_obj.getTabData("research", company_id)
                if data_dict["platform_redis_data"]:
                    crawl_status_list = data_dict["platform_redis_data"]["crawled_timestamp_dict"].values()

                if not data_dict["platform_redis_data"] or any(crawl_status_list):
                    req_obj = { "collection_name": "tata_research_collection",  "company_id": company_id }
                    records = self.mongo_obj.getCompanyData(req_obj)
                    data_dict["stored_data"] = records
                    temp_sources_to_crawl = []
                    temp_sources_to_sender = []
                    for source in self.source_names:
                        for record in records:
                            if source in record.get("source_name", ""):
                                data_dict[unique_id][source] = record["company_data"]
                                data_dict[unique_id][source+"_crawled_timestamp"] = record["crawled_timestamp"]
                                crawl_status = retreiveCrawlStatus(record, source, "research")
                                data_dict[unique_id][source+"_crawl_status"] = crawl_status
                                crawl_status_list.append(crawl_status)
                                if crawl_status: temp_sources_to_crawl.append(source)
                                break
                        else:
                            temp_sources_to_crawl.append(source)
                            crawl_status_list.append(True)
            except Exception as e:
                print "Exception in recent receiver", e

############ Need to call all crawler main scripts
            if (any(crawl_status_list) or not crawl_status_list) and not data_dict.get("feedback_flag", False):
                data_dict_crawler = deepcopy(data_dict)
                data_dict_crawler["platform_redis_data"] = {}
                # self.gm_client.submit_job("money_control_worker", json.dumps(data_dict_crawler), background= True)
                self.gm_client.submit_job("smc_crawler_worker", json.dumps(data_dict_crawler), background= True)
                # self.gm_client.submit_job("smc_crawler_worker", json.dumps(data_dict_crawler), background= True)
                print ":::-----CALL TO CRAWLERS------::::"


############ Need to call all different senders
            if data_dict[unique_id] or data_dict["platform_redis_data"]:
                data_dict_sender = deepcopy(data_dict)
                data_dict_sender[unique_id]["fresh_data_keys"] = []
                data_dict_sender["bypass_crawler"] = True
                # self.gm_client.submit_job(str(self.worker_names["recent_sender"]), json.dumps(data_dict_sender), background= True)
                self.gm_client.submit_job(str(self.worker_names["research_product_sender"]), json.dumps(data_dict_sender), background= True)
                print ":::-----CALL TO SENDER------::::"
        except Exception as e:
            print "Error in researchTabReceiver", traceback.format_exc(), e
        return json.dumps({})

if __name__ == '__main__':
    ResearchTabReceiver().gm_worker.work()
