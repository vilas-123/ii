import json
import gearman
import traceback
from pymongo import MongoClient
from ict.ict_kable_crawler import IctKableCrawler
from opportunity.ict_insights import generateICTinsights

class KableICTInsights(object):
    def __init__(self):
        print "\nInside ICT Insights Data"
        self.mongo_obj = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        self.source_db = self.mongo_obj["tata_crawlers_data"]
        self.coll_name = self.source_db["kable_ict"]
        self.ict_data = IctKableCrawler()
        with open("./web/config.json") as filename:self.config = json.load(filename)
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task("ict_insights", self.getICTData)
        self.company_search_link = "http://technology.globaldata.com/ict-client-prospector/ClientProspectorQuery"

    def getMongoData(self,kable_id,company_id,collection_name):
        result = self.mongo_obj.getCompanyData({"kable_id":kable_id,"company_id":company_id,"collection_name":collection_name},True)
        return result

    def getICTData(self,job,gearman_job):
        print "Recieved"
        insights_data = {}
        try:
            json_data = json.loads(gearman_job.data)
            timestamp = json_data["timestamp"]
            LOB = json_data.get("opportunity_page_data",{}).get("updated_lob","")

            if json_data["company_data"]:
                kable_id = json_data["company_data"][0].get("site_link",{}).get("kable","")
                if "company_name" in json_data["company_data"][0]: company_name = json_data["company_data"][0]["company_name"]
                if "id" in json_data["company_data"][0]: company_id = str(json_data["company_data"][0]["id"])
                company_dict = json_data["company_data"]
                page_number = str(company_dict[0].get('result_page',1))
                company_name_search = str(company_dict[0].get('search_term',''))
                comp_id_kable = str(company_dict[0].get('pid',''))
            jsonFormat = self.coll_name.find_one({"kable_id":kable_id})
            if jsonFormat:
                jsonFormat = jsonFormat["ict_data"]

            if not jsonFormat:
                jsonFormat_raw,jsonFormat = self.ict_data.scrap(page_number,company_name_search,comp_id_kable,company_id)
                if jsonFormat:
                    self.coll_name.insert_one({"pid":comp_id_kable,"kable_id":kable_id,"ict_data":jsonFormat,"crawled_timestamp":timestamp,"page_number":page_number})

            if jsonFormat:
                insight_present,insight_future,future_dict = generateICTinsights(LOB,jsonFormat)
                insights_data["statement"] = insight_present
                insights_data["statement_predictive"] = insight_future
                insights_data["data"] = future_dict
        except Exception as e:
            print "Error in getICTData:\n", traceback.format_exc(), e
        data_for_opportunity = {
            "timestamp": json_data["timestamp"],
            "uId":json_data['socket_id'],
            "opportunity_data":{"ict_data":insights_data}
            }
        self.gm_client.submit_job("opportunity_page_accumulator", json.dumps(data_for_opportunity), background=True)
        print "\tCall to opportunity_page_accumulator"
        return ""


if __name__ == '__main__':
    obj = KableICTInsights()
    obj.gm_worker.work()
