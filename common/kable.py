from __future__ import division
import requests, pickle
from bs4 import BeautifulSoup
import json
import time
from math import ceil
import traceback
import re
import gearman
from helper.cleaner import Cleaner
from helper.country_abbr import nameChanger
from common.get_proxy import GetProxyClass
from tatabot.telegram_alarm.telegram_alarm import TelegramAlarm
from copy import deepcopy

class KableLogin(object):
    def __init__(self):
        self.data_template = {
            "P_AddressLine1" : "address", 
            "P_Url":"company_url",
            "P_CompanyName": "company_name", 
            "P_TickerSymbol":"ticker", 
            "P_CompanyUrlNode":"site_link",
            "P_city":"city",
            "P_country":"country",
            "P_Id":"pid"
        }
        self.cln_obj = Cleaner()
        self.proxy_dict = GetProxyClass().getProxy()
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.config["kable_login"]),self.kableCall)
        self.telegram_alarm = TelegramAlarm()
        

    def telegramAlert(self,error):
        error_dict = {"worker_name" : str(self.config["kable_login"]), "error_desc" : str(error)}
        if self.config["production_server"] : self.telegram_alarm.telegramAlert(error_dict)
    
    def gramMatch(self, company_name,search_result):
        return True
    
    def transformURL(self, url):
        corrected_url = url
        if url:
            regexp = re.compile(r'(?:https?://)?(?:www\.)?(.+)')
            match = re.search(regexp,url)
            if match: 
                corrected_url = match.group(1).rstrip('/')
        return corrected_url
    
    def kableCall(self, job, gearman_job):
        data = json.loads(gearman_job.data)
        print "Data request!!!"
        company_name_list = data["company_name"]
        result = deepcopy(data["results"])
        s = pickle.loads(data["req_objects"]["req_obj_kable"])
        # result = []
        try:
            
            if not result:
                for company_name in company_name_list:
                    response = s.get("https://technology.globaldata.com/ict-client-prospector/ClientProspectorQuery?DimensionIdNumber=&AppliedDimensions=&SearchTerms={}&SearchByExactWord=false&ExpandMore=&ReturnContracts=false&PageNumber=&RecordsPerPage=&SortKeyName=&SortDirection=&Filters=&CompareFilters=&EqlExpression=&ItEventsRequired=false&MyprospectorId=&GraphList=false".format(company_name), proxies = self.proxy_dict)
        
                    result_json = json.loads(response.content)
                    records_per_page = result_json["RecordsPerPage"]
                    company_count = result_json["TotalProspectorCount"]
                    number_of_calls = int(ceil(company_count/records_per_page))
                    for i in range(1,number_of_calls + 1):
                        if i > 3:
                            break
                        if result_json["ClientProspectors"] :
                            for company in result_json["ClientProspectors"]:
                                filtered_result = {}
                                filtered_result["stripped_url"] = ""
                                if self.gramMatch(company_name, company["ClientProspectorProperties"]["P_CompanyName"]):
                                    for key in self.data_template:
                                        if key in company["ClientProspectorProperties"].keys():
                                            filtered_result[self.data_template[key]] = str(company["ClientProspectorProperties"][key].encode("utf-8")).lower()
                                        else:
                                                filtered_result[self.data_template[key]] = ""
                                    #transform the URL
                                    # filtered_result["company_url"] = transformURL(filtered_result["company_url"])
                                       
                                    #correct the result
                                    if "address" in filtered_result.keys() and filtered_result['address']:
                                        for key in ["P_city","P_state","P_country"]:
                                            if key in company["ClientProspectorProperties"].keys():
                                                filtered_result['address'] = filtered_result['address'] + "," + str(company["ClientProspectorProperties"][key].encode("utf-8")).lower()
                                    filtered_result["stripped_url"] = self.transformURL(filtered_result["company_url"])
                                    filtered_result["stripped_name"] = self.cln_obj.synonymsMatch(str(filtered_result["company_name"]), True)
                                    filtered_result["stripped_country"] = nameChanger(filtered_result["country"])
                                    #add page number
                                    filtered_result['result_page'] = result_json["PageNumber"]
                                    filtered_result["search_term"] = company_name
                                    result.append(filtered_result)
        
                        response = s.get("https://technology.globaldata.com/ict-client-prospector/ClientProspectorQuery?DimensionIdNumber=&AppliedDimensions=&SearchTerms={}&SearchByExactWord=false&ExpandMore=&ReturnContracts=false&PageNumber={}&RecordsPerPage=&SortKeyName=&SortDirection=&Filters=&CompareFilters=&EqlExpression=&ItEventsRequired=false&MyprospectorId=&GraphList=false".format(company_name,i+1), proxies = self.proxy_dict)
                        result_json = json.loads(response.content)
                
                # print result
        except Exception,e:
            print "Error While reaching sources :: ", traceback.print_exc()
            self.telegramAlert(e)
        print "Data send!!!!"
        
        data["search_resources"]["kable"] = result
        self.gm_client.submit_job(str(self.worker_names["search_list_accumulator"]), json.dumps(data), background= True)
        return json.dumps({})
  
  
if __name__=='__main__':
    obj = KableLogin()
    obj.gm_worker.work()

# 
# print response
# print dir(response)
# open("newpage.html","w").write(response.content)
# driver = webdriver.Chrome()
# driver.get('https://my.insideview.com/iv/launchPad.do?from=login&dum=true&remember_login=true')
# driver.find_element_by_xpath('/html/body/div[1]/div[2]/div/form/div/div[1]/div[2]/div[1]/div[1]/table/tbody/tr[1]/td[2]/input').send_keys('Pritesh.saparia@tatacommunications.com')
# driver.find_element_by_xpath('/html/body/div[1]/div[2]/div/form/div/div[1]/div[2]/div[1]/div[1]/table/tbody/tr[2]/td[2]/input').send_keys('$Allthebest2017')
# driver.find_element_by_xpath('/html/body/div[1]/div[2]/div/form/div/div[1]/div[2]/div[1]/div[1]/div[2]/input').click()
# time.sleep(5)
# driver.find_element_by_xpath('/html/body/div[9]/div/div[2]').click()
# time.sleep(5)
# driver.find_element_by_xpath('//*[@id="global_search"]').send_keys('genpact')
# driver.find_element_by_class_name('searchButton fa fa-search').click()

