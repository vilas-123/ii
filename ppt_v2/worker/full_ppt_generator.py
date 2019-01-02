import gearman
import subprocess
from ppt_v2.helper.ClientAndRecDev import CrAndRdPpt
from ppt_v2.helper.swot_ppt import Swot_Ppt
from ppt_v2.helper.financial_ppt import Financial_Ppt
from ppt_v2.helper.overview import ComapanyOverview
from ppt_v2.helper.geography import GeographyDesign
from ppt_v2.helper.strategy import StrategyPpt
from ppt_v2.helper.ict import Ict_Ppt
from ppt_v2.helper.financial_ppt import Financial_Ppt
from ppt_v2.helper.swot_ppt import Swot_Ppt
from ppt_v2.helper.sharepoint_ppt import SharepointPpt
from ppt_v2.common.common import Common
import json
from pymongo import MongoClient
import random
import re,os,shlex,time
import traceback
from ppt_v2.worker.ppt_receiver import PptReceiver




# from ppt.ppl_ppt import KeyPeople
# from ppt.vendor import Vendor_Ppt
# from ppt.research_product_ppt import ResearchProductPpt
# from ppt.research_location_ppt import ResearchLocationPpt
# from ppt.research_expansion_ppt import ResearchExpansionPpt
# from ppt.research_technology_ppt import ResearchTechnologyPpt
# from ppt.research_shareholding_ppt import ResearchShareholdingPpt
# from ppt.research_finance_ppt import ResearchFinancePpt
# from ppt.research_financial_analysis_ppt import FinancialAnalysisPpt
# from ppt.heatmap_ppt import HeatmapPpt

