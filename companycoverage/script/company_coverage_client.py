import re
import json
import time
from random import randint
import unidecode
import gearman
import traceback
from pprint import pprint
from tqdm import tqdm
from pymongo import MongoClient
from helper.cleaner import Cleaner

class CompTesting():
    def __init__(self):
        self.cln_obj = Cleaner()
        self.gm_client = gearman.GearmanClient(["localhost:4730"])
        self.gearman_admin_client = gearman.GearmanAdminClient(["localhost:4730"])
        self.client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        self.source_file_name = 'top_100_account_names_20Jun_ignore' #book_1_coverage_status
        mongo_connection_name = "sfdc_accounts_top_800"
        mongo_connection = False
        self.comp_coverage = self.client['coverage_status'][self.source_file_name]
        self.filename = self.source_file_name +'.json'
        self.completed_keys_file = self.source_file_name +'_completed.json'

        if mongo_connection:
            self.all_search_terms_json = list(self.client["coverage_status"][mongo_connection_name].aggregate([
                {
                  "$project":{
                      "account_name" : "$account_name",
                      "_id": 0
                  }
                }
            ]))
            print "DATA LENGHTFROM MONGO : ", len(self.all_search_terms_json)
        else:
            with open("companycoverage/input/"+self.filename) as f :
                self.all_search_terms_json = json.load(f)
        self.all_search_terms = {
            unidecode.unidecode(each.get('account_name',''))
            if isinstance(each.get('account_name',''),unicode) else each.get('account_name',''): each.get('account_id','')
            for each in  self.all_search_terms_json
                if each.get('account_name','')
            }
        try:
            with open("companycoverage/output/"+self.completed_keys_file) as f :
                self.completed_keys = list(set(json.load(f)))
        except IOError:
            print "COPMPLETED FILE IS EMPTY..!!!"
            self.completed_keys = []
        self.SFAccounts = self.client['tata_sfdc_data']["SFAccounts"]
        print "LOADED"

    def main(self):
        try:
            print "SOURCE_FILE_NAME : ",self.source_file_name
            print "STARTING TIME : ",time.time()
            print "TOTAL: ", len(self.all_search_terms.keys())
            all_search_terms = list(set(self.all_search_terms.keys()) - set(self.completed_keys))
            print "Remaining: ", len(all_search_terms)
            for index, query in enumerate(tqdm(all_search_terms)):
                account_id = self.all_search_terms.get(query,'')
                query = query.strip().lower()
                if isinstance(query,unicode): query = unidecode.unidecode(query)
                query_variation = self.cln_obj.synonymsMatch(query, True)
                skip_flag = False
                sleep_flag = False
                wait = True
                if query in self.completed_keys:
                    print "::skipping key::", query
                    wait = False
                else:
                    print "CRAWLING FOR : : ", index, query
                    data_to_send = {
                        "channel": "ui",
                        "email_id":"asmiv1@test.com",
                        "uId": "TESTING_COMP_SEARCH_FLOW",
                        "query": query,
                        "source_file_name": self.source_file_name,
                        "remote_ip": "default-user",
                        "timestamp": str(int(time.time())),
                        "user_type" : "coverage",
                        "operation" : "propensity_page", #"just_sfdc_mapping",
                        "page":"propensity_page",
                        # "account_id_main":account_id
                    }
                    self.gm_client.submit_job("tata_chat_worker", json.dumps(data_to_send), background=True)
                    self.completed_keys.append(query)
                    # import pdb; pdb.set_trace()
                if wait: self.dynamicSleep()
        except KeyboardInterrupt:
            print "KeyboardInterrupt"
        except Exception:
            print traceback.format_exc()
        with open("companycoverage/output/"+self.completed_keys_file, 'w') as f:
            json.dump(self.completed_keys, f, indent=4)
            print "SAVE SUCCESSFULY STATUS"
        print "COMPLETED ON : ",time.time()

    def dynamicSleep(self):
        time.sleep(10)
        pending_jobs = self.get_pending_jobs()
        while pending_jobs:
            sleep_time = int(pending_jobs*3)
            print "\tJobs are not completed"
            for i in tqdm(range(sleep_time),ncols=80,desc="\tSleeping"):time.sleep(1)
            pending_jobs = self.get_pending_jobs(True)
        # else:
        #     print "\tALL JOBS COMPLETED"

    def get_pending_jobs(self,log=False):
        job_threshold = 15
        ignore_jobs = ['tata_recent_development_bloomberg','tatacomm_initial_msg_worker','lsi_wmd_worker_sharepoint','tata_heatmap_accumulator','tata_ppt','refill_tabs','tata_login_request', "tata_research_tab_reciever","save_raw_data_discover", "tata_product_accumulator"]
        status_response = filter(lambda x: x['task'] not in ignore_jobs and x['queued'], list(self.gearman_admin_client.get_status()))
        sel_status_response = filter(lambda x: x['task'] in ["kable_login"],status_response)
        sel_status_response = []
        if log: pprint(map(lambda x:(x['task'],x['queued']),status_response))
        count = sum(map(lambda x:x['queued'],status_response))
        print "\tRemaining Jobs: ", count
        print "\tKable_login count",sel_status_response[0]["queued"] if sel_status_response else 0
        if count<=job_threshold and not (sel_status_response and sel_status_response[0].get('queued',0) > 2):
            count = 0
        print "\tFINALE COUNT :",count
        return count

obj = CompTesting()
obj.main()
