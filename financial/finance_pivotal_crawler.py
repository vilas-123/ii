import time
import json
import gearman
import traceback
from common.network_IO_requests import Helper
from common.mongo_get_store import MongoGetStore

class FinancePivotal(Helper):

    def __init__(self):
        super(FinancePivotal,self).__init__()
        self.i = 0
        self.headers = {
            'authorization': "Basic Y2xpZW50dGF0YTE6VGF0YUNvbW1zKiE=",
            'cache-control': "no-cache"
            }
        self.mongo_obj = MongoGetStore()
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task("finance_pivotalCrawl", self.run )


    def dumpJson(self, company_financial_json , collection_name):
        temp_dict = {}
        # print "company_financial_json \n\n", company_financial_json
        for key, value in company_financial_json.items():
            key = key.replace(".","")
            temp_dict[key] = {}
            if value and isinstance(value, dict):
                for k , v in value.items():
                    k = k.replace(".","")
                    temp_dict[key][k] = v
            else:
                temp_dict[key] = value
        # print "cleaned : : \n", temp_dict
        self.mongo_obj.storeFinanceData(temp_dict, collection_name)

    # def getCountrySummary(self, duns_id):
    #     print "in getCountrySummary"
    #     url = 'https://client-beta.pivotal.iq/api/company/country-summary/' + str(duns_id)
    #     response = requests.request("GET", url, headers=self.headers)
    #     country_summary_data = json.loads(response.content)
    #     return country_summary_data


    def arbiter(self, duns_id):
        country_summary_data = []
        do_crawling = True
        print "duns_id : ",duns_id
        if duns_id:# and not crawled_time_exp:
            req_obj = {
                "duns_id" : duns_id,
                "collection_name" : "companyData",
                "result_type" : []
            }
            print "Searching in Assist DataBase"
            country_summary_data =  self.mongo_obj.getAssist(req_obj)
            if country_summary_data and "country_summary_data" in country_summary_data:
                country_summary_data = country_summary_data["country_summary_data"]
                do_crawling = False
                print "Got data in Assist DataBase"
        if do_crawling:
            # print "Pummeling the Source"
            # country_summary_data = self.getCountrySummary(duns_id)
            country_summary_data = []
        return country_summary_data

    def changeKeys(self, dictionary):
        print "in changeKeys"
        new_dict = {}
        if dictionary:
            timestamp = str(int(round(time.time() * 1000)))
            for key, value in dictionary.items():
                key = key + "@#@upvote:0@#@downvote:0@#@net_result:0@#@id:" + timestamp + "_" + str(self.i)
                new_dict[key] = value
                self.i = self.i + 1
        return new_dict

    def getPivotalData(self,company_name, company_id, duns_id, pivotal_data):
        print "in getPivotalData"
        # country_summary_data = self.getCountrySummary(duns_id)
        country_summary_data = self.arbiter(duns_id) if duns_id else []
        country_pie_list = []
        for country_doc in country_summary_data:
            country_pie_dict = {
                "country_name" :country_doc["country"],
                "revenue" : country_doc["revenue"]
                }
            if country_doc["revenue"] > 0:
                country_pie_list.append(country_pie_dict)
        url = "https://client-beta.pivotal.iq/#/company/"+ str(duns_id) + "/companyview" 
        # company_financial_json["country_pie_dict"] =  self.changeKeys(country_pie_dict)
        pivotal_data["country_pie_dict"] =  country_pie_list
        pivotal_data['source_link'] = [url] if duns_id else []
        pivotal_data['source_name'] = 'pivotal'
        pivotal_data['crawled_timestamp'] = int(round(time.time() * 1000))
        pivotal_data['currency'] = 'USD'
        pivotal_data['format'] = "MILLION"


    def run(self, gearman_job, gearman_data):
        print "in pivotal run"
        data_dict =  json.loads(gearman_data.data)
        data_dict["data"] = {}
        data_dict["crawler_type"] = "finance"
        data_dict["crawler_name"] = "pivotal"
        data_dict["fresh_data"] = True
        duns_id = ""
        try:
            company_name = data_dict["company_data"][0]["stripped_name"]
            company_id = data_dict["company_data"][0]["id"]
            pivotal_data = {}
            if "duns" in data_dict and data_dict["duns"]:
                duns_id = data_dict["duns"]
            self.getPivotalData(company_name, company_id,duns_id,pivotal_data)
            data_dict["data"] = pivotal_data
        except Exception:
            print "ERROR in run",traceback.format_exc()
        # from pprint import pprint
        # pprint(data_dict["data"])
        print "call sent to accumulator... "
        self.gm_client.submit_job("finance_accumulator", data=json.dumps(data_dict), background = True, wait_until_complete=False)
        return ""

if __name__ == '__main__':

    try:
        # SocketConnection().connect()
        obj = FinancePivotal()
        print "waiting..."
        obj.gm_worker.work()
    except Exception as e:
        print e
        pass
