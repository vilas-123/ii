import json
import redis
import gearman
from common.mongo_get_store import MongoGetStore
from helper.multijob import Multitasker
from helper.cleaner import Cleaner
from copy import deepcopy
import base64
import re
import pickle
import traceback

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
        print "-----"*25
        query = json_data["query"]
        company_name_list = deepcopy(json_data["company_name"])
        mongo_data_found = []
        results = []
        json_data["search_resources"] = {}
        try:

            for company_name in company_name_list:
                search_data = self.mongo_obj.getCompanyList(company_name)
                if search_data:
                    mongo_data_found.append(True)
                    json_data["company_name"].remove(company_name)
                    results.extend(search_data)
                else:
                    mongo_data_found.append(False)

            json_data["intermediate_results"] = results
            if not all(mongo_data_found) and json_data["company_name"]:
            # if not json_data["results"]:
                json_data["results"] = []
                print "Got data from Mongo: ", list(set(company_name_list) - set(json_data["company_name"]))
                print "Calling workers for: ", json_data["company_name"]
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
                intermediate_results = self.getDistinctResults(json_data["intermediate_results"], company_name_list)
                json_data["results"] = deepcopy(intermediate_results)
                json_data["intermediate_results"] = []
                json_data["company_name"] = deepcopy(company_name_list)
                print json_data["company_name"]," ====> ", len(json_data["results"])
                self.gm_client.submit_job(str(self.worker_names["finalizer"]), json.dumps(json_data), background= True)

        except Exception as e:
            print "Exception in searchListProvider", e

        return json.dumps({})

    def getDistinctResults(self, comp_results, company_name_list):
        #removing duplicate and filtering results that doesn't match with search term
        try:
            comp_results = {comp_dict['id']:comp_dict for comp_dict in comp_results}.values()
            company_name_list = [i.strip().lower() for i in company_name_list]
            regex_escaped_comp_list = [re.escape(i) for i in company_name_list]
            pattern = r'\b'+r"\b|\b".join(regex_escaped_comp_list)+r'\b'
            comp_results = [res for res in comp_results if re.search(pattern,res["company_name"], re.IGNORECASE) or res["company_name"].strip().lower() in company_name_list]
        except Exception as e:
            print "Error in getDistinctResults:\n", traceback.format_exc()
        return comp_results

if __name__ == '__main__':
    obj = SearchListProvider()
    print "search list provider listening..."
    obj.gm_worker.work()
