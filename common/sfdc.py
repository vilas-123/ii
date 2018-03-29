import json
import traceback
from copy import deepcopy
from pymongo import MongoClient
import gearman
from helper.cleaner import Cleaner
from common.get_proxy import GetProxyClass
from tatabot.telegram_alarm.telegram_alarm import TelegramAlarm

class SFDCData(object):
    def __init__(self):
        self.proxy_dict = GetProxyClass().getProxy()
        self.cln_obj = Cleaner()
        with open("web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        with open("./common/empty_comp_dict.json") as f:
            self.empty_comp_dict = json.load(f)
        if self.config["mongo_security_flag"]:
            self.mongo_obj = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        else:
            self.mongo_obj = MongoClient()
        self.sfdc_master_data_collection = self.mongo_obj["tata_company_data"]["tata_heatmap_excel_collection"]
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.config["sfdc_login"]), self.getSfdcName)
        self.telegram_alarm = TelegramAlarm()

    def telegramAlert(self,error):
        error_dict = {"worker_name" : str(self.config["sfdc_login"]), "error_desc" : str(error)}
        if self.config["production_server"] : self.telegram_alarm.telegramAlert(error_dict)

    def getSfdcName(self, gjob, gdata):
        print "call received.."
        data = json.loads(gdata.data)
        company_name_list = data["company_name"]
        search_results = deepcopy(data["results"])
        print "\ncompany_list: ", company_name_list
        try:
            return_keys = ["customer_names","sales_group_name","sfdc_name","account_name","quest_sfdc_names"]
            if not search_results:
                for user_comp_name in company_name_list:
                    sfdc_mongo_data = list(self.sfdc_master_data_collection.find({"customer_names":{"$regex":'\\b'+user_comp_name+'\\b',"$options":"i"}},{"_id":0}))
                    if sfdc_mongo_data:
                        sfdc_mongo_data = map(lambda y:dict(filter(lambda x:x[0] in return_keys,y.items())),sfdc_mongo_data)
                        intermediate_results = self.searchResult(user_comp_name, sfdc_mongo_data)
                        search_results.extend(intermediate_results)
                search_results = sorted(search_results, key=lambda x: (len(x['company_name']),x["company_name"]))
        except Exception as e:
            print "\n Error in getSfdcName : ", traceback.format_exc()
            self.telegramAlert(e)
        data["search_resources"]["sfdc"] = search_results
        print json.dumps(search_results, indent=4)
        self.gm_client.submit_job(str(self.worker_names["search_list_accumulator"]), json.dumps(data), background= True)
        print "Data sent"
        print "-----"*20
        return json.dumps({})

    def searchResult(self, search_name, sfdc_data_list):
        output = []
        for sfdc_comp in sfdc_data_list:
            try:
                details = deepcopy(self.empty_comp_dict)
                details["company_name"] = sfdc_comp["customer_names"].lower()
                details["stripped_name"] = self.cln_obj.synonymsMatch(sfdc_comp["customer_names"], True)
                details["search_term"] = search_name
                details["site_link"]["sfdc"] = sfdc_comp
                output.append(details)
            except Exception as e:
                print "Error in searchResult",e
        return output

if __name__ == "__main__":
    ask_obj = SFDCData()
    print "waiting for call..."
    ask_obj.gm_worker.work()
