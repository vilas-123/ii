import json
import re
import gearman
import traceback
from common.mongo_get_store import MongoGetStore
from common.platform_redis import PlatfromCacheDb


class FinancialAnalysisCollector(object):

    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)

        self.mongo_obj = MongoGetStore()
        self.cache_obj = PlatfromCacheDb()
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task("tata_research_financial_analysis_collector", self.collector)


    def collector(self, gjob, gdata):
        try:
            import pdb; pdb.set_trace()
            data_dict = json.loads(gdata.data)
            data_dict["crawler_type"] = "research"
            data_dict["crawler_name"] = "financetabs_data"
            unique_id = data_dict["unique_id"]
            company_dict = data_dict["company_data"]
            company_id = ""
            if company_dict:
                company_id = company_dict[0]["id"]
            crawl_status_list = []

            yahoo_crawl_status = data_dict[unique_id].get("yahoo_finance_data", True)
            kable_crawl_status = data_dict[unique_id].get("kable_finance_data", True)
            craft_crawl_status = data_dict[unique_id].get("craft_finance_data", True)
            data_dict["platform_redis_data"] = self.cache_obj.getTabData("research_financial_analysis", company_id)

            data_from_mongo = {}
            data_from_mongo["yahoo_finance_data"] = data_dict[unique_id].get("yahoo_finance_data", {})
            data_from_mongo["kable_finance_data"] = data_dict[unique_id].get("kable_finance_data", {})
            data_from_mongo["craft_finance_data"] = data_dict[unique_id].get("craft_finance_data", {})

            if data_dict["platform_redis_data"]:
                print "redis data found"
                crawl_status_list.append(any([yahoo_crawl_status, kable_crawl_status, craft_crawl_status]))

            if not data_dict["platform_redis_data"] or any(crawl_status_list):
                if data_from_mongo:
                    data_dict["data"] = data_from_mongo
                else:

                    fin_data = {}
                    fin_data = self.mongo_obj.getFinData(company_id)
                    data_dict["data"] = fin_data
            print "Sending call for tata_research_financial_analysis_sender"
            self.gm_client.submit_job("tata_research_financial_analysis_sender", data=json.dumps(data_dict), background = True)

        except Exception as e:
            print "\nError in main", traceback.format_exc(), e
        return json.dumps({})

if __name__ == '__main__':

    obj = FinancialAnalysisCollector()
    obj.gm_worker.work()
