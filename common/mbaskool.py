import json
import re
import traceback
import requests
from bs4 import BeautifulSoup
from copy import deepcopy
import gearman
from helper.cleaner import Cleaner
from helper.country_abbr import nameChanger
from common.get_proxy import GetProxyClass
from tatabot.telegram_alarm.telegram_alarm import TelegramAlarm
from itertools import takewhile

class MbaSkoolData(object):
    def __init__(self):
        self.proxy_dict = GetProxyClass().getProxy()
        self.cln_obj = Cleaner()
        with open("web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.config["mbaskool_login"]), self.getLink)
        self.company_json = json.load(open("helper/company_name_url.json", "r"))
        self.telegram_alarm = TelegramAlarm()
    
    def telegramAlert(self,error):
        error_dict = {"worker_name" : str(self.config["mbaskool_login"]), "error_desc" : str(error)}
        if self.config["production_server"] : self.telegram_alarm.telegramAlert(error_dict)
    
    def getLink(self , gjob, gdata):
        data = json.loads(gdata.data)
        company_name_list = data["company_name"]
        search_list = deepcopy(data["results"])
        dict_company_name_ticker = {}
        try:
            if not search_list:
                for user_comp_name in company_name_list:
                    for company_name , company_url in self.company_json.items():
                        if user_comp_name and re.search("(?=(" +user_comp_name+ "))", company_name, re.IGNORECASE):
                            company_name_url  = {"company_name": company_name, "site_link": company_url }
                            search_list.extend(self.searchResult(company_name_url, user_comp_name))
        except Exception as e:
            print "\n Error in getCompanyUrl : ", traceback.format_exc()
            self.telegramAlert(e)
        data["search_resources"]["mbaskool"] = search_list
        print json.dumps(search_list, indent=4)
        self.gm_client.submit_job(str(self.worker_names["search_list_accumulator"]), json.dumps(data), background= True)
        
        return json.dumps({})


    def searchResult(self, result_dict, company_name):
        output = []
        matched_company = result_dict["company_name"]
        details = {}
        details["stripped_url"]= ""
        details["site_link"] = result_dict["site_link"]
        details["company_url"] = ""
        details["stripped_url"] = ""
        details["address"] = ""
        details["city"] = ""
        details["country"] = ""
        details["company_name"] = matched_company.lower()
        details["stripped_name"] = self.cln_obj.synonymsMatch(matched_company, True)
        details["stripped_country"] = ""
        details["ticker"] = " "
        details["search_term"] = company_name
        output.append(details)
        return output
        

if __name__ == "__main__":
    ask_obj = MbaSkoolData()
    print "waiting for call..."
    ask_obj.gm_worker.work()

    







