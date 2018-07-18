import gearman
import json
from common.mongo_get_store import MongoGetStore
import traceback
import os

class GeographicExcelCrawler(object):
    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.mongo_obj = MongoGetStore()
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["geographic_excel"]), self.extractCountryExcel )
        self.companies_dict = self.getCompaniesJSON()
        self.country_mapper = {
                        "presence_in_us" : "USA",
                        "presence_in_uk" : "UK",
                        "presence_in_china" : "China",
                        "presence_in_france" : "France",
                        "presence_in_africa" : "Africa",
                        "presence_in_se_asia" : "SE Asia",
                        "presence_in_germany" : "Germany",
                        "presence_in_me" : "ME",
                        "presence_in_india" : "India"
        }
        
    
    def getCompaniesJSON(self):
        companies_list_data = []
        companies_dict = {}
        try:
            if "companies_list.json" in os.listdir("./"):
                with open("companies_list.json", "r") as comp:
                    companies_list_data = json.load(comp)

            for company in companies_list_data:
                companies_dict[company["account_name"]] = company
        except:
            print "Exception in getCompaniesJSON: ", traceback.format_exc()
        # print companies_dict

        return companies_dict
    
    def extractCountryExcel(self, gjob, gdata):
        
        excel_countries = []
        # country_mapper = {
        #                 "presence_in_us" : "USA",
        #                 "presence_in_uk" : "UK",
        #                 "presence_in_china" : "China",
        #                 "presence_in_france" : "France",
        #                 "presence_in_africa" : "Africa",
        #                 "presence_in_se_asia" : "SE Asia",
        #                 "presence_in_germany" : "Germany",
        #                 "presence_in_me" : "ME",
        #                 "presence_in_india" : "India"
        # }
        # companies_dict = self.getCompaniesJSON()
        data_dic = json.loads(gdata.data)
        data_dic["data"] = { "source_link" : [], "country_list": []}
        data_dic["crawler_type"] = "geographic"
        data_dic["crawler_name"] = "excel"
        data_dic["fresh_data"] = False
        company_dict = data_dic["company_data"]
        company_name , company_id = "",""
        data_from_mongo = {}
        unique_id = data_dic["unique_id"]
        data_from_mongo = data_dic[unique_id].get("excel", {})
        crawl_status = data_dic[unique_id].get("excel_crawl_status", True)
        
        if company_dict:
            company_name = company_dict[0]["company_name"]
            company_id = company_dict[0]["id"]
            stripped_name = company_dict[0]["stripped_name"]
        
        # req_obj = { "collection_name": self.config["geographic_collection"], "company_id": company_id }

        # for record in self.mongo_obj.getCompanyData(req_obj):
        #     if "excel" in record.get("source_name", ""):
        #         data_from_mongo = record["company_data"]
        #         data_dic["data"]["country_list"] = data_from_mongo
        #         data_dic["data"]["source_link"] = record.get("source_link", "")
        #         break
            
        data_dic["fresh_data"] = True
        
        try:
            if company_name in self.companies_dict:
                company_dict = self.companies_dict[company_name]
                for presence, name in self.country_mapper.iteritems():
                    if presence in company_dict and company_dict[presence] in ["Yes"]:
                        excel_countries.append(name)
            
        except:
            print traceback.format_exc()
        data_dic["data"]["country_list"] = list(set(excel_countries))
        data_dic["data"]["source_link"].append("excel")
        
        self.gm_client.submit_job(str(self.worker_names["geographic_accumulator"]), json.dumps(data_dic), background= True)
        print "Accumulator...."
        return json.dumps({})

if __name__ == '__main__':
    print "waiting for request:\n"
    gobj = GeographicExcelCrawler()
    gobj.gm_worker.work()