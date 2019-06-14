import json
import gearman
import time
import traceback
import os
import unidecode
import pandas as pd
from tqdm import tqdm
from datetime import datetime
from pprint import pprint

class CoverageWorker(object):
    def __init__(self):
        self.gm_client = gearman.GearmanClient(["localhost:4730"])
        self.gm_worker = gearman.GearmanWorker(["localhost:4730"])
        self.gm_worker.register_task("client_coverage", self.main)
        self.gearman_admin_client =  gearman.GearmanAdminClient(["localhost:4730"])
    
    def readData(self, job_data):
        response = []
        try:
            response = json.loads(self.gm_client.submit_job('mongo_reader', json.dumps(job_data),background = False).result)
        except Exception as e:
            print "Exception in mongo interface: ",traceback.format_exc()
        return response
    
    def NRReceiver_interface(self,instant,mongo_data):
        print ("Conveying Job To Name Resolution Receiver")
        accounts = mongo_data["SFAccounts"] + mongo_data["ASMIAccounts"]
        for index, each_instant in enumerate(tqdm(accounts)):
            try:
                data_to_send = {
                    "user_id": mongo_data["user_id"],
                    "username": mongo_data["username"],
                    "user_type": "analyst",
                    "channel": "excel_interface",
                    "uId": instant["socket_id"],
                    "email_id": mongo_data["recipient_email"],
                    "timestamp": mongo_data["timestamp"],
                    "unique_id": mongo_data["unique_id"] + "__" + str(index),
                    "coverage_unique_id": mongo_data["unique_id"],
                    "companies_list": [each_instant],
                    "query": each_instant["SFAccounts_Name"]
                }
                self.gm_client.submit_job("tata_search_list_provider", json.dumps(data_to_send), background= True)
                # data_to_send.update({
                #     "remote_ip": "default-user",
                #     "timestamp": str(int(time.time())),
                #     "page":"propensity_page",
                #     "account_id":each_instant["SFAccounts_Id"]
                # })
                # self.gm_client.submit_job("tata_chat_worker", json.dumps(data_to_send), background=True)
                self.dynamicSleep()
            except Exception:
                print traceback.format_exc()

    def dynamicSleep(self):
        time.sleep(10)
        pending_jobs = self.get_pending_jobs()
        while pending_jobs:
            sleep_time = int(pending_jobs*3)
            print "\tJobs are not completed"
            for i in tqdm(range(sleep_time),ncols=80,desc="\tSleeping"):time.sleep(1)
            pending_jobs = self.get_pending_jobs(True)

    def get_pending_jobs(self,log=False):
        job_threshold = 15
        ignore_jobs = ['tata_recent_development','swot_strategy','tata_ict','asmi_data_request','tatacomm_initial_msg_worker','lsi_wmd_worker_sharepoint','tata_heatmap_accumulator','tata_ppt','refill_tabs','tata_login_request', "tata_research_tab_reciever","save_raw_data_discover", "tata_product_accumulator"]
        status_response = filter(lambda x: x['task'] not in ignore_jobs and x['queued'], list(self.gearman_admin_client.get_status()))
        sel_status_response = filter(lambda x: x['task'] in ["kable_login"] and x['queued'], list(self.gearman_admin_client.get_status()))
        count = sum(map(lambda x:x['queued'],status_response))
        sel_count = sum(map(lambda x:x['queued'],sel_status_response))
        if count<=job_threshold and not (sel_status_response and sel_count > 2):  count = 0
        if log:
            pprint(map(lambda x:(x['task'],x['queued']),status_response))
            print "\tFINALE COUNT :",count
        return count
    
    def main(self,gjob,gdata):
        print("CALL RECEIVED...")
        instant = json.loads(gdata.data)
        mongo_data = self.readData({
            "operation":"getAsmiRequestData",
            "user_id": instant["user_id"],
            "unique_id" :instant["unique_id"],
            "request_type" : "get_data",
            "collection_name":"asmi_user_request_collection"})
        if mongo_data: self.NRReceiver_interface(instant,mongo_data)
        print ("DONE WITH THE JOB")
        return ""
        
if __name__ == '__main__':
    CoverageWorker().gm_worker.work()
