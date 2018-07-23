import gearman
import subprocess
from ppt.ClientAndRecDev import CrAndRdPpt
from ppt.swot_ppt import Swot_Ppt
from ppt.financial_ppt import Financial_Ppt
from ppt.overview import ComapanyOverview
from ppt.geography import GeographyDesign
from ppt.strategy import StrategyPpt
from ppt.ict import Ict_Ppt
from ppt.financial_ppt import Financial_Ppt
from ppt.swot_ppt import Swot_Ppt
from ppt.ppl_ppt import KeyPeople
from ppt.vendor import Vendor_Ppt
from ppt.sharepoint_ppt import SharepointPpt
from ppt.research_product_ppt import ResearchProductPpt
from ppt.research_location_ppt import ResearchLocationPpt
# from ppt.research_expansion_ppt import ResearchExpansionPpt
# from ppt.research_technology_ppt import ResearchTechnologyPpt
from ppt.research_shareholding_ppt import ResearchShareholdingPpt
from ppt.research_finance_ppt import ResearchFinancePpt
from ppt.research_financial_analysis_ppt import ResearchFinancialAnalysisPpt
from ppt.heatmap_ppt import HeatmapPpt
from ppt.common import Common
from ppt.selected_tab_ppt import Selected_Tab_Ppt
import os, re
import redis
import shlex
import json
import base64
import traceback
import urllib, datetime
from socketIO_client import SocketIO
from pptx import Presentation
from pymongo import MongoClient
from dateutil.relativedelta import relativedelta
import time
import random
class GenPPT(object):

    def __init__(self):
        with open("tatabot/worker_name.config","r") as config_file:
            self.tatabot_worker_name_config = json.load(config_file)
        self.dir_path = "./web/docs"
        self.all_dir = "./web/docs/All/"
        self.path = "/docs/All/"
        self.dir_list=['overview','finance','swot','strategy','ict', "key_people", "recent_development","vendor","client_relation","research_product","research_shareholding","research_finance","research_location","research_financial_analysis","heatmap","sharepoint","geographic",'All']#"research_technology","research_expansion",
        self.tab_names = ['overview','finance','swot','strategy','ict', "key_people", "recent_development","vendor","client_relation","research_product","research_shareholding","research_finance","research_location","research_financial_analysis","heatmap","sharepoint","geographic"]
        with open("./web/config.json") as filename : self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names : self.worker_names = json.load(worker_names)
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["tata_ppt"]),self.run)
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.ttl = 88000
        self.functionCall = dict(
            overview = ComapanyOverview().main,
            finance = Financial_Ppt().main,
            swot = Swot_Ppt().main,
            strategy = StrategyPpt().strategyPpt,
            ict = Ict_Ppt().main,
            key_people = KeyPeople().run,
            recent_development = CrAndRdPpt().genrate_ppt,
            geographic = GeographyDesign().main,
            client_relation = CrAndRdPpt().genrate_ppt,
            vendor = Vendor_Ppt().main,
            sharepoint = SharepointPpt().main,
            heatmap = HeatmapPpt().main,
            research_product = ResearchProductPpt().main,
            research_shareholding = ResearchShareholdingPpt().main,
            research_finance = ResearchFinancePpt().main,
            research_location = ResearchLocationPpt().main,
            research_financial_analysis = ResearchFinancialAnalysisPpt().main
            # research_expansion = ResearchExpansionPpt().main,
            # research_technology = ResearchTechnologyPpt().main,            
        )

        self.max_calls = 19 # total 19
        self.common = Common()

    def getpptName(self,company_name):
        pptName = re.sub(r'[^A-Za-z0-9 ]',r'_',company_name)
        pptName = pptName.strip("_").replace(" ", "_") + "_BGR"
        return pptName

    def checkFeedbackOrUpdate(self, existing_labels):
        generate_ppt = False
        try:
            for tab_name,values in existing_labels.iteritems():
                feedback_flag = existing_labels[tab_name].get("feedback_flag", False)
                update_flag = existing_labels[tab_name].get("update_flag", False)
                if feedback_flag or update_flag:
                    generate_ppt = True
                    print "\n*****Tab Name : ",tab_name, "feedback_flag : ", feedback_flag, "update_flag : ",update_flag,"*****"
                    # break
        except Exception:
            print "ERROR in checkFeedbackOrUpdate ",traceback.format_exc()
        if not generate_ppt:
            print "ppt generate flag is ",generate_ppt
        return generate_ppt

    def run(self, gearman_job, job):
        
        try :
            start_time = datetime.datetime.now()
            map(lambda x : self.make_all_dir(x), self.dir_list)
            out = None
            json_data  = json.loads(job.data)
            socket_id = json_data.get("socket_id", "")
            print "\ntab_label : ", json_data.get("tab_label", "key_not_found")
            #print "Q ==> ", json_data.get('query_details',"===ERROR===\n\n\n\n")
            if json_data.get("selected_tab_flag",False):
                return Selected_Tab_Ppt().main(json_data)
            else :
                ppt_data = json_data["data"]
                company_name = ""
                company_id = ""
                company_data = json_data.get("company_data",[])
                if company_data:
                    #other parameters are not available in company_data
                    company_name = company_data[0].get("company_name","")
                    company_id = company_data[0].get("id","")
                    mod_company_id = self.cleanCompanyId(company_id)
                ppt_name = self.getpptName(company_name)
                func_to_call = str(json_data["tab_label"])
                channel = json_data["channel"]
                gen_ppt = False
                
                if company_id:
                    company_name = self.find_in_mongo(company_id)
                    print "call for ", func_to_call, company_name
                    socket = json_data["socket_id"]
                    if gen_ppt:
                        self.fullPptCreator(company_name, json_data, ppt_name, company_id)
                    else:
                        data_link = ""
                        if company_name:
                            link_company_name = company_name
                            if len(company_data)>0:
                                city = str(company_data[0].get('city',""))
                                country = str(company_data[0].get('country',""))
                                if city: link_company_name += ','+city.capitalize()
                                if country: link_company_name += ','+country.capitalize()

                            data_link = "http://"+str(self.config["serverip"])+":"+str(self.config["serverport"])+"/?"+ urllib.urlencode((('company',link_company_name),('id',str(company_id)), ('sid', socket_id)))
                        data = {
                            "company_name":company_name,
                            "data" : ppt_data,
                            "data_link" : data_link,
                            "feedback_flag" : json_data.get("feedback_flag", False),
                            "update_flag" : json_data.get("update_flag", False)
                        }
                        if ppt_data:
                            tcsppt_obj = GenPPT()
                            mod_company_id = self.cleanCompanyId(company_id)
                        redis_keys = self.gm_client.submit_job(str(self.worker_names["tata_ppt_redis"]), json.dumps({"worker_function" : "getRedisKeys", "company_id" : company_id}))
                        redis_keys = json.loads(redis_keys.result)
                        redis_keys = redis_keys["result"]

                        if company_id not in redis_keys:
                            self.gm_client.submit_job(str(self.worker_names["tata_ppt_redis"]), json.dumps({"worker_function" : "setRedisData", "company_id" : company_id, "data_to_save" : {func_to_call:data}}))
                        existing_labels  = self.gm_client.submit_job(str(self.worker_names["tata_ppt_redis"]), json.dumps({"worker_function" : "getCompanyRedisData", "company_id" : company_id}))
                        existing_labels  = json.loads(existing_labels.result)
                        existing_labels  = existing_labels["result"]
                        existing_labels[func_to_call] = data
                        self.gm_client.submit_job(str(self.worker_names["tata_ppt_redis"]), json.dumps({"worker_function" : "setRedisData", "company_id" : company_id, "data_to_save" : existing_labels}))
                        existing_labels  = self.gm_client.submit_job(str(self.worker_names["tata_ppt_redis"]), json.dumps({"worker_function" : "getCompanyRedisData", "company_id" : company_id}))
                        existing_labels  = json.loads(existing_labels.result)
                        existing_labels  = existing_labels["result"]
                        
                        # print existing_labels.keys(),len(existing_labels.keys()), list(set(self.tab_names)-set(existing_labels.keys()))
                        print "Remaining: ", list(set(self.tab_names)-set(existing_labels.keys()))
                        if len(existing_labels.keys()) == self.max_calls :

                            generate_ppt = False
                            ppt_exist_flag = False
                            generate_ppt = self.checkFeedbackOrUpdate(existing_labels)
                            if not generate_ppt:
                                ppt_exist_flag = self.checkPptInFolder(company_data, ppt_name)
                            file_path = self.path.lstrip("/") + mod_company_id + "/" + str(ppt_name) + ".pdf"
                            download_file_path = re.sub('pdf$','pptx',file_path)
                            # download_ppt = '<br><a href="' + download_file_path + '"><img src="images/bot/ppt.png" alt="Download PPT" /></a><br><b><a href="' + download_file_path + '">' + "Download PPT" + '</a></b>'
                            # response_text = "Please get the Report of <b>" + company_name + "</b> here: <a href='javascript:void(0)' class='iframe_open' data_file=" + file_path + ">" + str(ppt_name) + ".pptx" + "</a>" + download_ppt
                            comp_ppt_resp = random.choice(["Please get the Report of " + company_name + " here:","Your wait is over. Here is the Report of " + company_name])
                            response = dict(
                                                response_text = "<h3 class='documentHeading'>" + comp_ppt_resp + "</h3><div class='document_msg'><a href='javascript:void(0)' class='iframe_open' data_file=" + file_path + ">" + str(ppt_name) + ".pptx" + "</a><div class='downloadDoc'><a href='" + download_file_path + "'></a></div><div class='clear'></div></div>",
                                                socket_id = socket_id,
                                                channel = channel,
                                                return_flag = "0",
                                                data_present_flag = False
                                            )
                               
                            if not ppt_exist_flag or generate_ppt or not self.getppt_from_mongo(ppt_name,company_id):
                                response = self.fullPptCreator(company_name, json_data, ppt_name, company_id)
                            socket = json_data["socket_id"]
                            ppt_path = self.path + mod_company_id + "/" + str(ppt_name) + ".pptx"
                            if channel == "ui" and os.path.exists("web" + ppt_path): # emit ppt to the location - tata
                                socketIO = SocketIO('localhost', 9054, transports=['websocket'])
                                socketIO.emit("tata_ppt",dict(path = "http://" + self.config["serverip"] + ":7054" + ppt_path, sId = socket_id))
                                socketIO.disconnect()
                                del socketIO
                            elif channel == "SFB" :
                                print "emitting", response
                                # socketIO = SocketIO('localhost', 9054, transports=['websocket'])
                                if not os.path.exists("web" + ppt_path):
                                    response['response_text'] = random.choice(["Unable to generate powerpoint because no data found for the company","Sorry. I won't be able to generate report as I am unable to find data for this company."])
                                data_to_decider = json_data["query_details"]
                                data_to_decider["company_id"] = json_data['company_data'][0]["id"]
                                #data_to_decider["send_to_ui"] = True
                                data_to_decider["response_text"] = response["response_text"]
                                print "\n====> Submitting background job to decider.."
                                self.gm_client.submit_job(str(self.tatabot_worker_name_config["decider"]), json.dumps(data_to_decider), background = True)
                                # socketIO.emit("ppt_created",json.dumps(response))
                                # socketIO.disconnect()
                                # del socketIO
                            print "call returned from fullPptCreator..."
                            self.gm_client.submit_job(str(self.worker_names['tata_ppt_redis']), json.dumps({"worker_function" : "deleteRedisData", "company_id" : company_id}))
            time_diff = relativedelta(datetime.datetime.now(), start_time)
            print "time taken : ", time_diff.minutes, ":", time_diff.seconds
        except Exception as e:
            print e, traceback.format_exc()

        return "complete"

    def checkPptInFolder(self, comp_data, ppt_name):
        found_ppt = False
        try:
            company_id = comp_data[0]["id"]
            mod_company_id = self.cleanCompanyId(company_id)
            ppt_path = "web/docs/All/" + mod_company_id
            if os.path.exists(ppt_path) :
                if ppt_name + ".pptx" in os.listdir(ppt_path+"/"):
                    found_ppt = True
                    if not os.path.exists(ppt_path + "/" + str(ppt_name) + ".pdf"):
                        self.savePDF(ppt_path + "/" + str(ppt_name) + ".pptx")
        except Exception:
            print "ERROR in checkPptInFolder : ",traceback.format_exc()
        return found_ppt

    def fullPptCreator(self, company_name, json_data, ppt_name, company_id):
        try:
            print "in fullPptCreator, Final ppt generation started"
            func_to_call = str(json_data["tab_label"])
            channel = json_data["channel"]
            socket = json_data["socket_id"]
            existing_labels  = self.gm_client.submit_job(str(self.worker_names["tata_ppt_redis"]), json.dumps({"worker_function" : "getCompanyRedisData", "company_id" : company_id}))
            existing_labels  = json.loads(existing_labels.result)
            existing_labels  = existing_labels["result"]
            label = existing_labels.keys()
            prs = self.getPathWithID(self.all_dir, company_id)
            prs = prs + ppt_name + ".pptx"
            mod_company_id = self.cleanCompanyId(company_id)
            file_path = self.path.lstrip("/") + mod_company_id + "/" + str(ppt_name) + ".pdf"
            download_file_path = re.sub('pdf$','pptx',file_path)
            #download_ppt = '<br><a href="' + download_file_path + '"><img src="images/bot/ppt.png" alt="Download PPT" /></a><br><b><a href="' + download_file_path + '">' + "Download PPT" + '</a></b>'
            comp_ppt_resp = random.choice(["Please get the Report of " + company_name + " here:","Your wait is over. Here is the Report of " + company_name])
            response = dict(
                response_text = "<h3 class='documentHeading'>" + comp_ppt_resp + "</h3><div class='document_msg'><a href='javascript:void(0)' class='iframe_open' data_file=" + file_path + ">" + str(ppt_name) + ".pptx" + "</a><div class='downloadDoc'><a href='" + download_file_path + "'></a></div><div class='clear'></div></div>",
                socket_id = socket,
                channel = channel,
                return_flag = "0",
                data_present_flag = False
            )

            ordered_labels = [ data for data in self.dir_list[ : -1] if data in label]
            if "strategy" in existing_labels and not existing_labels["strategy"]["data"]["data"]:
                existing_labels["strategy"]["data"] = {}

            link = ""
            research_title_flag = False
            for label in ordered_labels:
                tmp_link=""
                slide_append_flag = True
                if existing_labels[label]["data"]:
                    print "call sent for :>>>>>>",label
                    final_ppt_data = {"data":existing_labels[label]["data"],"company_name": existing_labels[label]["company_name"],"data_link" : existing_labels[label]["data_link"]}
                    # import pdb;pdb.set_trace()
                    if 'research' in label.split('_') : 
                        if research_title_flag: final_ppt_data.update({'research_title_flag':False})
                        else : final_ppt_data.update({'research_title_flag':True})
                    tcsppt_obj = GenPPT()
                    try:
                        if not link: slide_append_flag = False
                        tmp_link = self.functionCall[label](final_ppt_data, label, ppt_name, prs, mod_company_id, tcsppt_obj, slide_append_flag)
                        if 'research' in label.split('_') and tmp_link and not research_title_flag: research_title_flag = True
                        if tmp_link : link = tmp_link
                    except Exception:
                        print "ERROR in  >>>>>>>>>>>",label
            if link:
                self.common.deleteSlide(link, 0)
                self.savePDF(self.path + mod_company_id + "/" + str(ppt_name) + ".pptx")
                self.save_in_mongo(str(ppt_name),company_id)
            print "Final ppt :: ", link
            print "-----"*10

        except Exception:
            print "Error in final ppt generation", traceback.format_exc()
            response = dict(
                response_text = "Sorry! Exception occurred in ppt generation.",
                socket_id = socket,
                channel = channel,
                return_flag = "0",
                data_present_flag = False
            )
        return response

    def savePDF(self, ppt_path):
        try:
            if ppt_path.startswith("/doc"):
                ppt_path = "web" + ppt_path
            if os.path.exists(ppt_path):
                subprocess.check_output(shlex.split('/usr/bin/unoconv ' + ppt_path))
                print "ppt converted into pdf and saved successfully"
        except Exception, e:
            print "Error in savePDF:\n", traceback.format_exc()

    def make_all_dir(self, x):
        dir_path = self.dir_path[-1]
        if not os.path.exists(dir_path) : os.makedirs(os.path.join(dir_path,x))

    def find_in_mongo(self, company_id):
        item = ""
        original_item = ""
        try:
            decoded_comp = base64.b64decode(company_id)
            original_item = decoded_comp.split("_")[0]
        except:
            pass
        return original_item

    def cleanCompanyId(self, company_id):
        try:
            company_id = company_id.replace("/","@FORWARD@")
        except Exception:
            print "ERROR in cleanCompanyId", traceback.format_exc()
        return company_id

    def getPathWithID(self, path, company_id):
        try:
            mod_company_id = self.cleanCompanyId(company_id)
            path = str(path).rstrip("/") + "/" + str(mod_company_id)
            if not os.path.exists(path) : os.makedirs(path)
            path = path + "/"
        except Exception,e:
            print "Error in getPathWithID"
        return path

    def save_in_mongo(self,ppt_name,company_id):
        try:
            client = MongoClient()
            if self.config["mongo_security_flag"] :
                client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
            source_collection = client.tata_company_data.ppt_company_list
            source_collection.update({'company_id': company_id},{'$set':{'ppt_name': ppt_name,'timestamp': time.time()}},upsert=True)
            client.close()
        except Exception as e:
            print "ERROR in save ppt details in mongo : \n", traceback.format_exc()
        return ""
    
    def getppt_from_mongo(self,ppt_name,company_id):
        document=[]
        try:
            client = MongoClient()
            if self.config["mongo_security_flag"] :
                client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
            source_collection = client.tata_company_data.ppt_company_list
            document = list(source_collection.find({"company_id" : company_id, "ppt_name" : ppt_name },{"_id" : 0.0}))
            client.close()
        except Exception as e:
            print "ERROR in getting saved ppt details from mongo : \n", traceback.format_exc()
        return document
    
    def personPptExistenceVerifier(self, name, company_id):
        ppt_generation_threshold = 172800 #2 days
        ppt_link = ""
        if self.config["mongo_security_flag"]:
            mongo_obj = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        else:
            mongo_obj = MongoClient()
        coll_obj = mongo_obj["tata_company_data"]["person_ppt"]
        name = re.sub("[^A-Za-z0-9]","_",name.strip().lower())
        return_value = coll_obj.find_one(dict(name=name, company_id=company_id))
        mongo_obj.close()
        current_timestamp = int(time.time())
        if return_value and "link" in return_value and os.path.exists(return_value["link"]) and (current_timestamp - return_value.get("timestamp",0) < ppt_generation_threshold):
            ppt_link = return_value["link"]
            if not os.path.exists(re.sub('pptx?$','pdf',ppt_link)):
                self.savePDF(ppt_link)
        return ppt_link

if __name__ == '__main__':
    run_obj = GenPPT()
    run_obj.gm_worker.work()
