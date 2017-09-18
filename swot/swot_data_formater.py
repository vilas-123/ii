from preprocess.summarization_gensim import Summarize
import traceback
import gearman
import json

class SwotFormatMaker(object):
    def __init__(self):
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        with open("./web/ui_config.json") as ui_file:
            self.ui_config = json.load(ui_file)
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        self.summarize = Summarize()
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        
        self.gm_worker.register_task("make_swot_data", self.prepareStrategyData)
    
    def prepareStrategyData(self, gjob, gdata):
        try:
            print "geting SWOT...!!!!!"
            json_data = json.loads(gdata.data)
            strength_data = filter(lambda x: x[1] == "strength", json_data["swot_output"])
            strength_data = map(lambda x: x[0], strength_data)
            weakness_data = filter(lambda x: x[1] == "weakness", json_data["swot_output"])
            weakness_data = map(lambda x: x[0], weakness_data)
            opportunity_data = filter(lambda x: x[1] == "opportunity", json_data["swot_output"])
            opportunity_data = map(lambda x: x[0], opportunity_data)
            threat_data = filter(lambda x: x[1] == "threat", json_data["swot_output"])
            threat_data = map(lambda x: x[0], threat_data)
                        
            json_data["crawler_type"] = "swot"
            json_data["crawler_name"] = "annual_report_swot"
            json_data["fresh_data"] = True
            
            
            output_data = {
                                "summary"  : "",
                                "swot" : {
                                        "strengths" : [ ],
                                        "strengths_summarized" : [ ],
                                        "weaknesses" : [ ],
                                        "weaknesses_summarized" : [ ],
                                        "opportunities" : [ ],
                                        "opportunities_summarized" : [ ],
                                        "threats" : [ ],
                                        "threats_summarized" : [ ]
                            
                                }
                            }
            
            combined_data = map(lambda x: x[0], json_data["swot_output"])
            combined_data = " ".join(combined_data)
            summary = self.summarize.run(combined_data)
            output_data["summary"] = summary
            
            # output_data["source_link"] = json_data["data"]["source_link"]                
            if strength_data:
                str_data_list = []
                for each_str in strength_data:
                    str_data = {
                                    "Description" : each_str,
                                    "Title" : "",
                                    "Type" : "Strengths"
                                }
                    str_data_list.append(str_data)
                output_data["swot"]["strengths"] = str_data_list
                output_data["swot"]["strengths_summarized"] = str_data_list
            
            if weakness_data:
                weak_data_list = []
                for each_weak in weakness_data:
                    weak_data = {
                                    "Description" : each_weak,
                                    "Title" : "",
                                    "Type" : "Weakness"
                                }
                    weak_data_list.append(weak_data)
                output_data["swot"]["weaknesses"] = weak_data_list
                output_data["swot"]["weaknesses_summarized"] = weak_data_list
            
            if opportunity_data:
                opportunity_data_list = []
                for each_oppr in opportunity_data:
                    opportunities_data = {
                                    "Description" : each_oppr,
                                    "Title" : "",
                                    "Type" : "Opportunities"
                                }
                    opportunity_data_list.append(opportunities_data)
                output_data["swot"]["opportunities"] = opportunity_data_list
                output_data["swot"]["opportunities_summarized"] = opportunity_data_list
                
            if threat_data:
                threat_data_list = []
                for each_threat in threat_data:
                    threats_data = {
                                    "Description" : each_threat,
                                    "Title" : "",
                                    "Type" : "Threats"
                                }
                    threat_data_list.append(threats_data)
                output_data["swot"]["threats"] = threat_data_list
                output_data["swot"]["threats_summarized"] = threat_data_list
            json_data["data"]["swot"] = output_data["swot"]
            json_data["data"]["summary"] = output_data["summary"]
            self.gm_client.submit_job(str(self.worker_names["swot_accumulator"]), json.dumps(json_data), background= True)
            print "data sent to accumulator----=======>>"                
        except Exception as e:
            print traceback.format_exc()
        return json.dumps({})
    
if __name__ == "__main__":
    swot_obj = SwotFormatMaker()
    print "working ..."
    swot_obj.gm_worker.work()