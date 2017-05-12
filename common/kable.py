from __future__ import division
import requests
from bs4 import BeautifulSoup
import json
import time
from math import ceil
import traceback
import re
from helper.cleaner import Cleaner
from helper.country_abbr import nameChanger

data_template = {
    "P_AddressLine1" : "address", 
    "P_Url":"company_url",
    "P_CompanyName": "company_name", 
    "P_TickerSymbol":"ticker", 
    "P_CompanyUrlNode":"site_link",
    "P_city":"city",
    "P_country":"country",
    "P_Id":"pid"
}

def gramMatch(company_name,search_result):
    return True

def transformURL(url):
    corrected_url = url
    if url:
        regexp = re.compile(r'(?:https?://)?(?:www.)?(\w+\.[\w\./=#&]+)')
        corrected_url = re.search(regexp,url).group(1).rstrip('/')
    return corrected_url

def kableCall(s, company_name):
    result = []
    cln_obj = Cleaner()
    try:
        response = s.get("http://intelligence.kable.co.uk/ict-client-prospector/ClientProspectorQuery?DimensionIdNumber=&AppliedDimensions=&SearchTerms={}&SearchByExactWord=false&ExpandMore=&ReturnContracts=false&PageNumber=&RecordsPerPage=&SortKeyName=&SortDirection=&Filters=&CompareFilters=&EqlExpression=&ItEventsRequired=false&MyprospectorId=&GraphList=false".format(company_name))
        result_json = json.loads(response.content)
        records_per_page = result_json["RecordsPerPage"]
        company_count = result_json["TotalProspectorCount"]
        number_of_calls = int(ceil(company_count/records_per_page))
        for i in range(1,number_of_calls + 1):
            if result_json["ClientProspectors"] :
                for company in result_json["ClientProspectors"]:
                    filtered_result = {}
                    filtered_result["stripped_url"] = ""
                    if gramMatch(company_name, company["ClientProspectorProperties"]["P_CompanyName"]):
                        for key in data_template:
                            if key in company["ClientProspectorProperties"].keys():
                                filtered_result[data_template[key]] = str(company["ClientProspectorProperties"][key].encode("utf-8")).lower()
                            else:
                                    filtered_result[data_template[key]] = ""
                        #transform the URL
                        filtered_result["company_url"] = transformURL(filtered_result["company_url"])
                           
                        #correct the result
                        if "address" in filtered_result.keys() and filtered_result['address']:
                            for key in ["P_city","P_state","P_country"]:
                                if key in company["ClientProspectorProperties"].keys():
                                    filtered_result['address'] = filtered_result['address'] + "," + str(company["ClientProspectorProperties"][key].encode("utf-8")).lower()
                        if str(filtered_result["company_url"]):
                            tmp = re.search(r'(?:https?:\/\/)?(?:www.)?(\w+\.[\w\.\/]+)', str(filtered_result["company_url"].encode("utf-8")))
                            if tmp:
                                filtered_result["stripped_url"] = tmp.group(1)
                        filtered_result["stripped_name"] = cln_obj.synonymsMatch(str(filtered_result["company_name"]), True)
                        filtered_result["stripped_country"] = nameChanger(filtered_result["country"])
                        #add page number
                        filtered_result['result_page'] = result_json["PageNumber"]
                        filtered_result["search_term"] = company_name
                        result.append(filtered_result)                        
            response = s.get("http://intelligence.kable.co.uk/ict-client-prospector/ClientProspectorQuery?DimensionIdNumber=&AppliedDimensions=&SearchTerms={}&SearchByExactWord=false&ExpandMore=&ReturnContracts=false&PageNumber={}&RecordsPerPage=&SortKeyName=&SortDirection=&Filters=&CompareFilters=&EqlExpression=&ItEventsRequired=false&MyprospectorId=&GraphList=false".format(company_name,i+1))
            result_json = json.loads(response.content)
    except Exception,e:
        print "Error While reaching sources :: ", traceback.print_exc()
    return result
            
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

