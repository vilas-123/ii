import json
import traceback
from bs4 import BeautifulSoup
from copy import deepcopy
import gearman
from pprint import pprint
from helper.cleaner import Cleaner
from common.network_IO_requests import Helper
from common.mongo_get_store import MongoGetStore
from tatabot.telegram_alarm.telegram_alarm import TelegramAlarm

class GetReutersData(Helper):
    def __init__(self):
        super(GetReutersData, self).__init__()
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
        self.gm_worker.register_task(str(self.config["reuters_login"]), self.getCompanyTicker)
        self.telegram_alarm = TelegramAlarm()


    def storeInMongo(self,company_data,timestamp):
        try:
            data_to_mongo = {
                "operation" : "storeNameResolution",
                "collection_name" : "nameresolution_fizzle" ,
                "SFAccounts_Name" :  company_data["SFAccounts_Name"],
                "SFAccounts_Id" : company_data["SFAccounts_Id"],
                "crawl_timestamp" : str(timestamp),
                "source_name" : "reuters"
                    }
            stored_data = json.loads(self.gm_client.submit_job('mongo_writer', json.dumps(data_to_mongo),background = False).result)
            if not stored_data:
                print ("FAILED TO SAVE IN MONGO")
        except Exception:
            print traceback.format_exc()

    def telegramAlert(self,error):
        error_dict = {"worker_name" : str(self.config["reuters_login"]), "error_desc" : str(error)}
        if self.config["production_server"] : self.telegram_alarm.telegramAlert(error_dict)

    def getCompanyTicker(self , gjob, gdata):
        data = json.loads(gdata.data)
        companies_list = data["companies_list"]
        print "\ncompany_list: ", map(lambda x:x["SFAccounts_Name"],companies_list)
        search_list = {}
        try:
            for company_entity in companies_list:
                print "Getting search resuls for: ", company_entity["SFAccounts_Name"]
                dict_company_name_ticker = {}
                for search_name in company_entity["search_names"]:
                    print "\tSearch term: ", search_name
                    url = "http://in.reuters.com/finance/stocks/lookup?searchType=any&comSortBy=marketcap&sortBy=&dateRange=&search="+search_name
                    _, status_code, response = self.requestHandler("reuters", url)
                    if status_code != 200:
                        print "Session Expired..", status_code
                        self.storeInMongo(company_entity,data.get("timestamp",""))

                    if status_code == 200:
                        soup = BeautifulSoup(response, "lxml")
                        DataGrid = soup.find('table')
                        if DataGrid:
                            for tabel_data in DataGrid.findAll('tr'):
                                all_td = tabel_data.findAll('td')
                                if all_td:
                                    company_name = all_td[0].text
                                    company_ticker = all_td[1].text
                                    if set(search_name.lower().split()).intersection(company_name.lower().split()):
                                        if company_name not in dict_company_name_ticker:
                                            dict_company_name_ticker[company_name] = [company_ticker]
                                        else:
                                            dict_company_name_ticker[company_name].append(company_ticker)

                intermediate_results = self.searchResult(dict_company_name_ticker, search_name)
                intermediate_results = sorted(intermediate_results, key=lambda x: (len(x['company_name']),x["company_name"]))
                if company_entity["SFAccounts_Name"] not in search_list:
                    search_list[company_entity["SFAccounts_Name"]] = intermediate_results
                    self.mongo_obj.save_crawlers_search("reuters", company_entity["SFAccounts_Name"], intermediate_results)

            print "printing first 10 search results..."
            pprint({key: map(lambda x:(x["company_name"],x["city"],x["country"]),values[:5]) for key, values in search_list.items()})
        except Exception as e:
            print "\n Error in getCompanyUrl : ", traceback.format_exc(), e
        data["search_resources"]["reuters"] = search_list
        data["crawler_name"] = "reuters"
        self.gm_client.submit_job(str(self.worker_names["search_list_accumulator"]), json.dumps(data), background= True)
        print "Data sent"
        print "------"*20
        return json.dumps({})


    def searchResult(self, result_dict, company_name):
        output = []
        for company, ticker_list in result_dict.items():
            try:
                details = deepcopy(self.empty_comp_dict)
                details["company_name"] = company.lower()
                details["stripped_name"] = self.cln_obj.synonymsMatch(company, True)
                details["ticker"] = ",".join(ticker_list)
                details["search_term"] = company_name
                output.append(details)
            except Exception as e:
                print "Error in searchResult",e
        return output


if __name__ == "__main__":
    ask_obj = GetReutersData()
    ask_obj.gm_worker.work()
    # ask_obj.getCompanyUrl("Daimler")
    # ask_obj.getOverview()
