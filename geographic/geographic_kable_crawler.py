import os
import gearman
import json 
from common.mongo_get_store import MongoGetStore

class GeographicKableCrawler(object):
    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.mongo_obj = MongoGetStore()
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["geographic_kable"]), self.extractCountrykable )
        
        
    def extractCountrykable(self, gjob,gdata):
        key_mapper = { "Locations" : "Country", "Subsidiaries" : "Country" }
        results = []
        data_dic = json.loads(gdata.data)
        data_dic["data"] = { "source_link" : [], "country_list": []}
        data_dic["crawler_type"] = "geographic"
        data_dic["crawler_name"] = "kable"
        data_dic["fresh_data"] = False
        company_dict = data_dic["company_data"]
        # kable_json = data_dic["kable_json"]
        # kable_source = data_dic["kable_source"]
        kable_source, kable_json = "", {}
        try:
            job_request = self.gm_client.submit_job(str(self.worker_names["kable_source_caller"]), json.dumps(data_dic),poll_timeout=30)
            if job_request.complete and job_request.result:
                sc_resp = json.loads(job_request.result)
                kable_source = sc_resp["kable_source"]
                kable_json = sc_resp["kable_json"]
        except Exception:
            print "EXCEPTION DURING VARIABLE INITIALISATION : ",traceback.format_exc()
        data_from_mongo = {}
        
        unique_id = data_dic["unique_id"]
        data_from_mongo = data_dic[unique_id].get("kable", {})
        crawl_status = data_dic[unique_id].get("kable_crawl_status", True)
        
        # if company_dict:
        #     company_name = company_dict[0]["company_name"]
        #     company_id = company_dict[0]["id"]
        
        # req_obj = { "collection_name": self.config["geographic_collection"], "company_id": company_id }
        # 
        # for record in self.mongo_obj.getCompanyData(req_obj):
        #     if "kable" in record.get("source_name", ""):
        #         data_from_mongo = record["company_data"]
        #         data_dic["data"]["country_list"] = data_from_mongo
        #         data_dic["data"]["source_link"] = record.get("source_link", "")
        #         break
        #     
        if crawl_status:
            data_dic["fresh_data"] = True
            try:
                for key, inside_key in key_mapper.items():
                        if key in kable_json and kable_json[key]:
                                results.extend( [addr_dict[inside_key] for addr_dict in kable_json[key] if inside_key in addr_dict and addr_dict[inside_key] ])
            except Exception as e:
                print "Exception in extractCountrykable", traceback.format_exc, e
            data_dic["data"]["country_list"] = list(set(results))
            data_dic["data"]["source_link"].append(kable_source)
        else:
            data_dic["data"] = data_from_mongo
        self.gm_client.submit_job(str(self.worker_names["geographic_accumulator"]), json.dumps(data_dic), background= True)
        return json.dumps({})

if __name__ == '__main__':
    print "waiting for request:\n"
    gobj = GeographicKableCrawler()
    gobj.gm_worker.work()