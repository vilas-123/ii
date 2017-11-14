import requests
import json
import sys
import pprint
import gearman
import traceback
from ict.ict_data_transformation import IctDataTransformation
from common.mongo_get_store import MongoGetStore
import os
import pickle
from ict.dataToDisplay import DisplayData
from common.get_proxy import GetProxyClass
import re
import time
from copy import deepcopy
from common.mongo_get_store import MongoGetStore
from common.platform_redis import PlatfromCacheDb
from common.crawl_status_provider import retreiveCrawlStatus

class IctReceiver(object):

    def __init__(self):
        print "\nInside ICT Main Worker....."
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.mongo_obj = MongoGetStore()
        self.cache_obj = PlatfromCacheDb()
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["ict"]), self.ictReceiver )
        self.source_names = self.config["ict_sources"]

    def ictReceiver(self, job, gearman_job):
        print "call received ..."
        data_dict = json.loads(gearman_job.data)
        company_id = ""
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
            duns_id = company_dict[0].get("duns", "")
        try:
            data_dict["platform_redis_data"] = self.cache_obj.getTabData("ict", company_id)
            if data_dict["platform_redis_data"]:
                crawl_status_list = data_dict["platform_redis_data"]["crawled_timestamp_dict"].values()
            if not data_dict["platform_redis_data"] or any(crawl_status_list):
                req_obj = { "collection_name": self.config["ict_collection"],  "company_id": company_id }
                records = self.mongo_obj.getCompanyData(req_obj)

                data_dict["stored_data"] = records
                for source in self.source_names:
                    for record in records:
                        if source in record.get("source_name", ""):
                            data_dict[unique_id][source] = record["company_data"]
                            data_dict[unique_id][source+"_crawled_timestamp"] = record["crawled_timestamp"]
                            crawl_status = retreiveCrawlStatus(record, source, "ict")
                            data_dict[unique_id][source+"_crawl_status"] = crawl_status
                            crawl_status_list.append(crawl_status)
                            break
                    else:
                        crawl_status_list.append(True)
        except Exception as e:
            print "Exception in ict receiver", e

        # print "\n inside ictReceiver ........",json.dumps(data_dict, indent = 4)
        try:
            if any(crawl_status_list) or not crawl_status_list:
                data_dict_crawler = deepcopy(data_dict)
                data_dict_crawler["platform_redis_data"] = {}
                self.gm_client.submit_job(str(self.worker_names["ict_kable"]), json.dumps(data_dict_crawler), background= True)
                self.gm_client.submit_job(str(self.worker_names["ict_pivotal"]), json.dumps(data_dict_crawler), background= True)

            if data_dict[unique_id] or data_dict["platform_redis_data"]:
                data_dict_sender = deepcopy(data_dict)
                data_dict_sender[unique_id]["fresh_data_keys"] = []
                data_dict_sender["bypass_crawler"] = True
                self.gm_client.submit_job(str(self.worker_names["ict_sender"]), json.dumps(data_dict_sender), background= True)


        except Exception as e:
            print "\n Error in ICT worker main : ", traceback.format_exc()
        return json.dumps({})
if __name__ == "__main__":
    IctReceiver().gm_worker.work()
