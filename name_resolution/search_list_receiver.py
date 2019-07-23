import json
import redis
import gearman
import traceback
from copy import deepcopy
from common.mongo_get_store import MongoGetStore
from common.platform_redis import PlatfromCacheDb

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
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=3)
        self.display_company_options = True
        self.relevancy_checked = 1
        self.recrawl_threshold = 2592000
        self.cache_obj = PlatfromCacheDb()
        self.ttl = 3600


    def searchListCreater(self, gjob, gdata):
        print "JOB INITIALISE"
        json_data = json.loads(gdata.data)
        unique_id = json_data["uId"] + "_" + str(json_data["timestamp"])
        json_data["unique_id"] = json_data["unique_id"] if "unique_id" in json_data else unique_id
        company_id = ""
        print "QUERY: ", json_data.get("query","")
        if "req_objects" in json_data: del json_data["req_objects"]
        companies_list = deepcopy(json_data["companies_list"])
        mongo_data_found = []
        companies_found = []
        companies_to_crawl = []
        reference_results = []
        results = []
        try:
            for company_dict in companies_list:
                search_data = self.mongo_obj.get_company_dict(company_dict["SFAccounts_Id"], company_dict["SFAccounts_Name"])
                if not search_data or json_data.get("failed_status",False): #failed_status is to send a company forcefully to nameresolution again
                    if search_data:
                        print "Exists in failed name resolution DB"
                        json_data.update({"SFAccounts_Id": str(company_dict["SFAccounts_Id"])})
                        self.mongo_obj.removeRecord(json_data)
                    mongo_data_found.append(False)
                    companies_to_crawl.append(company_dict)
                elif search_data:
                    mongo_data_found.append(True)
                    companies_found.append(company_dict)
                    results.append(search_data)
                    if self.display_company_options:
                        search_results = self.mongo_obj.getSortedResults(self.mongo_obj.get_company_search_list(company_dict["SFAccounts_Name"]), company_dict)
                        reference_results.extend(search_results)
            if self.display_company_options:
                for i in reference_results:
                    if i["id"] not in map(lambda x:x["id"], results):
                        results.append(i)

            json_data["intermediate_results"] = results
            json_data["search_resources"] = {}
            if not all(mongo_data_found) and json_data["companies_list"]:
                # print "CRAWLING : ", self.print_table(companies_to_crawl)
                json_data["companies_list"]  = companies_to_crawl
                for company in companies_to_crawl:
                    print "CRAWLING COMPANY_NAME : ",company["company_name"]
                    json_data_ = dict(json_data)
                    json_data_["companies_list"] = [company]
                    json_data_["operation"] = "redis_crawl_status"
                    if self.confirm_crawl_status(json_data_):
                        self.crawler_interface(json_data_) # self.call_all_search_sources(json_data)
                        self.set_crawl_status(json_data_)
                    else:
                        print "ALREADY CRAWLING"
                # json_data["companies_to_crawl"] = companies_to_crawl
                self.send_status_to_accumulator(json_data)
            else:
                self.sender_interface(json_data)

        except Exception as e:
            print "Exception in searchListProvider:\n", traceback.format_exc(), e
        return json.dumps({})


    def sender_interface(self, json_data):
        try:
            json_data["results"] = deepcopy(json_data["intermediate_results"])
            json_data["intermediate_results"] = []
            # print "SENDER : ", self.print_table(json_data["companies_list"])
            print ":::-----CALL TO SENDER------::::"
            self.gm_client.submit_job(str(self.worker_names["finalizer"]), json.dumps([json_data]), background= True)
        except Exception as e:
            print "Exception in sender interface:\n", traceback.format_exc(), e
        return json.dumps({})

    def crawler_interface(self, json_data):
        # excluded_sources = ["iv_login","sfdc_login","craft_login", "corporate_login"]
        try:
            source_list = ["kable_login","discover_login","pivotal_login","reuters_login","zauba_login","mbaskool_login","yahoo_finance_login"]
            for source in source_list:
                self.gm_client.submit_job(str(self.config[source]), json.dumps(json_data), background= True)
        except Exception as e:
            print "Exception in crawler interface:\n", traceback.format_exc(), e
        print ":::-----CALL TO CRAWLER------::::"

    def confirm_crawl_status(self, json_data):
        crawl = True
        json_data_ = dict(json_data)
        json_data_["company_id"] = json_data["companies_list"][0]["company_name"]
        json_data_["company_name"] = json_data["query"]
        json_data_["module_name"] = "name_resolution"
        try:
            crawl = json.loads(self.gm_client.submit_job('redis_handler', json.dumps(json_data_)).result)
        except Exception:
            print traceback.format_exc()
            crawl = True
        return crawl

    def set_crawl_status(self,json_data):
        json_data_ = dict(json_data)
        json_data_["company_id"] = json_data["companies_list"][0]["company_name"]
        json_data_["company_name"] = json_data["query"]
        json_data_["sub_write_operation"] = True
        json_data_["module_name"] = "name_resolution"
        try:
            self.gm_client.submit_job('redis_handler', json.dumps(json_data_),background = True)
        except Exception:
            print traceback.format_exc()


    def send_status_to_accumulator(self,json_data):
        json_data["crawler_name"] = "receiver"
        json_data["results"] = []
        try:
            self.gm_client.submit_job("tata_search_list_accumulator", json.dumps(json_data), background= True)
        except Exception:
            print traceback.format_exc()
        print ":::-----SENT STATUS TO ACCUMULATOR------::::"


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
