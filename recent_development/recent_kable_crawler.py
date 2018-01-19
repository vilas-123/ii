import gearman
import json
from common.mongo_get_store import MongoGetStore
from recent_development.extract_source import GetSource
from recent_development.relevant_checker import *
from recent_development.news_heading_relevancy import NewsHeadingRelevancy

class RectDevKableCrawler():
    
    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.mongo_obj = MongoGetStore()
        self.extract_source_obj = GetSource()
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["recent_development_kable"]), self.extractRecentDevelopmentKable)
    
    def extractRecentDevelopmentKable(self,gjob, gdata):
        data_dict =  json.loads(gdata.data)
        recent_development_data = {}
        data_dict["data"] = {}
        data_dict["crawler_type"] = "recent_development"
        data_dict["crawler_name"] = "kable"
        data_dict["fresh_data"] = False
        company_dict = data_dict["company_data"]
        # kable_source = data_dict["kable_source"]
        # kable_json = data_dict["kable_json"]
        # summary_link = data_dict["summary_link"]
        company_name , company_id = "",""
        unique_id = data_dict["unique_id"]
        data_from_mongo = data_dict[unique_id].get("kable", {})
        crawl_status = data_dict[unique_id].get("kable_crawl_status", True)
        summary_link, kable_source, kable_json = "", "", {}
        try:
            job_request = self.gm_client.submit_job(str(self.worker_names["kable_source_caller"]), json.dumps(data_dict),poll_timeout=30)
            if job_request.complete and job_request.result:
                sc_resp = json.loads(job_request.result)
                kable_source = sc_resp["kable_source"]
                kable_json = sc_resp["kable_json"]
                summary_link = sc_resp["summary_link"]
        except Exception:
            print "EXCEPTION DURING VARIABLE INITIALISATION : ",traceback.format_exc()
        
        if company_dict:
            company_name = company_dict[0]["company_name"]
            company_id = company_dict[0]["id"]
            stripped_company_name = company_dict[0]["stripped_name"]
            
        if crawl_status:
            data_dict["fresh_data"] = True
            try:
                if "History" in kable_json and kable_json["History"]:
                    for news in kable_json["History"]:
                        print news
                        print (">>>>>>>>>")
                        if "Year" in news and news["Year"]:
                            recent_development_data = self.addData(recent_development_data, news["Year"], news["Description"])
            except:
                print "Exception in extractRecentDevelopment: ", traceback.format_exc
                
            if len(recent_development_data.keys()) > 1:
                for years in sorted(recent_development_data.keys(), reverse = True)[1:]:
                    del recent_development_data[years]
                
            recent_development_data = self.extract_source_obj.getSource(kable_source, recent_development_data, company_name, summary_link)
            
            data_dict["data"] = recent_development_data
        else:
            data_dict["data"] = data_from_mongo
        
        try:
            # pass
            # data_dict["data"] = filterNews(data_dict["data"], stripped_company_name)
            print ">>before"
            print json.dumps(data_dict["data"], indent = 4)
            if "data" in data_dict and data_dict["data"]:
                for key, value in data_dict["data"].iteritems():
                    data_dict["data"][key] = NewsHeadingRelevancy().main(value,company_name, stripped_company_name )
            print ">>After"
            print json.dumps(data_dict["data"], indent = 4)
        except Exception:
            print "ERROR in News Selection algorithm", traceback.format_exc()
        print json.dumps(data_dict["data"], indent = 4)
        self.gm_client.submit_job(str(self.worker_names["recent_development_accumulator"]), data=json.dumps(data_dict), background = True)
        
        return json.dumps({})
    
    def addData(self, recent_development_data, year, desc):
        if year not in recent_development_data:
            recent_development_data[year] = [desc]
        elif year in recent_development_data:
            recent_development_data[year].append(desc)

        return recent_development_data
    
if __name__ == '__main__':
    print "waiting for request:\n"
    RectDevKableCrawler().gm_worker.work()