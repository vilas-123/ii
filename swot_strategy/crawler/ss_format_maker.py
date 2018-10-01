import json
import gearman
import traceback
from preprocess.summarization_gensim import Summarize

class StrategyFormatMaker(object):
    def __init__(self):
        with open("./web/config.json") as filename: self.config = json.load(filename)
        self.summarize_obj = Summarize()
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker.register_task("make_swot_strategy_data", self.prepareStrategyData)
        self.key_mapper = {
            "opportunity" : "opportunities",
            "weakness" : "weaknesses",
            "strength" : "strengths",
            "threat" : "threats"
        }
        print "LOADED"
        
    def keyConversion(self,diary):
        diary["count"] += 1 
        key = "@#@upvote:0@#@downvote:0@#@net_result:0@#@id:"+"_".join(str(diary["timestamp"]).split("."))+"_"+str(diary["count"])+"_annual_report"
        return key
    
    def summarize(self, description):
        try:
            ratio = 0.5
            if len(description.split(" ")) > 150:
                ratio = 0.2
            description = self.summarize_obj.run(description, ratio)
        except Exception:
            print traceback.format_exc()
        return description
    
    def prepareStrategyData(self, gjob, gdata):
        print "getting Strategy...!!!"
        instant = json.loads(gdata.data)
        instant["module_data"] = {
            "strategy" : [],
            "swot" : {},
            "crawled_timestamp" : int(instant["swot"].get("crawled_timestamp_dict",{}).get("annual_report",0))
        }
        instant["module_name"] = "swot_strategy"
        instant["crawler_name"] = "annual_report"
        diary = {
            "count" : 0,
            "timestamp": instant["timestamp"]
        }
        try:
            map(lambda x:
                    (
                        (
                            instant["module_data"]["swot"].setdefault(self.key_mapper[x[1].strip().lower()],[]).append(
                                {
                                    "Type": "",
                                    "Title": "",
                                    "Description":x[0],
                                    "feedback" : self.keyConversion(diary),
                                    "summarized":self.summarize(x[0]),
                                    'source' : "annual_report",
                                    "source_link" : instant["source_link"][0] if instant["source_link"] else ""
                                })
                            if x[1] in ["weakness","strength","opportunity","threat"]
                            else ()
                        ),
                        (
                            instant["module_data"]["strategy"].append(
                                {
                                    'Topic' : '',
                                    'Heading' : '',
                                    'Description' : x[0],
                                    'source' : "annual_report",
                                    'feedback' : self.keyConversion(diary),
                                    'source_link' : instant["source_link"][0] if instant["source_link"] else ""
                                }
                            )if x[1] in ["strategy"]
                            else ()
                        )
                    )
            ,instant["p2v_text"])
        except Exception:
            print traceback.format_exc()
        if instant["module_data"]["swot"] or instant["module_data"]["strategy"]:
            instant["module_data"]["crawled_timestamp"] = int(instant["timestamp"])
            # instant["module_data"]["swot"] = []
            print "FOUND DATA"
        self.gm_client.submit_job("ss_accumulator", json.dumps(instant), background = True)
        print "call sent to ss_accumulator...."
        return json.dumps({})

if __name__ == "__main__":
    fm_obj = StrategyFormatMaker()
    fm_obj.gm_worker.work()
    
    
    
# strategy =  [
#                 {
#                     'Topic' : 'Bussiness',
#                     'Heading' : 'Marketing And Sales',
#                     'Discription' : 'We directly market and sell our products and services to businesses of many sizes and in many industries, government agencies and educational institutions.',
#                     'source' : "annual_report",
#                     'feedback' : "@#@upvote:0@#@downvote:0@#@net_result:0@#@id:123456_1_annual_report",
#                     'source_link' : "https://www.sec.gov/Archives/edgar/data/1341439/000119312516628942/d203801d10k.htm"
#                 },
#                 {
#                     'Topic' : 'Bussiness',
#                     'Heading' : 'Marketing And Sales',
#                     'Discription' : 'We also market and sell our offerings through indirect channels.',
#                     'source' : "annual_report",
#                     'feedback' : "@#@upvote:0@#@downvote:0@#@net_result:0@#@id:123456_2_annual_report",
#                     'source_link' : "https://www.sec.gov/Archives/edgar/data/1341439/000119312516628942/d203801d10k.htm"
# 
#                 },
#                 {
#                     'Topic' : 'Bussiness',
#                     'Heading' : 'Competition',
#                     'Discription' : 'Our customers are demanding less complexity and lower total cost in the implementation, sourcing, integration and ongoing maintenance of their enterprise software and hardware.',
#                     'source' : "annual_report",
#                     'feedback' : "@#@upvote:0@#@downvote:0@#@net_result:0@#@id:123456_2_annual_report",
#                     'source_link' : "https://www.sec.gov/Archives/edgar/data/1341439/000119312516628942/d203801d10k.htm"
#                 }
#             ]
