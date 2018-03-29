import json
import traceback
import requests
from bs4 import BeautifulSoup
from copy import deepcopy
import gearman
from helper.cleaner import Cleaner
from common.get_proxy import GetProxyClass
from tatabot.telegram_alarm.telegram_alarm import TelegramAlarm

class GetReutersData(object):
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
        self.gm_worker.register_task(str(self.config["reuters_login"]), self.getCompanyTicker)
        self.telegram_alarm = TelegramAlarm()

    def telegramAlert(self,error):
        error_dict = {"worker_name" : str(self.config["reuters_login"]), "error_desc" : str(error)}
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
                    get_data = requests.get("http://in.reuters.com/finance/stocks/lookup?searchType=any&comSortBy=marketcap&sortBy=&dateRange=&search="+comp_name, proxies =self.proxy_dict)
                    soup = BeautifulSoup(get_data.text, "lxml")

                    try:
                        DataGrid=soup.find('table')
                        if DataGrid:
                            for tabel_data in DataGrid.findAll('tr'):
                                all_td = tabel_data.findAll('td')
                                if all_td:
                                    company_name = all_td[0].text
                                    company_ticker = all_td[1].text
                                    if set(comp_name.lower().split()).intersection(company_name.lower().split()):
                                        if not company_name in dict_company_name_ticker:
                                            dict_company_name_ticker[company_name] = [company_ticker]
                                        else:
                                            dict_company_name_ticker[company_name].append(company_ticker)

                        intermediate_results = self.searchResult(dict_company_name_ticker, comp_name)
                        search_list.extend(intermediate_results)
                    except Exception as e:
                        print "\n Error in dictNameComp : ", traceback.format_exc()
                        self.telegramAlert(e)

                search_list = sorted(search_list, key=lambda x: (len(x['company_name']),x["company_name"]))
                print "printing first 10 search results..."
                print json.dumps(map(lambda x:x["company_name"],search_list)[:10], indent=4)
        except Exception as e:
            print "\n Error in getCompanyUrl : ", traceback.format_exc()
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
