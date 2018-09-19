import json
import redis
import gearman
import traceback
from copy import deepcopy
from common.mongo_get_store import MongoGetStore
######### Temporary Import: Need to remove this (5th sep 2018) ##########
from finalizer import Finalizer
#########################################################################

class SearchListProvider(object):

    def __init__(self, ):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.mongo_obj = MongoGetStore()
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["search_list_provider"]), self.searchListCreater)
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=9)
        self.finalizer_obj = Finalizer()
        self.display_company_options = True

    def searchListCreater(self, gjob, gdata):
        json_data = json.loads(gdata.data)
        print "______"*24
        print "Query: ", json_data.get("query","")
        if "req_objects" in json_data: del json_data["req_objects"]
        companies_list = deepcopy(json_data["companies_list"])
        mongo_data_found = []
        results = []
        json_data["search_resources"] = {}
        reference_results = []
        try:
            for company_dict in companies_list:
                search_data = self.mongo_obj.get_company_dict(company_dict["SFAccounts_Id"])
                if self.display_company_options:
                    old_results = self.mongo_obj.getSortedResults(self.mongo_obj.getCompanyList(company_dict["stripped_name"]))
                    map(lambda x: x["site_link"].pop("sfdc",""), old_results)
                    ########## will remove this ultimately ###############
                    if not search_data and any(map(lambda x:x.get("site_link",{}),old_results)):
                        search_data = self.finalizer_obj.get_matched_dict(company_dict, old_results)
                        print company_dict["SFAccounts_Name"], json.dumps(search_data, indent=4)
                        self.mongo_obj.save_company_dict(search_data)
                    ######################################################
                if search_data:
                    mongo_data_found.append(True)
                    json_data["companies_list"].remove(company_dict)
                    if search_data["id"] not in map(lambda x:x["id"], results):
                        results.append(search_data)
                    if self.display_company_options: reference_results.extend([i for i in old_results if i["id"] != search_data["id"]])
                else:
                    mongo_data_found.append(False)

            if self.display_company_options:
                reference_results = {i["id"]:i for i in reference_results}.values()
                for i in reference_results:
                    if i["id"] not in map(lambda x:x["id"], results):
                        results.append(i)

            json_data["intermediate_results"] = results
            if not all(mongo_data_found) and json_data["companies_list"]:
                json_data["results"] = []
                print "Got data from Mongo: \n",
                self.print_table([i for i in companies_list if i not in json_data["companies_list"]])
                print "Calling workers for: \n",
                self.print_table(json_data["companies_list"])
                self.call_all_search_sources(json_data)
            else:
                print "Sending directly to finalizer"
                json_data["results"] = deepcopy(json_data["intermediate_results"])
                json_data["intermediate_results"] = []
                json_data["companies_list"] = deepcopy(companies_list)
                self.print_table(json_data["companies_list"])
                self.gm_client.submit_job(str(self.worker_names["finalizer"]), json.dumps(json_data), background= True)
        except Exception as e:
            print "Exception in searchListProvider:\n", traceback.format_exc(), e
        return json.dumps({})

    def call_all_search_sources(self, json_data):
        # excluded_sources = ["iv_login","sfdc_login","craft_login", "corporate_login"]
        source_list = ["kable_login","discover_login","pivotal_login","reuters_login","zauba_login","mbaskool_login","yahoo_finance_login"]
        for source in source_list:
            self.gm_client.submit_job(str(self.config[source]), json.dumps(json_data), background= True)
        print "Background job submitted to all workers..!!"

    def print_table(self, list_of_dicts, colList=None):
        try:
            if list_of_dicts:
                if not colList: colList = list(list_of_dicts[0].keys() if list_of_dicts else [])
                myList = [colList] # 1st row = header
                for item in list_of_dicts: myList.append([str(item[col] or '') for col in colList])
                colSize = [max(map(len,col)) for col in zip(*myList)]
                formatStr = ' | '.join(["{{:<{}}}".format(i) for i in colSize])
                myList.insert(1, ['-' * i for i in colSize]) # Seperating line
                print "---".join(myList[1])
                for item in myList: print(formatStr.format(*item))
                print "---".join(myList[1])
        except Exception as e:
            print "Error in print_table:\n", traceback.format_exc(), e

if __name__ == '__main__':
    obj = SearchListProvider()
    print "search list provider listening..."
    obj.gm_worker.work()
