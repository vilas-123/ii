import json
import redis
import gearman
import traceback
from pymongo import MongoClient
from helper.cleaner import Cleaner
from unidecode import unidecode
from tatabot.extractor.company_identifier import CompanyIdentifier
from socketIO_client import SocketIO
socketIO = SocketIO('localhost', 9054, transports=['websocket'])

class Runner(object):
    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        if self.config["mongo_security_flag"]:
            self.mongo_obj = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        else:
            self.mongo_obj = MongoClient()
        self.sfdc_companies = self.mongo_obj["tata_compname_resolution"]["tata_sfdc_companies"]
        self.comp_extractor_obj = CompanyIdentifier()
        self.cleaner_obj = Cleaner()
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.config["chat_worker"]),self.run)
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=9)
        self.ttl = 88000
        print "waiting for call..."

    def run(self, gearman_job, job):
        print "in chat_worker run"
        json_data = json.loads(job.data)
        companies_list = []
        try:
            ################# V1 SECTION ############################
            print "\tEmail: ", json_data.get("email_id","")
            print "\tType: ", json_data.get("user_type","")
            print "\tSocket_id: ", json_data.get("uId","")
            if json_data.get("email_id","") == "asmiv1@test.com" and json_data.get("uId",""):
                if json_data.get("company_id",""):
                    search_results = json.loads(self.redis_obj.get(json_data["uId"]))
                    search_results = map(lambda x:dict(company_name=x["company_name"],_id=x["id"],city=x["city"],country=x["country"],SFAccounts_Name=x.get("SFAccounts_Name","")),search_results)
                    data_to_ui = {"session_id":json_data["uId"],"search_results":search_results}
                    socketIO.emit("platform_return_data",data_to_ui)
                    print "search results emitted to ui"
                else:
                    if json_data.get("_id",""):
                        self.gm_client.submit_job(str(self.config["refresh_call"]), json.dumps(json_data), background= True)
                        print "Call to finalizer"
                    else:
                        companies_list = sum(self.comp_extractor_obj.getCompany(json_data).values(),[])
                        companies_list = self.add_ordered_search_names(companies_list)
                        json_data["companies_list"] = companies_list
                        if json_data.get("uId","") == "TESTING_COMP_SEARCH_FLOW" and json_data.get("operation","") == "just_sfdc_mapping":
                            print "JUST_SFDC_MAPPING : ",json_data["companies_list"]
                            self.gm_client.submit_job("tata_coverage_mongo_operations", json.dumps(json_data), background= True)
                            print "Call to coverage dumper"
                        elif json_data.get("uId","") == "TESTING_COMP_SEARCH_FLOW" and json_data.get("operation","") == "propensity_page":
                            print "PROPENSITY_PAGE ACCOUNT : ", len(json_data["companies_list"])
                            for each_company in json_data["companies_list"]:
                                json_data["account_id"] = each_company["SFAccounts_Id"]
                                if not json_data.get("repeated",False):
                                    json_data["repeated"] = True
                                    self.gm_client.submit_job("propensity_page_call", json.dumps(json_data), background=True)
                                    print "CALL TO PROPENSITY_PAGE"
                                else:
                                    print "PROPENSITY_PAGE REPEADTED"
                            self.gm_client.submit_job("tata_coverage_mongo_operations", json.dumps(json_data), background= True)
                            print "CALL TO COVERAGE DUMPER"
                        else:
                            self.gm_client.submit_job(str(self.worker_names["search_list_provider"]), json.dumps(json_data), background= True)
                            print "Call to search_list_provider"
            ################# V1 SECTION ENDS #########################
            else:
                if json_data.get("opportunity_flag", False):
                    self.gm_client.submit_job("opportunity_page_call", json.dumps(json_data), background=True)
                    print "Call to opportunity worker..."
                elif json_data.get("page", "") == "propensity_page" and json_data.get("account_id",""):
                    self.gm_client.submit_job("propensity_page_call", json.dumps(json_data), background=True)
                    print "Call to propensity worker..."
                else:
                    if "account_id" not in json_data:
                        companies_list = sum(self.comp_extractor_obj.getCompany(json_data).values(),[])
                    else:
                        sfdc_doc = self.sfdc_companies.find_one({"SFAccounts_Id":json_data["account_id"]},{"_id":0})
                        if not sfdc_doc:
                            print "\tCompany Absent: ", json_data["account_id"]
                            #gearman call to add new company in tata_sfdc_companies
                        companies_list.append(sfdc_doc)

                    companies_list = self.add_ordered_search_names(companies_list)
                    json_data["companies_list"] = companies_list
                    if json_data.get('query',""):
                        json_data['query'] = unidecode(json_data['query'])
                    self.gm_client.submit_job(str(self.worker_names["search_list_provider"]), json.dumps(json_data), background= True)
                    print "Call to search_list_provider"
                print "------"*15
        except Exception as e:
            print "Error in run:\n", traceback.format_exc(), e
        print "DONE WITH THE JOB"
        return json.dumps(companies_list)

    def add_ordered_search_names(self, companies_list):
        for company_dict in companies_list:
            search_names = []
            country_present_name = self.cleaner_obj.synonymsMatch(company_dict["company_name"], True, country_flag=False)
            search_names.append(company_dict["company_name"])
            if company_dict.get("SFAccounts_Name","").strip().lower() not in search_names: search_names.append(company_dict.get("SFAccounts_Name",""))
            if country_present_name not in search_names: search_names.append(country_present_name)
            if company_dict["stripped_name"] not in search_names: search_names.append(company_dict["stripped_name"])
            variations = sorted(company_dict["variations"], key=len, reverse=True)
            for each_var in variations:
                if each_var not in search_names:
                    search_names.append(each_var)
            company_dict["search_names"] = search_names
        return companies_list

if __name__ == '__main__':
    run_obj = Runner()
    run_obj.gm_worker.work()
