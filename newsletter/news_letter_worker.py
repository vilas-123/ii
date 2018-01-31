###########################################
import json
import redis
import random
import gearman
import traceback
from copy import deepcopy
from pymongo import MongoClient
###########################################

class Helper(object):
    def __init__(self):
        super(Helper, self).__init__()
        with open("./web/config.json") as filename: self.config = json.load(filename)
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=13)
        self.bup_redis_obj = redis.StrictRedis(host='localhost', port=6379, db=15)
        self.client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task("newsletter_gather", self.nLInterface)
        self.source_db = self.client[str(self.config["mongo_data_dump_db"])]
 
    def reloadStatus(self):
        redis_data = {}
        try:
            redis_key = "status"
            if self.bup_redis_obj.exists(redis_key):
                redis_data = json.loads(self.bup_redis_obj.get(redis_key))
        except Exception as e:
            print "EXCEPTION IN REDISTRUSTEE: ", e
        if not redis_data: pass #load default
        return redis_data
    
    def saveStatus(self,status):
        try:
            redis_key = "status"
            self.bup_redis_obj.setex(redis_key, self.ttl, json.dumps(status))
        except Exception as e:
            print "EXCEPTION IN REDISACCMTOR : ",e
    
    def redisKeys(self):
        redis_keys = self.redis_obj.keys()
        return redis_keys
    
    def redisTrustee(self,redis_key):
        redis_data = {}
        try:
            if redis_key and self.redis_obj.exists(redis_key):
                redis_data = json.loads(self.redis_obj.get(redis_key))
        except Exception as e:
            print "EXCEPTION IN REDISTRUSTEE: ", e
        return redis_data
    
    def mongoTrustee(self,company_id):
        records = {}
        try:
            source_collection = self.source_db["tata_companies_newsletter"]
            records = source_collection.find_one({"company_id": company_id})
            if records and "company_data" in records:
                records =  records["company_data"]
            else: records = {}
        except:
            print "Exception in mongoTrustee: ", traceback.format_exc()
        return records
    
    def mongoAccmltr(self,company_id,comp_news):
        try:
            source_collection = self.source_db["tata_companies_newsletter"]
            comp_data = {"company_id" : company_id,"company_data":comp_news}
            source_collection.update({"company_id" : company_id}, comp_data, upsert = True)
        except Exception as e:
            print "Error in mongoAccmltr :", traceback.format_exc()
    
    def mongoSubsNews(self,dataToMongo):
        subs_email = dataToMongo["subs_email"]
        try:
            source_collection = self.source_db["tata_subscribers_newsletter"]
            source_collection.update({"subs_email" : subs_email}, dataToMongo, upsert = True)
            print "News updated for :",subs_email
        except Exception as e:
            print "Error in mongoAccmltr :", traceback.format_exc()
        
        
    
    def grpSubs(self,comp_subs):
        subs_comp = {}
        for c_id,s_ids in comp_subs.items():
            for s_id in s_ids:
                if s_id not in subs_comp: subs_comp[s_id] = []
                if c_id not in subs_comp[s_id] : subs_comp[s_id].append(c_id)
        return subs_comp
        
    def subsComp(self):
        redis_keys = self.redisKeys()
        redis_data = dict(map(lambda c_id: (c_id,self.redisTrustee(c_id)),redis_keys))
        comp_subs = dict(map(lambda (c_id,c_data):(c_id,c_data["subscribers"]) if c_data else (c_id,[]),redis_data.items()))
        subs_comp = self.grpSubs(comp_subs)
        tsubs_time = filter(None,map(lambda (c_id,c_data): c_data["subscribers_time"] if "subscribers_time" in c_data else {}, redis_data.items()))
        subs_time = reduce(lambda y,x : dict(y.items()+x.items()),tsubs_time) if tsubs_time else {}
        status = {"comp_calls":len(redis_keys),"comp_names":redis_keys}
        # self.saveStatus(status)
        return redis_keys,comp_subs,subs_comp,subs_time,status
    
    def comprNews(self,str_news,ret_news):
        if str_news and ret_news:
            ret_news = filter(lambda n: n not in str_news,ret_news)
        if ret_news:
            ret_news = random.sample(ret_news,4) if len(ret_news)>4 else ret_news
            str_news.extend(ret_news)
        return str_news,ret_news
    
    def newsConsolidator(self,e_comp,subs_email,subs_news):
        news = {"subs_email":subs_email,"comp_news":[]}
        indexs = map(lambda c_id: subs_news["company_ids"].index(c_id) ,e_comp)
        ns_comp = dict(filter(None,map(lambda ind: (subs_news["company_ids"][ind],subs_news["news"][ind]) if len(subs_news["news"])>ind else (),indexs)))
        comp_names = dict(map(lambda ind: (subs_news["company_ids"][ind],subs_news["company_names"][ind]),indexs))
        for comp_id,comp_news in ns_comp.items():
            temp_news = {}
            str_news = self.mongoTrustee(comp_id)
            for head,values in comp_news.items():
                h_o_news = str_news[head] if head in str_news else []
                h_o_news,values = self.comprNews(h_o_news,values)
                if h_o_news : str_news[head] = h_o_news
                if values:
                    if head not in temp_news: temp_news[head] = []
                    temp_news[head].extend(values)
            news["comp_news"].append({"company_id":comp_id,"news":temp_news,"company_name":comp_names[comp_id]})
            self.mongoAccmltr(comp_id,str_news)
            
        indexs = sorted(indexs,reverse = True)
        for ind in indexs:
            if len(subs_news["company_ids"]) > ind: subs_news["company_ids"].pop(ind)
            if len(subs_news["news"]) > ind: subs_news["news"].pop(ind)
        return news,subs_news
    
    
    
