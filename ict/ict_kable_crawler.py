import requests
import json
import sys
import pprint
import gearman
import traceback
from ict.ict_data_transformation import IctDataTransformation
from common.mongo_get_store import MongoGetStore
import os
import pickle
from ict.dataToDisplay import DisplayData
from common.get_proxy import GetProxyClass
import re
import time
from copy import deepcopy


class IctKableCrawler(object):

    def __init__(self):
        print "\nInside ICT Kable Crawler....."
        self.mongo_obj = MongoGetStore()

        self.company_search_link  = "http://technology.globaldata.com/ict-client-prospector/ClientProspectorQuery"
        self.ict_data_transformation = IctDataTransformation()
        self.display_data = DisplayData()
        self.proxy_dict = GetProxyClass().getProxy()
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["ict_kable"]), self.ictKableCrawler)

    def searchCompanyData(self, intermediate_res = {}, companyName = "" , company_id = "", comp_id = ""):
        try:
            jsonFormat = {}
            companyList = intermediate_res['ClientProspectors']
            companyData = {}
            for company in companyList:
                if company['ClientProspectorProperties']["P_Id"] == str(company_id) :
                    companyData = company['ClientProspectorProperties']
                if companyData:
                     break
            if not companyData:
                print "\n No Data Found for company : ", companyData
            if companyData:
                with open('./ict/ict_flat.json','r') as json_data:
                    jsonFormat = json.load(json_data)
                keysInFormat = jsonFormat.keys()

                for key in keysInFormat:
                    jsonFormat[key]['budget_numerical'] = companyData[key]

                # with open('./ict/data/' + comp_id + '/ict_raw_data.json', 'w') as outfile:
                    # json.dump(jsonFormat, outfile , indent = 4)
                # print "\n created ict raw data for company : ", companyName , company_id, comp_id
        except Exception as e:
            print "\n Error in ICT searchCompanyData : ", traceback.format_exc()
        return jsonFormat

    def scrap(self, pageNo = "", companyName = "", company_id = "", req_obj = {}, comp_id = ""):
        try:
            jsonFormat = {}
            company_search_param = {
                                        "DimensionIdNumber" : "",
                                        "AppliedDimensions" : "",
                                        "SearchTerms" : "",
                                        "SearchByExactWord ": False,
                                        "ExpandMore" : "",
                                        "ReturnContracts" : False,
                                        "PageNumber" : "",
                                        "RecordsPerPage": "",
                                        "SortKeyName": "",
                                        "SortDirection": "",
                                        "Filters ": "",
                                        "CompareFilters ": "",
                                        "EqlExpression": "",
                                        "ItEventsRequired" : False,
                                        "MyprospectorId" : "",
                                        "GraphList" : False
                                    }
            intermediate_res = {}
            companyName = companyName.lower()
            company_search_param["SearchTerms"] = companyName
            company_search_param["PageNumber"] = pageNo
            search_response = req_obj.get(self.company_search_link, params = company_search_param, proxies = self.proxy_dict)
            intermediate_res = search_response.json()
            with open("trial.json", "w") as wj:
                json.dump(intermediate_res, wj)
            jsonFormat = self.searchCompanyData(intermediate_res, companyName ,company_id, comp_id)
        except Exception as e:
            print "\n Error in ICT scrap : ", traceback.format_exc()
        return jsonFormat    
        
    def ictKableCrawler(self, job, gearman_job):
        try:
            # print "\n inside ictKableCrawler......"
            json_data = json.loads(gearman_job.data)
            data_Visualize_dict = {}

            # print "\n received data : ", json.dumps(json_data, indent = 4)

            json_data["crawler_type"] = "ict"
            json_data["crawler_name"] = "kable"
            json_data["fresh_data"] = False
            timestamp = json_data["timestamp"]
            company_dict = json_data["company_data"]
            company_name , company_id = "" , ""
            crawler_data = {"crawled_timestamp": timestamp, "source_name" : "", "collection_name" : self.config["ict_collection"],"company_id" : "","company_name" : "", "company_data" : {}}
            unique_id = json_data["unique_id"]
            data_from_mongo = json_data[unique_id].get("kable", {})
            crawl_status = json_data[unique_id].get("kable_crawl_status", True)
            json_data["data"] = data_from_mongo
            original_company_name = ""
            comp_id = ""
            ppt_found_flag = json_data.get("ppt_found", False)

            if json_data["company_data"]:
                if "company_name" in json_data["company_data"][0]: original_company_name = json_data["company_data"][0]["company_name"]
                if "id" in json_data["company_data"][0]: comp_id = str(json_data["company_data"][0]["id"])
                crawler_data = {"crawled_timestamp": timestamp, "source_name" : "kable", "collection_name" : self.config["ict_collection"],"company_id" : comp_id,"company_name" : original_company_name, "company_data" : {}}

            # data_Visualize_dict_list =  self.mongo_obj.getCompanyData( {"collection_name" : self.config["ict_collection"], "company_id" : comp_id})

            # if data_Visualize_dict_list:
            #     print "\n ict data found for company ......"
            #     for di in data_Visualize_dict_list:
            #         if "source_name" in di and di["source_name"] == "kable":
            #             if "_id" in di:
            #                 del di["_id"]
            #             data_Visualize_dict = di
            #             json_data["data"] = data_Visualize_dict
            #             break
            if crawl_status:
                dataToVisualise = { "byChannel" : [] ,
                                "byFunction" : [] ,
                                "bySegment" : {},
                                "source_link" : []
                              }
                json_data["fresh_data"] = True
                if "company_data" in json_data:
                    company_dict = json_data["company_data"]
                    if company_dict and company_dict[0]:
                        page_number = str(company_dict[0]['result_page']).lower().strip()
                        company_name = str(company_dict[0]['search_term']).lower().strip()
                        company_id = str(company_dict[0]['pid']).lower().strip()
                        if "company_name" in company_dict[0] and company_dict[0]['company_name']:
                            query_name = str(company_dict[0]['company_name']).lower().strip()
                            # print "\n crawl company : ",query_name, original_company_name
                            source = "http://technology.globaldata.com/ict-client-prospector/#/prospectorDetails?q=" + query_name + "&n=" + company_id
                        else:
                            source = "Kable"
                    # if not os.path.exists('./ict/data/'+ comp_id + "/" ):
                        # os.makedirs('./ict/data/'+ comp_id + "/")
                    req_obj = pickle.loads(json_data["req_obj_kable"])
                    jsonFormat = self.scrap(page_number, company_name, company_id, req_obj, comp_id)
                    ##@#@
                    if jsonFormat:
                    # if os.path.isfile('./ict/data/' + comp_id + '/ict_raw_data.json'):
                        processed_dict = self.ict_data_transformation.main(jsonFormat)
                        data_Visualize_dict = self.display_data.main( processed_dict, source )
                    # with open("./ict/data/"+  comp_id  +"/dataToVisualize.json", "r") as dj:
                        # data_Visualize_dict = json.load(dj)
                    if ("byChannel" in data_Visualize_dict and not data_Visualize_dict["byChannel"]) and ("byFunction" in data_Visualize_dict and not data_Visualize_dict["byFunction"]) and ("bySegment" in data_Visualize_dict and not data_Visualize_dict["bySegment"]):
                        data_Visualize_dict = {}
                        print "no data found"
                    crawler_data = {"crawled_timestamp": timestamp, "source_name" : "kable",
                                    "collection_name" : self.config["ict_collection"],"company_id" : comp_id,
                                    "company_name" : original_company_name,
                                    "company_data" : {"ict@#@upvote:0@#@downvote:0@#@net_result:0@#@id:" + str(timestamp) + "_kable" : data_Visualize_dict}}
                    self.mongo_obj.storeCompanyData(deepcopy(crawler_data))
                    # print "\n hello", json.dumps(crawler_data, indent = 4 )
                    # raw_input("===========")
                    json_data["data"] = crawler_data["company_data"]
            else:
                json_data["data"] = data_from_mongo
        except Exception as e:
            json_data["data"] = crawler_data["company_data"]
            print "\n Error in ICT main : ", traceback.format_exc()
            print "ERROR !!! data not sent"
        self.gm_client.submit_job(str(self.worker_names["ict_accumulator"]), json.dumps(json_data), background= True)
        return json.dumps({})

if __name__ == "__main__":
    IctKableCrawler().gm_worker.work()
