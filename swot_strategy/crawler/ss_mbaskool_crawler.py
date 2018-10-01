import re
import json
import traceback
from bs4 import BeautifulSoup
from preprocess.summarization_gensim import Summarize
from common.network_IO_requests import Helper
from gearman import GearmanClient,GearmanWorker

class SWOTMBACrawler(Helper):
    
    def __init__(self):
        super(SWOTMBACrawler,self).__init__()
        self.summarize_obj = Summarize()
        self.gm_worker = GearmanWorker(["localhost:4730"])
        self.gm_client = GearmanClient(["localhost:4730"])
        self.gm_worker.register_task("ss_mbaskool_crawler", self.swotMbaskoolCrawler )
        print "LOADED"
        
    def getEachLine(self,paragraph):
        lines = []
        map(lambda line: lines.append(re.sub('[^A-Za-z0-9,]+', ' ', re.sub("\s+"," ",line.strip()))) if line else "", re.compile("\d\d?\.").split(paragraph))
        return lines
    
    def keyConversion(self,diary):
        diary["count"] += 1
        key = "@#@upvote:0@#@downvote:0@#@net_result:0@#@id:"+"_".join(str(diary["timestamp"]).split("."))+"_"+str(diary["count"])+"_mbaskool"
        return key
    
    def swotScrap(self,instant,diary,response_content):
        soup = BeautifulSoup(response_content, "lxml")
        for table in soup.findAll('table'):
            try:
                for each in table.findAll('tr'):
                    each_td = each.findAll('td')
                    if each_td[0].text.strip().lower() in ["strengths","weaknesses","opportunities","threats"]:
                        map(lambda line:
                            (
                                diary["module_data"]["swot"].setdefault(each_td[0].text.strip().lower(),[]).append({
                                    "Type":"",
                                    "Description":line,
                                    "Title": "",
                                    "feedback" : self.keyConversion(diary),
                                    "summarized":self.summarize(line),
                                    'source' : "mbaskool",
                                    "source_link": diary["source_link"]
                                }),
                            ),
                            self.getEachLine(each_td[1].text.strip())
                        )
            except Exception:
                print traceback.format_exc()
                continue
                
    def summarize(self, description):
        try:
            ratio = 0.5
            if len(description.split(".")) > 2:
                ratio = 0.2
            description = self.summarize_obj.run(description, ratio)
            if description.strip().endswith(",") :
                description = description[:-1]
        except Exception:
            print traceback.format_exc()
        return description
    
    def receptionist(self,instant,diary):
        instant["module_name"] = "swot"
        instant["crawler_name"] = "mbaskool"
        diary.update({
            "module_data" : {
                "swot" : {},
                "crawled_timestamp" : instant["swot"].get("crawled_timestamp_dict",{}).get("mbaskool",0)
            },
            "count" : 0,
            "timestamp" : instant["timestamp"],
            "company_name" : instant["company_data"][0]["company_name"],
            "company_id" : instant["company_data"][0]["id"],
            "source_link" : ""
        })
        if instant["company_data"][0]["site_link"].get("mbaskool"):
            diary["source_link"] = "http://www.mbaskool.com"+str(instant["company_data"][0]["site_link"]["mbaskool"])
    
    def swotMbaskoolCrawler(self, gjob, gdata):
        instant = json.loads(gdata.data)
        diary = {}
        print "call received ..."
        try:
            self.receptionist(instant,diary)
            hostname,response_status,response_content = self.requestHandler("mbaskool",diary["source_link"],10,{},False,False) if  diary["source_link"] else ("",500,"")
            self.swotScrap(instant,diary,response_content)
            if any(diary["module_data"]["swot"].values()):
                diary["module_data"]["crawled_timestamp"] = int(instant["timestamp"])
                print "DATA FOUND"
            instant["module_data"] = diary["module_data"]
            self.gm_client.submit_job("ss_accumulator", json.dumps(instant), background= True)
        except Exception:
            print traceback.format_exc()
        print "call sent to accumulator ..."
        return json.dumps({})
    
if __name__ == '__main__':
    SWOTMBACrawler().gm_worker.work()



