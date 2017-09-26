import requests
import json
import sys
import pprint
import gearman
import traceback
from ict_data_transformation import IctDataTransformation
from common.get_proxy import GetProxyClass
import os
import pickle
from dataToDisplay import DisplayData
from socketIO_client import SocketIO
socketIO = SocketIO('localhost', 8054, transports=['websocket'])


class SocketConnection(object):
    def connect(self):
        socketIO.emit('authenticate', {'token': 'bot'})

    def disconnect(self):
        socketIO.disconnect()

class ICTMain(object):

    def __init__(self):
        print "\n Inside ICT Main Worker....."
        self.gearman_worker = gearman.GearmanWorker(["localhost:4730"])
        with open("../common/worker_name.config", "r") as cj:
            config_json = json.load(cj)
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
        self.proxy_dict = GetProxyClass().getProxy()
        self.ict_data_transformation = IctDataTransformation()
        self.display_data = DisplayData()
        self.gearman_worker.register_task(str(config_json["ict"]), self.main)

    # def deleteFiles(self, path, file_type):
    #     filelist = [ f for f in os.listdir(path) if f.endswith(file_type) ]
    #     for f in filelist:
    #         print path + "/" + f
    #         os.remove(path+"/" + f)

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
        self.req_obj = requests.Session()
        self.req_obj.get("https://intelligence.kable.co.uk/Account/GetBillingWithLogin/", params = self.auth, headers = self.headers, proxies = self.proxy_dict)

    def searchCompanyData(self, intermediate_res = {}, companyName = "" , company_id = ""):
        try:
            companyList = intermediate_res['ClientProspectors']
            companyData = {}
            for company in companyList:
                #print companyName, company['ClientProspectorProperties']['P_CompanyName']
                print companyName , company_id , company['ClientProspectorProperties']['P_Id']
                #if company['ClientProspectorProperties']['P_CompanyName'].lower().strip() == companyName :
                if company['ClientProspectorProperties']["P_Id"] == company_id :
                    companyData = company['ClientProspectorProperties']
                if companyData:
                     break
            if not companyData:
                print "\n No Data Found for company : ", companyData
            if companyData:
                with open('ict_flat.json','r') as json_data:
                    jsonFormat = json.load(json_data)
                keysInFormat = jsonFormat.keys()

                for key in keysInFormat:
                    jsonFormat[key]['budget_numerical'] = companyData[key]

                with open('./data/ict_raw_data.json', 'w') as outfile:
                    json.dump(jsonFormat, outfile , indent = 4)
                print "\n created ict raw data for company : ", companyName , company_id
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

    def scrap2(self, pageNo, companyName, req_obj):
        try:
            companyName = companyName.lower()
            self.company_search_param["SearchTerms"] = companyName
            self.company_search_param["PageNumber"] = pageNo
            search_response = req_obj.get(self.company_search_link, params = self.company_search_param, proxies = self.proxy_dict)
            self.searchCompanyData(search_response, companyName)
        except Exception as e:
            print "\n Error in ICT scrap2 : ", traceback.format_exc()

    def main(self, job, gearman_job):
        data_Visualize_dict = {}
        print "inside main ..........."
        try:
            #self.deleteFiles("./data", ".json")
            print "inside main ..........."
            page_number = ""
            company_name = ""
            json_data = json.loads(gearman_job.data)
            # self.login()

            {"results" : data_Visualize_dict}
            print "\n inside main...", json.dumps(json_data, indent = 4)
            if "company_data" in json_data:
                company_dict = json_data["company_data"]
                if company_dict and company_dict[0]:
                    page_number = str(company_dict[0]['result_page']).lower().strip()
                    company_name = str(company_dict[0]['search_term']).lower().strip()
                    company_id = str(company_dict[0]['pid']).lower().strip()
                #self.scrap(page_number, company_name)
                self.req_obj = pickle.loads(json_data["req_obj_kable"])
                self.scrap(page_number, company_name, company_id)
                if os.path.isfile('./data/ict_raw_data.json'):
                    self.ict_data_transformation.main()
                self.display_data.main()
                with open("./data/dataToVisualize.json", "r") as dj:
                    data_Visualize_dict = json.load(dj)
                print data_Visualize_dict
        except Exception as e:
            print "\n Error in ICT main : ", traceback.format_exc()
            data_Visualize_dict = {}
        if "byChannel" in data_Visualize_dict and not data_Visualize_dict["byChannel"] and "byFunction" in data_Visualize_dict and not data_Visualize_dict["byFunction"] and "bySegment" in data_Visualize_dict and not data_Visualize_dict["bySegment"]:
            data_Visualize_dict = {}
        socketIO.emit('tata_ict', {'ict_data': data_Visualize_dict})
        return json.dumps(data_Visualize_dict)

if __name__ == "__main__":
    try:
        SocketConnection().connect()
        ICTMain().gearman_worker.work()
    except:
        SocketConnection().disconnect()
