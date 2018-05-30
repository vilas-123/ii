import json, time
import gearman
import re
from pymongo import MongoClient

class CompTesting():

    def __init__(self):
        self.gm_client = gearman.GearmanClient(["localhost:4730"])
        self.client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        self.comp_coverage = self.client["tata_company_data"]["company_coverage"]
        with open("companycoverage/sfdc_accounts.json") as f:
            self.all_search_terms = json.load(f)

    def main(self):
        for index, each in enumerate(self.all_search_terms):
            # mongodata = self.comp_coverage.find({"company_name":each.lower()})
            mongodata = self.comp_coverage.find({"query": re.compile(each, re.IGNORECASE)})
            if not mongodata.count():
                print index, each
                data_to_send = {
                    "channel":"ui",
                    "uId": "TESTING_COMP_SEARCH_FLOW",
                    "query": each,
                    "remote_ip": "default-user",
                    "timestamp": str(int(time.time()))
                }
                self.gm_client.submit_job("tata_chat_worker",json.dumps(data_to_send))
                starttime = 0
                # while (not self.comp_coverage.find({"company_name":each}).count() or starttime>10):
                while (not self.comp_coverage.find({"query": re.compile(each, re.IGNORECASE)}).count() or starttime>10):
                    starttime += 1
                    time.sleep(2)

if __name__ == '__main__':
    obj = CompTesting()
    obj.main()
