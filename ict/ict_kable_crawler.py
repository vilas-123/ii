import requests
import json
import sys
import gearman
import traceback
import os
import re
import time
import redis
import pickle
import re
import pymongo
from bs4 import BeautifulSoup
from gearman import PRIORITY_HIGH
from common.network_IO_requests import Helper
from ict.ict_data_transformation import IctDataTransformation
from ict.dataToDisplay import DisplayData
from common.get_proxy import GetProxyClass

class IctKableCrawler(Helper):
    def __init__(self):
        print "\nInside ICT Kable Crawler....."
        super(IctKableCrawler,self).__init__()
        self.company_search_link  = "http://technology.globaldata.com/ict-client-prospector/ClientProspectorQuery"
        self.ict_data_transformation = IctDataTransformation()
        self.display_data = DisplayData()
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open('./ict/ict_flat_new.json','r') as json_d:
            self.json_data = json.load(json_d)
        self.client = pymongo.MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task("ict_kable", self.ictKableCrawler)
        self.source_db = self.client["tata_company_data"]
        self.crawlers_db = self.client["tata_crawlers_data"]

    def getICTData(self, company_id, pid):
        #First hit the kable_ict_data collection and then hit kable_ict collection
        jsonFormat_mongo = {}
        mongo_data_ict = {}
        mongo_data = self.source_db["kable_ict_data"].find_one({"company_id":company_id},{"_id":0})
        if mongo_data:
            jsonFormat_mongo = mongo_data["company_data"]
            mongo_data_ict = {re.sub(r'^P_','',key) : value for key, value in jsonFormat_mongo.items()}
        else:
            mongo_data = self.crawlers_db["kable_ict"].find_one({"pid":pid},{"_id":0})
            if mongo_data:
                jsonFormat_mongo = mongo_data["ict_data"]
                jsonFormat_mongo = {re.sub(r'^P_','',key): jsonFormat_mongo.pop(key) for key in jsonFormat_mongo.keys()}
                for key in self.json_data:
                    if key in jsonFormat_mongo:
                        mongo_data_ict.setdefault(key,self.json_data[key])['budget_numerical'] = jsonFormat_mongo[key]

        return mongo_data_ict

    def mongoStoreOperations(self, jsonFormat, jsonFormat_raw, company_info):
        if jsonFormat_raw:
            data_to_mongo = {
                "operation": "ICTKableDataOperations",
                "collection_name": "kable_ict",
                "update_data":{
                        "kable_id":jsonFormat_raw.get('UrlNode',''),
                        "ict_data":jsonFormat_raw,
                        "crawled_timestamp":int(time.time()),
                        "pid":company_info["pid"]
                    }
                }
            stored_data = json.loads(self.gm_client.submit_job('mongo_writer', json.dumps(data_to_mongo),background = False).result)

        if jsonFormat:
            data_to_mongo ={
                "operation": "ICTKableDataOperations",
                "collection_name": "kable_ict_data",
                "update_data":{
                    "crawled_timestamp" : int(time.time()),
                    "collection_name" : "kable_ict_data",
                    "company_id" : company_info["id"],
                    "company_name" : company_info["company_name"],
                    "company_data": jsonFormat,
                    "source_name": "kable"
            }}
            stored_data = json.loads(self.gm_client.submit_job('mongo_writer', json.dumps(data_to_mongo),background = False).result)


    def scrap(self, pid):
        try:
            intermediate_res = {}
            jsonFormat = {}
            jsonFormat_raw = {}
            url = "https://technology.globaldata.com/ict-client-prospector/ProspectorDetails?Id=" + pid
            _,status_code,intermediate_res = self.requestHandlerPost("kable",url,30,{},{},True,True)
            if status_code == 200 and intermediate_res:
                jsonFormat_raw = intermediate_res.get('Prospector',{})
                for key in self.json_data:
                    if key in jsonFormat_raw:
                        jsonFormat.setdefault(key,self.json_data[key])['budget_numerical'] = jsonFormat_raw[key]

        except Exception as e:
            print "\n Error in ICT scrap : ", traceback.format_exc()
        return jsonFormat, jsonFormat_raw

    def get_source(self, company_info):
        source = "Kable"
        if company_info.get('company_name',""):
            source = "https://technology.globaldata.com/prospector/details?id={}&p=1&r=20&key=fITB_P&order=Descending".format(company_info.get("pid",""))

        return source

    def create_crawler_data(self, jsonFormat, company_info, source):
        crawler_data = {}
        data_Visualize_dict = {}
        processed_dict = self.ict_data_transformation.main(jsonFormat)
        data_Visualize_dict = self.display_data.main(processed_dict, source)
        if ("byChannel" in data_Visualize_dict and not data_Visualize_dict["byChannel"]) and ("byFunction" in data_Visualize_dict and not data_Visualize_dict["byFunction"]) and ("bySegment" in data_Visualize_dict and not data_Visualize_dict["bySegment"]):
            data_Visualize_dict = {}
            print "no data found"
        if data_Visualize_dict:
            company_data = {"ict@#@upvote:0@#@downvote:0@#@net_result:0@#@id:" + str(int(time.time())) + "_kable" : data_Visualize_dict}
        else:
            company_data = {}
        crawler_data = {
                        "crawled_timestamp": int(time.time()),
                        "source_name" : "kable",
                        "collection_name" : self.config["ict_collection"],
                        "company_id" : company_info["id"],
                        "company_name" : company_info["company_name"],
                        "company_data" : company_data
                        }

        return crawler_data


    def ictKableCrawler(self, job, gearman_job):
        import pdb; pdb.set_trace()
        json_data = json.loads(gearman_job.data)
        jsonFormat, jsonFormat_raw = {}, {}
        crawler_data = {}
        json_data["crawler_name"] = "kable"
        json_data["module_name"] = "ict"
        json_data["fresh_data"] = True
        json_data["data"] = {}
        try:
            company_info = json_data["company_data"][0]
            pid = company_info.get("pid","")
            company_id = company_info["id"]
            if pid:
                #### Step -1 Scrap Data ########
                jsonFormat, jsonFormat_raw = self.scrap(pid)
                if jsonFormat or jsonFormat_raw : self.mongoStoreOperations(jsonFormat, jsonFormat_raw, company_info)
                if not jsonFormat:
                    #IF there is no crawled data then
                    jsonFormat = self.getICTData(company_id, pid)

                source = self.get_source(company_info)
                crawler_data = self.create_crawler_data(jsonFormat, company_info, source)

        except Exception as e:
            crawler_data["company_data"] = {}
            print "\n Error in ICT main : ", traceback.format_exc()
            print "ERROR !!! data not sent"

        json_data["data"] = crawler_data["company_data"]
        self.gm_client.submit_job("ict_accumulator", json.dumps(json_data), background= True)
        print "Data to Accumulator----->"
        return json.dumps({})


if __name__ == "__main__":
    IctKableCrawler().gm_worker.work()
