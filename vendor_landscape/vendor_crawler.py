import requests
import json
import time
import random
import pymongo
from pymongo import MongoClient
import traceback
import gearman
from copy import deepcopy
from common.mongo_get_store import MongoGetStore

class PivotalIQVendor():

    def __init__(self):
        self.headers = {
            'authorization': "Basic Y2xpZW50dGF0YTE6VGF0YUNvbW1zKiE=",
            'cache-control': "no-cache"
            }
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.mongo_obj = MongoGetStore()
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["vendor_pivotal"]), self.vendorCrawler )

    def installView(self, duns_id):
        print duns_id
        url = 'https://client-beta.pivotal.iq/api/company/install-view/' + str(duns_id)
        response = requests.request("GET", url, headers=self.headers)
        vendor_data = json.loads(response.content)
        # print json.dumps(vendor_data)
        return vendor_data

    # def run(self,  gearman_job, gearman_data):

    def arbiter(self, duns_id, recrawler_status):
        vendor_data = []
        pummel = True
        print "duns_id : ",duns_id ,":::::::::::::  recrawler_status : ",recrawler_status
        if duns_id:# and not recrawler_status:
            req_obj = {
                "duns_id" : duns_id,
                "collection_name" : "vendorData",
                "result_type" : []
            }
            print "Searching in Assist DataBase"

            vendor_data =  self.mongo_obj.getAssist(req_obj)

            if vendor_data:
                pummel = False
                print "Got data in Assist DataBase"
        if pummel:
            print "Pummeling the source"
            # vendor_data = self.installView(duns_id)
            vendor_data = []
        return vendor_data

    def vendorCrawler(self, gjob, gdata ):
        print "request received ...."
        tmp = {}
        data_dict = {}
        try:
            duns_id = ""
            data_dict = json.loads(gdata.data)
            if "company_data" in data_dict and data_dict["company_data"] and "duns" in data_dict["company_data"][0]:
                duns_id = data_dict["company_data"][0]["duns"]
            print "duns_id", duns_id
            data_dict["crawler_type"] = "vendor"
            data_dict["crawler_name"] = "pivotal"
            data_dict["fresh_data"] = False
            unique_id = data_dict["unique_id"]
            data_from_mongo = data_dict[unique_id].get("pivotal", {})
            crawl_status = data_dict[unique_id].get("pivotal_crawl_status", True)
            recrawler_status = data_dict[unique_id].get("pivotal_crawl_status", False)

            i = 0
            if crawl_status:
                try:
                    data_dict["fresh_data"] = True
                    temp = {}
                    vendor_data = self.arbiter(duns_id, recrawler_status)
                    if vendor_data and "products" in vendor_data and vendor_data["products"]:
                        products = vendor_data["products"]
                        for product in products:
                            categoryName = product["categoryName"]
                            vendorName = product["vendorName"]
                            productName = product["productName"]
                            if categoryName and vendorName and productName:
                                if categoryName not in temp:
                                    temp[categoryName] = {}
                                    temp[categoryName][vendorName] = [productName]
                                elif categoryName in temp and vendorName not in temp[categoryName]:
                                    temp[categoryName][vendorName] =  [productName]
                                elif categoryName in temp and vendorName in temp[categoryName]:
                                    temp[categoryName][vendorName].append(productName)
                    tmp["source_link"] = "https://client-beta.pivotal.iq/api/company/install-view/" + str(duns_id)
                    tmp["company_data"] = temp
                    tmp["duns_id"] = duns_id
                except Exception as e:
                    print "Exception in vendor crawler"
                data_dict["data"] = tmp
            else:
                data_dict["data"] = data_from_mongo

            self.gm_client.submit_job(str(self.worker_names["vendor_accumulator"]), json.dumps(data_dict), background= True)
            # print json.dumps(data_dict)
        except Exception:
            print "ERROR in vendorCrawler",traceback.format_exc()
            data_dict["data"] = {}
            self.gm_client.submit_job(str(self.worker_names["vendor_accumulator"]), json.dumps(data_dict), background= True)
        return json.dumps(data_dict)


if __name__ == '__main__':
    obj = PivotalIQVendor()
    obj.gm_worker.work()

    # obj.gm_worker.work()
