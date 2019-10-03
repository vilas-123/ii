import json
import redis
import time
import traceback
from pymongo import MongoClient
from asmi_data_request.script.asmi_data_request_io import IO_Operation
from gearman import GearmanClient,GearmanWorker,GearmanAdminClient

class CronDataRequest(IO_Operation):
    def __init__(self):
        super(CronDataRequest, self).__init__()
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=2,decode_responses=True)
        self.ttl = 86400
        self.icp_permit_threshold = 604800 ### For 7 days
        self.coverage_permit_threshold = 2592000  # 1 month
        self.client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        self.coverage_db = self.client['coverage_status']
        self.sfdc_db = self.client['tata_sfdc_data']
        self.three_hrs = 10800000
        self.six_hrs = 21600000
        self.nine_hrs = 32400000
        self.twelve_hrs = 43200000
        self.gm_client = GearmanClient(["localhost:4730"])

    def redis_interface(self):
        pending_jobs, processing_jobs, processed_jobs = [], [], []
        pending_ids, processing_ids, processed_ids = {}, {}, {}
        try:
            redis_keys = self.redis_obj.keys(pattern = "*_accountId_data_request")
            if redis_keys:
                for each_key in redis_keys:
                    redis_data = json.loads(self.redis_obj.get(each_key))
                    if redis_data:
                        if redis_data["status"].lower() == "pending":
                            pending_jobs.append(redis_data)
                            if redis_data["account_id"] in pending_jobs: print redis_data["account_id"] ," :: ACOOUNT ID ALREADY PRESENT IN PENDING JOB"
                            pending_ids[redis_data["account_id"]] = len(pending_jobs) - 1
                        elif redis_data["status"].lower() == "processing" and int(time.time())*1000 - int(redis_data['timestamp']) > 3600000:
                            pending_jobs.append(redis_data)
                            if redis_data["account_id"] in pending_jobs: print redis_data["account_id"] ," :: ACOOUNT ID ALREADY PRESENT IN PENDING JOB"
                            pending_ids[redis_data["account_id"]] = len(pending_jobs) - 1
                        elif redis_data["status"].lower() == "processing":
                            processing_jobs.append(redis_data)
                            if redis_data["account_id"] in processing_jobs: print redis_data["account_id"] ," :: ACOOUNT ID ALREADY PRESENT IN PROCESSING JOB"
                            processing_ids[redis_data["account_id"]] = len(processing_jobs) - 1
                        elif redis_data["status"].lower() == "processed":
                            processed_jobs.append(redis_data)
                            if redis_data["account_id"] in processed_jobs: print redis_data["account_id"] ," :: ACOOUNT ID ALREADY PRESENT IN PROCESSED JOB"
                            processed_ids[redis_data["account_id"]] = len(processed_jobs) - 1
                            # self.redis_obj.delete(str(redis_data["account_id"])+"_accountId_data_request")
        except Exception:
            print traceback.format_exc()
        return pending_jobs, processing_jobs, processed_jobs,pending_ids, processing_ids, processed_ids
    
    def mongo_interface(self, pending_jobs, processing_jobs, processed_jobs, pending_ids, processing_ids, processed_ids):
        try:
            mongo_data = list(self.coverage_db['asmi_user_request_collection'].find({"task_status":"InProgress", "client_coverage_v2.completed":False},{"_id":0}))
            unique_id_completed = []
            unique_id_with_issue = []
            each_unique_id = []
            if mongo_data:
                for each_record in mongo_data:
                    unique_id = each_record["unique_id"]
                    each_unique_id.append(unique_id)
                    record_account_id = []
                    for each_account in each_record['SFAccounts'] + each_record['ASMIAccounts']:
                        account_id = each_account["SFAccounts_Id"]
                        record_account_id.append(account_id)
                        if account_id in pending_ids:
                            if unique_id not in pending_jobs[pending_ids[account_id]]["associated_unique_id"] :
                                pending_jobs[pending_ids[account_id]]["associated_unique_id"].append(unique_id)
                        elif account_id in processing_ids:
                            if unique_id not in processing_jobs[processing_ids[account_id]]["associated_unique_id"] :
                                processing_jobs[processing_ids[account_id]]["associated_unique_id"].append(unique_id)
                        elif account_id in processed_ids :
                            if unique_id not in processed_jobs[processed_ids[account_id]]["associated_unique_id"] :
                                processed_jobs[processed_ids[account_id]]["associated_unique_id"].append(unique_id)
                        else:
                            pending_jobs.append({
                                "account_id" : account_id,
                                "status": "pending",
                                "timestamp":int(time.time())*1000,
                                "data": each_account,
                                "associated_unique_id":[unique_id]
                            })
                            pending_ids[account_id] = len(pending_jobs) - 1
                    considered_completed,issue = self.considered_completed(record_account_id,each_record)
                    if considered_completed: unique_id_completed.append(unique_id)
                    if issue: unique_id_with_issue.append(unique_id)
                if each_unique_id: print "UNIQUE_ID_PICKED : ",json.dumps(each_unique_id,indent =4)
                if unique_id_completed: print "UNIQUE_ID_COMPLETED : ",json.dumps(unique_id_completed,indent =4)
                if unique_id_with_issue: print "UNIQUE_ID_WITH_ISSUE : ",json.dumps(unique_id_with_issue,indent =4)
                self.update_job_status_call_excel_interface(unique_id_completed,unique_id_with_issue)
        except Exception: print traceback.format_exc()

    def update_job_status_call_excel_interface(self, unique_id_completed,unique_id_with_issue):
        if unique_id_completed:
            self.coverage_db["asmi_user_request_collection"].update_many({"unique_id":{"$in":unique_id_completed}},{"$set": {"client_coverage_v2.completed": True, "task_status":"Generation"}})
            self.gearman_job_handler(unique_id_completed, 'excel_creation_worker')
            print "Call To Excel Generator For Unquie Ids:",unique_id_completed
        if unique_id_with_issue:
            self.coverage_db["asmi_user_request_collection"].update_many({"unique_id":{"$in":unique_id_with_issue}},{"$set": {"client_coverage_v2.issue": True}})

    def considered_completed(self,account_ids, each_record):
        considered_completed = False
        issue = False
        account_ids = set(account_ids)
        ASMIData_exist_account_ids = set(each_record["ASMIData_exist"])
        ICPFitment_exist_account_ids = set(each_record["ICPFitment_exist"])
        ASMIData_ICPFitment_exist_account_ids = set(ASMIData_exist_account_ids) & set(ICPFitment_exist_account_ids)
        ####### To get progress percentage for accounts completed ###########
        account_progress = float((len(ASMIData_ICPFitment_exist_account_ids) * 100)/len(account_ids))
        time_elapsed =  int(time.time())*1000 - each_record["client_coverage_v2"]["timestamp"] ### For time completed
        if account_ids.issubset(ASMIData_ICPFitment_exist_account_ids): considered_completed = True
        elif account_ids.issubset(ICPFitment_exist_account_ids): considered_completed = True
        elif (account_progress >= 98.0) and (time_elapsed >= self.three_hrs): considered_completed = True
        elif (account_progress >= 95.0) and (time_elapsed >= self.six_hrs): considered_completed = True
        elif (account_progress >= 90.0) and (time_elapsed >= self.nine_hrs): considered_completed = True
        elif (account_progress >= 85.0) and (time_elapsed >= self.twelve_hrs*2): considered_completed, issue = True, True 
        return considered_completed,issue

    def storeInRedis(self,redis_data):
        redis_key = str(redis_data["account_id"]) + "_accountId_data_request"
        while_condition = True
        while_loop = 0
        while while_condition:
            try:
                self.redis_obj.setex(redis_key, self.ttl, json.dumps(redis_data))
                while_condition =  False
            except Exception:
                if while_loop > 10 and while_condition: while_condition =  False
                while_loop += 1

    def update_redis_data(self,pending_jobs, processing_jobs, processed_jobs, pending_ids, processing_ids, processed_ids):
        #Deleting Processed jobs
        if processed_ids: self.redis_obj.delete(*[x+"_accountId_data_request" for x in processed_ids.keys()])
        for each_job in pending_jobs+processing_jobs: self.storeInRedis(each_job)
    
    def update_asmi_user_request_collection(self,processed_jobs, processed_ids):
        for each_job in processed_jobs:
            while_condition = True
            while_loop = 0
            while while_condition:
                try:
                    self.coverage_db["asmi_user_request_collection"].update_many({"unique_id":{"$in":each_job["associated_unique_id"]}},{"$addToSet": {"ICPFitment_exist": each_job["account_id"],"ASMIData_exist": each_job["account_id"]}})
                    while_condition =  False
                except Exception:
                    if while_loop > 10 and while_condition: while_condition =  False
                    while_loop += 1
            
    def filter_processed_account(self, pending_jobs, processing_jobs, processed_jobs, pending_ids, processing_ids, processed_ids):
        for each_account in pending_jobs + processing_jobs:
            try:
                account_id =  each_account["account_id"]
                coverage_data =  self.coverage_db["company_coverage"].find_one({"account_id":account_id},{"_id":0,"timestamp":1})
                icp_data = self.sfdc_db["icp_fitment_backend"].find_one({"sfdc_id":account_id},{"_id":0,"crawl_timestamp":1})
                if not icp_data: icp_data = self.sfdc_db["icp_fitment"].find_one({"sfdc_id":account_id},{"_id":0,"crawl_timestamp":1})
                if coverage_data and icp_data:
                    rule_1 = (int(time.time()) - self.format_timestamp(coverage_data["timestamp"])) < self.coverage_permit_threshold
                    # rule_2 = (int(time.time()) - self.format_timestamp(icp_data["crawl_timestamp"])) < self.icp_permit_threshold
                    rule_2 =  True  #Now we are considering ASMI data in backend data generation .. so we can bypass this check now.
                    if rule_1 and rule_2:
                        each_account["status"] = "processed"
                        processed_jobs.append(each_account)
                        processed_ids[account_id] = len(processed_jobs) -1
            except Exception:
                print traceback.format_exc()
        
        pending_ids_, processing_ids_ = {},{}
        processing_jobs_ = []
        pending_jobs_ = []
        for each_account in pending_jobs:
            each_account["timestamp"]  = int(time.time())*1000
            each_account["status"] = "pending"
            if each_account["account_id"] not in processed_ids:
                pending_jobs_.append(each_account)
                pending_ids_[each_account["account_id"]] = len(pending_jobs_) -1
        
        for each_account in processing_jobs:
            each_account["status"] = "processing"
            if each_account["account_id"] not in processed_ids:
                processing_jobs_.append(each_account)
                processing_ids_[each_account["account_id"]] = len(processing_jobs_) -1
                
        return pending_jobs_, processing_jobs_,processed_jobs, pending_ids_, processing_ids_,processed_ids

    def main(self):
        print "=====ASMI DATA REQUEST CRON====="
        try:
            # import pdb; pdb.set_trace()
            pending_jobs, processing_jobs, processed_jobs, pending_ids, processing_ids, processed_ids = self.redis_interface()
            self.mongo_interface(pending_jobs, processing_jobs, processed_jobs, pending_ids, processing_ids, processed_ids)
            pending_jobs, processing_jobs, processed_jobs, pending_ids, processing_ids, processed_ids = self.filter_processed_account(pending_jobs, processing_jobs, processed_jobs, pending_ids, processing_ids, processed_ids)
            self.update_asmi_user_request_collection(processed_jobs, processed_ids)
            self.update_redis_data(pending_jobs, processing_jobs, processed_jobs, pending_ids, processing_ids, processed_ids)
        except Exception: print traceback.format_exc()
        print "DONE WITH THE JOB"

if __name__ == '__main__':
    CronDataRequest().main()
