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
from helper.cleaner import Cleaner
from worker import Runner
from tatabot.extractor.company_identifier import CompanyIdentifier

class CoverageWorker(object):
    def __init__(self):
        self.cln_obj = Cleaner()
        self.worker_obj = Runner()
        self.comp_extractor_obj = CompanyIdentifier()
        self.gm_client = gearman.GearmanClient(["localhost:4730"])
        self.gm_worker = gearman.GearmanWorker(["localhost:4730"])
        self.gm_worker.register_task("client_coverage", self.main)
        self.gearman_admin_client =  gearman.GearmanAdminClient(["localhost:4730"])
        self.permit_threshold = 604800 ### For 7 days
        print("LOADED")

    def readData(self, job_data):
        response = []
        try:
            response = json.loads(self.gm_client.submit_job('mongo_reader', json.dumps(job_data),background = False).result)
        except Exception as e:
            print "Exception in mongo interface: ",traceback.format_exc()
        return response

    def storeData(self,data_to_mongo):
        stored_data = False
        try:
            stored_data = json.loads(self.gm_client.submit_job('mongo_writer', json.dumps(data_to_mongo),background = False).result)
        except Exception:
            print traceback.format_exc()
        return stored_data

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

    def mapAccounts(self,account_id,diary,query,query_variation):
        try:
            RESOLVED = False
            company_data = []
            sfdc_company_data = []
            if account_id:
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
            if not RESOLVED:
                diary["Non_SFAccounts"].append({
                    "account_id" : account_id,
                    "account_name":query,
                    "stripped_name":query_variation,
                    "search_term":query_variation})
        except Exception as e:
            print traceback.format_exc(e)

    def asmiMapping(self,diary):
        print ("LINKING TO ACCOUNTs")
        for index, accounts in enumerate(tqdm(diary["converted_data"])):
            try:
                account_id = accounts.get("account_id","")
                query = accounts.get("account_name","").strip().lower()
                if isinstance(query,unicode): query = unidecode.unidecode(query)
                query_variation = self.cln_obj.synonymsMatch(query, True)
                if account_id:
                    self.mapAccounts(account_id,diary,query,query_variation)
                elif accounts.get("account_name",""):
                    sfdc_company_data = self.generateCompanyData(query, query_variation,[])
                    if sfdc_company_data:
                        map(lambda d: self.mapAccounts(d.get('SFAccounts_Id',''),diary,query,query_variation) ,sfdc_company_data)
                    else:
                        diary["Non_SFAccounts"].append({
                            "account_id" : "",
                            "account_name":query,
                            "stripped_name":query_variation,
                            "search_term":query_variation
                        })
            except Exception:
                print traceback.format_exc()

    def format_timestamp(self,timestamp):
        timestamp = str(timestamp)[:10]
        if "." in timestamp:
            timestamp = timestamp.split(".")[0]
        if len(timestamp) < 10:
            len_diff = 10 -len(timestamp)
            timestamp = str(int(timestamp) * (10 ** len_diff))
        timestamp = int(timestamp)
        return timestamp

    def account_decider(self,each_account, instant, diary):
        coverage_call = True
        try:
            coverage_data = self.readData({
                "operation":"getAsmiCoverageData",
                "request_type" : "coverage_data",
                "account_id" : each_account["SFAccounts_Id"],
                "collection_name":"company_coverage"})
            icp_data = self.readData({
                "operation":"getAsmiCoverageData",
                "request_type" : "icp_fitment_data",
                "account_id" : each_account["SFAccounts_Id"],
                "collection_name":"icp_fitment"})
            if coverage_data and icp_data:
                rule_1 = (int(time.time()) - self.format_timestamp(coverage_data["timestamp"])) < self.permit_threshold
                rule_2 = (int(time.time()) - self.format_timestamp(icp_data["crawl_timestamp"])) < self.permit_threshold
                # print "TIME : ", int(time.time())
                # print "COVEARGE : ", self.format_timestamp(coverage_data["timestamp"])
                # print "ICP : ",self.format_timestamp(icp_data["crawl_timestamp"])
                print "ACCOUNT :", each_account["SFAccounts_Id"] ," CONSIDER : ", bool(rule_1 and rule_2)
                if rule_1 and rule_2 :
                    coverage_call = False
                    for request_type in ["update_account_id","update_icp_fitment"]:
                        stored_status = self.storeData({
                            "operation" : "setAsmiRequestData",
                            "collection_name" : "asmi_user_request_collection",
                            "request_type" : request_type,
                            "user_id" : diary["user_id"],
                            "unique_id" : diary["unique_id"],
                            "account_id": each_account["SFAccounts_Id"]
                            })
                        if not stored_status:
                            print "FAILED TO STORE IN MONGO"
                            coverage_call = True
                            break
            if coverage_call:
                print "SENDING CALL ON NAME RESOLUTION"
        except Exception:
            coverage_call = True
            print traceback.format_exc()
        return coverage_call

    def nrreceiver_interface(self,instant,diary):
        print ("Conveying Job To Name Resolution Receiver")
        accounts = diary["SFAccounts"] + diary["ASMIAccounts"]
        for index, each_instant in enumerate(tqdm(accounts)):
            try:
                if self.account_decider(each_instant, instant, diary):
                    data_to_send = {
                        "user_id": diary["user_id"],
                        "username": diary["username"],
                        "user_type": "analyst",
                        "channel": "excel_interface",
                        "uId": instant["socket_id"],
                        "email_id": diary["user_email"],
                        "timestamp": diary["timestamp"],
                        "coverage_unique_id": diary["unique_id"],
                        "companies_list": [each_instant],
                        "query": each_instant["SFAccounts_Name"]
                    }
                    data_to_send["unique_id"] = diary["unique_id"] + "__" + str(index) + "__" + str(int(time.time()*100))
                    self.gm_client.submit_job("tata_search_list_provider", json.dumps(data_to_send), background= True)
                    self.dynamicSleep()
                else:
                    print ("STATUS ALREADY EXISTS")
            except Exception:
                print traceback.format_exc()
        self.storeData({
            "operation" : "setAsmiRequestData",
            "collection_name" : "asmi_user_request_collection",
            "request_type" : "update_data",
            "user_id" : diary["user_id"],
            "unique_id" : diary["unique_id"],
            "update_data" : {
                "client_coverage_v2" : {
                    "completed" : True,
                    "timestamp" : int(time.time()*1000),
                }
                }})

    def dynamicSleep(self):
        time.sleep(3)
        pending_jobs = self.get_pending_jobs()
        while pending_jobs:
            sleep_time = int(pending_jobs*3)
            print "\tJobs are not completed"
            for i in tqdm(range(sleep_time),ncols=80,desc="\tSleeping"):time.sleep(1)
            pending_jobs = self.get_pending_jobs(True)

    def get_pending_jobs(self,log=False):
        job_threshold = 30
        #'tata_ict','tata_finance','tata_overview','swot_strategy','tata_recent_development', 'tata_geographic',
        ignore_jobs = ['propensity_marketing_view','excel_email_responder','emailer_worker','client_coverage','asmi_data_request','tatacomm_initial_msg_worker','lsi_wmd_worker_sharepoint','tata_heatmap_accumulator','tata_ppt','refill_tabs','tata_login_request', "tata_research_tab_reciever","save_raw_data_discover", "tata_product_accumulator"]
        status_response = filter(lambda x: x['task'] not in ignore_jobs and x['queued'], list(self.gearman_admin_client.get_status()))
        sel_status_response = filter(lambda x: x['task'] in ["kable_login"] and x['queued'], list(self.gearman_admin_client.get_status()))
        count = sum(map(lambda x:x['queued'],status_response))
        sel_count = sum(map(lambda x:x['queued'],sel_status_response))
        if count<=job_threshold and not (sel_status_response and sel_count > 4):  count = 0
        if log:
            if status_response:
                pprint(map(lambda x:(x['task'],x['queued']),status_response))
            elif sel_status_response:
                pprint(map(lambda x:(x['task'],x['queued']),sel_status_response))
            print "\tFINALE COUNT :",count
        return count

    def mapping_interface(self,instant,diary):
        try:
            self.storeData({
                "operation" : "setAsmiRequestData",
                "collection_name" : "asmi_user_request_collection",
                "request_type" : "update_data",
                "user_id" : diary["user_id"],
                "unique_id" : diary["unique_id"],
                "update_data" : {
                    "task_status" : "Initialized"
                    }})
            self.asmiMapping(diary)
            self.storeData({
                "operation" : "setAsmiRequestData",
                "collection_name" : "asmi_user_request_collection",
                "request_type" : "update_data",
                "user_id" : diary["user_id"],
                "unique_id" : diary["unique_id"],
                "update_data" : {
                    "ASMIAccounts" : diary["ASMIAccounts"],
                    "SFAccounts": diary["SFAccounts"],
                    "Non_SFAccounts": diary["Non_SFAccounts"],
                    "task_status" : "InProgress",
                    "client_coverage_v2" : {
                        "completed" : False,
                        "timestamp" : int(time.time()*1000)
                    }
                    }})
            self.gm_client.submit_job('asmi_data_request',json.dumps({
                "username": diary["username"],
                "user_id": diary["user_id"],
                "user_specific": True,
                "socket_id": instant["socket_id"],
                "request_type": "status",
                "timestamp": str(int(time.time()*1000)),
                "email": diary["user_email"],
                "backend_job" : True,
                "client_name" : "client_coverage"
            }),background = True)
            print ("STATUS CALL SENT ON ASMI_DATA_REQUEST")
        except Exception:
            print traceback.format_exc()

    def receptionist(self,instant,diary,mongo_data):
        diary["ASMIAccounts"] = []
        diary["SFAccounts"] = []
        diary["Non_SFAccounts"] = []
        diary["converted_data"] = mongo_data["converted_data"]
        diary["user_id"] = instant["user_id"]
        diary["username"] = instant["username"]
        diary["unique_id"] = instant["unique_id"]
        diary["user_email"] = mongo_data["user_email"]
        diary["timestamp"] = mongo_data["timestamp"]

    def main(self,gjob,gdata):
        print("CALL RECEIVED V2...")
        instant = json.loads(gdata.data)
        diary = {}
        mongo_data = self.readData({
            "operation":"getAsmiRequestData",
            "user_id": instant["user_id"],
            "unique_id" :instant["unique_id"],
            "request_type" : "get_data",
            "collection_name":"asmi_user_request_collection"})
        self.receptionist(instant,diary,mongo_data)
        if instant.get("issue",False):
            diary["SFAccounts"] = filter( lambda d : d["SFAccounts_Id"] not in mongo_data["ICP_Fitment_accounts"], mongo_data["SFAccounts"])
            diary["ASMIAccounts"] = filter( lambda d : d["SFAccounts_Id"] not in mongo_data["ICP_Fitment_accounts"], mongo_data["ASMIAccounts"])
        else :
            self.mapping_interface(instant,diary)
        self.nrreceiver_interface(instant,diary)
        print ("DONE WITH THE JOB")
        return ""

if __name__ == '__main__':
    CoverageWorker().gm_worker.work()
