import json
import re
import traceback
from copy import deepcopy
import gearman
from helper.cleaner import Cleaner
from common.get_proxy import GetProxyClass
from tatabot.telegram_alarm.telegram_alarm import TelegramAlarm

class MbaSkoolData(object):
    def __init__(self):
        self.proxy_dict = GetProxyClass().getProxy()
        self.cln_obj = Cleaner()
        with open("web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        with open("./common/empty_comp_dict.json") as f:
            self.empty_comp_dict = json.load(f)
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
        print "\ncompany_list: ", company_name_list
        try:
            if not search_list:
                for user_comp_name in company_name_list:
                    for company_name , company_url in self.company_json.items():
                        if user_comp_name and re.search("(?=(" +user_comp_name+ "))", company_name, re.IGNORECASE):
                            company_name_url  = {"company_name": company_name, "site_link": company_url }

                            intermediate_results = self.searchResult(company_name_url, user_comp_name)
                            search_list.extend(intermediate_results)

                search_list = sorted(search_list, key=lambda x: (len(x['company_name']),x["company_name"]))
                print "printing first 10 search results..."
                print json.dumps(map(lambda x:x["company_name"],search_list)[:10], indent=4)
        except Exception as e:
            print "\n Error in getCompanyUrl : ", traceback.format_exc()
            self.telegramAlert(e)
        data["search_resources"]["mbaskool"] = search_list
        self.gm_client.submit_job(str(self.worker_names["search_list_accumulator"]), json.dumps(data), background= True)
        print "Data sent"
        print "------"*20
        return json.dumps({})

    def searchResult(self, result_dict, company_name):
        output = []
        try:
            matched_company = result_dict["company_name"]
            details = deepcopy(self.empty_comp_dict)
            details["company_name"] = matched_company.lower()
            details["stripped_name"] = self.cln_obj.synonymsMatch(matched_company, True)
            details["search_term"] = company_name
            mbaskool_link = result_dict["site_link"]
            if mbaskool_link: details["site_link"]["mbaskool"] = mbaskool_link
            output.append(details)
        except Exception as e:
            print "Error in searchResult", e
        return output

if __name__ == "__main__":
    ask_obj = MbaSkoolData()
    print "waiting for call..."
    ask_obj.gm_worker.work()
