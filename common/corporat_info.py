from bs4 import BeautifulSoup
import requests
import traceback
import gearman
import json
import re
from helper.cleaner import Cleaner
from common.get_proxy import GetProxyClass
from helper.country_abbr import nameChanger
from tatabot.telegram_alarm.telegram_alarm import TelegramAlarm
from copy import deepcopy

class CompanyData(object):

        def __init__(self):
            self.proxy_dict = GetProxyClass().getProxy()
            self.cln_obj = Cleaner()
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
            link_list = []
            data = json.loads(gdata.data)
            search_list = deepcopy(data["results"])
            company_name_list = data["company_name"]
            print "\ncompany_list: ", company_name_list
            try:
                if not search_list:
                    for search_company in company_name_list:
                        url = "http://www.corporateinformation.com/Company-Search.aspx?s="+search_company+""
                        page = requests.get(url, proxies=self.proxy_dict).text
                        soup = BeautifulSoup(page, 'lxml')
                        table = soup.find_all("table", id=re.compile(r"CPH1_dlCompanySearchResults"))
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

                        intermediate_results = self.searchResult(link_list, search_company)
                        search_list.extend(intermediate_results)

                    #TO GET DISTINCT SORTED RESULTS
                    search_list = {i["company_name"]:i for i in search_list}.values()
                    search_list = sorted(search_list, key=lambda x: (len(x['company_name']),x["company_name"]))
                    print "printing first 10 search results..."
                    print json.dumps(map(lambda x:x["company_name"],search_list)[:10], indent=4)
            except Exception as e:
                print "\n Error in company_links : ", traceback.format_exc()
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
                    response = requests.get(corporate_link, proxies=self.proxy_dict, timeout=5)
                    if "status_code" in dir(response) and response.status_code == 200:
                        details["site_link"]["corporate"] = corporate_link
                        output.append(details)
                except Exception as e:
                    print "Error in searchResult",e
            return output

if __name__ == '__main__':
        obj = CompanyData()
        obj.gm_worker.work()
