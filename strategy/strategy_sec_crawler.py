import json
import pdb
import sys
import gearman
import time
# import copy
from copy import deepcopy
import pickle
import time
from time import sleep
import traceback
from common.mongo_get_store import MongoGetStore
from strategy.ScrapEdgar import ScrapEdgar


class StrategySecCrawler():
    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        with open("./web/ui_config.json") as ui_file:
            self.ui_config = json.load(ui_file)
        self.mongo_obj = MongoGetStore()

        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.scrapedgar = ScrapEdgar()
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker.register_task(str(self.worker_names["strategy_sec_crawl"]), self.strategySecCrawlers)

        with open("./strategy/pid.json") as pidfile:
            self.json_dict = json.load(pidfile)

    def strategySecCrawlers(self, gearman_job, gearman_data):

        data_dict = json.loads(gearman_data.data)
        # import pdb; pdb.set_trace()
        data_dict["data"] = {}
        company_id = ""
        data_from_mongo = {}
        company_name = ""
        data_dict["crawler_type"] = "strategy"
        data_dict["crawler_name"] = "sec"
        data_dict["fresh_data"] = False
        timestamp = data_dict["timestamp"]
        crawler_name = data_dict["crawler_name"]
        unique_id = data_dict["unique_id"]
        data_from_mongo = data_dict[unique_id].get("sec", {})
        crawl_status = data_dict[unique_id].get("sec_crawl_status", True)

        try:
            company_dict = data_dict["company_data"]
            if company_dict:
                company_name = company_dict[0]["company_name"]
                company_id = company_dict[0]["id"]
                # stripped_name = company_dict[0]["stripped_name"]
                # search_term = data_dict.get("query")
                # data_dict["data"] = self.scrapedgar.extract_tags(company_name,timestamp,crawler_name,stripped_name,search_term)

            if crawl_status:
                print "Going to collect data..........."
                company_dict = data_dict["company_data"]
                data_dict["fresh_data"] = True
                company_name = company_dict[0]["company_name"]
                search_term = company_dict[0]["search_term"]
                stripped_name = company_dict[0]["stripped_name"]
                data_dict["data"] = self.scrapedgar.extract_tags(company_name,timestamp,crawler_name,stripped_name,search_term)
                # print data_dict.get("data",{})
            else:
                data_dict["data"] = data_from_mongo

            self.gm_client.submit_job(str(self.worker_names["strategy_accumulator"]), json.dumps(data_dict), background = True)
        except Exception as e :
            print e
            self.gm_client.submit_job(str(self.worker_names["strategy_accumulator"]), json.dumps(data_dict), background = True)

        return json.dumps({})



if __name__ == '__main__':
    print "waiting for request:\n"

    StrategySecCrawler().gm_worker.work()
