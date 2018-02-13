#################################################
import json
import time
import redis
import pickle
import random
import gearman
import calendar
from copy import deepcopy
from datetime import datetime
from pymongo import MongoClient
################################################

####################################*********** Redis***************###########################################
class Helper(object):
    def __init__(self):
        super(Helper, self).__init__()
        self.ttl = 86400
        self.readJson()
        self.req_obj_discover = pickle.dumps("")
        self.req_obj_iv = pickle.dumps("")
        self.req_obj_kable = pickle.dumps("")
        self.req_obj_agent3 = pickle.dumps("")
        self.randon_socket = ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h', 'i', 'j', 'k', 'l', 'm', 'n', 'o', 'p', 'q', 'r', 's', 't', 'u', 'v', 'w', 'x', 'y', 'z','A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J', 'K', 'L', 'M', 'N', 'O', 'P', 'Q', 'R', 'S', 'T', 'U', 'V', 'W', 'X', 'Y', 'Z']
        self.randon_number = ["1","2","3","4","5","6","7","8","9","0"]
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=13)
        self.redis_obj_comp_list = redis.StrictRedis(host='localhost', port=6379, db=9)
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.checkLoginObj()
    
    def readJson(self):
        with open("./web/config.json") as filename: self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names: self.worker_names = json.load(worker_names)
    
    def redisAccmtor(self,comp_subs):
        self.redis_obj.flushall()                    #Important
        for comp_id,comp_data in comp_subs.items():
            try:
                redis_key = comp_id
                if redis_key :self.redis_obj.setex(redis_key, self.ttl, json.dumps(comp_data))
            except Exception as e:
                print "EXCEPTION IN REDISACCMTOR : ",e

    def redisTrustee(self,redis_key):
        redis_data = {}
        try:
            if redis_key and self.redis_obj.exists(redis_key):
                redis_data = json.loads(self.redis_obj.get(redis_key))
        except Exception as e:
            print "EXCEPTION IN REDISTRUSTEE: ", e
        return redis_data
    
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


####################################*********** Redis ***************###########################################

####################################*********** Notifier ***************###########################################
class NLNotifier(Helper):
    def __init__(self):
        super(NLNotifier, self).__init__()
        self.mongo_obj = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        self.source_db = self.mongo_obj[str(self.config["mongo_data_dump_db"])]
        
    def companyDict(self,company_ids):
        raw_rslts = list(self.source_db["tata_company_search"].aggregate([{ '$unwind': "$company_data_list" },{'$match':{'company_data_list.id':{'$in': company_ids}}}]))
        grp_rslts = {}
        for raw_dict in raw_rslts:
            if "company_data_list" in raw_dict and "id" in raw_dict["company_data_list"]:
                if raw_dict["company_data_list"]["id"] not in grp_rslts: grp_rslts[raw_dict["company_data_list"]["id"]] =[]
                raw_dict["company_data_list"]["sorted"] = raw_dict["sorted"] if "sorted" in raw_dict else False
                if "_id" in raw_dict["company_data_list"]: del raw_dict["company_data_list"]["_id"]
                grp_rslts[raw_dict["company_data_list"]["id"]].append(raw_dict["company_data_list"])  #company_data_list is dictonary
        grp_rslts = dict(map(lambda (k,v):(k,self.selector(v)),grp_rslts.items()))
        return grp_rslts
    
    def selector(self,v):
        rslts = {}
        s_rslts = sorted(v,key=lambda sv:"sorted" in sv and isinstance(sv["sorted"],bool),reverse = True)
        if s_rslts: rslts = s_rslts[0]
        return rslts
    
    def subscribers(self):
        subscribers = []
        try:
            day_str =  calendar.day_name[datetime.utcnow().weekday()].lower()
            b_time,p_time = datetime.utcnow().strftime("%H:%M"),str(int(datetime.utcnow().strftime("%H"))+3)+str(datetime.utcnow().strftime(":%M"))
            print b_time, "---------", p_time,day_str
            tmp_subs = list(self.source_db["tata_user_details"].aggregate([{'$match':{'$and':[{'newsletter_data.utc_day':{'$in': [day_str,""]}},{ 'newsletter_data.utc_time': { '$gt':b_time,"$lte":p_time }}]}}]))
            subscribers = filter(None,map(lambda subs: dict([("email_id",subs["emailId"])] + subs["newsletter_data"].items()) if "newsletter_data" in subs and "emailId" in subs else {} ,tmp_subs))
        except Exception as e:
            print "EXCEPTION IN SUBSCRIBERS : ",e
        return subscribers
    
    def recentMerchant(self,comp_subs,subs_comp):
        self.checkLoginObj()
        print "Subscribers have been notifying :\n", json.dumps(subs_comp.keys(),indent = 4)

        for comp_id,comp_dict in comp_subs.items():
            timestamp = time.time()
            socket_id = "".join(random.sample(self.randon_socket,10))+ "".join(random.sample(self.randon_number,7)) + "".join(random.sample(sum([self.randon_number,self.randon_socket],[]) ,4)) 
            data_to_send = {
                            "subscribers" : comp_dict["subscribers"],
                            "company_data" : [comp_dict["company_data"]],
                            "req_obj_kable" : pickle.dumps(self.req_obj_kable),
                            "req_obj_iv" : pickle.dumps(self.req_obj_iv),
                            "req_obj_discover" : pickle.dumps(self.req_obj_discover),
                            "req_obj_agent3" : pickle.dumps(self.req_obj_agent3),
                            "channel":"newsletter", "classifier":"", "timestamp" : timestamp,
                            "query" : "",
                            "socket_id":socket_id,
                            "ppt_flag": True
                        }
            print "Request sent for :\n",json.dumps(comp_dict["company_data"],indent = 2)
            self.gm_client.submit_job(str(self.worker_names["recent_development"]), json.dumps(data_to_send), background = True)
    
    def tie_up(self,comp_id,comp_dict,subscribers):
        subs = filter(None,map(lambda subscriber: subscriber["email_id"] if "subscribed_company_ids" in subscriber and comp_id in subscriber["subscribed_company_ids"] else "",subscribers))
        subs_time = dict(filter(None,map(lambda subscriber: (subscriber["email_id"],subscriber["utc_time"]) if "utc_time" in subscriber else (),subscribers)))
        response = {
            "subscribers": subs,
            "company_data": comp_dict,
            "subscribers_time":subs_time
        }
        return response
    
    def nl_notifier(self):
        subscribers = self.subscribers()
        company_ids = (list(set(sum(map(lambda subscriber: subscriber["subscribed_company_ids"] if "subscribed_company_ids" in subscriber else [],subscribers),[]))))
        company_disp = self.companyDict(company_ids)
        subs_comp = dict(map(lambda subscriber: (subscriber["email_id"],subscriber["subscribed_company_ids"]),subscribers))
        comp_subs = dict(map(lambda (k,v): (k,self.tie_up(k,v,subscribers)),company_disp.items()))
        self.redisAccmtor(comp_subs)
        self.recentMerchant(comp_subs,subs_comp)
    

####################################*********** Notifier ***************###########################################

if __name__ == '__main__':
    NLNotifier().nl_notifier()


