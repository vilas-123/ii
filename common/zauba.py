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
from pymongo import MongoClient
from tatabot.telegram_alarm.telegram_alarm import TelegramAlarm

class companySearchResultsZauba():

    def __init__ (self):
        self.company_list = []
        self.proxy_dict = GetProxyClass().getProxy()
        self.cln_obj = Cleaner()
        with open("web/config.json") as filename:
                self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
                self.worker_names = json.load(worker_names)
        # client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        if self.config["mongo_security_flag"]:
            client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        else:
            client = MongoClient()
        db = client.companiesCollection
        self.collection = db['modifiedCompanies']
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.config["zauba_login"]), self.dataCrawler)
        self.telegram_alarm = TelegramAlarm()

    def telegramAlert(self,error):
        error_dict = {"worker_name" : str(self.config["zauba_login"]), "error_desc" : str(error)}
        if self.config["production_server"] : self.telegram_alarm.telegramAlert(error_dict)


    def dataCrawler(self, gjob, gdata):

        '''Extracting list of companies and their site links for the given company name'''
        data = json.loads(gdata.data)
        search_list = deepcopy(data["results"])
        company_name_list = data["company_name"]
        print "\ncompany_list: ", company_name_list
        try:
            search_list = self.mongoCompanyNameSearch(company_name_list)
            if not search_list:
                for user_company in company_name_list:
                    url = 'https://www.zaubacorp.com/companysearchresults/'+user_company
                    request = requests.get(url, proxies = self.proxy_dict)
                    soup = BeautifulSoup(request.content,'lxml')
                    table_data = soup.find("table",{"id":"results"})
                    link_list = []
                    table_rows = []
                    if table_data:
                        table_rows = table_data.findAll("tr")
                    for each_row in table_rows[1:]:
                        company_dict = {}
                        comp_name = each_row.findAll("h5")
                        if comp_name and len(comp_name)>1:
                            company = comp_name[1].text.strip().replace('"','').replace("'",'').lower()
                            link = each_row.find("a")["href"]
                            company_dict["company_name"] = company
                            company_dict["site_link"] = link
                        if company_dict["company_name"] and re.search(r'\b' + user_company+ r'\b', company_dict["company_name"], re.IGNORECASE):
                            link_list.append(company_dict)
                        # row_soup = BeautifulSoup(each_row.encode('utf-8'),'lxml')
                        # for each_link in row_soup.findAll('a',href=True,text=True):
                        #     link_text = each_link['href'].strip()
                        #     link_soup = BeautifulSoup(each_link.encode('utf-8'),'lxml')
                        #     for each_company in link_soup.findAll('h5'):
                        #         company = each_company.text.strip().replace('"','').replace("'",'').lower()
                        #         company_dict.update({'company_name':company})
                        #         company_dict.update({'site_link':link_text})
                        # link_list.append(company_dict)
                    search_list.extend(self.searchResult(link_list, user_company))
        except Exception, e:
            print '\n Error in crawling the company name search', traceback.format_exc()
            self.telegramAlert(e)

        data["search_resources"]["zauba"] = search_list
        # print json.dumps(search_list, indent=4)
        # print len(search_list)
        print "Data sent"
        self.gm_client.submit_job(str(self.worker_names["search_list_accumulator"]), json.dumps(data), background= True)

        return json.dumps({})


    def searchResult(self, result, company_name):
        output = []
        for each in result:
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

    def mongoCompanyNameSearch(self, company_list):
        site_link_list = []
        search_list = []
        for company in company_list:
            try:
                cursor = self.collection.find({"Company": {"$regex": company, "$options": "-i"}})
                for document in cursor:
                    name_dict = {}
                    cin = document["CIN"]
                    name_dict['company_name'] = document['Company'].lower()
                    name_dict['site_link'] = 'https://www.zaubacorp.com/{0}/{1}'.format(document['Company'].replace(" ","-"),str(cin))
                    site_link_list.append(name_dict)
                search_list.extend(self.searchResult(site_link_list, company))
            except Exception as e:
                print "Exception in mongo data", e
                self.telegramAlert(e)
        return search_list

if __name__ == '__main__':
    print "waiting for call..."
    obj = companySearchResultsZauba()
    obj.gm_worker.work()
    # obj.getCompanyName()
