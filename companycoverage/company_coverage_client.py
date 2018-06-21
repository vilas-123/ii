import re
import json
import time
from random import randint

import gearman
from pymongo import MongoClient


class CompTesting():
    def __init__(self):
        self.gm_client = gearman.GearmanClient(["localhost:4730"])
	self.client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        self.filename = 'sfdc_accounts.json'
        self.logfile = 'info.log'
        self.errorfile = 'error.log'
	self.completed_keys_file = 'completed.json'
        self.source_file_name = 'sfdc_accounts'
        with open(self.filename) as f:
            self.all_search_terms = json.load(f)
	self.comp_coverage = self.client["tata_company_data"]["company_coverage"]
        try:
            with open(self.completed_keys_file) as f:
                self.completed_keys = json.load(f)
        except IOError:
            self.completed_keys = []


    def main(self):
        try:
	    all_search_terms = list(set(self.all_search_terms) - set(self.completed_keys))
            for index, key in enumerate(all_search_terms[:1500]):
		print index, key
                with open(self.logfile, 'a') as f:
                    f.write(str(key))
		if True:
		    self.completed_keys.append(key)
                    mongodata = self.comp_coverage.find({"query": re.compile(key, re.IGNORECASE)})
                    if not mongodata.count():
                        data_to_send = {
                            "channel": "ui",
                            "uId": "TESTING_COMP_SEARCH_FLOW",
                            "query": key,
                            "source_file_name": self.source_file_name,
                            "remote_ip": "default-user",
                            "timestamp": str(int(time.time()))
                        }
                        self.gm_client.submit_job("tata_chat_worker", json.dumps(data_to_send), background=True)
			time.sleep(120)

                with open(self.logfile, 'a') as f:
                    f.write(' .. completed .. sleeping...\n')
		time.sleep(randint(1,3))

            with open(self.completed_keys_file, 'w') as f:
                json.dump(self.completed_keys, f, indent=4)

	except KeyboardInterrupt:
            with open(self.completed_keys_file, 'w') as f:
                json.dump(self.completed_keys, f, indent=4)
        except Exception as e:
            with open(self.errorfile, 'a') as f:
                f.write(str(e)+'\n')

obj = CompTesting()
obj.main()

