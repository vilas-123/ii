import json
import traceback
from gearman import GearmanClient,GearmanWorker
from preprocess.summarization_gensim import Summarize
from common.network_IO_requests import Helper

class SWOTKableCrawler(Helper):
    def __init__(self):
        super(SWOTKableCrawler,self).__init__()
        self.summarize_obj = Summarize()
        self.gm_worker = GearmanWorker(["localhost:4730"])
        self.gm_client = GearmanClient(["localhost:4730"])
        self.gm_worker.register_task("ss_kable_crawler", self.swotKableCrawler )
        print ("LOADED")
    
    def log_traceback(self,ex):
        alert = {
            "alert": " :: SWOT KABLE CRAWLER ERROR :: ",
            "recipients" : ["vishwvir@lightinfosys.com"]
        }
        alert["alert"] = alert["alert"] + "".join(ex)
        self.gm_client.submit_job("alert_about_issues", json.dumps(alert), background= True)
        
    def receptionist(self,instant,diary):
        instant["module_name"] = "swot"
        instant["crawler_name"] = "kable"
        diary.update({
            "module_data" : {
                "swot" : {},
                "crawled_timestamp" : instant["swot"].get("crawled_timestamp_dict",{}).get("kable",0)
            },
            "count" : 0,
            "timestamp" : instant["timestamp"],
            "company_name" : instant["company_data"][0]["company_name"],
            "company_id" : instant["company_data"][0]["id"],
        })
        site_link = instant['company_data'][0]['site_link'].get('kable')
        if site_link:
            diary['source_link'] = "https://technology.globaldata.com/ict-client-prospector/#/prospectorDetails?q="+str(instant["company_data"][0]["company_name"])+"&n="+str(instant["company_data"][0]["pid"])
            diary['url'] = "https://technology.globaldata.com/ict-client-prospector/Summary?Id="+str(site_link)
        else:
            diary['source_link'] = ""
            diary['url'] = ""
        # diary['url'] = "https://technology.globaldata.com/ict-client-prospector/Summary?Id=vishwvirsingh"

    def dumpJson(self,diary, response_json):
        try:
            response_json["company_name"] = diary["company_name"]
            response_json["company_id"] = diary["company_id"]
            response_json["source_name"] = "kable"
            response_json["crawled_timestamp"] = self.current_milli_time()
            response_json["collection_name"] = "kable_crawl_data"
            response_json["operation"] = "storeCrawlerDataStatus"
            stored_data = json.loads(self.gm_client.submit_job('mongo_writer', json.dumps(response_json),background = False).result)
        except Exception as e:
            self.log_traceback(e)
            
    def swotConversion(self, swot_json, timestamp,source):
        i = 0
        if "swot" in swot_json:
            for k, v in swot_json["swot"].items():
                i+=1
                del swot_json["swot"][k]
                k = k+"@#@upvote:0@#@downvote:0@#@net_result:0@#@id:"+"_".join(str(timestamp).split("."))+"_"+str(i)+"_"+str(source)
                swot_json["swot"][k] = v

        if "summary" in swot_json:
            i+=1
            summary_value = swot_json["summary"]
            del swot_json["summary"]
            k = "summary"+"@#@upvote:0@#@downvote:0@#@net_result:0@#@id:"+"_".join(str(timestamp).split("."))+"_"+str(i)+"_"+str(source)
            swot_json[k] = summary_value
        return swot_json
    
    
    def keyConversion(self,diary):
        diary["count"] += 1 
        key = "@#@upvote:0@#@downvote:0@#@net_result:0@#@id:"+"_".join(str(diary["timestamp"]).split("."))+"_"+str(diary["count"])+"_kable"
        return key

    def swotScrap(self, instant, diary, response_json):
        for key in ["Strengths", "Weaknesses", "Opportunities", "Threats"]:
            try:
                if key in response_json:
                    key_norm = key.strip().lower()
                    if key_norm not in diary['module_data']['swot']:
                        diary['module_data']['swot'][key_norm] = []
                    if not response_json[key]:
                        continue
                    for i in response_json[key]:
                        diary['module_data']['swot'][key_norm].append({
                            "Type": i["Type"],
                            "Title": i["Title"],
                            "Description": i["Description"],
                            "feedback": self.keyConversion(diary),
                            "summarized": self.summarize(i["Description"]),
                            'source' : "kable",
                            "source_link": diary["source_link"]
                            })
            except Exception as e:
                self.log_traceback(e)

    def summarize(self, description):
        try:
            ratio = 0.5
            if len(description.split(".")) > 2:
                ratio = 0.2
            description = self.summarize_obj.run(description, ratio)
        except Exception as e:
            self.log_traceback(e)
        return description
        
    def swotKableCrawler(self, _ , g_d):
        print "CALL RECEIVED"
        instant = json.loads(g_d.data)
        try:
            diary = {}
            self.receptionist(instant,diary)
            hostname,response_status,response_json = self.requestHandler("kable",diary["url"],15,{},True,True) if  diary["url"] else ("",500,{})
            self.swotScrap(instant,diary,response_json)
            if any(diary["module_data"]["swot"].values()):
                self.dumpJson(diary, response_json)
                diary["module_data"]["crawled_timestamp"] = int(instant["timestamp"])
                print "DATA FOUND"
            instant["module_data"] = diary["module_data"]
            self.gm_client.submit_job("ss_accumulator", json.dumps(instant), background= True)
            print "call sent to accumulator ..... "
        except Exception as e:
            self.log_traceback(e)
        return ""
    
if __name__ == '__main__':
    SWOTKableCrawler().gm_worker.work()
        
        
        
    