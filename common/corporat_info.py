from bs4 import BeautifulSoup, Tag
import requests
import traceback
import gearman
import json
import re
from helper.cleaner import Cleaner
from helper.country_abbr import nameChanger
from common.get_proxy import GetProxyClass
# from html_table_extractor.extractor import Extractor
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
                self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
                self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
                self.gm_worker.register_task(str(self.config["corporate_login"]), self.company_links)
                self.telegram_alarm = TelegramAlarm()

        def telegramAlert(self,error):
                error_dict = {"worker_name" : str(self.config["corporate_login"]), "error_desc" : str(error)}
                if self.config["production_server"] : self.telegram_alarm.telegramAlert(error_dict)
        
        def company_links(self, gjob, gdata):
                link_list = []
                data = json.loads(gdata.data)
                search_list = deepcopy(data["results"])
                company_name_list = data["company_name"]
                try:
                    if not search_list:
                        for search_company in company_name_list:
                                url = "http://www.corporateinformation.com/Company-Search.aspx?s="+search_company+""
                                page = requests.get(url, proxies=self.proxy_dict).text
                                #print page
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
                                search_list.extend(self.searchResult(link_list, search_company))
                        
                except Exception as e:
                     print "\n Error in company_links : ", traceback.format_exc()
                     self.telegramAlert(e)
                print json.dumps(search_list, indent=4)
                data["search_resources"]["corporate"] = search_list
                self.gm_client.submit_job(str(self.worker_names["search_list_accumulator"]), json.dumps(data), background= True)
                
                return json.dumps({})
        
        def searchResult(self, result_dict, company_name):
                output = []
                for each in result_dict:
                        details = {}
                        details["stripped_url"]= ""
                        details["site_link"] = each["site_link"]
                        details["company_url"] = ""
                        details["stripped_url"] = ""
                        details["address"] = ""
                        details["city"] = ""
                        details["country"] = ""
                        details["company_name"] = each["company_name"].lower()
                        details["stripped_name"] = self.cln_obj.synonymsMatch(each["company_name"], True)
                        details["stripped_country"] = ""
                        details["ticker"] = ""
                        details["search_term"] = company_name
                        output.append(details)
                return output
        


if __name__ == '__main__':
        obj = CompanyData()
        obj.gm_worker.work()
    
