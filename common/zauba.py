import requests
import traceback
import json
from bs4 import BeautifulSoup, Tag
import re
import gearman
from helper.cleaner import Cleaner
from helper.country_abbr import nameChanger
from common.get_proxy import GetProxyClass
from html_table_extractor.extractor import Extractor
from copy import deepcopy

class companySearchResultsZauba():
    
    def __init__ (self):
        self.company_list = []
        self.proxy_dict = GetProxyClass().getProxy()
        self.cln_obj = Cleaner()
        with open("web/config.json") as filename:
                self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
                self.worker_names = json.load(worker_names)
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.config["zauba_login"]), self.dataCrawler)
    
        
    def dataCrawler(self, gjob, gdata):
        
        '''Extracting list of companies and their site links for the given company name'''
        link_list = []
        data = json.loads(gdata.data)
        search_list = deepcopy(data["results"])
        company_name_list = data["company_name"]
        
        try:
            #check db if not then crawl and make link from db as given below
            # https://www.zaubacorp.com/companysearchresults/F01155
            
            if not search_list:
                for company in company_name_list:
                    url = 'https://www.zaubacorp.com/companysearchresults/'+company
                    request = requests.get(url)
                    soup = BeautifulSoup(request.content,'lxml')
                    table_data = soup.find("table",{"id":"results"})
                    table_rows = table_data.findAll("tr")
                    
                    for each_row in table_rows[1:]:
                        company_dict = {}
                        row_soup = BeautifulSoup(each_row.encode('utf-8'),'lxml')
                        for each_link in row_soup.findAll('a',href=True,text=True):
                            link_text = each_link['href'].strip()
                            link_soup = BeautifulSoup(each_link.encode('utf-8'),'lxml')
                            for each_company in link_soup.findAll('h5'):
                                company = each_company.text.strip().replace('"','').replace("'",'').lower()
                                company_dict.update({'company_name':company})
                                company_dict.update({'site_link':link_text})
                        link_list.append(company_dict)
                    search_list.extend(self.searchResult(link_list, company))    
        except:
            print '\n Error in crawling the company name search', traceback.format_exc()
            
        data["search_resources"]["zauba"] = search_list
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
    companySearchResultsZauba().getCompanyName()