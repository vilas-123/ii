import json
import gearman
import time
import traceback
import os
import unidecode
import pandas as pd
from tqdm import tqdm
from datetime import datetime
from socketIO_client import SocketIO
socketIO = SocketIO('localhost', 9054, transports=['websocket'])

class IO_Operation(object):
    def __init__(self):
        super(IO_Operation, self).__init__()

    def log_traceback(self,ex):
        alert = {
            "alert": " :: Asmi Account Enrichment Request :: ",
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
        print json.dumps(data_to_send,indent =4)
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
                "email_id" : [diary["email"]],
                "unique_id" : diary["unique_id"]
                }
            if diary["status"].lower() == "valid":
                data_to_send["data"]["sheets_in_report"] = ["Firmographics Data",
                    "ICT Breakdown Details",
                    "ICP Products Details",
                    "Opportunities Details",
                    "Vendor Details",
                    "Relationship Summary Details"]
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

    def clientCoverage(self,instant,diary):
        try:
            data_to_send  = {
                "user_id" : diary["user_id"],
                "username" : diary["username"],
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
            sheet_path = "web/asmi_data_request/input/"+file_name+".xlsx"
            with open(sheet_path,"wb") as wf:
                wf.write(bytearray(instant["upload_sheet"]["data"]))
            diary["upload_sheet_path"] = sheet_path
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
        headers = ["_".join(h.strip().split()).lower() for h in list(df)]
        if "account_name" in headers:
            diary["status"] = "Valid"
            for account in excel_data:
                temp_acc = {}
                for key,value in account.items():
                    key = "_".join(key.strip().split()).lower()
                    if key == "account_id" and value == "NA":
                        temp_acc["account_id"] = ""
                    else:
                        temp_acc[key] = value
                final_data.append(temp_acc)
            diary["converted_data"] = final_data
        else:
            diary["status"] = "Invalid"
        diary["error_message"] = ""

class AsmiDataRequest(IO_Operation,DataProcessing):
    def __init__(self):
        super(AsmiDataRequest, self).__init__()
        self.request_type = {
            "status" : self.getStatus,
            "validate_report" : self.validateReport,
            "set_recipient_and_generate_report" : self.setRecipientGenerateReport,
            "client_coverage_v1" : self.clientCoverageV1
        }
        self.gm_client = gearman.GearmanClient(["localhost:4730"])
        self.gm_worker = gearman.GearmanWorker(["localhost:4730"])
        self.gm_worker.register_task("asmi_data_request", self.interface)
        print "AsmiDataRequest LOADED"

    def receptionist(self,instant,diary):
        diary["upload_sheet_path"] = ""
        diary["download_sheet"] = ""
        diary["json_file"] = ""
        diary["converted_data"] = []
        diary["user_id"] = str(instant["user_id"])
        diary["email"] = instant["email"]
        diary["timestamp"] = str(instant["timestamp"])
        diary["username"] = instant["username"]
        diary["user_specific"] = True
        diary["date"] = datetime.utcfromtimestamp(int(time.time())).strftime('%d-%m-%Y %H:%M:%S')
        diary["unique_id"] = instant.get("unique_id","")
        if not diary["unique_id"] or instant["request_type"] == "validate_report":
            diary["unique_id"] = instant["socket_id"] + "__" + str(instant["user_id"]) + "__" + str(instant["timestamp"])

    def getStatus(self,instant,diary):
        response = []
        mongo_data = self.readData({
            "operation":"getAsmiRequestData",
            "request_type" : "status",
            "user_id": diary["user_id"],
            "user_specific" : diary["user_specific"],
            "collection_name": "asmi_user_request_collection"
            })
        if mongo_data:
            for each_record in filter(lambda x : x["task_status"] not in ["Initialized","Terminated"] and x["socket_id"] not in ["client_coverage_v1"],mongo_data["mongo_data"]):
                each_record["download_sheet"] = each_record["download_sheet"].replace("web/","")  if each_record["download_sheet"] else ""
                each_record["upload_sheet"] = each_record["upload_sheet"].replace("web/","") if each_record["upload_sheet"] else ""
                each_record = dict(filter(lambda (key,value): key in ["user_id","unique_id","user_email","recipient_email","username","date","upload_sheet",
                    "download_sheet","status","task_status","uploaded_file_name","generated_file_name"
                ],each_record.items()))
                response.append(each_record)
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
            "user_email" : diary["email"],
            "recipient_email" : [diary["email"]],
            "username" : diary["username"],
            "socket_id" : instant["socket_id"],
            "timestamp": diary["timestamp"],
            "date" : diary["date"],
            "upload_sheet" : diary["upload_sheet_path"],
            "uploaded_file_name":instant["uploaded_file_name"],
            "generated_file_name":"",
            "download_sheet" : diary["download_sheet"],
            "status" : diary["status"],
            "converted_data" : diary["converted_data"],
            "ASMIAccounts" : [],
            "SFAccounts": [],
            "SFAccounts_mapped" : [],
            "ICP_Fitment_accounts" : [],
            "Non_SFAccounts": [],
            "task_status" : "Initialized"  if diary["status"] == "Valid" else "Terminated",
            "sheets_in_report" : []
        })
        self.fmtEmits(instant,diary,"","data_status")

    def setRecipientGenerateReport(self,instant,diary):
        try:
            self.storeData(instant,diary,{
                "operation" : "setAsmiRequestData",
                "collection_name" : "asmi_user_request_collection",
                "request_type" : "update_data",
                "user_id" : diary["user_id"],
                "unique_id" : diary["unique_id"],
                "update_data" : {
                    "recipient_email" : instant["recipient_email"],
                    "sheets_in_report" : instant["sheets_in_report"],
                    "task_status" : "InProgress"
                    # "ASMIAccounts" : diary["ASMIAccounts"],
                    # "SFAccounts": diary["SFAccounts"],
                    # "Non_SFAccounts": diary["Non_SFAccounts"],
                }
            })
            self.getStatus(instant,diary)
            self.clientCoverage(instant,diary)
        except Exception as ex:
            self.log_traceback(ex)
        
    def clientCoverageV1(self,instant,diary):
        try:
            print ("Client Coverage - V1 Job Received")
            self.storeData(instant,diary,{
                "operation" : "setAsmiRequestData",
                "collection_name" : "asmi_user_request_collection",
                "request_type" : "save_initial_status",
                "user_id" : diary["user_id"],
                "unique_id" : diary["unique_id"],
                "user_email" : diary["email"],
                "recipient_email" : [diary["email"]],
                "username" : diary["username"],
                "socket_id" : instant["socket_id"],
                "timestamp": diary["timestamp"],
                "date" : diary["date"],
                "upload_sheet" : instant["upload_sheet_path"],
                "uploaded_file_name":instant["uploaded_file_name"],
                "generated_file_name":"",
                "download_sheet" : instant["download_sheet"],
                "status" : "client_coverage_v1__Valid",
                "converted_data" : instant["converted_data"],
                "ASMIAccounts" : [],
                "SFAccounts": [],
                "SFAccounts_mapped" : [],
                "ICP_Fitment_accounts" : [],
                "Non_SFAccounts": [],
                "task_status" : "client_coverage_v1",
                "sheets_in_report" : []
            })
            self.clientCoverage(instant,diary)
        except Exception:
            print traceback.format_exc()

    def main(self, instant):
        try:
            diary = {}
            print ("REQUEST TYPE : ",instant["request_type"])
            self.receptionist(instant,diary)
            self.request_type[instant["request_type"]](instant,diary)
        except Exception as e:
            self.log_traceback(e)
        print("DONE WITH THE JOB...")
        return json.dumps({})

    def interface(self,_,g_d):
        print("CALL RECEIVED...")
        instant = json.loads(g_d.data)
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
