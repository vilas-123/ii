import json
import gearman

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
    
    def checkAccounts(self):
        print ("CRON JOB INITIATED")
        records = self.readData({
            "operation":"getAsmiRequestData",
            "request_type" : "task_status",
            "collection_name":"asmi_user_request_collection"})
        if records and records['mongo_data']:
            for mongo_data in records['mongo_data']:
                account_ids = [d['SFAccounts_Id'] for d in mongo_data['SFAccounts']]
                matched_ids = mongo_data['SFAccounts_mapped']
                try:
                    if len(account_ids)==len(matched_ids) and not set(account_ids).difference(set(matched_ids)) or True:
                        instant = {}
                        instant['user_id'] = mongo_data['user_id']
                        instant['unique_id'] = mongo_data['unique_id']
                        self.storeData({
                                "operation" : "setAsmiRequestData",
                                "collection_name" : "asmi_user_request_collection",
                                "request_type" : "update_job_status",
                                "user_id" : instant["user_id"],
                                "unique_id" : instant["unique_id"],
                                "update_data":{"status":"Generation"} 
                            })
                        self.gm_client.submit_job('excel_creation_worker',json.dumps(instant),background = True)
                        print ("Call Sent On Excel Generator For :",mongo_data['unique_id'])
                    else:
                        print ("Coverage Active For :",mongo_data['unique_id'])
                except Exception:
                    print (traceback.format_exc())
        else:
            print ("NO DATA FOUND")
        print ("DONE WITH THE JOB")
if __name__ == '__main__':
    ExcelTaskManager().checkAccounts()