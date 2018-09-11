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

    def telegramAlert(self,error):
        error_dict = {"worker_name" : str(self.config["reuters_login"]), "error_desc" : str(error)}
        if self.config["production_server"] : self.telegram_alarm.telegramAlert(error_dict)

    def getCompanyTicker(self , gjob, gdata):
        data = json.loads(gdata.data)
        companies_list = data["companies_list"]
        company_name_list = list(set(map(lambda x:x["search_name"], companies_list)))
        print "\ncompany_list: ", company_name_list
        # search_list = deepcopy(data["results"])
        search_list = {}
        try:
            if not search_list:
                for search_name in company_name_list:
                    print "Getting search results for: ", search_name
                    dict_company_name_ticker = {}
                    url = "http://in.reuters.com/finance/stocks/lookup?searchType=any&comSortBy=marketcap&sortBy=&dateRange=&search="+search_name
                    _, status_code, response = self.requestHandler("reuters", url)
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
                                        if not company_name in dict_company_name_ticker:
                                            dict_company_name_ticker[company_name] = [company_ticker]
                                        else:
                                            dict_company_name_ticker[company_name].append(company_ticker)

                        intermediate_results = self.searchResult(dict_company_name_ticker, search_name)
                        intermediate_results = sorted(intermediate_results, key=lambda x: (len(x['company_name']),x["company_name"]))
                        search_list[search_name] = intermediate_results
                        self.mongo_obj.save_crawlers_search("reuters", search_name, intermediate_results)

                print "printing first 10 search results..."
                pprint({key: map(lambda x:(x["company_name"],x["city"],x["country"]),values[:5]) for key, values in search_list.items()})
        except Exception as e:
            print "\n Error in getCompanyUrl : ", traceback.format_exc(), e
        data["search_resources"]["reuters"] = search_list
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
