import re
import json
import gearman
import traceback
from copy import deepcopy
from pprint import pprint
from helper.cleaner import Cleaner
from common.mongo_get_store import MongoGetStore
from tatabot.telegram_alarm.telegram_alarm import TelegramAlarm

class MbaSkoolData(object):
    def __init__(self):
        self.cln_obj = Cleaner()
        self.mongo_obj = MongoGetStore()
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
        companies_list = data["companies_list"]
        print "\ncompany_list: ", map(lambda x:x["SFAccounts_Name"],companies_list)
        search_list = {}
        try:
            for company_entity in companies_list:
                print "Getting search results for: ", company_entity["SFAccounts_Name"]
                link_list = []
                for search_name in company_entity["search_names"]:
                    print "\tSearch term: ", search_name
                    for company_name, company_url in self.company_json.items():
                        if search_name and company_url and self.gramMatch(search_name, company_name):
                            company_name_url = {"company_name": company_name, "site_link": company_url}
                            link_list.append(self.generate_search_dict(company_name_url, search_name))

                intermediate_results = {x["site_link"]["mbaskool"]:x for x in link_list}.values()
                intermediate_results = sorted(intermediate_results, key=lambda x: (len(x['company_name']),x["company_name"]))
                if company_entity["SFAccounts_Name"] not in search_list:
                    search_list[company_entity["SFAccounts_Name"]] = intermediate_results
                    self.mongo_obj.save_crawlers_search("mbaskool", company_entity["SFAccounts_Name"], intermediate_results)

                print "printing first 5 search results..."
                pprint({key: map(lambda x:(x["company_name"],x["site_link"].get("mbaskool","")),values[:5]) for key, values in search_list.items()})
        except Exception as e:
            print "\n Error in getCompanyUrl : ", traceback.format_exc()
            self.telegramAlert(e)
        data["search_resources"]["mbaskool"] = search_list
        data["crawler_name"] = "mbaskool"
        self.gm_client.submit_job(str(self.worker_names["search_list_accumulator"]), json.dumps(data), background= True)
        print "Data sent"
        print "------"*20
        return json.dumps({})

    def generate_search_dict(self, result_dict, company_name):
        matched_company = result_dict["company_name"]
        details = deepcopy(self.empty_comp_dict)
        details["company_name"] = matched_company.lower()
        details["stripped_name"] = self.cln_obj.synonymsMatch(matched_company, True)
        details["search_term"] = company_name
        details["site_link"]["mbaskool"] = result_dict["site_link"]
        return details

    def gramMatch(self, company_name,search_result):
        flag = False
        company_name = company_name.strip().lower()
        cleaned_company_name = re.sub(' +',' ', re.sub('[^A-Za-z0-9 -&]', '', company_name))
        pattern = r'\b' + re.escape(company_name) + r'\b'
        cleaned_pattern = r'(\b|\s)' + re.escape(cleaned_company_name) + r'(\b|\s)'
        if re.search(pattern,search_result, re.IGNORECASE) or re.search(cleaned_pattern,re.sub(' +',' ', re.sub('[^A-Za-z0-9 -&]', '', search_result)), re.IGNORECASE):
            flag = True
        return flag

if __name__ == "__main__":
    ask_obj = MbaSkoolData()
    print "waiting for call..."
    ask_obj.gm_worker.work()
