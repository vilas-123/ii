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
from socketIO_client import SocketIO
socketIO = SocketIO('localhost', 8054, transports=['websocket'])
from common.get_proxy import GetProxyClass
import re
import time

class SocketConnection(object):
    def connect(self):
        socketIO.emit('authenticate', {'token': 'bot'})

    def disconnect(self):
        socketIO.disconnect()

class ICTMain(object):

    def __init__(self):
        print "\nInside ICT Main Worker....."
        self.gearman_worker = gearman.GearmanWorker(["localhost:4730"])
        with open("./common/worker_name.config", "r") as cj:
            self.worker_names = json.load(cj)
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        self.mongo_obj = MongoGetStore()
        self.company_search_link  = "https://technology.globaldata.com/ict-client-prospector/ClientProspectorQuery"
        self.company_search_param = {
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
        self.ict_data_transformation = IctDataTransformation()
        self.display_data = DisplayData()
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gearman_worker.register_task(str(self.worker_names["ict"]), self.main)
        self.proxy_dict = GetProxyClass().getProxy()

    def login(self):
        self.headers = {
                            "Accept":"text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                            "Connection":"keep-alive",
                            "Content-Type":	"application/x-www-form-urlencoded",
                            "User-Agent":"Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:53.0) Gecko/20100101 Firefox/53.0"
                        }
        self.auth = {
                        "pwd":"evs@1234",
                        "rme":"true",
                        "uid":"Smriti.singh@tatacommunications.com"
                    }
        #self.req_obj = requests.Session()
        #self.req_obj.get("https://intelligence.kable.co.uk/Account/GetBillingWithLogin/", params = self.auth, headers = self.headers)

    def searchCompanyData(self, intermediate_res = {}, companyName = "" , company_id = ""):
        try:
            if company_id[-1] == '/':
                IdtoSearch = company_id[:-1]
            companyList = intermediate_res['ClientProspectors']
            companyData = {}
            for company in companyList:
                #print companyName , IdtoSearch , company['ClientProspectorProperties']['P_Id']
                #if company['ClientProspectorProperties']['P_CompanyName'].lower().strip() == companyName :
                if company['ClientProspectorProperties']["P_Id"] == IdtoSearch :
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

                with open('./ict/data/' + company_id + 'ict_raw_data.json', 'w') as outfile:
                    json.dump(jsonFormat, outfile , indent = 4)
                print "\n created ict raw data for company : ", companyName , IdtoSearch
        except Exception as e:
            print "\n Error in ICT searchCompanyData : ", traceback.format_exc()

    #def scrap(self, pageNo = "", companyName = ""):
    def scrap(self, pageNo = "", companyName = "", company_id = ""):
        try:
            intermediate_res = {}
            companyName = companyName.lower()
            self.company_search_param["SearchTerms"] = companyName
            self.company_search_param["PageNumber"] = pageNo
            search_response = self.req_obj.get(self.company_search_link, params = self.company_search_param, proxies = self.proxy_dict)
            intermediate_res = search_response.json()
            with open("trial.json", "w") as wj:
                json.dump(intermediate_res, wj)
            #self.searchCompanyData(intermediate_res, companyName)
            self.searchCompanyData(intermediate_res, companyName ,company_id)
        except Exception as e:
            print "\n Error in ICT scrap : ", traceback.format_exc()

    def scrap2(self, pageNo = "", companyName = "", company_id = ""):
        try:
            companyName = companyName.lower()
            self.company_search_param["SearchTerms"] = companyName
            self.company_search_param["PageNumber"] = pageNo
            search_response = req_obj.get(self.company_search_link, params = self.company_search_param, proxies = self.proxy_dict)
            self.searchCompanyData(search_response, companyName)
        except Exception as e:
            print "\n Error in ICT scrap2 : ", traceback.format_exc()


    def createSubReplica(self, key_name, source_name):
        try:
            sub_replica = {"upvote" : 0, "downvote" : 0, "id" : "", "net_result" : 0}
            broken_key_list = key_name.split("@#@")
            sub_replica["upvote"] = int(broken_key_list[1].split("upvote:")[1])
            sub_replica["downvote"] = int(broken_key_list[2].split("downvote:")[1])
            sub_replica["net_result"] = int(broken_key_list[3].split("net_result:")[1])
            sub_replica["id"] = broken_key_list[4].split("id:")[1]
            sub_replica["source_name"] = source_name
            sub_replica["tab_name"] = "ict"
        except Exception as e:
            print "\n Error in createSubReplica : ", traceback.format_exc()
        return sub_replica

    def cleanData(self, input_dict, source_name):
        try:
            replica_dict = {}
            data_Visualize_dict = {}
            for key in input_dict:
                replica_dict[key.split("@#@")[0]] = self.createSubReplica(key, source_name)
                data_Visualize_dict[key.split("_")[-1]] = input_dict[re.search(r"ict@#@upvote:[0-9]+@#@downvote:[0-9]+@#@net_result:[0-9\-]+@#@id:[0-9\.]+_kable", key).group()]
        except Exception as e:
            print "\n Error in cleanData", traceback.format_exc()
        return  data_Visualize_dict, replica_dict

    def main(self, job, gearman_job):
        data_Visualize_dict = {}
        try:
            page_number = ""
            company_name = ""
            data_Visualize_dict = {}
            data_Visualize_dict_list = [] #<======
            json_data = json.loads(gearman_job.data)
            # print json.dumps(json_data, indent = 4)
            ppt_found_flag = json_data.get("ppt_found", False)
            # self.login()

            # {"results" : data_Visualize_dict}
            #print "\n data inside main...", json.dumps(json_data, indent = 4)
            mongo_company_name = ""
            if len(json_data["company_data"]) >= 0:
                if "stripped_name" in json_data["company_data"][0]: mongo_company_name = json_data["company_data"][0]["stripped_name"]

            data_Visualize_dict_list = self.mongo_obj.getCompanyData( {"collection_name" : self.config["ict_collection"], "company_name" : mongo_company_name})
            # print json.dumps(data_Visualize_dict_list, indent = 4)
            if data_Visualize_dict_list:                   #<======
                if "company_data" in data_Visualize_dict_list[0]:
                    data_Visualize_dict = data_Visualize_dict_list[0]["company_data"] #<======
            if not data_Visualize_dict:

                if "company_data" in json_data:
                    company_dict = json_data["company_data"]
                    if company_dict and company_dict[0]:
                        page_number = str(company_dict[0]['result_page']).lower().strip()
                        company_name = str(company_dict[0]['search_term']).lower().strip()
                        company_id = str(company_dict[0]['pid']).lower().strip()
                        if "company_name" in company_dict[0] and company_dict[0]['company_name']:
                            query_name = str(company_dict[0]['company_name']).lower().strip()
                            print "\n crawl company : ",query_name
                            source = "https://technology.globaldata.com/ict-client-prospector/#/prospectorDetails?q=" + query_name + "&n=" + company_id
                        else:
                            source = "Kable"
                    if company_id:
                        company_id += '/'
                    if not os.path.exists('./ict/data/'+ company_id ):
                        os.makedirs('./ict/data/'+ company_id)
                    #self.scrap(page_number, company_name)
                        self.req_obj = pickle.loads(json_data["req_obj_kable"])

                        self.scrap(page_number, company_name, company_id)

                    if os.path.isfile('./ict/data/' + company_id + 'ict_raw_data.json'):
                        self.ict_data_transformation.main(company_id)
                    self.display_data.main( company_id, source )
                    with open("./ict/data/"+  company_id  +"dataToVisualize.json", "r") as dj:
                        data_Visualize_dict = json.load(dj)

                    if ("byChannel" in data_Visualize_dict and not data_Visualize_dict["byChannel"]) and ("byFunction" in data_Visualize_dict and not data_Visualize_dict["byFunction"]) and ("bySegment" in data_Visualize_dict and not data_Visualize_dict["bySegment"]):
                        data_Visualize_dict = {}
                        print "no data found"
                    #print data_Visualize_dict
                    if data_Visualize_dict:
                        self.mongo_obj.storeCompanyData({"crawled_timestamp": str(time.time()).split()[0], "source_name" : "kable", "collection_name" : self.config["ict_collection"], "company_name" : mongo_company_name, "company_data" : {"ict@#@upvote:0@#@downvote:0@#@net_result:0@#@id:" + str(time.time()).split(".")[0] + "_kable" : data_Visualize_dict}})  #<=========
                        print "\n data is successfully stored in mongo for company : ", mongo_company_name
                        data_Visualize_dict_list = self.mongo_obj.getCompanyData( {"collection_name" : self.config["ict_collection"], "company_name" : mongo_company_name}) #<------
                        if data_Visualize_dict_list:
                            if "company_data" in data_Visualize_dict_list[0]:
                                data_Visualize_dict = data_Visualize_dict_list[0]["company_data"]

            data_Visualize_dict, replica_dict  = self.cleanData(data_Visualize_dict, "kable") #<======
            print "data_Visualize_dict : ",data_Visualize_dict
            print "replica_dict : ", replica_dict

            if not ppt_found_flag:
                data_for_ppt = {
                            "data" : data_Visualize_dict["kable"],
                            "ppt_name" : json_data["timestamp"],
                            "tab_label" : "ict",
                            "channel" : json_data["channel"],
                            "socket_id" : json_data["socket_id"],
                            "req_obj_kable" : json_data["req_obj_kable"],
                            "req_obj_iv" : json_data["req_obj_iv"],
                            "req_obj_discover" : json_data["req_obj_discover"]
                            }
                self.gm_client.submit_job(str(self.worker_names["tata_ppt"]), json.dumps(data_for_ppt), background= True)

            if data_Visualize_dict:
                print "Response sent"
                if json_data["channel"] in ["SFB"]:
                    return json.dumps(data_Visualize_dict["kable"])
                else:
                    # print json.dumps(data_Visualize_dict["kable"], indent = 4)
                    ui_data = {"company_data" : {}, "company_name" : "", "crawled_timestamp" : "", "source_name" : "", "replica" : {}}
                    ui_data = {"company_data" : data_Visualize_dict["kable"], "company_name" : mongo_company_name, "crawled_timestamp" : json_data["timestamp"], "source_name" : "kable", "replica" : {"company_data" : replica_dict}}
                    # print json.dumps({'ict_data': ui_data, "sId" : json_data["socket_id"]},indent =4)
                    # raw_input("--------")
                    socketIO.emit('tata_ict', {'ict_data': ui_data, "sId" : json_data["socket_id"]})
            elif json_data["channel"] not in ["SFB"]:
                data_Visualize_dict = {"kable" : {}}
                print "\n inside blank response : ", data_Visualize_dict
                socketIO.emit('tata_ict', {'ict_data': data_Visualize_dict["kable"], "sId" : json_data["socket_id"]})
            else:
                data_Visualize_dict = {"kable" : {}}
                return json.dumps(data_Visualize_dict["kable"])
        except Exception as e:
            data_Visualize_dict = {"kable" : {}}
            print "\n Error in ICT main : ", traceback.format_exc()
            print "ERROR !!! data not sent"
            if json_data["channel"] not in ["SFB"]:
                socketIO.emit('tata_ict', {'ict_data': data_Visualize_dict["kable"], "sId" : json_data["socket_id"]})
        return json.dumps(data_Visualize_dict["kable"])

if __name__ == "__main__":
    try:
        SocketConnection().connect()
        ICTMain().gearman_worker.work()
    except:
        SocketConnection().disconnect()
