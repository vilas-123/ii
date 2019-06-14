import json
import gearman
import time
import traceback
import os
import unidecode
import pandas as pd
from tqdm import tqdm
from datetime import datetime
from helper.cleaner import Cleaner
from socketIO_client import SocketIO
from worker import Runner
from tatabot.extractor.company_identifier import CompanyIdentifier
socketIO = SocketIO('localhost', 9054, transports=['websocket'])

class IO_Operation(object):
    def __init__(self):
        super(IO_Operation, self).__init__()

    def log_traceback(self,ex):
        alert = {
            "alert": " :: MONGO READER ERROR :: ",
            "recipients" : ["vishwvir@lightinfosys.com"]
        }
        alert["alert"] = alert["alert"] + str(ex)
        print (alert["alert"])
        self.gm_client.submit_job("alert_about_issues", json.dumps(alert), background= True)

    def readData(self, job_data):
        response = []
        try:
            response = json.loads(self.gm_client.submit_job('mongo_reader', json.dumps(job_data),background = False).result)
        except Exception as e:
            print "Exception in mongo interface: ",traceback.format_exc()
        return response

    def uiEmits(self,instant,data_to_send):
        socketIO.emit('asmi_data_request', data_to_send)
        print "USER DATA EMITTED"

    def fmtEmits(self,instant, diary, response, job_type):
        data_to_send = {
            "sId" : instant["socket_id"]
        }
        if job_type == "status":
            data_to_send["data"] = {
                "request_type" : "status",
                "history" : response
            }
        elif job_type == "data_status":
            data_to_send["data"] = {
                "request_type" : "data_status",
                "data_status" : diary["status"],
                "email_id" : diary["email"],
                "unique_id" : diary["unique_id"]
            }
        self.uiEmits(instant,data_to_send)

    def storeData(self,instant,diary,data_to_mongo):
        try:
            stored_data = json.loads(self.gm_client.submit_job('mongo_writer', json.dumps(data_to_mongo),background = False).result)
            if stored_data:
                print ("SAVED IN MONGO")
            else:
                print ("FAILED TO SAVE IN MONGO")
        except Exception:
            print traceback.format_exc()
    
    def generateCompanyData(self, query, query_variation,companies_list):
        if not companies_list:
            data_to_send = {"email_id":"asmiv1@test.com","query": unicode(query)}
            companies_list = sum(self.comp_extractor_obj.getCompany(data_to_send).values(),[])
        companies_list = self.worker_obj.add_ordered_search_names(companies_list)
        if companies_list:
            for c_dict in companies_list:
                c_dict["search_term"] = query_variation
                c_dict["company_name"] = query
        return companies_list

    def clientCoverage(self,instant,diary):
        try:
            data_to_send  = {
                "user_id" : diary["user_id"],
                "unique_id" : diary["unique_id"],
                "socket_id" : instant["socket_id"]
            }
            self.gm_client.submit_job("client_coverage", json.dumps(data_to_send), background= True)
            print ("CALL SENT ON CLIENT COVERAGE")
        except Exception:
            print traceback.format_exc()

