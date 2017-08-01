import json
import pdb
import sys
from copy import deepcopy
import traceback
import gearman
from preprocess.summarization_gensim import Summarize
from common.get_proxy import GetProxyClass
from common.mongo_get_store import MongoGetStore

class SWOTKableCrawler(object):
    
    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.proxy_dict = GetProxyClass().getProxy()
        self.mongo_obj = MongoGetStore()
        self.summarize_obj = Summarize()
        self.overview_json_format = json.load(open("./overview/overview.json", "r"))
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["swot_kable"]), self.swotKableCrawler )
        
        
    def swotKableCrawler(self, gjob, gdata):
        
        data_dict = json.loads(gdata.data)
        data_dict["data"] = {}
        data_dict["crawler_type"] = "swot"
        data_dict["crawler_name"] = "kable"
        data_dict["fresh_data"] = False
        company_name = ""
        company_id = ""
        company_dict = data_dict["company_data"]
        data_from_mongo = {}
        try:
            if company_dict:
                company_name = company_dict[0]["company_name"]
                company_id = company_dict[0]["id"]
                
            req_obj = { "collection_name": self.config["swot_collection"], "company_id": company_id }
    
            for record in self.mongo_obj.getCompanyData(req_obj):
                if "kable" in record.get("source_name", ""):
                    data_from_mongo = record["company_data"]
                    data_dict["data"] = data_from_mongo
                    break
                
            
            if not data_from_mongo:
                data_dict["fresh_data"] = True
                kable_json = data_dict["kable_json"]
                summary_link = data_dict["summary_link"]
                kable_source = data_dict["kable_source"]
                try:
                    swot_json = self.scrapSWOTKable(kable_json, summary_link, kable_source)
                    swot_json = self.getSummerizedSwot(deepcopy(swot_json))
                except Exception as e:
                    print "Error in Swot", e
                data_dict["data"] = swot_json
        except Exception as e:
            print "Exception in Swot kable crawler", e

        self.gm_client.submit_job(str(self.worker_names["swot_accumulator"]), json.dumps(data_dict), background= True)
        print ">>>>>>>>>>>>>"
        return json.dumps({})
        
    

    def nestedSet(self, dic, keys, value):
        try:
            for key in keys[:-1]:
                dic = dic.setdefault(key, {})
            if value == None:
                dic[keys[-1]] = []
            else:
                dic[keys[-1]] = value
        except:
            print traceback.format_exc()

    def scrapSWOTKable(self, summary_response, summary_link, kable_source):
        try:
            swot_json = json.load(open("./swot/swot_analysis.json", "r"))
            swot_mapper = { "Strengths" : ["swot", "strengths"], "Weaknesses" : ["swot", "weaknesses"], "Opportunities" : ["swot", "opportunities"], "Threats" : ["swot", "threats"], "SwotOverview" : ["summary"]}
            
            for k, v in swot_mapper.items():
                if k in summary_response:
                    self.nestedSet(swot_json, v, summary_response[k])
        
            swot_json["source_link"].append(kable_source)
        except:
            print traceback.format_exc()
        return swot_json


    def getSummerizedSwot(self, swot_json):

        try:
            if "swot" in swot_json and swot_json["swot"]:
                for swot_k, swot_val_list in swot_json["swot"].items():
                    if swot_val_list:
                        new_val_list = []
                        for val_dict in swot_val_list:
                            if "Description" in val_dict and val_dict["Description"]:
                                new_val_dict = deepcopy(val_dict)
                                ratio = 0.5

                                if len(val_dict["Description"].split(".")) > 2:
                                    ratio = 0.2

                                new_val_dict["Description"] = self.summarize_obj.run(val_dict["Description"], ratio)

                                new_val_list.append(new_val_dict)
                        swot_json["swot"][swot_k+"_summarized"]  = new_val_list
        except:
            print "Exception in getSummerizedSwot", traceback.format_exc()
        # return json.dumps(swot_json, indent = 4)
        return swot_json
    
if __name__ == '__main__':
    SWOTKableCrawler().gm_worker.work()