class NLNotifier(Helper):
    def __init__(self):
        super(NLNotifier, self).__init__()
        self.subs_news = {}
        self.companies,self.comp_subs,self.subs_comp,self.subs_time,self.status = self.subsComp()
        print "Waiting........."
        
    def subscribersNews(self,comp_news):
        comp_id = comp_news["company_data"][0]["id"]
        news =  comp_news["recent_development"]
        subscribers = comp_news["subscribers"]
        comp_name = comp_news["company_data"][0]["company_name"]
        print "-----CALL RECEIVED FOR -------",comp_name
        print "-----ALL SUBSCRIBERS----------",subscribers
        print "-----NEWS---------------------",json.dumps(news,indent = 4)
        notified = False
        for subs_email in subscribers:
            dataToMongo = {}
            subs_time = self.subs_time[subs_email]
            if subs_email not in self.subs_news:self.subs_news[subs_email] = {"news":[],"company_ids":[],"company_names":[]}
            if comp_id not in self.subs_news[subs_email]["company_ids"]:
                self.subs_news[subs_email]["news"].append(news)
                self.subs_news[subs_email]["company_ids"].append(comp_id)
                self.subs_news[subs_email]["company_names"].append(comp_name)
            elif comp_id in self.subs_news[subs_email]["company_ids"]:
                index = self.subs_news[subs_email]["company_ids"].index(comp_id)
                if len(self.subs_news[subs_email]["news"]) > index:
                    self.subs_news[subs_email]["news"][index] = news
                else:self.subs_news[subs_email]["news"].append(news)
            e_comp,e_status = self.getheredAll(subs_email,self.subs_news[subs_email]["company_ids"])
            if e_status and e_comp:
                dataToMongo, self.subs_news[subs_email] = self.newsConsolidator(e_comp,subs_email,deepcopy(self.subs_news[subs_email]))    
            # if "comp_news" in dataToMongo and dataToMongo["comp_news"]:
                dataToMongo.update({"time":subs_time,"notified":"no"})
                self.mongoSubsNews(dataToMongo)
        return notified
        
            
    def getheredAll(self,subs_id ,company_ids):
        e_comp,e_status = [],False
        if subs_id in self.subs_comp and len(self.subs_comp[subs_id]) <= len(company_ids):
            e_comp =  company_ids
            e_status = True
        return e_comp,e_status                                    
            
    def nLInterface(self,g_job,g_data):
        print "Got Call........."
        if not self.status["comp_calls"]:
            self.companies,self.comp_subs,self.subs_comp,self.subs_time,self.status = self.subsComp()
        if self.status["comp_calls"]:
            self.status["comp_calls"] -= 1
            # self.saveStatus(self.status)
        comp_news = json.loads(g_data.data)
        notified = self.subscribersNews(comp_news)
        return json.dumps({})
        
        
        


    
    
if __name__ == '__main__':

    NLNotifier().gm_worker.work()    
        
    