class DataProcessing(object):
    def __init__(self):
        super(DataProcessing, self).__init__()

    def objectToExcel(self,instant,diary):
        try:
            file_name = diary["user_id"] + "_" + diary["timestamp"]
            sheet_path = "asmi_data_request/input/"+file_name+".xlsx"
            with open(sheet_path,"wb") as wf:
                wf.write(bytearray(instant["upload_sheet"]["data"]))
            diary["upload_sheet_path"] = sheet_path
        except Exception:
            print traceback.format_exc()

    def asmiMapping(self,diary):
        for index, accounts in enumerate(tqdm(diary["converted_data"])):
            try:
                RESOLVED = False
                account_id = accounts.get("account_id","")
                query = accounts.get("account_name","").strip().lower()
                if isinstance(query,unicode): query = unidecode.unidecode(query)
                query_variation = self.cln_obj.synonymsMatch(query, True)
                if account_id:
                    company_data = []
                    sfdc_company_data = []
                    mongo_data = self.readData({
                        "operation":"getAsmiRequestData",
                        "request_type" : "sfdc_presence_asmi_mapping",
                        "user_id": diary["user_id"],
                        "account_id" :account_id,
                        "collection_name":"tata_company_search_sfdc"})
                    if mongo_data:
                        company_data = mongo_data["company_search_sfdc_data"]
                        sfdc_company_data = mongo_data["tata_sfdc_companies_data"]
                    if sfdc_company_data and company_data :
                        diary["ASMIAccounts"].extend(self.generateCompanyData(query, query_variation,sfdc_company_data))
                        RESOLVED = True
                    elif sfdc_company_data:
                        diary["SFAccounts"].extend(self.generateCompanyData(query, query_variation,sfdc_company_data))
                        RESOLVED = True
                elif accounts.get("account_name",""):
                    sfdc_company_data = self.generateCompanyData(query, query_variation,[])
                    if sfdc_company_data:
                        diary["SFAccounts"].extend(sfdc_company_data)
                        RESOLVED = True
                if not RESOLVED:
                    diary["Non_SFAccounts"].append({
                        "account_id" : account_id,
                        "account_name":query,
                        "stripped_name":query_variation,
                        "search_term":query_variation})
            except Exception:
                print traceback.format_exc()

    def excelConversion(self, diary):
        diary["converted_data"] = []
        excel_data = []
        sheet = diary["upload_sheet_path"]
        xls_file = pd.ExcelFile(sheet)
        df = xls_file.parse(str(xls_file.sheet_names[0]))
        df = df.fillna(value = "")
        excel_data = df.to_dict(orient = "records")
        final_data = []
        headers = ["_".join(h.split()).lower() for h in list(df)]
        if "account_name" in headers:
            diary["status"] = "valid"
            for account in excel_data:
                temp_acc = {}
                for key,value in account.items():
                    key = "_".join(key.split()).lower()
                    if key == "account_id" and value == "NA":
                        temp_acc["account_id"] = ""
                    else:
                        temp_acc[key] = value
                final_data.append(temp_acc)
            diary["converted_data"] = final_data
        else:
            diary["status"] = "invalid"

