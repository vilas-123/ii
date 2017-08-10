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
import os
import redis
import json
from socketIO_client import SocketIO
from pptx import Presentation
import traceback
from pymongo import MongoClient

class GenPPT(object):
    
    def __init__(self):
        self.dir_path = "./web/docs"
        self.all_dir = "./web/docs/All/"
        self.path = "/docs/All/"
        self.dir_list=['overview','finance','swot','strategy','ict', "key_people", "recent_development","client_relation","geographic", 'All']
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["tata_ppt"]),self.run)
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=15)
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
            key_people = KeyPeople().run
        )
        self.prs_default = "./ppt/default.pptx"
        self.max_calls = 9
        
        self.util_func = dict(
            delete = StrategyPpt().deleteSlide,
            topic = StrategyPpt().topic
        )
    #remove when key ppl is integrated
    def dummyKeyPPL(self, data, func_to_call, ppt_name, prs_default, save_in_other=False):
        pass
    
    def run(self, gearman_job, job):
        
        try :
            map(lambda x : self.make_all_dir(x), self.dir_list)
            out = None
            json_data  = json.loads(job.data)
            ppt_data = json_data["data"]
            ppt_name= str(json_data["ppt_name"])
            
            func_to_call = str(json_data["tab_label"])
            
            channel = json_data["channel"]
            gen_ppt = False
            company_name, original_company_name = self.find_in_mongo(ppt_name)
            print "call for ", func_to_call, original_company_name
            # gen_ppt = json_data['gen_ppt']
            socket = json_data["socket_id"]
            if gen_ppt:
                self.ppt_vendor(json_data)
            else:
                data_link = ""
                type_dct = {"overview" : "company_overview", "finance" : "financial_overview",
                            "swot" : "swot", "strategy" : "strategy", "ict" : "ict",
                            "key_people" : "key_people", "recent_development" : "recent_development",
                            "geographic" : "geographical_presence", "client_relation" : "client_relations"}
                if company_name:
                    data_link = "http://"+str(self.config["serverip"])+":"+str(self.config["serverport"])+"/?company="+ company_name+"&section="+type_dct[func_to_call]
                data = {
                    "company_name":company_name,
                    "data" : ppt_data,
                    "data_link" : data_link
                }
                
                if ppt_data:
                    link = self.functionCall[func_to_call](data,func_to_call,ppt_name,self.prs_default)
                # check if ppt_name exists in redis 
                redis_keys = self.redis_obj.keys(pattern = ppt_name)
                if ppt_name not in redis_keys:
                    self.redis_obj.setex(ppt_name, self.ttl, json.dumps({func_to_call:data}))
                # if present this will reflect the number of calls to be made
                existing_labels  = json.loads(self.redis_obj.get(ppt_name))
                if func_to_call not in existing_labels.keys():
                    existing_labels[func_to_call] = data
                    self.redis_obj.setex(ppt_name, self.ttl, json.dumps(existing_labels))
                    existing_labels = json.loads(self.redis_obj.get(ppt_name))
                if len(existing_labels.keys()) == self.max_calls :
                    print "Final ppt generation started"
                    self.ppt_vendor(company_name, json_data)
        except Exception as e:
            print e, traceback.format_exc()
            # print json.loads(job.data)
        
        return "complete"
        
    def ppt_vendor(self, company_name, json_data):
        try:
            ppt_name= str(json_data["ppt_name"])
            func_to_call = str(json_data["tab_label"])
            channel = json_data["channel"]
            # gen_ppt = json_data["gen_ppt"]
            socket = json_data["socket_id"]
            existing_labels  = json.loads(self.redis_obj.get(ppt_name))
            label = existing_labels.keys()
            prs = self.all_dir + ppt_name + ".pptx"
            
            response = dict(
                response_text = "Please get the Report here : http://" + str(self.config["serverip"]) + ":" + str(self.config["serverport"])  + self.path + str(ppt_name) + ".pptx",
                socket_id = socket,
                channel = channel,
                return_flag = "0",
                data_present_flag = False
            )
            
            # removing 'all' from directory list will give ordered labels
            ordered_labels = [ data for data in self.dir_list[ : -1] if data in label]
            # creating the first slide with company name
            # print self.all_dir + ppt_name + ".pptx" , "Ordered labels", ordered_labels
            self.util_func["topic"](self.prs_default, company_name, self.all_dir + ppt_name + ".pptx")
            
            for label in ordered_labels:
                if existing_labels[label]["data"]:
                    final_ppt_data = {"data":existing_labels[label]["data"],
                                      "company_name": existing_labels[label]["company_name"],
                                      "data_link" : existing_labels[label]["data_link"]}
                    link = self.functionCall[label]( final_ppt_data, label, ppt_name, prs, save_in_other = True)
            
            self.util_func["delete"](link, 0)
            print "Final ppt :: ", link
            
        except Exception:
            print "Error in final ppt generation", traceback.format_exc()
            response = dict(
                response_text = "Sorry! Exception occurred in ppt generation.",
                socket_id = socket,
                channel = channel,
                return_flag = "0",
                data_present_flag = False
            )
        
        if channel == "ui": # emit ppt to the location - tata   
                    socketIO = SocketIO('localhost', 8054, transports=['websocket'])
                    socketIO.emit("tata_ppt",dict(path = self.path + str(ppt_name) + ".pptx", sId = socket))
                    socketIO.disconnect()
                    del socketIO
        else:# emit ppt to the location - tatabot
            print "emitting", response
            socketIO = SocketIO('localhost', 8077, transports=['websocket'])
            socketIO.emit("ppt_created",json.dumps(response))
            socketIO.disconnect()
            del socketIO
            
    def make_all_dir(self, x):
        if not os.path.exists(os.path.join(self.dir_path,x)):
            os.makedirs(os.path.join(self.dir_path,x))
    
    def find_in_mongo(self, ppt_name):
        item = ""
        original_item = ""
        try:
            client = MongoClient()
            source_db = client[str(self.config["mongo_data_dump_db"])]
            source_collection = source_db["ppt_company_list"]
            # {"ppt_name" : "23423423", "company_name" : "xyz"}

            records = source_collection.find({"ppt_name": str(ppt_name)})
            for record  in records:
                del record["_id"]
                item = record["company_name"].replace("_", " ")
                original_item = record["original_company_name"]
                break
            client.close()
        except:
            pass
        
        return item, original_item
        

if __name__ == '__main__':
    run_obj = GenPPT()
    run_obj.gm_worker.work()