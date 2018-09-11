import json
import base64
from helper.cleaner import Cleaner
from unidecode import unidecode
import re
from common.get_proxy import GetProxyClass
import gearman
import traceback
from copy import deepcopy
from pprint import pprint
import pycountry
from common.mongo_get_store import MongoGetStore
from tatabot.telegram_alarm.telegram_alarm import TelegramAlarm

class PivotalLogin(object):

    def __init__(self):

        with open("web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        with open("./common/empty_comp_dict.json") as f:
            self.empty_comp_dict = json.load(f)
        self.proxy_dict = GetProxyClass().getProxy()
        self.mongo_obj = MongoGetStore()
        self.cln_obj = Cleaner()
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.config["pivotal_login"]),self.run)
        self.telegram_alarm = TelegramAlarm()

    def telegramAlert(self,error):
        error_dict = {"worker_name" : str(self.config["pivotal_login"]), "error_desc" : str(error)}
        if self.config["production_server"] : self.telegram_alarm.telegramAlert(error_dict)

    def run(self, gearman_job, job):
        data = json.loads(job.data)
        # output = deepcopy(data["results"])
        companies_list = data["companies_list"]
        company_name_list = list(set(map(lambda x:x["search_name"], companies_list)))
        print "\ncompany_list: ", company_name_list
        output = {}
        try:
            if not output:
                for search_name in company_name_list:
                    print "Getting search results for: ", search_name
                    company_name = re.sub(r'[^A-Za-z0-9\&\@\.\\\* ]',"",search_name)
                    intermediate_results = self.arbiter(company_name)
                    #TO GET DISTINCT SORTED RESULTS
                    intermediate_results = {base64.b64encode(str(self.cln_obj.synonymsMatch(comp_data["company_name"]) + "_" + comp_data["city"] + "_" + comp_data["country"])):comp_data for comp_data in intermediate_results}.values()
                    intermediate_results = sorted(intermediate_results, key=lambda x: (len(x['company_name']),x["company_name"]))
                    output[search_name] = intermediate_results
                    self.mongo_obj.save_crawlers_search("pivotal", search_name, intermediate_results)

            print "printing first 5 search results..."
            pprint({key: map(lambda x:(x["company_name"],x["city"],x["country"]),values[:5]) for key, values in output.items()})
        except Exception,e:
            print "Error in pivotal :: ", traceback.format_exc()
            self.telegramAlert(e)
        data["search_resources"]["pivotal"] = output
        self.gm_client.submit_job(str(self.worker_names["search_list_accumulator"]), json.dumps(data), background= True)
        print "Data sent"
        print "------"*20
        return json.dumps({})

    def arbiter(self, company_name):
        search_data = []
        req_obj = {
            "duns_id" : "",
            "collection_name" : "companySearchData",
            "company_name" : company_name,
            "result_type" : []
        }
        print "Searching in Assist DataBase"
        search_data =  self.mongo_obj.getAssist(req_obj)
        if search_data:
            print "Got data in Assist DataBase"
        else:
            print "pummeling from the source"
            # search_data = self.searchCompany(company_name)
            search_data = []
        if search_data:
            search_data = map(lambda search_dict: self.mould_Search_Data(search_dict, company_name), search_data)
        return search_data

    def getCountryName(self,country_code):
        alpha_num,company_details,country_name = len(str(country_code)),"",""
        try:
            if alpha_num == 2 :country_details = pycountry.countries.get(alpha_2 =country_code)
            elif alpha_num == 3 :country_details = pycountry.countries.get(alpha_3 =country_code)
        except Exception as e:
            print "Country Not Found ::",e
            self.telegramAlert(e)
        if country_details : country_name = country_details.name
        return country_name.lower()

    def mould_Search_Data(self, search_data, searched_name):
        try:
            comp_dict = deepcopy(self.empty_comp_dict)
            comp_dict["search_term"] = searched_name
            if "address" in search_data:
                if "country" in search_data["address"]:
                    comp_dict["country"] = unidecode(self.getCountryName(search_data["address"]["country"])).encode("utf-8").lower()
                    comp_dict["stripped_country"] = search_data["address"]["country"]
                if "town" in search_data["address"]:
                    comp_dict["city"] = unidecode(search_data["address"]["town"]).encode("utf-8").lower()
            if "name" in search_data:
                comp_dict["company_name"] = unidecode(search_data["name"]).encode("utf-8").lower()
                comp_dict["stripped_name"] = self.cln_obj.synonymsMatch(search_data["name"], True)
            comp_dict["site_link"]["pivotal"] = "pivotal"
            comp_dict["duns"] = search_data["duns"]
        except Exception as e:
            print "Exception in mould_Search_Data",e
            self.telegramAlert(e)
        return comp_dict

if __name__ == '__main__':
	obj = PivotalLogin()
	obj.gm_worker.work()
