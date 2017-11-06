import json
import redis
import gearman
from common.mongo_get_store import MongoGetStore
from helper.multijob import Multitasker
from helper.cleaner import Cleaner
import base64
import re
import pickle

class SearchListProvider(object):
    
    def __init__(self, ):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["search_list_provider"]), self.searchListCreater)
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=9)
        self.req_obj_discover = ""
        self.req_obj_iv = ""
        self.req_obj_kable = ""
        self.req_obj_agent3 = ""
        self.cln_obj = Cleaner()
        self.multitask_obj = Multitasker()
        self.mongo_obj = MongoGetStore()
        with open("helper/companies_dict.json") as check_company_file:
            self.check_company_dict = json.load(check_company_file)
        with open("helper/companylist.json") as check_company_file2:
            self.check_company_uk = json.load(check_company_file2)
    
        
    def searchListCreater(self, gjob, gdata):
        json_data = json.loads(gdata.data)
        query = json_data["query"]
        company_name_list = json_data["company_name"]
        
        
        results = []
        json_data["search_resources"] = {}
        try:
            for company_name in company_name_list:
                results.extend(self.mongo_obj.getCompanyList(company_name))
                
            json_data["results"] = results
            if not json_data["results"]:
                
                print "Calling workers: "
                self.gm_client.submit_job(str(self.config["iv_login"]), json.dumps(json_data), background= True)
                self.gm_client.submit_job(str(self.config["kable_login"]), json.dumps(json_data), background= True)
                self.gm_client.submit_job(str(self.config["discover_login"]), json.dumps(json_data), background= True)
                self.gm_client.submit_job(str(self.config["pivotal_login"]), json.dumps(json_data), background= True)
                self.gm_client.submit_job(str(self.config["corporate_login"]), json.dumps(json_data), background= True)
                self.gm_client.submit_job(str(self.config["reuters_login"]), json.dumps(json_data), background= True)
                self.gm_client.submit_job(str(self.config["zauba_login"]), json.dumps(json_data), background= True)
                self.gm_client.submit_job(str(self.config["mbaskool_login"]), json.dumps(json_data), background= True)
                self.gm_client.submit_job(str(self.config["yahoo_finance_login"]), json.dumps(json_data), background= True)
                
            else:
                print "Sending directly to finalizer"
                self.gm_client.submit_job(str(self.worker_names["finalizer"]), json.dumps(json_data), background= True)

        except Exception as e:
            print "Exception in searchListProvider", e
        
        return json.dumps({})
 
if __name__ == '__main__':
    obj = SearchListProvider()
    print "search list provider listening..."
    obj.gm_worker.work()

