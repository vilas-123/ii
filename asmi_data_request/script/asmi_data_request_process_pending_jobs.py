import json
import re
import traceback
import redis
import time
from tqdm import tqdm
from unidecode import unidecode
from gearman import GearmanClient,GearmanWorker,GearmanAdminClient


class PendingJobFilter(object):
    def __init__(self):
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=2)
        self.gm_worker = GearmanWorker(["localhost:4730"])
        self.gm_client = GearmanClient(["localhost:4730"])
        self.gearman_admin_client =  GearmanAdminClient(["localhost:4730"])
        self.sleep_threshold = 1800 #30 min
        self.ttl = 86400
        print("LOADED")

    def update_redis_data(self, each_instant,job_status):
        account_id = each_instant["data"]["SFAccounts_Id"]
        each_instant["status"] = job_status
        each_instant["timestamp"] = str(int(time.time()*1000))
        self.redis_obj.setex(str(account_id)+"_accountId_data_request",self.ttl,json.dumps(each_instant))

    def while_sleep_time(self,sleep_time,pending_jobs):
        if sleep_time >= self.sleep_threshold or pending_jobs: sleep_time = 100
        elif not pending_jobs: sleep_time += 100
        else: sleep_time += 100
        print ("SLEEPING FOR : ",sleep_time," seconds")
        time.sleep(sleep_time)
        return sleep_time

    def get_redis_pending_jobs(self):
        job_keys = self.redis_obj.keys(pattern = "*_accountId_data_request")
        job_data = []
        if job_keys:
            for each_key in job_keys:
                redis_data = json.loads(self.redis_obj.get(each_key))
                if redis_data["status"].lower() == "pending":
                    job_data.append(redis_data)
        return job_data

    def dynamicSleep(self):
        time.sleep(1)
        pending_jobs = self.get_gearman_pending_jobs()
        while pending_jobs:
            sleep_time = int(pending_jobs)
            for i in tqdm(range(sleep_time),ncols=80,desc="\tsleeping"): 
                time.sleep(1)
            pending_jobs = self.get_gearman_pending_jobs(True)

    def get_gearman_pending_jobs(self,log=False):
        job_threshold = 45
        ignore_jobs = [
            'tata_ict',
            'tata_finance',
            'tata_overview',
            'swot_strategy',
            'tata_recent_development',
            'tata_geographic',
            'marketing_dependency_call',
            'propensity_page_call',
            'propensity_marketing_view',
            'excel_email_responder',
            'emailer_worker',
            'client_coverage',
            'asmi_data_request',
            'tatacomm_initial_msg_worker',
            'lsi_wmd_worker_sharepoint',
            'tata_heatmap_receiver',
            'tata_heatmap_accumulator',
            'tata_ppt',
            'refill_tabs',
            'tata_login_request',
            "tata_research_tab_reciever",
            "save_raw_data_discover",
            "tata_product_accumulator",
            "tata_coverage_mongo_operations",
            "asmi_data_request_set_recipient",
            "excel_creation_worker",
            "mongo_reader",
            "mongo_writer",
            "tata_yahoo_finance_login",
            "tcs_calendar",
            "alice_AutoBotHR",
            "bing_spell_checker",
            "tata_search_list_accumulator",
            "tata_analyst_newsletter_html",
            "corporate_login",
            "training_handler",
            "alice_random_AutoBotHR",
            "document_handler",
            "sfdc_login",
            "doc_background_worker",
            "sharepoint_feedback",
            "tata_login_request",
            "asmi_data_request_excel_validator",
            "random_light_handler",
            "language_identifier",
            "tata_sfdc",
            "login_request_kable",
            "tatacomm_refresh_reply",
            "discover_login",
            "tata_chat_worker",
            "tata_spacy_worker",
            "sentence_worker",
            "tata_search_list_provider",
            "alert_about_issues",
            "get_set_mysql",
            "embedding_worker",
            "craft_login",
            "excel_email_responder",
            "asmi_data_request_set_recipient",
            "newsletter_html_worker",
            "sad_handler",
            "query_handler",
            "zauba_login",
            "refill_tabs",
            "login_request_discover",
            "redis_handler",
            "login_request_iv",
            "ui_page_handler",
            "marketing_dependency_call",
            "asmi_data_request",
            "iv_login",
            "tata_spacy_hobby_extract",
            "tatacomm_feedback_reply",
            "landing_page_data",
            "bloomberg_request",
            "feedback_new"
        ]
        while_condition = True
        while_loop = 0
        count = 0
        while while_condition:
            try:
                status_response = filter(lambda x: x['task'] not in ignore_jobs and x['queued'], list(self.gearman_admin_client.get_status()))
                sel_status_response = filter(lambda x: x['task'] in ["kable_login"] and x['queued'], list(self.gearman_admin_client.get_status()))
                count = sum(map(lambda x:x['queued'],status_response))
                sel_count = sum(map(lambda x:x['queued'],sel_status_response))
                if count <= job_threshold and not (sel_status_response and sel_count > 4):  
                    count = 0
                while_condition = False
            except Exception:
                while_loop += 1
                print traceback.format_exc()
            if while_loop > 8 and while_condition:
                while_condition,count = False,0
                print (" :::::::::: IGNORED ::::::  GEARMAN_ADMIN_CLIENT GET_STATUS:::::::::: ")
        #if log:
        #    if status_response:
        #        pprint(map(lambda x:(x['task'],x['queued']),status_response))
        #    elif sel_status_response:
        #        pprint(map(lambda x:(x['task'],x['queued']),sel_status_response))
        #    print "\tFINALE COUNT :",count
        return count

    def nrreceiver_interface(self, pending_jobs):
        print ("Conveying Job To Name Resolution Receiver")
        for index, each_instant in enumerate(tqdm(pending_jobs)):
            try:
                timestamp = str(int(time.time()*1000))
                data_to_send = {
                    "user_id": 397,
                    "username": "Sanjeev",
                    "user_type": "analyst",
                    "channel": "excel_interface",
                    "uId": "asmi_data_request_pending_job" + "__" + each_instant["account_id"] + "__" + str(index),
                    "email_id": "sanjeev.nair2@tatacommunications.com",
                    "timestamp": timestamp,
                    "coverage_unique_id": each_instant["account_id"] + "__" + timestamp + "__"+ str(index),
                    "companies_list": [each_instant["data"]],
                    "query": re.sub(r"\s+"," ", re.sub(r"[^A-Za-z0-9&\-\.' ]", " ", unidecode(each_instant["data"]["SFAccounts_Name"]))).strip()
                }
                data_to_send["unique_id"] = each_instant["account_id"] + "__" + str(index) + "__" + timestamp
                self.gm_client.submit_job("tata_search_list_provider", json.dumps(data_to_send), background= True)
                self.update_redis_data(each_instant,"processing")
                self.dynamicSleep()
            except Exception:
                print traceback.format_exc()

    def main(self):
        sleep_time = 0
        while True:
            #import pdb; pdb.set_trace()
            pending_jobs = self.get_redis_pending_jobs()
            if pending_jobs: self.nrreceiver_interface(pending_jobs)
            sleep_time = self.while_sleep_time(sleep_time,pending_jobs)


if __name__ == '__main__':
    # PendingJobFilter().gm_worker.work()
    PendingJobFilter().main()
