import time
import json
from pymongo import MongoClient
import gearman
from tqdm import tqdm
from random import randint

class CheckFailedCompanies(object):
    def __init__(self):
        self.gm_client = gearman.GearmanClient(["localhost:4730"])
        self.gearman_admin_client = gearman.GearmanAdminClient(["localhost:4730"])
        self.client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        self.source_db = self.client["name_resolution"]
        self.coll = self.source_db["source_issue"]
        # self.coll = self.source_db["nameresolution_fizzle"]
        
    def CrawlFailedCompanies(self):
        records =  self.coll.find({},{"_id":0})
        for companies in tqdm(records):
            print json.dumps(companies,indent =4)
            data_to_send = {
                "failed_status":True,
                "channel": "ui",
                "email_id":"asmiv1@test.com",
                "uId": "TESTING_COMP_SEARCH_FLOW",
                "query": companies["SFAccounts_Name"],
                "remote_ip": "default-user",
                "timestamp": str(int(time.time())),
                "account_id":companies["SFAccounts_Id"],
                "collection_name": 'source_issue',
                "db_name": 'name_resolution'
            }
            self.gm_client.submit_job("tata_chat_worker", json.dumps(data_to_send), background=True)
            print "Call for Company Crawl"
            # self.coll.remove({"SFAccounts_Id":str(companies["SFAccounts_Id"])})
            # print "Removed form failed companies"
            time.sleep(randint(300,500))
            
if __name__ == '__main__':
    CheckFailedCompanies().CrawlFailedCompanies()
    