class AsmiDataRequest(IO_Operation,DataProcessing):
    def __init__(self):
        super(AsmiDataRequest, self).__init__()
        self.cln_obj = Cleaner()
        self.worker_obj = Runner()
        self.io_operation = IO_Operation()
        self.data_processing = DataProcessing()
        self.comp_extractor_obj = CompanyIdentifier()
        self.request_type = {
            "status" : self.getStatus,
            "validate_report" : self.validateReport,
            "set_recipient_and_generate_report" : self.setRecipientGenerateReport
        }
        self.gm_client = gearman.GearmanClient(["localhost:4730"])
        self.gm_worker = gearman.GearmanWorker(["localhost:4730"])
        self.gm_worker.register_task("asmi_data_request", self.interface)
        print "AsmiDataRequest LOADED"

    def receptionist(self,instant,diary):
        diary["ASMIAccounts"] = []
        diary["SFAccounts"] = []
        diary["Non_SFAccounts"] = []
        diary["upload_sheet_path"] = ""
        diary["download_sheet"] = ""
        diary["json_file"] = ""
        diary["converted_data"] = []
        diary["user_id"] = str(instant["user_id"])
        diary["email"] = instant["email"]
        diary["timestamp"] = str(instant["timestamp"])
        diary["username"] = instant["username"]
        diary["SFAccounts"] = []
        diary["Non_SFAccounts"] = []
        diary["user_specific"] = True
        diary["date"] = datetime.utcfromtimestamp(int(time.time())).strftime('%d-%m-%Y %H:%M:%S')
        if instant["request_type"] == "validate_report":
            diary["unique_id"] = instant["socket_id"] + "__" + str(instant["user_id"]) + "__" + str(instant["timestamp"])
        else:
            diary["unique_id"] = instant.get("unique_id",instant["socket_id"] + "__" + str(instant["user_id"]) + "__" + str(instant["timestamp"]))
        
        #for demo purpose :
        # diary["unique_id"] = instant["socket_id"] + "__" + str(instant["user_id"])
        # instant["request_type"] = "set_recipient_and_generate_report"
        # instant["recipient_email"] = "vishwvir@lightinfosys.com"
        # diary["unique_id"] = "Z7FYYhRFp_OlwfwmAAAr__4__1560507495604"
        
        print "Diary : ",json.dumps(diary,indent =4)

    def getStatus(self,instant,diary):
        response = self.readData({
            "operation":"getAsmiRequestData",
            "request_type" : "status",
            "user_id": diary["user_id"],
            "user_specific" : diary["user_specific"],
            "collection_name": "asmi_user_request_collection"
            })
        if response: response = response["mongo_data"]
        else: response = []
        self.fmtEmits(instant,diary,response,"status")

    def validateReport(self,instant,diary):
        self.objectToExcel(instant,diary)
        self.excelConversion(diary)
        self.storeData(instant,diary,{
            "operation" : "setAsmiRequestData",
            "collection_name" : "asmi_user_request_collection",
            "request_type" : "save_initial_status",
            "user_id" : diary["user_id"],
            "unique_id" : diary["unique_id"],
            "recipient_email" : diary["email"],
            "username" : diary["username"],
            "socket_id" : instant["socket_id"],
            "timestamp": diary["timestamp"],
            "date" : diary["date"],
            "upload_sheet" : diary["upload_sheet_path"],
            "download_sheet" : diary["download_sheet"],
            "status" : diary["status"],
            "converted_data" : diary["converted_data"],
            "ASMIAccounts" : diary["ASMIAccounts"],
            "SFAccounts": diary["SFAccounts"],
            "SFAccounts_mapped" : [],
            "Non_SFAccounts": diary["Non_SFAccounts"],
            "task_status" : "Initialized"
        })
        self.fmtEmits(instant,diary,"","data_status")

    def setRecipientGenerateReport(self,instant,diary):
        try:
            mongo_data = self.readData({
                "operation":"getAsmiRequestData",
                "user_id": diary["user_id"],
                "unique_id" :diary["unique_id"],
                "request_type" : "get_data",
                "collection_name":"asmi_user_request_collection"})
            diary["converted_data"] = mongo_data["converted_data"]
            self.asmiMapping(diary)
            self.storeData(instant,diary,{
                "operation" : "setAsmiRequestData",
                "collection_name" : "asmi_user_request_collection",
                "request_type" : "update_data",
                "user_id" : diary["user_id"],
                "unique_id" : diary["unique_id"],
                "update_data" : {
                    "recipient_email" : instant["recipient_email"],
                    "ASMIAccounts" : diary["ASMIAccounts"],
                    "SFAccounts": diary["SFAccounts"],
                    "Non_SFAccounts": diary["Non_SFAccounts"],
                    "task_status" : "InProgress"
                }
            })
        except Exception as ex:
            self.log_traceback(ex)
        self.clientCoverage(instant,diary)

    def main(self, instant):
        try:
            diary = {}
            self.receptionist(instant,diary)
            print ("REQUEST TYPE : ",instant["request_type"])
            self.request_type[instant["request_type"]](instant,diary)
        except Exception as e:
            self.log_traceback(e)
        print("DONE WITH THE JOB...")
        return json.dumps({})
    
    def interface(self,_,g_d):
        print("CALL RECEIVED...")
        instant = json.loads(g_d.data)
        print json.dumps(instant,indent =4)
        response = self.main(instant)
        return response

if __name__ == "__main__":
    AsmiDataRequest().gm_worker.work()
    # instant = {
    #     "username": "sanjeev",
    #     "user_id": "4",
    #     "user_specific": True,
    #     "upload_sheet": "",
    #     "socket_id": "virP6dmhOxnxfWY30XAAAT",
    #     "request_type": "validate_report",
    #     "timestamp": "1560265159627",
    #     "email": "sanjeev.nair2@tatacommunications.com"
    # }
    # instant = {
    #     "username": "sanjeev",
    #     "user_id": "4",
    #     "user_specific": "",
    #     "upload_sheet": "",
    #     "socket_id": "virP6dmhOxnxfWY30XAAAT",
    #     "request_type": "set_recipient_and_generate_report",
    #     "recipient_email" : "vishwvir@lightinfosys.com",
    #     "timestamp": "1560265859627",
    #     "email": "sanjeev.nair2@tatacommunications.com",
    #     "unique_id" : "virP6dmhOxnxfWY30XAAAT__4__1560265159627"
    # }
    # AsmiDataRequest().main(instant)
