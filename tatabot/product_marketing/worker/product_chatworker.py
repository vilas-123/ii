############# ##################################################################### 
import json
import time
import gearman
import traceback
from nltk import ngrams
from copy import deepcopy
from tatabot.product_marketing.db.redis_handler import DBase
############# ##################################################################### 
    
    
    
############ PRODUCT HELPER CLASS #####################################################################            
class Helper(object):

##################################################################### 
    def __init__(self):
        try:
            super(Helper,self).__init__()
            self.redis_ref = DBase()
            self.sources = 3
            self.source_names = ["product_playbook","product_customer","product_sharepoint"]
            with open("./web/config.json") as filename: self.config = json.load(filename)
            with open("./common/worker_name.config") as worker_names: self.worker_names = json.load(worker_names)
            with open("tatabot/product_marketing/db/diary_structure.json") as diary_json: self.diary = json.load(diary_json)
            self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
            self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
            self.gm_worker.register_task(str(self.worker_names["product_chatworker"]), self.interface)
            print "HELPER LOADED"
        except Exception:
            print "EXCEPTION : ",traceback.format_exc()

##################################################################### 
    def grams(self,query):
        q_grams = {}
        words_num = len(query.split())
        g_limit = words_num + 1 
        q_grams = dict(map(lambda grams: (grams,map(lambda ngram : " ".join(ngram),ngrams(query.split(), grams))),range(1,g_limit,1)))
        return q_grams

##################################################################### 
    def messenger(self,instant,replica,diary):
        # import pdb; pdb.set_trace()
        accumulate_id = "{0}*_*{1}".format(instant["session_id"], instant["timestamp"])
        to_crawlers = deepcopy(instant)
        to_crawlers.update({
            "diary" : diary,
            "replica" : replica,
            "accumulate_id" :accumulate_id,
            "threads" : len(diary["specific"]) if diary["specific"] else self.sources                       
        })
        try:
            map(lambda k: self.gm_client.submit_job(str(self.worker_names[k]), json.dumps(to_crawlers), background = True),diary["specific"] if diary["specific"] else self.source_names)
            print "REQUEST SENT TO" , diary["specific"] if diary["specific"] else "ALL CRWALERS"
        except Exception:
            print "EXCEPTION IN MESSENGER"

############ PRODUCT CHAT WORKER CLASS #####################################################################             
class ProductChatWorker(Helper):

#####################################################################     
    def __init__(self):
        try:
            super(ProductChatWorker, self).__init__()
        except Exception:
            print "EXCEPTION : ",traceback.format_exc()
        print "Waiting for requests on {} ........".format(str(self.worker_names["product_chatworker"]))

    def initialize(self,instant,replica,diary):
        instant["session_id"] = instant["uId"]
        diary["product_name"] =  instant["product_name"]
        diary["customer_name"] = instant["customer_name"]
        instant["channel"] = "product"
        instant["query"] = instant["query"].lower()
        replica.update(self.redis_ref.reloadStatus(instant["session_id"]))
        print "Initialized Diary : ", json.dumps(diary,indent =4 )

    def receptionist(self,instant,replica,diary):
        operate, resp_struct = True, {}.fromkeys(["chat_panel","panel","prefix"],"")
        #on unsure state
        if replica["exit_product_flow"] and instant["query"].lower() in ["yes"]:
            operate, instant.setdefault("product_response",[{"source_name":"product_chatworker","response":resp_struct}])[0]["response"]["chat_panel"] = False,""
        # customer reference
        if instant["selection_type"] == "show_product_customer":
            operate, instant.setdefault("product_response",[{"source_name":"product_chatworker","response":resp_struct}])[0]["response"] = False, replica["show_product_customer"]
        if not operate : diary["specific"].append("product_responder")
        return operate

#####################################################################     
    def assist(self,instant,replica,diary):
        try:
            diary["ngrams"] = self.grams(instant["query"])
            #playbook 
            if instant["selection_type"] == "product_playbook_productive":
                replica["playbook_productive"].append(instant["query"])
                diary["specific"].append("product_playbook")
            if instant["selection_type"] == "product_name":
                diary["product_name"] = instant["query"]
                diary["specific"].append("product_playbook")
            #customer_reference
            if instant["selection_type"] == "product_industry":
                diary["industry_name"] = instant["query"]
                diary["specific"].append("product_customer")        #customer_reference
            if instant["selection_type"] == "product_customer":
                diary["customer_name"] = instant["query"]
                diary["specific"].append("product_customer")
            #sharepoint
            if instant["product_name"] and instant["product_name"] != replica["product_name"] and "product_playbook" in diary["specific"]:
                diary["specific"].append("product_sharepoint")
        except Exception:
            print "EXCEPTION IN ASSIST :",traceback.format_exc()
        
#####################################################################         
    def interface(self,g_j,g_d):
        instant, diary, replica = json.loads(g_d.data), deepcopy(self.diary), {}
        self.initialize(instant,replica,diary)
        operate = self.receptionist(instant,replica,diary) #handling chatworker direct call need to responder
        if operate :
            self.assist(instant,replica,diary)
        self.messenger(instant,replica,diary)
        return ""
#####################################################################         
        
if __name__ == '__main__':
    # ProductChatWorker().interface()
    ProductChatWorker().gm_worker.work()

    # instant = {
        #     "product_name" : "cisco spark",
        #     "customer_name" : "chello dmc",
        #     "session_id" : "ADDC",
        #     "timestamp" : str(time.time()),
        #     "query" : "tell me about cisco spark"
        # }
    
 #***************************************************************************************************************#
   
    