import json
from copy import deepcopy

import gearman

from common.mongo_get_store import MongoGetStore
from common.platform_redis import PlatfromCacheDb
from common.crawl_status_provider import retreiveCrawlStatus


class RecentDevelopmentReceiver():
    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.source_names = self.config["recent_sources"]
        self.mongo_obj = MongoGetStore()
        self.cache_obj = PlatfromCacheDb()
        self.gm_client = gearman.GearmanClient([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker = gearman.GearmanWorker([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker.register_task(str(self.worker_names["recent_development"]), self.recentDevelopmentReceiver)

    def recentDevelopmentReceiver(self, gjob, gdata):
        data_dict = json.loads(gdata.data)
        company_dict = data_dict["company_data"]
        timestamp = data_dict["timestamp"]
        socket_id = data_dict["socket_id"]
        unique_id = socket_id + "_" + str(timestamp)
        data_dict["unique_id"] = unique_id
        data_dict[unique_id] = {}
        data_dict["stored_data"] = {}
        crawl_status_list = []
        crawler_calls = False
        relevancy_checked = True
        skip_newsletter_call = False
        if company_dict:
            company_id = company_dict[0]["id"]
            
        try:
            data_dict["platform_redis_data"] = self.cache_obj.getTabData("recent_development", company_id)
            if data_dict["platform_redis_data"]:
                crawl_status_list.append(all(data_dict["platform_redis_data"]["crawled_timestamp_dict"].values()))

            if not data_dict["platform_redis_data"] or any(crawl_status_list):
                req_obj = {"collection_name": self.config["recent_development_collection"],  "company_id": company_id}
                records = self.mongo_obj.getCompanyData(req_obj)
                if records:
                    records = records[0]
                    data_dict["stored_data"] = records
                    if ("relevancy_checked" not in records) or ("relevancy_checked" in records and records["relevancy_checked"] != 4):
                        relevancy_checked = False
                    data_dict[unique_id]["data"] = records["company_data"]["data"]
                    data_dict[unique_id]["intent_data"] = records["company_data"]["intent_data"]
                    data_dict[unique_id]["crawled_timestamp_dict"] = records["crawled_timestamp_dict"]
                    tmp_crawl_status = []
                    for source in self.source_names:
                        data_dict[unique_id][source+"_last_crawl"] = records["crawled_timestamp_dict"].get(source, 0)
                        tmp_crawl_status.append(retreiveCrawlStatus({"crawled_timestamp": data_dict[unique_id][source+"_last_crawl"]}, source, "recent_development"))
                    crawl_status_list.append(all(tmp_crawl_status))
        except Exception as e:
            print "Exception in recent receiver", e

        if (any(crawl_status_list) or not crawl_status_list  or not relevancy_checked) and not data_dict.get("feedback_flag", False):
            print "relevancy_checked : ", relevancy_checked
            crawler_calls = True
            skip_newsletter_call = True
            data_dict_crawler = deepcopy(data_dict)
            data_dict_crawler["platform_redis_data"] = {}

            self.gm_client.submit_job(str(self.worker_names["recent_development_money_control"]), json.dumps(data_dict_crawler), background=True)
            self.gm_client.submit_job(str(self.worker_names["recent_development_kable"]), json.dumps(data_dict_crawler), background=True)
            # self.gm_client.submit_job(str(self.worker_names["recent_development_iv"]), json.dumps(data_dict_crawler), background= True) # data is ambiguous so not using
            self.gm_client.submit_job(str(self.worker_names["recent_development_bloomberg"]), json.dumps(data_dict_crawler), background=True)
            self.gm_client.submit_job(str(self.worker_names["recent_development_prnews"]), json.dumps(data_dict_crawler), background=True)
            self.gm_client.submit_job(str(self.worker_names["recent_development_agent3"]), json.dumps(data_dict_crawler), background=True)
            self.gm_client.submit_job(str(self.worker_names["recent_development_press_release"]), json.dumps(data_dict_crawler), background=True)
            # self.gm_client.submit_job(str(self.worker_names["recent_development_economic_times"]), json.dumps(data_dict_crawler), background= True)
            self.gm_client.submit_job(str(self.worker_names["recent_development_capacity_media"]), json.dumps(data_dict_crawler), background=True)
            self.gm_client.submit_job(str(self.worker_names["recent_development_telecoms"]), json.dumps(data_dict_crawler), background=True)
            self.gm_client.submit_job(str(self.worker_names["recent_development_telecompaper"]), json.dumps(data_dict_crawler), background=True)
            self.gm_client.submit_job(str(self.worker_names["recent_development_nojitter"]), json.dumps(data_dict_crawler), background=True)
            self.gm_client.submit_job(str(self.worker_names["recent_development_hindu_news"]), json.dumps(data_dict_crawler), background=True)
            print ":::-----CALL TO CRAWLERS------::::"

        if (data_dict[unique_id] or data_dict["platform_redis_data"]):
            data_dict_sender = deepcopy(data_dict)
            data_dict_sender["bypass_crawler"] = True
            data_dict_sender["crawler_calls"] = crawler_calls
            data_dict_sender["skip_newsletter_call"] = skip_newsletter_call

            self.gm_client.submit_job(str(self.worker_names["recent_sender"]), json.dumps(data_dict_sender), background=True)
            print ":::-----CALL TO SENDER------::::"
        return json.dumps({})


if __name__ == '__main__':
    RecentDevelopmentReceiver().gm_worker.work()
