import json
import re
import gearman
import redis
from common.mongo_get_store import MongoGetStore

class FinancialAnalysisCollector(object):

    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.mongo_obj = MongoGetStore()
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["research_financial_analysis_collector"]), self.collector)


    def collector(self, gjob, gdata):
        try:
            # import pdb; pdb.set_trace()
            data_dict = json.loads(gdata.data)
            data_dict["crawler_type"] = "research"
            data_dict["crawler_name"] = "financetabs_data"
            data_dict["fresh_data"] = False
            unique_id = data_dict["unique_id"]
            yahoo_crawl_status = data_dict[unique_id].get("yahoo_finance_data", True)
            kable_crawl_status = data_dict[unique_id].get("kable_finance_data", True)
            craft_crawl_status = data_dict[unique_id].get("craft_finance_data", True)


            data_from_mongo = {}
            data_from_mongo["yahoo_finance_data"] = data_dict[unique_id].get("yahoo_finance_data", {})
            data_from_mongo["kable_finance_data"] = data_dict[unique_id].get("kable_finance_data", {})
            data_from_mongo["craft_finance_data"] = data_dict[unique_id].get("craft_finance_data", {})


            if any([yahoo_crawl_status, kable_crawl_status, craft_crawl_status]):
                company_dict = data_dict["company_data"]
                company_id = ""
                fin_data = {}
                if company_dict:
                    company_id = company_dict[0]["id"]
                    fin_data = self.mongo_obj.getFinData(company_id)
                    data_dict["fresh_data"] = True

                data_dict["data"] = fin_data
            else:
                data_dict["data"] = data_from_mongo
            print "Sending call for research_financial_analysis_accumulator"
            self.gm_client.submit_job(str(self.worker_names["research_financial_analysis_accumulator"]), data=json.dumps(data_dict), background = True)

        except Exception as e:
            print "\nError in main", traceback.format_exc(), e
        return json.dumps({})



if __name__ == '__main__':

    obj = FinancialAnalysisCollector()
    obj.gm_worker.work()
