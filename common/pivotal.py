import requests
import json
from helper.cleaner import Cleaner
import re
from helper.country_abbr import nameChanger
from common.get_proxy import GetProxyClass
from common.mongo_get_store import MongoGetStore
import gearman
import pickle
import traceback
import sys
from copy import deepcopy
import pycountry
from tatabot.telegram_alarm.telegram_alarm import TelegramAlarm


class PivotalLogin(object):

    def __init__(self):

        with open("web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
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
        output = deepcopy(data["results"])
        company_name_list = data["company_name"]

        try:
            if not output:
                for company_name in company_name_list:
                    company_name = re.sub(r'[^A-Za-z0-9\&\@\.\\\* ]',"",company_name)
                    output.extend(self.arbiter(company_name))
        except Exception,e:
            print "Error in pivotal :: ", traceback.format_exc()
            self.telegramAlert(e)

        data["search_resources"]["pivotal"] = output
        self.gm_client.submit_job(str(self.worker_names["search_list_accumulator"]), json.dumps(data), background= True)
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
            search_data = map(lambda search_dict: self.mould_Search_Data(search_dict, company_name) , search_data)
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
            search_data["search_term"] = searched_name
            search_data["country"] = ""
            search_data["stripped_country"] = ""
            search_data["city"] = ""
            search_data["company_name"] = ""
            search_data["stripped_url"] = ""
            search_data["ticker"] = ""
            search_data["site_link"] = ""
            search_data["stripped_name"] = ""
            if "address" in search_data:
                if "country" in search_data["address"]:
                    search_data["country"] =  self.getCountryName(search_data["address"]["country"])
                    search_data["stripped_country"] = search_data["address"]["country"]
                if "town" in search_data["address"]:
                    search_data["city"] = search_data["address"]["town"]
            if "name" in search_data:
                search_data["company_name"] = search_data["name"].lower()
                search_data["stripped_name"] = self.cln_obj.synonymsMatch(search_data["company_name"], True)
            #Deleeting Key::::::::::::::
            if "roles" in search_data: del search_data["roles"]
            if "active" in search_data: del search_data["active"]
            if "score" in search_data: del search_data["score"]

        except Exception as e:
            print "Exception in mould_Search_Data",e
            self.telegramAlert(e)
        return search_data


if __name__ == '__main__':

	obj = PivotalLogin()
	obj.gm_worker.work()
