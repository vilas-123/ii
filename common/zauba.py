import re
import json
import gearman
import traceback
from pprint import pprint
from copy import deepcopy
from bs4 import BeautifulSoup
from pymongo import MongoClient
from helper.cleaner import Cleaner
from common.network_IO_requests import Helper
from common.mongo_get_store import MongoGetStore
from tatabot.telegram_alarm.telegram_alarm import TelegramAlarm

class companySearchResultsZauba(Helper):

    def __init__(self):
        super(companySearchResultsZauba, self).__init__()
        self.company_list = []
        self.cln_obj = Cleaner()
        self.mongo_obj = MongoGetStore()
        with open("web/config.json") as filename:
                self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
                self.worker_names = json.load(worker_names)
        with open("./common/empty_comp_dict.json") as f:
            self.empty_comp_dict = json.load(f)
        if self.config["mongo_security_flag"]:
            client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        else:
            client = MongoClient()
        db = client.companiesCollection
        self.collection = db['modifiedCompanies']
        self.mca_companies_collection = client["tata_compname_resolution"]["mca_companies_all"]
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.config["zauba_login"]), self.dataCrawler)
        self.telegram_alarm = TelegramAlarm()

    def telegramAlert(self,error):
        error_dict = {"worker_name" : str(self.config["zauba_login"]), "error_desc" : str(error)}
        if self.config["production_server"] : self.telegram_alarm.telegramAlert(error_dict)


    def storeInMongo(self,company_data,timestamp):
        try:
            data_to_mongo = {
                "operation" : "storeNameResolution",
                "collection_name" : "nameresolution_fizzle" ,
                "SFAccounts_Name" :  company_data["SFAccounts_Name"],
                "SFAccounts_Id" : company_data["SFAccounts_Id"],
                "crawl_timestamp" : str(timestamp),
                "source_name" : "zuaba"
                    }
            stored_data = json.loads(self.gm_client.submit_job('mongo_writer', json.dumps(data_to_mongo),background = False).result)
            if not stored_data:
                print ("FAILED TO SAVE IN MONGO")
        except Exception:
            print traceback.format_exc()
    
    
    def dataCrawler(self, gjob, gdata):
        '''Extracting list of companies and their site links for the given company name'''
        data = json.loads(gdata.data)
        # search_list = deepcopy(data["results"])
        companies_list = data["companies_list"]
        print "\ncompany_list: ", map(lambda x:x["SFAccounts_Name"],companies_list)
        search_list = {}
        try:
            for company_entity in companies_list:
                print "Getting search results for:", company_entity["SFAccounts_Name"]
                link_list = []
                for search_name in company_entity["search_names"]:
                    user_company = search_name
                    print "\tSearch term: ", user_company
                    url = 'https://www.zaubacorp.com/companysearchresults/'+user_company
                    _, status_code, response = self.requestHandler("zauba", url)
                    if status_code != 200:
                        print "Session Expired..", status_code
                        self.storeInMongo(company_entity,data.get("timestamp",""))
                    
                    
                    if status_code == 200:
                        soup = BeautifulSoup(response,'lxml')
                        table_data = soup.find("table",{"id":"results"})
                        table_rows = []
                        if table_data:
                            table_rows = table_data.findAll("tr")
                        for each_row in table_rows[1:]:
                            company_dict = {}
                            comp_name = each_row.findAll("h5")
                            if comp_name and len(comp_name)>1:
                                company = comp_name[1].text.strip().replace('"','').replace("'",'').lower()
                                company = self.cln_obj.synonymsMatch(company)
                                link = each_row.find("a")["href"]
                                company_dict["company_name"] = company
                                company_dict["site_link"] = link
                            if company_dict["company_name"] and re.search(r'\b' + user_company+ r'\b', company_dict["company_name"], re.IGNORECASE):
                                link_list.append(company_dict)

                link_list = {x["site_link"]:x for x in link_list}.values()
                intermediate_results = self.searchResult(link_list, user_company)
                #TO GET DISTINCT SORTED RESULTS
                intermediate_results = {self.cln_obj.synonymsMatch(re.sub(r'\(.+?\)',' ',comp_dict['company_name']),True):comp_dict for comp_dict in intermediate_results}.values()
                intermediate_results = sorted(intermediate_results, key=lambda x: (len(x['company_name']),x["company_name"]))

                if company_entity["SFAccounts_Name"] not in search_list:
                    search_list[company_entity["SFAccounts_Name"]] = intermediate_results
                    self.mongo_obj.save_crawlers_search("zauba", company_entity["SFAccounts_Name"], intermediate_results)

                print "printing first 5 search results..."

            pprint({key: map(lambda x:(x["company_name"],x["site_link"].get("zauba","")),values[:5]) for key, values in search_list.items()})
        except Exception, e:
            print '\n Error in crawling the company name search', traceback.format_exc()
            self.telegramAlert(e)

        data["search_resources"]["zauba"] = search_list
        self.gm_client.submit_job(str(self.worker_names["search_list_accumulator"]), json.dumps(data), background= True)
        print "Data sent"
        print "------"*20
        return json.dumps({})


    def searchResult(self, result, company_name):
        output = []
        try:
            if len(result)>20:
                small_companies = list(self.mca_companies_collection.find({"COMPANY_NAME":{"$regex":"\\b" + company_name + "\\b","$options":"i"},"Authorized Capital Rs":{"$lte":100000}},{"COMPANY_NAME":1,"_id":0}))
                small_companies = map(lambda x: self.cln_obj.synonymsMatch(x['COMPANY_NAME'],True), small_companies)
                result = filter(lambda x:self.cln_obj.synonymsMatch(x['company_name'],True) not in small_companies, result)
            for each in result:
                details = deepcopy(self.empty_comp_dict)
                details["company_name"] = each["company_name"].lower()
                details["stripped_name"] = self.cln_obj.synonymsMatch(each["company_name"], True)
                details["search_term"] = company_name
                details["stripped_country"] = "IN"
                details["country"] = "india"
                zauba_link = each["site_link"]
                if zauba_link: details["site_link"]["zauba"] = zauba_link
                output.append(details)
        except Exception as e:
            print "Error in searchResult", e
        return output

if __name__ == '__main__':
    print "waiting for call..."
    obj = companySearchResultsZauba()
    obj.gm_worker.work()
    # obj.getCompanyName()
