from gearman import GearmanWorker
import json
from pymongo import MongoClient
from common.bloombergCompanyInfo import BloombergCrawl
import traceback
class bloomBurger():
    def __init__(self):
        self.bloom_obj = BloombergCrawl()
        self.gm_worker = GearmanWorker(["localhost:4730"])
        self.gm_worker.register_task("bloomberg_request",self.bloomer)
    
    def bloomer(self, job, gm_job):
        print "in bloomer call"
        try:
            data = json.loads(gm_job.data)
            ticker = data["ticker_list"]
            company_name = data["company_name"]
            country_code = data["country_code"]
            type = data["type"]
            json_result = {}
            for each in ticker:
                print (company_name, each,  stripped_country, type)
                json_result = self.bloom_obj.run(company_name, each,  stripped_country, type)
                if json_result:
                    print "data found in bloomberg"
                    break
        except Exception:
            print traceback.format_exc()
        return json.dumps(json_result)

if __name__ == '__main__':
    bBobj = bloomBurger()
    bBobj.gm_worker.work()