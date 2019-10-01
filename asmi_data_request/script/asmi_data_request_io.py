import json
import traceback
from socketIO_client import SocketIO
from collections import OrderedDict
from gearman.errors import ConnectionError, ExceededConnectionAttempts, ServerUnavailable,InvalidClientState,InvalidAdminClientState

socketIO = SocketIO('localhost', 9054, transports=['websocket'])

class IO_Operation(object):
    def __init__(self):
        super(IO_Operation, self).__init__()
        print ("IO_Operation LOADED")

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
                data_to_send["data"]["sheets_in_report"] = [
                    "Firmographics Data",
                    "ICT Breakdown Details",
                    "ICP Products Details",
                    "Opportunities Details",
                    "Vendor Details",
                    "Contacts Data",
                    "Blended Intent",
                    "Relationship Summary Details"
                ]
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

    def getADRData(self,instant,diary,data = {"return_data" : OrderedDict()},operation_name= "get_initial_data"):
        try:
            if operation_name == "get_initial_data":
                data["return_data"]["username"] = diary["username"]

                data["return_data"]["user_id"] = diary["user_id"]
                data["return_data"]["unique_id"] = diary["unique_id"]

                data["return_data"]["user_email"] = diary["email"]
                data["return_data"]["recipient_email"] = [diary["email"]]

                data["return_data"]["socket_id"] = instant["socket_id"]

                data["return_data"]["timestamp"] = diary["timestamp"]
                data["return_data"]["date"] = diary["date"]

                data["return_data"]["uploaded_sheet_path"] = diary["uploaded_sheet_path"]
                data["return_data"]["uploaded_sheet_name"] = instant["uploaded_sheet_name"]
                data["return_data"]["asmi_report_name"] = ""
                data["return_data"]["asmi_report_path"] = ""

                data["return_data"]["converted_data"] = diary["converted_data"]
                data["return_data"]["ASMIAccounts"] = []
                data["return_data"]["SFAccounts"] = []
                data["return_data"]["Non_SFAccounts"] = []
                data["return_data"]["ASMIData_exist"] = []
                data["return_data"]["ICPFitment_exist"] = []

                data["return_data"]["sheets_in_report"] = []
                data["return_data"]["status"] = diary["status"]
                data["return_data"]["task_status"] = "FileValidated" if diary["status"] == "Valid" else "Terminated"
        except Exception:
            print traceback.format_exc()
        return data

    def format_timestamp(self,timestamp):
        timestamp = str(timestamp)[:10]
        if "." in timestamp:
            timestamp = timestamp.split(".")[0]
        if len(timestamp) < 10:
            len_diff = 10 -len(timestamp)
            timestamp = str(int(timestamp) * (10 ** len_diff))
        timestamp = int(timestamp)
        return timestamp

    def while_handler(self,while_loop, while_condition,exception_name_):
        time.sleep(2)
        if while_loop[exception_name_] > 5: while_condition = False
        while_loop[exception_name_] += 1
        return while_loop, while_condition

    def gearman_job_handler(self,instant, job_name):
        while_condition = True
        while_loop = {
            "ExceededConnectionAttempts" : 0,
            "InvalidClientState" : 0,
            "InvalidAdminClientState" : 0,
            "ServerUnavailable" : 0
        }
        while while_condition:
            try:
                self.gm_client.submit_job(job_name, json.dumps(instant), background= True)
                while_condition = False
            except ExceededConnectionAttempts:
                while_loop, while_condition = self.while_handler(while_loop, while_condition,"ExceededConnectionAttempts")
                if not  while_condition : print "ExceededConnectionAttempts :: ", json.dumps(instant,indent=4)
            except InvalidClientState:
                while_loop, while_condition = self.while_handler(while_loop, while_condition,"InvalidClientState")
                if not  while_condition : print "InvalidClientState :: ", json.dumps(instant,indent=4)
            except InvalidAdminClientState:
                while_loop, while_condition = self.while_handler(while_loop, while_condition,"InvalidAdminClientState")
                if not  while_condition : print "InvalidAdminClientState :: ", json.dumps(instant,indent=4)
            except Exception:
                while_condition = False
                print "{} :: ".format(job_name),traceback.format_exc() ,json.dumps(instant,indent =4)
