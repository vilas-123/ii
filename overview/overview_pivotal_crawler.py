import requests
import json
import re
import redis
import gearman
import traceback
from copy import deepcopy
from common.get_proxy import GetProxyClass
from common.mongo_get_store import MongoGetStore
from preprocess.summarization_gensim import Summarize
from common.network_IO_requests import Helper

class OverviewPivotal(Helper):
    def __init__(self):
        super(OverviewPivotal, self).__init__()
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        self.mongo_obj = MongoGetStore()
        self.proxy_dict = GetProxyClass().getProxy()
        self.summarize_obj = Summarize()
        self.headers = {
           'authorization': "Basic Y2xpZW50dGF0YTE6VGF0YUNvbW1zKiE=",
           'cache-control': "no-cache"
           }
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=12)
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task("tata_overview_pivotal", self.overviewPivotalCrawler )

    def searchCompanyWithDuns(self, duns_id):
        company_data = {}
        try:
            url = 'https://client-beta.pivotal.iq/api/company/company-view/'+ str(duns_id)
            _, status_code, response = self.requestHandler("pivotal", url, headers=self.headers)
            company_data = json.loads(response)
            # print json.dumps(company_data)
        except Exception as e:
            print traceback.format_exc()
        return company_data

    def companyHierarchy(self, duns_id, full = ""):
        hierarchy_data = {}
        try:
            url = 'https://client-beta.pivotal.iq/api/company/hierarchy/'+ str(duns_id) + full
            _, status_code, response = self.requestHandler("pivotal", url, headers=self.headers)
            hierarchy_data = json.loads(response)
        except Exception as e:
            print traceback.format_exc()
        return hierarchy_data

    def arbiter(self, duns_id, recrawler_status):
        hierarchy_data = {}
        company_data = {}
        pummel_hierarchy_data = pummel_company_data = True
        print "duns_id : ",duns_id ,":::::::::::::  recrawler_status : ",recrawler_status

        if duns_id:# and not recrawler_status:
            print "Searching in Assist DataBase for Hierarchy_data"
            req_obj = {
                "duns_id" : duns_id,
                "collection_name" : "companyHierarchyData",
                "result_type" : {}
            }
            hierarchy_data =  self.mongo_obj.getAssist(req_obj)
            if hierarchy_data:
                pummel_hierarchy_data = False
                print "Got the Data for Hierarchy_data in Assist DataBase"

            print "Searching in Assist DataBase for Company_data"
            req_obj = {
                "duns_id" : duns_id,
                "collection_name" : "companyData",
                "result_type" : {}
            }
            company_data =  self.mongo_obj.getAssist(req_obj)
            if company_data:
                pummel_company_data = False
                print "Got the Data for Company_data in Assist DataBase"

        if pummel_hierarchy_data:
            print "Pummeling Hierarchy_data source"
            hierarchy_data = {}
        if pummel_company_data:
            print "Pummeling Company_data source"
            company_data = {}

        return hierarchy_data,company_data

    def overviewPivotalCrawler(self, gjob, gdata ):
        country_code = ""
        company_dict = {}
        company_id = ""
        company_name = ""
        duns_id = ""
        headquarter = ""

        data_dict = json.loads(gdata.data)
        data_dict["data"] = {}
        company_data_list = data_dict["company_data"]
        data_dict["crawler_type"] = "overview"
        data_dict["crawler_name"] = "pivotal"
        unique_id = data_dict["unique_id"]
        data_from_mongo = data_dict[unique_id].get("pivotal", {})
        crawl_status = data_dict[unique_id].get("pivotal_crawl_status", True)
        recrawler_status = data_dict[unique_id].get("pivotal_crawl_status", False)

        data_dict["fresh_data"] = False

        if company_data_list:
            company_dict = company_data_list[0]

        if company_dict:
            duns_id = company_dict.get("duns", "")
            company_name = company_dict["company_name"]
            company_id = company_dict["id"]
            country_code = company_dict["stripped_country"]

        if crawl_status:
            data_dict["fresh_data"] = True
            hierarchy_data = {}
            source_link = "https://client-beta.pivotal.iq/#/company/"+str(duns_id)+"/companyview"

            with open("./overview/overview.json", "r") as overview_file:
                overview_json = json.load(overview_file)
            try:
                hierarchy_data,company_data = self.arbiter(duns_id,recrawler_status)
                if company_data:
                    address = company_data["address"]["line1"] + ", " + company_data["address"]["town"] + ", " + company_data["address"]["country"] + ", " + company_data["address"]["postalcode"]
                    if "Headquarters" in company_data["familyTreeRoles"]:
                        headquarter = company_data["name"] + ", " + company_data["address"]["line1"] + ", " + company_data["address"]["town"]
                    summary = company_data.get("summary", "")
                    no_of_emp = company_data.get("employees", "")
                    website = company_data.get("url", "")
                    overview_json["overview"]["description"] = re.sub("<.*?>", "", summary)
                    overview_json["overview"]["summarized_description"] = self.summarize_obj.run(re.sub("<.*?>", "", summary))
                    overview_json["overview"]["website"] = company_data["url"]
                    overview_json["overview"]["address"] = address
                    overview_json["overview"]["employees"] = no_of_emp
                    overview_json["overview"]["subsidiary"] = hierarchy_data
                    overview_json["overview"]["duns"] = duns_id
                    overview_json["overview"]["cuid"] = ""
                    overview_json["overview"]["headquarter"] = headquarter
                    overview_json["overview"]["founder"] = ""
                    overview_json["overview"]["geographic_presence"] = ""
                    overview_json["source_link"].append(source_link)
            except Exception as e:
                print "Error in pivotal!", traceback.format_exc()
            data_dict["data"] = overview_json
        else:
            data_dict["data"] = data_from_mongo


        self.gm_client.submit_job("tata_overview_accumulator", json.dumps(data_dict), background= True)

        return json.dumps({})


if __name__ == '__main__':
    OverviewPivotal().gm_worker.work()
