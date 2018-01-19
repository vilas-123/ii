import json
import pdb
import sys
import pickle
import re
import gearman
from copy import deepcopy
from bs4 import BeautifulSoup as bs
from common.get_proxy import GetProxyClass
from common.mongo_get_store import MongoGetStore
import traceback
from preprocess.summarization_gensim import Summarize

class OverviewKableCrawler(object):
    
    def __init__(self ):
        self.proxy_dict = GetProxyClass().getProxy()
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.mongo_obj = MongoGetStore()
        self.summarize_obj = Summarize()
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["overview_kable"]), self.overviewKableCrawler )


    def overviewKableCrawler(self, gjob, gdata):
        print "call received"
        data_dict = json.loads(gdata.data)
        data_dict["data"] = {}
        data_dict["crawler_type"] = "overview"
        data_dict["crawler_name"] = "kable"
        data_dict["fresh_data"] = False
        company_name = ""
        company_id = ""
        unique_id = data_dict["unique_id"]
        data_from_mongo = data_dict[unique_id].get("kable", {})
        crawl_status = data_dict[unique_id].get("kable_crawl_status", True)
        # kable_source = data_dict["kable_source"]
        # summary_response = data_dict["kable_json"]
        # summary_link = data_dict["summary_link"]
        summary_link, kable_source, summary_response = "", "", {}
        try:
            job_request = self.gm_client.submit_job(str(self.worker_names["kable_source_caller"]), json.dumps(data_dict),poll_timeout=30)
            if job_request.complete and job_request.result:
                sc_resp = json.loads(job_request.result)
                kable_source = sc_resp["kable_source"]
                summary_response = sc_resp["kable_json"]
                summary_link = sc_resp["summary_link"]
        except Exception:
            print "EXCEPTION DURING VARIABLE INITIALISATION : ",traceback.format_exc()
        
        company_dict = data_dict["company_data"]
        
        if company_dict:
            company_name = company_dict[0]["company_name"]
            company_id = company_dict[0]["id"]
        
        if crawl_status:
            data_dict["fresh_data"] = True
            overview_json = json.load(open("./overview/overview.json", "r"))
            try:
                overview_mapper = {   "CompanyWebsiteUrl" : [ "overview", "website" ],
                                        # "KeyEmployees" : ["key_people"], "Products" : ["products"],
                                        "Overview" : ["overview", "description"],
                                        "Revenue" : ["key_financials", "revenue"],
                                        "FiscalYearEnd" : ["key_financials", "fiscal_year_end"],
                                        "TotalEmployees" : ["overview", "employees"],
                                        "BusinessSegment" : ["segments"],
                                        "Locations" : ["overview", "geographic_presence"]
                                    }
                for k, v in overview_mapper.items():
                    if k in summary_response:
                        self.nestedSet(overview_json, v, summary_response[k])
        
                address_keys = ["AddressLine1", "AddressLine2", "AddressLine3", "City", "Country", "ZipCode"]
                address_list = []
                for a_key in address_keys:
                    if a_key in summary_response and summary_response[a_key]:
                        address_list.append(summary_response[a_key])
    
                overview_json["overview"]["address"] = ", ".join(address_list)
                if isinstance(overview_json["overview"]["founder"], list):
                    overview_json["overview"]["founder"] = ", ".join(overview_json["overview"]["founder"])
                overview_json["source_link"].append(kable_source)
            except:
                print traceback.format_exc()
                
            try:
                country_list = sorted(list(set([location["Country"] for location in overview_json["overview"]["geographic_presence"]])))
                
                address_keys = ["City", "Country"]
                address_list = []
                string = ""
        
                for loc in overview_json["overview"]["geographic_presence"]:
                    if "IsHeadOffice" in loc and loc["IsHeadOffice"]:
                        for a_key in address_keys:
                            if a_key in loc and loc[a_key]: address_list.append(loc[a_key])
                        break
               
                if address_list: overview_json["overview"]["headquarter"] = ", ".join(address_list)
                if country_list : string = "Located in " + ", ".join(country_list) 
                overview_json["overview"]["geographic_presence"] = string
        
                for overview_k, overview_val in overview_json["overview"].iteritems():
                    if isinstance(overview_val, str) or isinstance(overview_val, unicode) and overview_k in ["headquarter", "address"]:
                        if isinstance(overview_val, unicode):
                             overview_val = overview_val.encode('ascii', 'ignore')
                        overview_json["overview"][overview_k] = str(overview_val).strip().title()
                if "description" in overview_json["overview"] and overview_json["overview"]["description"]:
                    overview_json["overview"]["description"] = overview_json["overview"]["description"].replace('"', '&quot;')
                    overview_json["overview"]["summarized_description"] = self.summarize_obj.run(overview_json["overview"]["description"])
            except:
                print traceback.format_exc()
            data_dict["data"] = overview_json
            #print json.dumps(data_dict["data"], indent = 3) 
        else:
            data_dict["data"] = data_from_mongo
        print "call to accumulator"        
        self.gm_client.submit_job(str(self.worker_names["overview_accumulator"]), json.dumps(data_dict), background= True)
        
        return json.dumps({})

    def nestedSet(self, dic, keys, value):
        try:
            for key in keys[:-1]:
                dic = dic.setdefault(key, {})
            if value == None:
                dic[keys[-1]] = ""
            else:
                if keys[-1] == "employees" and str(value) in ["0", 0]:
                    value = ""
                dic[keys[-1]] = value
        except:
            print traceback.format_exc()
            
    def addData(self, kable_json, iv_json):
        for iv_key, iv_val in iv_json.iteritems():
            if isinstance(iv_val, dict):
                for iv_inner_key , iv_inner_val in iv_val.iteritems():
                     if iv_inner_val and not kable_json[iv_key][iv_inner_key]:
                            kable_json[iv_key][iv_inner_key] = iv_inner_val
            else:
                if iv_val and not kable_json[iv_key]:
                    kable_json[iv_key] = iv_val
                elif iv_key == 'sources':
                    kable_json[iv_key].extend(iv_val)
        return kable_json

if __name__ == '__main__':
    OverviewKableCrawler().gm_worker.work()