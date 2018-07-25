import re
import json
import time
from random import randint
import unidecode
import gearman
import traceback
from tqdm import tqdm
from pymongo import MongoClient


class CompTesting():
    def __init__(self):
        self.gm_client = gearman.GearmanClient(["localhost:4730"])
        self.client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        self.source_file_name = 'sfdc_accounts'
        self.other_source_file_name = 'sfdc_accounts_with_open_opportunity_of_last_3_year_recent'
        if self.other_source_file_name:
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
        with open(self.filename) as f :
            self.all_search_terms = json.load(f)
        try:
            with open(self.completed_keys_file) as f :
                self.completed_keys = json.load(f)
        except IOError:
            self.completed_keys = []
	print "LOADED"

    def main(self):
        try:
	    self.all_search_terms = [unidecode.unidecode(key) if isinstance(key,unicode) else key for key in self.all_search_terms]
            all_search_terms = list(set(self.all_search_terms) - set(self.completed_keys))
            for index, key in enumerate(tqdm(all_search_terms[:1500])):
                #print index, key
                if isinstance(key,unicode): key = unidecode.unidecode(key)
		print index, key
                # if True:
                self.completed_keys.append(key)
                #     mongodata = self.comp_coverage.find({"query": re.compile(key, re.IGNORECASE)})
                    # if not mongodata.count():
                data_to_send = {
                    "channel": "ui",
                    "uId": "TESTING_COMP_SEARCH_FLOW",
                    "query": key,
                    "source_file_name": self.source_file_name,
                    "remote_ip": "default-user",
                    "timestamp": str(int(time.time()))
                }
                self.gm_client.submit_job("tata_chat_worker", json.dumps(data_to_send), background=True)
                time.sleep(150)      
                with open(self.completed_keys_file, 'w') as f:
                    json.dump(self.completed_keys, f, indent=4)

        except KeyboardInterrupt:
                with open(self.completed_keys_file, 'w') as f:
                    json.dump(self.completed_keys, f, indent=4)
        except Exception as e:
            print traceback.format_exc()

obj = CompTesting()
obj.main()