class fullPPtGenerator(object):
    def __init__(self):
        self.dir_path = "./web/docs"
        self.all_dir = "./web/docs/All/"
        self.path = "/docs/All/"
        with open("./web/config.json") as filename : self.config = json.load(filename)
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task("tata_ppt_full_generator",self.fullPptCreator)
        # self.dir_list=['overview','finance','swot','strategy','ict', "key_people", "recent_development","vendor","client_relation","research_products","research_shareholdings","research_finance","research_plantlocations","financial_analysis","heatmap","sharepoint","geographic",'All']#"research_technology","research_expansion",
        # self.tab_names = ['overview','finance','swot','strategy','ict', "key_people", "recent_development","vendor","client_relation","research_products","research_shareholdings","research_finance","research_plantlocations","financial_analysis","heatmap","sharepoint","geographic"]
        self.dir_list=['overview','finance','swot','strategy','ict',"recent_development","sharepoint","geographic",'All']#"research_technology","research_expansion",
        self.tab_names = ['overview','finance','swot','strategy','ict',"recent_development","sharepoint","geographic"]
        self.rec_obj = PptReceiver()
        self.common = Common()
        self.functionCall = dict(
                    overview = ComapanyOverview().main,
                    finance = Financial_Ppt().main,
                    swot = Swot_Ppt().main,
                    strategy = StrategyPpt().strategyPpt,
                    ict = Ict_Ppt().main,
                    recent_development = CrAndRdPpt().genrate_ppt_RD,
                    sharepoint = SharepointPpt().main,
                    geographic = GeographyDesign().main,
                    # key_people = KeyPeople().run,
                    # client_relation = CrAndRdPpt().genrate_ppt,
                    # vendor = Vendor_Ppt().main,
                    # heatmap = HeatmapPpt().main,
                    # research_products = ResearchProductPpt().main,
                    # research_shareholdings = ResearchShareholdingPpt().main,
                    # research_finance = ResearchFinancePpt().main,
                    # research_plantlocations = ResearchLocationPpt().main,
                    # financial_analysis = FinancialAnalysisPpt().main
                    # research_expansion = ResearchExpansionPpt().main,
                    # research_technology = ResearchTechnologyPpt().main,            
                )
    
    def checkPptInFolder(self,ppt_url):
        found_ppt = False
        try:
            file_name = os.path.basename(ppt_url)
            ppt_path = '.'+ppt_url.strip(file_name)
            if os.path.exists(ppt_path) :
                if file_name in os.listdir(ppt_path):
                    found_ppt = True
                    pdf_file = file_name
                    pdf_file  = pdf_file.replace(".pptx",".pdf")
                    if pdf_file not in os.listdir(ppt_path): self.savePDF(ppt_url)
        except Exception:
            print ("ERROR in checkPptInFolder : ",traceback.format_exc())
        return found_ppt
    
    def getRedisSocketInfo(self,company_id):
        redis_socket_info = self.gm_client.submit_job("tata_ppt_redis", json.dumps({"worker_function" : "getKeyRedisData", "company_id" : company_id+'_ppt_calls'}))
        redis_socket_info = json.loads(redis_socket_info.result).get('result',{})
        if not redis_socket_info: redis_socket_info = {'full_ppt':{},'selected_tab_ppt':{}}
        return redis_socket_info
    
    def save_in_mongo(self,data_to_save):
        try:
            client = MongoClient()
            if self.config["mongo_security_flag"] :
                client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
            source_collection = client.tata_company_data.ppt_company_list
            source_collection.insert_one(data_to_save)
            client.close()
        except Exception as e:
            print ("ERROR in save ppt details in mongo : \n", traceback.format_exc())
        return ""

    def savePDF(self, ppt_path):
        try:
            if ppt_path.startswith("/doc"):
                ppt_path = "web" + ppt_path
            if os.path.exists(ppt_path):
                subprocess.check_output(shlex.split('/usr/bin/unoconv ' + ppt_path))
                print ("ppt converted into pdf and saved successfully")
        except Exception as e:
            print ("Error in savePDF:\n", traceback.format_exc())

        
    def getPathWithID(self, path, modified_company_id):
        try:
            path = str(path).rstrip("/") + "/" + str(modified_company_id)
            if not os.path.exists(path) : os.makedirs(path)
            path = path + "/"
        except Exception as e:
            print ("Error in getPathWithID")
        return path
        
        
    def fullPptCreator(self,gearman_job,job):
        try:
            json_data  = json.loads(job.data)
            company_name = json_data.get("company_name","")
            timestamp = json_data.get("timestamp","")
            company_id  = json_data.get("company_id","")
            modified_company_id  = json_data.get("modified_company_id","")            
            ppt_name  = json_data.get("ppt_name","")
            ppt_data  = json_data.get("ppt_data",{})
            selected_tab_list =  json_data.get("selected_tab_list",[])
            file_path = self.path.lstrip("/") + modified_company_id + "/" + str(ppt_name) + ".pdf"
            download_file_path = re.sub('pdf$','pptx',file_path)
            print ("in fullPptCreator, Final ppt generation started")
            prs = self.getPathWithID(self.all_dir, modified_company_id)
            prs = prs + ppt_name + ".pptx"
            tab_present_in_ppt = []
            ordered_labels = [ data for data in self.dir_list[ : -1] if data in ppt_data.keys()]
            link = ""
            research_title_flag = False
            generation_progress = self.gm_client.submit_job("tata_ppt_redis", json.dumps({"worker_function" : "getGenerateStatus", "company_id" : company_id}))
            generation_progress = json.loads(generation_progress.result).get('result',False)
            
            for label in ordered_labels:
                
                if ppt_data[label].get("data",{}):
                    tmp_link=""
                    slide_append_flag = True
                if ppt_data[label]:
                    print ("call sent for :>>>>>>",label)
                    tab_present_in_ppt.append(label)
                    final_ppt_data = {
                        "data":ppt_data[label]["data"],
                        "company_name": company_name ,
                        "data_link" : ppt_data[label].get("data_link",'')
                        }
                    try:
                        if not link: slide_append_flag = False
                        
                        tmp_link = self.functionCall[label](final_ppt_data,prs,slide_append_flag)
                        if tmp_link : link = tmp_link
                    except Exception:
                        print ("ERROR in  >>>>>>>>>>>",label)
            if link:
                timestamp = ppt_name.split('_')[-1]
                self.common.deleteSlide(link, 0)
                redis_socket_info = self.getRedisSocketInfo(company_id)
                self.savePDF("/web"+self.path + modified_company_id + "/" + str(ppt_name) + ".pptx")
                exists = self.checkPptInFolder(link)
                data_to_save ={
                  "company_id":company_id,
                  "ppt_link":str(link),
                  "company_name":company_name,
                  "generated_timestamp":timestamp,
                  "exists":exists,
                  "tabs_present":tab_present_in_ppt}
                self.save_in_mongo(data_to_save)
            
            
            if len(selected_tab_list)<8 and link:
                    json_data['filePath'] = link
                    ppt_url = self.rec_obj.getSelectedTabFileName(str(link),json_data.get("selected_tab_list",[]))
                    json_data['selected_tab_ppt_link'] = ppt_url
                    print (":::-----CALL TO SELECTION TAB PPT------::::")
                    self.gm_client.submit_job("selected_tab_ppt",json.dumps(json_data),background = True)
            else:
                json_data['link'] = str(link)
                json_data['generated_timestamp'] = timestamp
                json_data['tabs_present_in_ppt'] = tab_present_in_ppt
                self.gm_client.submit_job("tata_ppt_sender",json.dumps(json_data),background = True)
                print (":::::::----------CALL TO SENDER-----------::::::::")
                # self.gm_client.submit_job("tata_ppt_redis", json.dumps({"worker_function" : "deleteRedisData", "company_id" : company_id+"generate_status"})) 
            print ("Final ppt :: ", link)
          
        except Exception:
            print ("Error in final ppt generation", traceback.format_exc())
        return json.dumps({'link' : link})

if __name__ == '__main__':
   fullPPtGenerator().gm_worker.work()  