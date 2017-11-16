from gearman import GearmanWorker
import json
from pymongo import MongoClient
from common.bloombergCompanyInfo import BloombergCrawl
from tatabot.telegram_alarm.telegram_alarm import TelegramAlarm
import traceback
class bloomBurger():
    def __init__(self):
        self.bloom_obj = BloombergCrawl()
        self.gm_worker = GearmanWorker(["localhost:4730"])
        self.gm_worker.register_task("bloomberg_request",self.bloomer)
        self.telegram_alarm = TelegramAlarm()
    
    def telegramAlert(self,error):
        error_dict = {"worker_name" : "bloomberg_request", "error_desc" : str(error)}
        if self.config["production_server"] : self.telegram_alarm.telegramAlert(error_dict)
    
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
                print (company_name, each,  country_code, type)
                json_result = self.bloom_obj.run(company_name, each,  country_code, type)
                if len(json_result)>1:
                    print "data found in bloomberg"
                    break
        except Exception:
            print traceback.format_exc()
            self.telegramAlert(e)
        return json.dumps(json_result)

if __name__ == '__main__':
    bBobj = bloomBurger()
    bBobj.gm_worker.work()
