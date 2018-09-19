import re
import json
import gearman
import traceback
from pprint import pprint
from copy import deepcopy
from bs4 import BeautifulSoup
from helper.cleaner import Cleaner
from helper.country_abbr import nameChanger
from common.network_IO_requests import Helper
from common.mongo_get_store import MongoGetStore
from tatabot.telegram_alarm.telegram_alarm import TelegramAlarm

class CompanyData(Helper):

        def __init__(self):
            super(CompanyData, self).__init__()
            self.cln_obj = Cleaner()
            self.mongo_obj = MongoGetStore()
            with open("web/config.json") as filename:
                    self.config = json.load(filename)
            with open("./common/worker_name.config") as worker_names:
                    self.worker_names = json.load(worker_names)
            with open("./geographic/countries.json") as f:
                    self.country_names = map(lambda x:x.lower(),json.load(f))
            with open("./common/empty_comp_dict.json") as f:
                self.empty_comp_dict = json.load(f)
            self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
            self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
            self.gm_worker.register_task(str(self.config["corporate_login"]), self.company_links)
            self.telegram_alarm = TelegramAlarm()

        def telegramAlert(self,error):
            error_dict = {"worker_name" : str(self.config["corporate_login"]), "error_desc" : str(error)}
            if self.config["production_server"] : self.telegram_alarm.telegramAlert(error_dict)

        def company_links(self, gjob, gdata):
            print "call received"
            data = json.loads(gdata.data)
            # search_list = deepcopy(data["results"])
            companies_list = data["companies_list"]
            company_name_list = list(set(map(lambda x:x["search_name"], companies_list)))
            print "\ncompany_list: ", company_name_list
            search_list = {}
            try:
                if not search_list:
                    for search_name in company_name_list:
                        print "Getting search results for: ", search_name
                        url = "http://www.corporateinformation.com/Company-Search.aspx?s="+search_name+""
                        _, status_code, response = self.requestHandler("corporate_info", url, timeout=30)
                        if status_code == 200:
                            soup = BeautifulSoup(response, 'lxml')
                            table = soup.find_all("table", id=re.compile(r"CPH1_dlCompanySearchResults"))
                            link_list = []
                            for elements in table:
                                rows = elements.find_all("a")
                                for item in rows:
                                    a_tag = item.get("href")
                                    link = "http://www.corporateinformation.com/"+a_tag+""
                                    if item.text:
                                        temp_dct = {
                                                "company_name": item.text,
                                                "site_link": link
                                        }
                                        link_list.append(temp_dct)

                            intermediate_results = self.searchResult(link_list, search_name)
                            #TO GET DISTINCT SORTED RESULTS
                            intermediate_results = {i["company_name"]:i for i in intermediate_results}.values()
                            intermediate_results = sorted(intermediate_results, key=lambda x: (len(x['company_name']),x["company_name"]))
                            search_list[search_name] = intermediate_results
                            self.mongo_obj.save_crawlers_search("corporate", search_name, intermediate_results)

                    print "printing first 5 search results..."
                    pprint({key: map(lambda x:(x["company_name"],x["city"],x["country"]),values[:5]) for key, values in search_list.items()})
            except Exception as e:
                print "\n Error in company_links : ", traceback.format_exc(), e
                self.telegramAlert(e)
            data["search_resources"]["corporate"] = search_list
            self.gm_client.submit_job(str(self.worker_names["search_list_accumulator"]), json.dumps(data), background= True)
            print "Data sent"
            print "------"*20
            return json.dumps({})

        def searchResult(self, result_dict, company_name):
            output = []
            for each in result_dict:
                try:
                    details = deepcopy(self.empty_comp_dict)
                    ticker_names = filter(lambda x:x.isupper(),re.findall(r"\((.+?)\)",each["company_name"]))
                    without_bracket_name = re.sub(r'\s+',' ',re.sub(r'\(.+?\)',' ',each["company_name"].lower()))
                    splitted_name = without_bracket_name.split("-")
                    if len(splitted_name)>1 and splitted_name[-1].strip().lower() in self.country_names:
                        details["country"] = splitted_name[-1].strip().lower()
                        details["stripped_country"] = nameChanger(details["country"])
                        without_bracket_name = splitted_name[0].strip().lower()
                    details["company_name"] = without_bracket_name.strip().lower()
                    details["stripped_name"] = self.cln_obj.synonymsMatch(details["company_name"], True)
                    details["search_term"] = company_name
                    details["ticker"] = ", ".join(ticker_names).strip().lower()
                    corporate_link = each["site_link"]
                    _, status_code, response = self.requestHandler("corporate_info", corporate_link)
                    if status_code == 200:
                        details["site_link"]["corporate"] = corporate_link
                        output.append(details)
                except Exception as e:
                    print "Error in searchResult",e
            return output

if __name__ == '__main__':
        obj = CompanyData()
        obj.gm_worker.work()
