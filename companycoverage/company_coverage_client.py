import json, time
import gearman
import re
from pymongo import MongoClient

class CompTesting():

    def __init__(self):
        self.gm_client = gearman.GearmanClient(["localhost:4730"])
        self.client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        self.comp_coverage = self.client["tata_company_data"]["company_coverage"]
        self.source_file_name = 'sfdc_accounts'
        with open("companycoverage/"+self.source_file_name+".json") as f:
            self.all_search_terms = json.load(f)

    def main(self):
        for index, each in enumerate(self.all_search_terms):
            # mongodata = self.comp_coverage.find({"company_name":each.lower()})
            mongodata = self.comp_coverage.find_one({"query": each},{'_id': False})
            submit_job_flag = False
            if not mongodata : submit_job_flag = True
            if mongodata and mongodata.get('source_file_name','') != self.source_file_name: submit_job_flag = True
            if submit_job_flag:
                print index, each
                data_to_send = {
                    "channel":"ui",
                    "uId": "TESTING_COMP_SEARCH_FLOW",
                    "query": each,
                    "remote_ip": "default-user",
                    "timestamp": str(int(time.time())),
                    "source_file_name":self.source_file_name
                }
                self.gm_client.submit_job("tata_chat_worker",json.dumps(data_to_send))
                starttime = 0
                # while (not self.comp_coverage.find({"company_name":each}).count() or starttime>10):
                while (not self.comp_coverage.find_one({"query": each},{'_id': False}) or starttime>10):
                    starttime += 1
                    time.sleep(2)

if __name__ == '__main__':
    obj = CompTesting()
    obj.main()
