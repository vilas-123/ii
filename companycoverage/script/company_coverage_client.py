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
        #self.source_file_name = 'sfdc_accounts'
        #self.source_file_name = 'sfdc_coverage_full'
        #self.source_file_name = 'company_coverage_sfsc_15k'
        #self.other_source_file_name = 'sfdc_accounts_with_open_opportunity_of_last_3_year_recent'
        self.other_source_file_name = 'tata_top_5000_selected_accounts'
        if self.other_source_file_name:
        #if False:
            self.source_file_name = self.other_source_file_name
            self.comp_coverage = self.client['tata_company_data'][self.other_source_file_name]
            self.logfile = 'other_info.log'
            self.errorfile ='other_error.log'
        else:
            self.comp_coverage = self.client["tata_company_data"]["company_coverage"]           
            self.logfile = 'info.log'
            self.errorfile = 'error.log'
            
        self.filename = self.source_file_name +'.json'        
        self.completed_keys_file = self.source_file_name +'_completed.json'
        with open("companycoverage/input/"+self.filename) as f :
            self.all_search_terms_json = json.load(f)
            
        self.all_search_terms = {
            unidecode.unidecode(each.get('Account Name',''))
            if isinstance(each.get('Account Name',''),unicode) else each.get('Account Name',''): each.get('Account ID','')
            for each in  self.all_search_terms_json
                if each.get('Account Name','')
            }
        
        try:
            with open("companycoverage/output/"+self.completed_keys_file) as f :
                self.completed_keys = json.load(f)
        except IOError:
            print "COPMPLETED FILE IS EMPTY..!!!"
            self.completed_keys = []
        self.SFAccounts = self.client['tata_sfdc_data']["SFAccounts"]
        print "LOADED"

    def main(self):
        try:
            print "self.source_file_name : ",self.source_file_name
            # self.all_search_terms = [unidecode.unidecode(key) if isinstance(key,unicode) else key for key in self.all_search_terms]
            # all_search_terms = list(set(self.all_search_terms) - set(self.completed_keys))
            all_search_terms = list(set(self.all_search_terms.keys()) - set(self.completed_keys))
            print "Remaining: ", len(all_search_terms)
            for index, query in enumerate(tqdm(all_search_terms)):
                account_id_ = self.all_search_terms.get(query,'')
                account_id = ""
                if account_id_ :
                    account_id = self.SFAccounts.find_one({'Account_ID__c':account_id}).get("Id",'')
                
                if not account_id :
                    print "No SFDC ACCOUNT ID FOUND ::skipping key::",key
                    continue                    
                query = query.strip().lower()
                if isinstance(query,unicode): query = unidecode.unidecode(query)
                query_variation = self.cln_obj.synonymsMatch(query, True)
                skip_flag = False
                # for key in list(set([query,query_variation])):
                for key in [query]:
                    if key in self.completed_keys:
                        print "::skipping key::", key
                        skip_flag = True
                        continue
                    print "crawling for : : ", index, key
                    self.completed_keys.append(key)
                    data_to_send = {
                    "channel": "ui",
                    "email_id":"asmiv1@test.com",
                    "uId": "TESTING_COMP_SEARCH_FLOW",
                    "query": key,
                    "source_file_name": self.source_file_name,
                    "remote_ip": "default-user",
                    "timestamp": str(int(time.time())),
                    # "page":"propensity_page",
                    "account_id":account_id
                    }
                    self.gm_client.submit_job("tata_chat_worker", json.dumps(data_to_send), background=True)
                    time.sleep(3)
                    with open("companycoverage/output/"+self.completed_keys_file, 'w') as f:
                        json.dump(self.completed_keys, f, indent=4)
                if not skip_flag:
                    #time.sleep(150)
                    self.dynamicSleep()

        except KeyboardInterrupt:
                with open("companycoverage/output/"+self.completed_keys_file, 'w') as f:
                    json.dump(self.completed_keys, f, indent=4)
        except Exception as e:
            print traceback.format_exc()

    def dynamicSleep(self):
        pending_jobs = self.get_pending_jobs()
        while pending_jobs:
            sleep_time = int(pending_jobs*1.5)
            print "\tJobs are not completed"
            for i in tqdm(range(sleep_time),ncols=80,desc="\tSleeping"):time.sleep(1)
            pending_jobs = self.get_pending_jobs(True)
        else:
            print "\tALL JOBS COMPLETED"

    def get_pending_jobs(self,log=False):
        job_threshold = 20
        #ignore_jobs = ['lsi_wmd_worker_sharepoint','tata_heatmap_accumulator','tata_ppt','refill_tabs','tata_login_request']
        ignore_jobs = []
        status_response = filter(lambda x: x['task'] not in ignore_jobs and x['queued'], list(self.gearman_admin_client.get_status()))
        if log: pprint(map(lambda x:(x['task'],x['queued']),status_response))
        count = sum(map(lambda x:x['queued'],status_response))
        print "\tRemaining Jobs: ", count
        if count<=job_threshold: count = 0
        count = 0
        time.sleep(300)
        #raw_input("------")
        return count

obj = CompTesting()
obj.main()


