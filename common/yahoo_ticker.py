import json
import gearman
import traceback
from copy import deepcopy
from pprint import pprint
from helper.cleaner import Cleaner
from common.network_IO_requests import Helper
from common.mongo_get_store import MongoGetStore
from tatabot.telegram_alarm.telegram_alarm import TelegramAlarm

class GetYahooFinanceData(Helper):

    def __init__(self):
        super(GetYahooFinanceData, self).__init__()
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
        self.gm_worker.register_task(str(self.config["yahoo_finance_login"]), self.getCompanyTicker)
        self.telegram_alarm = TelegramAlarm()

    def telegramAlert(self,error):
        error_dict = {"worker_name" : str(self.config["yahoo_finance_login"]), "error_desc" : str(error)}
        if self.config["production_server"] : self.telegram_alarm.telegramAlert(error_dict)

    def storeInMongo(self,company_data,timestamp):
        try:
            data_to_mongo = {
                "operation" : "storeNameResolution",
                "collection_name" : "nameresolution_fizzle" ,
                "SFAccounts_Name" :  company_data["SFAccounts_Name"],
                "SFAccounts_Id" : company_data["SFAccounts_Id"],
                "crawl_timestamp" : str(timestamp),
                "source_name" : "yahoo_finance"
                    }
            stored_data = json.loads(self.gm_client.submit_job('mongo_writer', json.dumps(data_to_mongo),background = False).result)
            if not stored_data:
                print ("FAILED TO SAVE IN MONGO")
        except Exception:
            print traceback.format_exc()
    
    
    def getCompanyTicker(self , gjob, gdata):
        data = json.loads(gdata.data)
        companies_list = data["companies_list"]
        print "\ncompany_list: ", map(lambda x:x["SFAccounts_Name"],companies_list)
        search_list = {}
        headers = {
            "accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8",
            "accept-encoding": "gzip, deflate, br",
            "accept-language": "en-GB,en-US;q=0.9,en;q=0.8",
            "user-agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/63.0.3239.108 Safari/537.36"
            }
        try:
            for company_entity in companies_list:
                print "\nGetting search results for: ", company_entity["SFAccounts_Name"]
                result_list = []
                for search_name in company_entity["search_names"]:
                    print "\tSearch term: ", search_name
                    dict_company_name_ticker = {}
                    url = 'https://in.finance.yahoo.com/_finance_doubledown/api/resource/searchassist;searchTerm='+search_name
                    _, status_code, comp_details = self.requestHandler("yahoo_finance", url, timeout=10, type_json=True, headers=headers)
                    if status_code != 200:
                        print "Session Expired..", status_code
                        self.storeInMongo(company_entity,data.get("timestamp",""))
                    
                    
                    if status_code == 200 and comp_details.get("items",[]):
                        list_compName_symbols = comp_details["items"]
                        for comp_details in list_compName_symbols:
                            dict_company_name_ticker= {"comp":comp_details["name"].strip().lower() , "symbol":comp_details["symbol"]}
                            result_list.append(dict_company_name_ticker)

                result_list = self.mergeResults(result_list)
                intermediate_results = self.searchResult(result_list, search_name)
                intermediate_results = sorted(intermediate_results, key=lambda x: (len(x['company_name']),x["company_name"]))
                if company_entity["SFAccounts_Name"] not in search_list:
                    search_list[company_entity["SFAccounts_Name"]] = intermediate_results
                    self.mongo_obj.save_crawlers_search("yahoo_finance", company_entity["SFAccounts_Name"], intermediate_results)

            print "printing first 5 search results..."
            pprint({key: map(lambda x:(x["company_name"],x["ticker"]),values[:5]) for key, values in search_list.items()})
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
