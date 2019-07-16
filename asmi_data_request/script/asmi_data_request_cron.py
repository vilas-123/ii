import json
import gearman
import traceback
import time


class ExcelTaskManager(object):
    def __init__(self):
        self.gm_client = gearman.GearmanClient(["localhost:4730"])

    def storeData(self,data_to_mongo):
        try:
            stored_data = json.loads(self.gm_client.submit_job('mongo_writer', json.dumps(data_to_mongo),background = False).result)
            if stored_data:
                print ("SAVED IN MONGO")
            else:
                print ("FAILED TO SAVE IN MONGO")
        except Exception:
            print traceback.format_exc()

    def readData(self, job_data):
        response = []
        try:
            response = json.loads(self.gm_client.submit_job('mongo_reader', json.dumps(job_data),background = False).result)
        except Exception as e:
            print "Exception in mongo interface: ",traceback.format_exc()
        return response

    def client_coverge_staus(self, mongo_data):
        status = False
        if mongo_data.get("client_coverage_v2",{}):
           time_diff = int(time.time()*1000) - mongo_data["client_coverage_v2"]["timestamp"]
           if mongo_data["client_coverage_v2"]["completed"] and time_diff >= 3600000 :
               status = True
        print "client_coverge_staus : ",status
        return status

    def checkAccounts(self):
        print ("CRON JOB INITIATED")
        records = self.readData({
            "operation":"getAsmiRequestData",
            "request_type" : "task_status",
            "collection_name":"asmi_user_request_collection"})
        if records and records['mongo_data']:
            for mongo_data in records['mongo_data']:
                account_ids = list(set([d['SFAccounts_Id'] for d in mongo_data['SFAccounts']]))
                account_ids_asmi = list(set([d['SFAccounts_Id'] for d in mongo_data['ASMIAccounts']]))
                matched_ids = list(set(mongo_data['SFAccounts_mapped']).intersection(set(mongo_data['ICP_Fitment_accounts'])))
                account_ids = account_ids + account_ids_asmi
                try:
                    if len(account_ids)==len(matched_ids) and not set(account_ids).difference(set(matched_ids)) or self.client_coverge_staus(mongo_data):
                        instant = {}
                        instant['user_id'] = mongo_data['user_id']
                        instant['unique_id'] = mongo_data['unique_id']
                        # instant["sheets_required"] = mongo_data.get("sheets_in_report",[])
                        self.storeData({
                                "operation" : "setAsmiRequestData",
                                "collection_name" : "asmi_user_request_collection",
                                "request_type" : "update_job_status",
                                "user_id" : instant["user_id"],
                                "unique_id" : instant["unique_id"],
                                "update_data":{"status":"Generation"}
                            })
                        self.gm_client.submit_job('excel_creation_worker',json.dumps(instant),background = True)
                        print ("Excel Generator For Unquie Id:",mongo_data['unique_id'])
                        self.gm_client.submit_job('asmi_data_request',json.dumps({
                            "username": mongo_data["username"],
                            "user_id": mongo_data["user_id"],
                            "user_specific": True,
                            "socket_id": mongo_data["socket_id"],
                            "request_type": "status",
                            "timestamp": str(int(time.time()*1000)),
                            "email": mongo_data["user_email"],
                            "backend_job" : True,
                            "client_name" : "cron_job"
                        }),background = True)
                        print ("Status Update For Socket ID :",mongo_data['socket_id'])
                    # else:
                    #     print ("Coverage Active For :",mongo_data['unique_id'])
                except Exception:
                    print (traceback.format_exc())
        else:
            print ("NO DATA FOUND")
        print ("DONE WITH THE JOB")
if __name__ == '__main__':
    ExcelTaskManager().checkAccounts()
