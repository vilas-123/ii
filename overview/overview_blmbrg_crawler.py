import requests
import json
import re
import sys
import redis
import gearman
from copy import deepcopy
import pickle
from socketIO_client import SocketIO
import time
from time import sleep
from common.get_proxy import GetProxyClass
from common.mongo_get_store import MongoGetStore
import traceback
from preprocess.summarization_gensim import Summarize

class OverviewBloombergCrawler():
    def __init__(self):
        
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        
        self.mongo_obj = MongoGetStore()
        self.proxy_dict = GetProxyClass().getProxy()
        self.summarize_obj = Summarize()
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=12)
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["overview_bloomberg"]), self.overviewBloombergCrawler )
        
    def overviewBloombergCrawler(self, gjob, gdata ):
        
        data_dict = json.loads(gdata.data)
        company_dict = data_dict["company_data"]
        country_code = ""
        ticker_list = []
        data_dict["data"] = {}
        data_dict["crawler_type"] = "overview"
        data_dict["crawler_name"] = "bloomberg"
        data_dict["fresh_data"] = False
        company_name = ""
        company_id = ""
        data_from_mongo = {}
        blmbrg_data = {}
        
        if company_dict:
            company_name = company_dict[0]["company_name"]
            company_id = company_dict[0]["id"]
            country_code = company_dict[0]["stripped_country"]
            ticker_list.extend(company_dict[0]["ticker"].split(","))
            
        req_obj = { "collection_name": self.config["overview_collection"],  "company_id": company_id }

        for record in self.mongo_obj.getCompanyData(req_obj):
            if "bloomberg" in record.get("source_name", ""):
                data_from_mongo = record["company_data"]
                data_dict["data"] = data_from_mongo
                break
        
        # def OverviewBloombergCrawler(self, country_code, mongo_compnay_name, ticker_list ):
        if not data_from_mongo:
            data_dict["fresh_data"] = True
            if "us" in country_code.lower():
                try:
                    data_sent = dict(company_name = company_name, ticker_list = ticker_list, country_code = "US", type = "company_overview")
                    blmbrg_intermediate_data = json.loads(self.gm_client.submit_job("bloomberg_request", json.dumps(data_sent)).result)
    
                    if len(blmbrg_data.keys())>1:
                        overview_json = json.load(open("./overview/overview.json", "r"))
                        blmbrg_data = self.bloombergMerger(overview_json, blmbrg_intermediate_data)
                        
                        if "description" in blmbrg_data["overview"] and blmbrg_data["overview"]["description"]:
                            blmbrg_data["overview"]["description"] = blmbrg_data["overview"]["description"].replace('"', '&quot;')
                            blmbrg_data["overview"]["summarized_description"] = self.summarize_obj.run(blmbrg_data["overview"]["description"])
                except:
                    print "Error in bloomberg!", traceback.format_exc()
            data_dict["data"] = blmbrg_data
        print blmbrg_data
            
        self.gm_client.submit_job(str(self.worker_names["overview_accumulator"]), json.dumps(data_dict), background= True)
        
        return json.dumps({})
    
    
    def bloombergMerger(self, overview_json, blmbrg_data ):
        if blmbrg_data:
            if "overview" not in overview_json:
                overview_json["overview"] = {}
            for b_k, b_v in blmbrg_data.items():
                if b_k in overview_json["overview"] and not overview_json["overview"][b_k] and b_v:
                    overview_json["overview"][b_k] = b_v
            if "source_link" in blmbrg_data:
                overview_json["source_link"].append(blmbrg_data["source_link"])
        return overview_json
    
    
if __name__ == '__main__':
    OverviewBloombergCrawler().gm_worker.work()
    