import gearman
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
import os, re
import redis
import json
import base64
from socketIO_client import SocketIO
from pptx import Presentation
import traceback
from pymongo import MongoClient
from ppt.selected_tab_ppt import Selected_Tab_Ppt
from ppt.vendor import Vendor_Ppt
import urllib, datetime
from dateutil.relativedelta import relativedelta
import time
from pyPdf import PdfFileWriter, PdfFileReader
from subprocess import call

class GenPPT(object):

    def __init__(self):
        self.dir_path = "./web/docs"
        self.all_dir = "./web/docs/All/"
        self.path = "/docs/All/"
        self.dir_list=['overview','finance','swot','strategy','ict', "key_people", "recent_development","vendor","client_relation","geographic", 'All']
        self.tab_names = ['overview','finance','swot','strategy','ict', "key_people", "recent_development","vendor","client_relation","geographic"]
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["tata_ppt"]),self.run)
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        # self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=15)
        self.ttl = 88000
        self.functionCall = dict(
            client_relation = CrAndRdPpt().genrate_ppt,
            recent_development = CrAndRdPpt().genrate_ppt,
            swot = Swot_Ppt().main,
            finance = Financial_Ppt().main,
            overview = ComapanyOverview().main,
            geographic = GeographyDesign().main,
            strategy = StrategyPpt().strategyPpt,
            ict = Ict_Ppt().main,
            key_people = KeyPeople().run,
            vendor = Vendor_Ppt().main
        )
        self.prs_default = "./ppt/default.pptx"
        self.max_calls = 10

        self.util_func = dict(
            delete = StrategyPpt().deleteSlide,
            topic = StrategyPpt().topic
        )
    #remove when key ppl is integrated
    def dummyKeyPPL(self, data, func_to_call, ppt_name, prs_default, save_in_other=False):
        pass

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
            print "tab_label : ", json_data.get("tab_label", "key_not_found")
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
                    # gen_ppt = json_data['gen_ppt']
                    socket = json_data["socket_id"]
                    if gen_ppt:
                        self.fullPptCreator(company_name, json_data, ppt_name, company_id)
                    else:
                        data_link = ""
                        type_dct = {"overview" : "company_overview", "finance" : "financial_overview",
                                    "swot" : "swot", "strategy" : "strategy", "ict" : "ict",
                                    "key_people" : "key_people", "recent_development" : "recent_development",
                                    "geographic" : "geographical_presence",
                                    "vendor": "vendor", "client_relation" : "client_relations"}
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
                            # link = self.functionCall[func_to_call](data,func_to_call,ppt_name, self.prs_default, mod_company_id, tcsppt_obj)
                        # check if ppt_name exists in redis
                        # redis_keys = self.redis_obj.keys(pattern = company_id)
                        redis_keys = self.gm_client.submit_job(str(self.worker_names["tata_ppt_redis"]), json.dumps({"worker_function" : "getRedisKeys", "company_id" : company_id}))
                        redis_keys = json.loads(redis_keys.result)
                        redis_keys = redis_keys["result"]
                        
                        if company_id not in redis_keys:
                            # self.redis_obj.setex(company_id, self.ttl, json.dumps({func_to_call:data}))
                            self.gm_client.submit_job(str(self.worker_names["tata_ppt_redis"]), json.dumps({"worker_function" : "setRedisData", "company_id" : company_id, "data_to_save" : {func_to_call:data}}))
                        # if present this will reflect the number of calls to be made
                        # existing_labels  = json.loads(self.redis_obj.get(company_id))
                        existing_labels  = self.gm_client.submit_job(str(self.worker_names["tata_ppt_redis"]), json.dumps({"worker_function" : "getCompanyRedisData", "company_id" : company_id}))
                        existing_labels  = json.loads(existing_labels.result)
                        existing_labels  = existing_labels["result"]
                        # if func_to_call not in existing_labels.keys():
                        existing_labels[func_to_call] = data
                        # self.redis_obj.setex(company_id, self.ttl, json.dumps(existing_labels))
                        self.gm_client.submit_job(str(self.worker_names["tata_ppt_redis"]), json.dumps({"worker_function" : "setRedisData", "company_id" : company_id, "data_to_save" : existing_labels}))                        
                        # existing_labels = json.loads(self.redis_obj.get(company_id))
                        existing_labels  = self.gm_client.submit_job(str(self.worker_names["tata_ppt_redis"]), json.dumps({"worker_function" : "getCompanyRedisData", "company_id" : company_id}))
                        existing_labels  = json.loads(existing_labels.result)
                        existing_labels  = existing_labels["result"]
                            
                        print existing_labels.keys(),len(existing_labels.keys()), list(set(self.tab_names)-set(existing_labels.keys()))
                        if len(existing_labels.keys()) == self.max_calls :
                            
                            generate_ppt = False
                            ppt_exist_flag = False
                            generate_ppt = self.checkFeedbackOrUpdate(existing_labels)
                            if not generate_ppt:
                                ppt_exist_flag = self.checkPptInFolder(company_data, ppt_name)
                            file_path = self.path.lstrip("/") + mod_company_id + "/" + str(ppt_name) + ".pdf"
                            download_file_path = re.sub('pdf$','pptx',file_path)
                            download_ppt = '<br><a href="' + download_file_path + '"><img src="images/bot/ppt.png" alt="Download PPT" /></a><br><b><a href="' + download_file_path + '">' + "Download PPT" + '</a></b>'
                            response = dict(
                                                response_text = "Please get the Report of <b>" + company_name + "</b> here: <a href='javascript:void(0)' class='iframe_open' data_file=" + file_path + ">" + str(ppt_name) + ".pptx" + "</a>" + download_ppt,
                                                socket_id = socket_id,
                                                channel = channel,
                                                return_flag = "0",
                                                data_present_flag = False
                                            )
                            if not ppt_exist_flag or generate_ppt:
                                response = self.fullPptCreator(company_name, json_data, ppt_name, company_id)
                            socket = json_data["socket_id"]
                            ppt_path = self.path + mod_company_id + "/" + str(ppt_name) + ".pptx"
                            if channel == "ui" and os.path.exists("web" + ppt_path): # emit ppt to the location - tata
                                socketIO = SocketIO('localhost', 8054, transports=['websocket'])
                                socketIO.emit("tata_ppt",dict(path = "http://" + self.config["serverip"] + ":7054" + ppt_path, sId = socket_id))
                                socketIO.disconnect()
                                del socketIO
                            elif channel == "SFB" : # emit ppt to the location - tatabot
                                print "emitting", response
                                socketIO = SocketIO('localhost', 8054, transports=['websocket'])
                                if not os.path.exists("web" + ppt_path):
                                    response['response_text'] = "Unable to generate powerpoint because no data found for the company" 
                                socketIO.emit("ppt_created",json.dumps(response))
                                socketIO.disconnect()
                                del socketIO
                            print "call returned from fullPptCreator..."
                            # self.redis_obj.delete(company_id)
                            self.gm_client.submit_job(str(self.worker_names['tata_ppt_redis']), json.dumps({"worker_function" : "deleteRedisData", "company_id" : company_id}))
            time_diff = relativedelta(datetime.datetime.now(), start_time)
            print "time taken : ", time_diff.minutes, ":", time_diff.seconds
        except Exception as e:
            print e, traceback.format_exc()
            # print json.loads(job.data)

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
            # ppt_name= str(json_data["ppt_name"])
            func_to_call = str(json_data["tab_label"])
            channel = json_data["channel"]
            # gen_ppt = json_data["gen_ppt"]
            socket = json_data["socket_id"]
            # existing_labels  = json.loads(self.redis_obj.get(company_id))
            existing_labels  = self.gm_client.submit_job(str(self.worker_names["tata_ppt_redis"]), json.dumps({"worker_function" : "getCompanyRedisData", "company_id" : company_id}))
            existing_labels  = json.loads(existing_labels.result)
            existing_labels  = existing_labels["result"]
            label = existing_labels.keys()
            prs = self.getPathWithID(self.all_dir, company_id)
            prs = prs + ppt_name + ".pptx"
            mod_company_id = self.cleanCompanyId(company_id)
            file_path = self.path.lstrip("/") + mod_company_id + "/" + str(ppt_name) + ".pdf"
            download_file_path = re.sub('pdf$','pptx',file_path)
            download_ppt = '<br><a href="' + download_file_path + '"><img src="images/bot/ppt.png" alt="Download PPT" /></a><br><b><a href="' + download_file_path + '">' + "Download PPT" + '</a></b>'
            response = dict(
                response_text = "Please get the Report of <b>" + company_name + "</b> here: <a href='javascript:void(0)' class='iframe_open' data_file=" + file_path + ">" + str(ppt_name) + ".pptx" + "</a>" + download_ppt,
                socket_id = socket,
                channel = channel,
                return_flag = "0",
                data_present_flag = False
            )

            # removing 'all' from directory list will give ordered labels
            
            ordered_labels = [ data for data in self.dir_list[ : -1] if data in label]
            # creating the first slide with company name
            # print self.all_dir + ppt_name + ".pptx" , "Ordered labels", ordered_labels
            #------patch for startegy-----
            if "strategy" in existing_labels and not existing_labels["strategy"]["data"]["data"]:
                existing_labels["strategy"]["data"] = {}
            if any(map(lambda x: bool(existing_labels[x]["data"]), existing_labels.keys())):
                self.util_func["topic"](self.prs_default, company_name, prs)
            link = ""
            presentation_id = ''
            path='.'+self.all_dir
            presentation_id_list=[]
            file_path = path + mod_company_id + "/"
            for label in ordered_labels:
                print "current label : ",label
                if label == 'key_people': presentation_id =''
                # if label not in ['geographic']: continue
                existing_labels[label].update({'company_id':mod_company_id})
                if existing_labels[label]["data"]:
                    print "call sent for :>>>>>>",label
                    json_data = {"presentation_id":""}
                    json_data.update({"file_name": existing_labels[label]["company_name"]})
                    json_data.update({"tab":label})
                    json_data.update({"ppt_data":existing_labels[label]})
                    json_data.update({"file_path":""})
                    if label in 'finance': json_data.update({"file_path" : file_path + "finance.xlsx"})
                    if label in 'ict': json_data.update({"file_path" : file_path + "ict.xlsx"})
                    if label in 'recent_development': json_data.update({"file_path" : file_path + "recent.xlsx"})
                    if label in 'geographic': json_data.update({"file_path" : file_path+ str(ppt_name) + ".jpeg"})
                    try:
                        if presentation_id : json_data.update({"presentation_id":presentation_id})                       
                        response = self.gm_client.submit_job("google_api_pptx", json.dumps(json_data))
                        result = json.loads(response.result)
                        if not presentation_id :
                            presentation_id = result.get('presentation_id','').encode("utf-8")
                            if presentation_id not in presentation_id_list: presentation_id_list.append(presentation_id)
                    except Exception:
                        print "ERROR in  >>>>>>>>>>>",label
            pdfs=[]
            # presentation_id_list=['111CuF6GJv5NLyv5NRbnhi6SXKp-AaxwTyGEOa_P1E_M', '1mWurtHul9RYZT6bkylIHmR45FsQYVlAGxNCSl2-Pd_w']
            for index,presentation_id in enumerate(presentation_id_list):
                if presentation_id:
                    try:                    
                        print "call sent for :>>>>>> Downloading"                            
                        json_data = {"presentation_id":presentation_id,"tab":"download","file_path": file_path +"Part_"+str(index)+".pdf"}
                        response = self.gm_client.submit_job("google_api_pptx", json.dumps(json_data))
                        if response.result:
                            response = json.loads(response.result)
                            link = response.get('file_path','')
                            if link:
                                pdfs.append('.'+link.lstrip('.'))
                                if index == (len(presentation_id_list)-1) :print ("Downloading Completed......")
                    except Exception:
                        print "ERROR in Downloading"
                        print traceback.format_exc()
            link = ''        
            if pdfs:  
                merged_pdf = PdfFileWriter()
                for index,filename in enumerate(pdfs):
                    inputpdf = PdfFileReader(file(filename, "rb"))
                    total_page = inputpdf.getNumPages()
                    start_index = 1
                    if index == 0: start_index = 0
                    for page in range(start_index,total_page):
                        merged_pdf.addPage(inputpdf.getPage(page))                
                with open(self.all_dir + mod_company_id + "/" + str(ppt_name) + ".pdf", "wb") as outputStream:
                    merged_pdf.write(outputStream)
                link = self.all_dir + mod_company_id + "/" + str(ppt_name)
                call(['cp',link + ".pdf",link + ".pptx"])
                link += ".pptx"
                
            # for label in ordered_labels:
            #     print "current label : ",label
            #     
            #          
            #     if existing_labels[label]["data"]:
            #         print "call sent for :>>>>>>",label
            #         final_ppt_data = {"data":existing_labels[label]["data"],
            #                           "company_name": existing_labels[label]["company_name"],
            #                           "data_link" : existing_labels[label]["data_link"]}
            #         tcsppt_obj = GenPPT()
            #         try:
            #             link = self.functionCall[label]( final_ppt_data, label, ppt_name, prs, mod_company_id, tcsppt_obj, save_in_other = True)
            #         except Exception:
            #             print "ERROR in  >>>>>>>>>>>",label
            # self.savePDF(self.path + mod_company_id + "/" + str(ppt_name) + ".pptx")
            # if link:
            #     self.util_func["delete"](link, 0)
            # # self.redis_obj.delete(company_id)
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
            os.system('unoconv ' + ppt_path)
            print "ppt converted into pdf and saved successfully"
        except Exception, e:
            print "Error in savePDF:\n", traceback.format_exc()

    def make_all_dir(self, x):
        if not os.path.exists(os.path.join(self.dir_path,x)):
            os.makedirs(os.path.join(self.dir_path,x))

    def find_in_mongo(self, company_id):
        item = ""
        original_item = ""
        try:
            decoded_comp = base64.b64decode(company_id)
            original_item = decoded_comp.split("_")[0]
            # client = MongoClient()
            # source_db = client[str(self.config["mongo_data_dump_db"])]
            # source_collection = source_db["ppt_company_list"]
            # records = source_collection.find({"company_id": company_id})
            # for record  in records:
            #     del record["_id"]
            #     item = record["company_name"].replace("_", " ")
            #     original_item = record["original_company_name"]
            #     break
            # client.close()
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
            # company_id = re.escape(str(company_id))
            mod_company_id = self.cleanCompanyId(company_id)
            path = str(path).rstrip("/") + "/" + str(mod_company_id)
            if not os.path.exists(path) : os.makedirs(path)
            path = path + "/"
        except Exception,e:
            print "Error in getPathWithID"
        return path

if __name__ == '__main__':
    run_obj = GenPPT()
    run_obj.gm_worker.work()
