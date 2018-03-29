import json
import traceback
import requests
from copy import deepcopy
import gearman
from helper.cleaner import Cleaner
from common.get_proxy import GetProxyClass
from tatabot.telegram_alarm.telegram_alarm import TelegramAlarm

class GetYahooFinanceData(object):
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
        self.gm_worker.register_task(str(self.config["yahoo_finance_login"]), self.getCompanyTicker)
        self.telegram_alarm = TelegramAlarm()

    def telegramAlert(self,error):
        error_dict = {"worker_name" : str(self.config["yahoo_finance_login"]), "error_desc" : str(error)}
        if self.config["production_server"] : self.telegram_alarm.telegramAlert(error_dict)

    def getCompanyTicker(self , gjob, gdata):
        data = json.loads(gdata.data)
        company_name_list = data["company_name"]
        search_list = deepcopy(data["results"])
        print "\ncompany_list: ", company_name_list
        try:
            if not search_list:
                for comp_name in company_name_list:
                    dict_company_name_ticker = {}
                    try:
                        # comp_name = "tcs"
                        company_data = requests.get('https://in.finance.yahoo.com/_finance_doubledown/api/resource/searchassist;searchTerm='+comp_name , proxies =self.proxy_dict ,timeout = 5)
                        company_name = []
                        company_symbols = []
                        result_list = []
                        comp_details =  company_data.json()
                        list_compName_symbols =  comp_details["items"]
                        for comp_details in list_compName_symbols:
                            dict_company_name_ticker= {"comp":comp_details["name"].strip().lower() , "symbol":comp_details["symbol"]}
                            result_list.append(dict_company_name_ticker)
                        result_list = self.mergeResults(result_list)

                        intermediate_results = self.searchResult(result_list, comp_name)
                        search_list.extend(intermediate_results)
                    except Exception as e:
                        print "\n Error in dictNameComp : ", traceback.format_exc()
                        self.telegramAlert(e)
                search_list = sorted(search_list, key=lambda x: (len(x['company_name']),x["company_name"]))
                print "printing first 10 search results..."
                print json.dumps(map(lambda x:x["company_name"],search_list)[:10], indent=4)
        except Exception as e:
            print "\n Error in getCompanyUrl : ", traceback.format_exc()
            self.telegramAlert(e)
        data["search_resources"]["yahoo_finance"] = search_list
        self.gm_client.submit_job(str(self.worker_names["search_list_accumulator"]), json.dumps(data), background= True)
        print "Data sent"
        print "------"*20
        return json.dumps({})

    def searchResult(self , result_list , comp_name):
        output = []
        for company in result_list:
            try:
                details = deepcopy(self.empty_comp_dict)
                details["company_name"] = company["comp"].lower()
                details["stripped_name"] = self.cln_obj.synonymsMatch(company["comp"].lower(), True)
                details["ticker"] = company["symbol"]
                details["search_term"] = comp_name
                output.append(details)
            except Exception as e:
                print "Error in searchResult",e
        return output

    def mergeResults(self, res_list):
        comp_names = [each["comp"].lower().strip() for each in res_list]
        comp_names = list(set(comp_names))
        final_res_list = []
        for each_name in comp_names:
            same_comp_list = filter(lambda x:x["comp"] == each_name, res_list)
            comp_dict = {
                "comp": each_name,
                "symbol": ",".join([each["symbol"] for each in same_comp_list])
            }
            final_res_list.append(comp_dict)
        return final_res_list

if __name__ == "__main__":
    ask_obj = GetYahooFinanceData()
    ask_obj.gm_worker.work()
    # ask_obj.getCompanyUrl("Daimler")
    # ask_obj.getCompanyTicker()
