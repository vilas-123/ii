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
from asmi_data_request.script.asmi_data_request_io import IO_Operation
socketIO = SocketIO('localhost', 9054, transports=['websocket'])

class AsmiDataRequest(IO_Operation):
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
        if "user_id" not in instant: instant["user_id"] = "397"

        if "uploaded_sheet_name" not in instant and "uploaded_file_name" in instant:
            instant["uploaded_sheet_name"] = instant["uploaded_file_name"]
            del instant["uploaded_file_name"]

        if "uploaded_sheet_object" not in instant and "upload_sheet" in instant:
            instant["uploaded_sheet_object"] = instant["upload_sheet"]
            del instant["upload_sheet"]

        instant["user_id"] = str(instant["user_id"])
        diary["user_id"] = instant["user_id"]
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
            "user_specific" : diary["user_specific"] if diary["user_id"] not in ["397"] else False ,
            "collection_name": "asmi_user_request_collection"
            })
        if mongo_data:
            for each_record in filter(lambda x : x["task_status"] not in ["FileValidated","Terminated"] and x["socket_id"] not in ["client_coverage_v1"],mongo_data["mongo_data"]):
                each_record["asmi_report_path"] = each_record["asmi_report_path"].replace("web/","")  if each_record["asmi_report_path"] else ""
                each_record["uploaded_sheet_path"] = each_record["uploaded_sheet_path"].replace("web/","") if each_record["uploaded_sheet_path"] else ""
                each_record = dict(filter(lambda (key,value): key in ["user_id","unique_id","user_email","recipient_email","username","date","uploaded_sheet_path",
                    "asmi_report_path","status","task_status","uploaded_sheet_name","asmi_report_name"
                ],each_record.items()))

                #TEMP##
                each_record["download_sheet"] = each_record["asmi_report_path"]
                each_record["upload_sheet"] = each_record["uploaded_sheet_path"]
                each_record["download_sheet"] = each_record["asmi_report_path"]
                each_record["uploaded_file_name"] = each_record["uploaded_sheet_name"]
                each_record["generated_file_name"] = each_record["asmi_report_name"]
                #######
                response.append(each_record)
        self.fmtEmits(instant,diary,response,"status")

    def validateReport(self,instant,diary):
        self.gm_client.submit_job('asmi_data_request_excel_validator',json.dumps({'instant':instant,'diary':diary}),background= True)
        print "CALL FORWARDED TO VALIDATE REPORT"

    def setRecipientGenerateReport(self,instant,diary):
        try:
            if instant.get("build_campaign", False):
                ### Call To Campaign builder ###########
                data_to_campaign_builder = {
                    "unique_id" : instant["unique_id"],
                    "build_campaign_account_enrichment" : True,
                    "collection_name" : "asmi_user_request_collection",
                    "uId" : instant["socket_id"],
                    "userId" : instant["user_id"],
                    "email" : instant["email"],
                    "username" : instant["username"],
                    "accounts_view": [],
                    "filters": {},
                    "offset": 0,
                    "asmi_campaign_id": "",
                    "section": "accounts",
                    "step": 0,
                    "flow_key": "campaign_builder"
                 }
                self.gm_client.submit_job('campaign_builder_call',json.dumps(data_to_campaign_builder),background= True)
                print "CALL REDIRECTED TO CAMPAIGN BUILDER"
            else:
                #### Call To Generate report ###########
                self.gm_client.submit_job('asmi_data_request_set_recipient',json.dumps({'instant':instant,'diary':diary}),background= True)
                print "CALL FORWARDED TO SET RECIPIENT GENERATE REPORT"
        except Exception as ex:
            self.log_traceback(ex)

    def clientCoverage(self,instant,diary):
        try:
            data_to_send  = {"user_id" : diary["user_id"],"username" : diary["username"],"unique_id" : diary["unique_id"],"socket_id" : instant["socket_id"]}
            self.gm_client.submit_job("", json.dumps(data_to_send), background= True)
            print ("CALL SENT ON CLIENT COVERAGE")
        except Exception:
            print traceback.format_exc()

    def clientCoverageV1(self,instant,diary):
        try:
            print ("Client Coverage - V1 Job Received")
            data_to_store = self.getADRData(instant,diary,operation_name= "get_initial_data")["return_data"]
            data_to_store["operation"] = "setAsmiRequestData"
            data_to_store["collection_name"] = "asmi_user_request_collection"
            data_to_store["request_type"] = "save_initial_status"
            self.storeData(instant,diary,data_to_store)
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
    instant = {
        "username": "sanjeev",
        "user_id": "397",
        "user_specific": "",
        "upload_sheet": "",
        "socket_id": "virP6dmhOxnxfWY30XAAAT",
        # "request_type": "set_recipient_and_generate_report",
        # "request_type": "status",
        # "request_type": "validate_report",
        # "request_type": "client_coverage_v1",
        "recipient_email" : "vishwvir@lightinfosys.com",
        "timestamp": "1560265859627",
        "email": "sanjeev.nair2@tatacommunications.com",
        "unique_id" : "virP6dmhOxnxfWY30XAAAT__4__1560265159627"
    }
    AsmiDataRequest().main(instant)
