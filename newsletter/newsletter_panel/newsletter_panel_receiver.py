import json
import time
import redis
import pickle
import datetime

import gearman
from socketIO_client import SocketIO

from common.mongo_get_store import MongoGetStore

socketIO = SocketIO('localhost', 9054, transports=['websocket'])

class Helper(object):
        
    def __init__(self):
        super(Helper, self).__init__()
        self.req_obj_discover = pickle.dumps("")
        self.req_obj_iv = pickle.dumps("")
        self.req_obj_kable = pickle.dumps("")
        self.req_obj_agent3 = pickle.dumps("")
        
        with open("./web/config.json") as filename: self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names: self.worker_names = json.load(worker_names)
        
        self.mongo_obj = MongoGetStore()
        self.redis_obj_comp_list = redis.StrictRedis(host='localhost', port=6379, db=9)
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["analyst_newsletter"]), self.nLInterface)
        
        
    def checkLoginObj(self):
        login_obj = {}
        if "LOGIN_REQ_OBJECTS" in self.redis_obj_comp_list.keys():
            login_obj = json.loads(self.redis_obj_comp_list.get("LOGIN_REQ_OBJECTS"))
            self.req_obj_discover = pickle.loads(self.getPickleDumpsVal(login_obj.get("discover","")))
            self.req_obj_iv = pickle.loads(self.getPickleDumpsVal(login_obj.get("iv","")))
            self.req_obj_kable = pickle.loads(self.getPickleDumpsVal(login_obj.get("kable","")))
            self.req_obj_agent3 = pickle.loads(self.getPickleDumpsVal(login_obj.get("agent3","")))
        self.gm_client.submit_job(str(self.config["login_request"]), json.dumps({}), background= True)
        
    def getPickleDumpsVal(self, value):
        if not value:
            value = pickle.dumps("")
        return value
    
    
    def responseFetchNewsletter(self,instant,mongo_data):
        response = {
            "socket_id" : instant["socket_id"],
            "newsletter_id":instant["newsletter_id"],
            "news_data": [],
            "count" : 0
        }
        if "category" in instant and instant["category"]:
            response["news_data"] = mongo_data["company_news"]
            response["count"] = len(mongo_data["company_news"])
            if response["news_data"]:
                offset = instant.get('offset',0)
                limit = instant.get('limit',10)
                response['news_data'] = response['news_data'][offset:offset+limit]
        else:
            response["category_list"] = []
            map(lambda x : response["category_list"].append(x["category"]) if x["category"] not in response["category_list"] else [], mongo_data["company_news"])
            response["news_data"] = filter(lambda x: x["category"] == response["category_list"][0],mongo_data["company_news"]) if response["category_list"] else []
            response["count"] = len(response["news_data"])
            
        
            
        socketIO.emit('send_newslist', response)    
        #####send response to node
        

class NewsletterPanel(Helper):
    
    def __init__(self):
        
        super(NewsletterPanel,self).__init__()
        
        self.task_mapper = {
            "create_newsletter" : self.createNewsletter,
            "fetch_news" : self.fetchNewsletterByCategory,
            "preview_newsletter" : self.createPreview,
            "add_edit_news" : self.editNewsletter,
            "selected_news" : self.editNewsletter,
            "removed_news"  : self.editNewsletter,
            "send_news" : self.sendNewsletter
        }


    def createNewsletter(self,instant):
        print "in createNewsletter "
        self.checkLoginObj()
        company_details = self.mongo_obj.getcompanyDict(instant["company_ids"])
        newsletter_for = company_details.keys()
        print "Analyst has been requesting :\n", json.dumps(newsletter_for,indent = 4)
        num_comps = len(newsletter_for)
        i = 0.01
        for comp_id,comp_dict in company_details.items():
            i += 0.01
            timestamp = time.time() + i
            data_to_send = {
                "threads" : num_comps,"company_data" : [comp_dict],"socket_id" : instant["socket_id"],
                "req_obj_kable" : pickle.dumps(self.req_obj_kable),"req_obj_iv" : pickle.dumps(self.req_obj_iv),
                "req_obj_discover" : pickle.dumps(self.req_obj_discover),"req_obj_agent3" : pickle.dumps(self.req_obj_agent3),
                "channel":"analyst_newsletter", "classifier":"", "timestamp" : timestamp,
                "query" : "","feedback_flag" : False,"ppt_flag": True,
                "recipient_id" : instant["recipient_id"],
                "newsletter_id" :instant["newsletter_id"],
                "accumulate_id" : str(instant["socket_id"]) +  str(instant["newsletter_id"])
            }
            print "\nRequest sent for : ",comp_dict["company_name"]
            self.gm_client.submit_job(str(self.worker_names["recent_development"]), json.dumps(data_to_send), background = True)
        return ""

    
    def createPreview(self,instant):
        try:
            set_by = {
            "newsletter_id" : instant["newsletter_id"],
            "news_ids" : instant["news_ids"],
            "company_news" : [],
            "operation" : "selected_news"
            }
        
            self.mongo_obj.newsletterPanelActions(set_by)
        except Exception as e:
            print "Selected_news", e
        
        search_by = {
            "newsletter_id":instant["newsletter_id"],
            "operation" : instant["operation"]
        }
        instant.update(self.mongo_obj.getNewsletterPanel(search_by))

        self.gm_client.submit_job(str(self.worker_names["analyst_newsletter_html"]), json.dumps(instant), background = True)
     
     
    def fetchNewsletterByCategory(self, instant):
        search_by = {
            "newsletter_id":instant["newsletter_id"],
        }
        if "category" in instant and instant["category"]:
            search_by["category"] = instant["category"]
        raw = self.mongo_obj.getNewsletterPanel(search_by)
        self.responseFetchNewsletter(instant,raw)
        
    
    def editNewsletter(self,instant):
        if instant["operation"] in ["add_edit_news"] and instant.get("company_news",[]) and not instant.get("news_ids",[]):
            count = 0
            for index,c_news in enumerate(instant["company_news"]):
                if not ("news_id" in c_news and c_news["news_id"]):
                    count += 1
                    gen_id = "analyst_"+str(time.time()).replace(".","_")+"_"+str(count)
                    instant.setdefault("news_ids",[]).append(gen_id)
                    c_news["news_id"] = gen_id
                else: instant.setdefault("news_ids",[]).append(c_news["news_id"])
                c_news["date"] = datetime.datetime.today().strftime("%d/%m/%Y")
                instant["company_news"][index] = c_news
        
        set_by = {
            "newsletter_id" : instant["newsletter_id"],
            "news_ids" : instant["news_ids"],
            "company_news" : instant.get("company_news",[]),
            "operation" : instant["operation"]
        }
        
        self.mongo_obj.newsletterPanelActions(set_by)
        
    def sendNewsletter(self,instant):
        set_by = {
            "newsletter_id" : instant["newsletter_id"],
            "utc_time" : instant["time"],
            "notified" : "no"
        }
        self.mongo_obj.sendNewsletter(set_by)
    
    def nLInterface(self,g_j,g_d):
        print "call received ....."
        instant = json.loads(g_d.data)
        instant["channel"] = "analyst_newsletter"
        self.task_mapper[instant["operation"]](instant)
        print instant["operation"], "operation is done."
        return ""
        
if __name__ == '__main__':
    NewsletterPanel().gm_worker.work()
    

        
