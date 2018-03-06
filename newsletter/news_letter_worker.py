###########################################
import re
import json
import time
import redis
import random
import gearman
import traceback
from copy import deepcopy
from pymongo import MongoClient
from tatabot.worker.company_logo_crawler import LogoCrawler
###########################################

class Helper(object):
    def __init__(self):
        super(Helper, self).__init__()
        with open("./web/config.json") as filename: self.config = json.load(filename)
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=13)
        self.bup_redis_obj = redis.StrictRedis(host='localhost', port=6379, db=1)
        self.client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task("newsletter_gather", self.nLInterface)
        self.source_db = self.client[str(self.config["mongo_data_dump_db"])]
        self.logo_crawler = LogoCrawler()
        self.ttl = 800000
 
    def reloadStatus(self):
        redis_data,redis_status = {}, {}
        try:
            redis_key = "tata_newsletter_worker"
            if self.bup_redis_obj.exists(redis_key):
                redis_data_temp = json.loads(self.bup_redis_obj.get(redis_key))
                if redis_data_temp: redis_data = redis_data_temp
        except Exception as e:
            print "EXCEPTION IN REDISTRUSTEE: ", e
        try:
            redis_key = "tata_newsletter_call_status"
            if self.bup_redis_obj.exists(redis_key):
                redis_data_temp = json.loads(self.bup_redis_obj.get(redis_key))
                if redis_data_temp and "comp_calls" in redis_data_temp and redis_data_temp["comp_calls"]: redis_status = redis_data_temp
        except Exception as e:
            print "EXCEPTION IN REDISTRUSTEE: ", e
        return redis_data,redis_status
    
    def saveStatus(self,redis_data,redis_status):
        try:
            redis_key = "tata_newsletter_worker"
            self.bup_redis_obj.setex(redis_key, self.ttl, json.dumps(redis_data))
        except Exception as e:
            print "EXCEPTION IN REDISACCMTOR : ",e
        try:
            redis_key = "tata_newsletter_call_status"
            self.bup_redis_obj.setex(redis_key, self.ttl, json.dumps(redis_status))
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
    
    def mongoTrustee(self,subs_email):
        records = []
        try:
            to_ts = int(time.time())
            from_ts = to_ts - 604800
            source_collection = self.source_db["tata_subscriber_news"]
            records = list(source_collection.aggregate([{'$match':{'$and':[{'subs_email':{'$eq': subs_email}},{ 'time': { '$gte':from_ts,"$lt":to_ts }}]}}]))
        except:
            print "Exception in mongoTrustee: ", traceback.format_exc()
        return records
    
    def mongoAccmltr(self,comp_news):
        try:
            ts = int(time.time())
            source_collection = self.source_db["tata_subscriber_news"]
            comp_news.update({"time":ts})
            inserted_id = source_collection.insert_one(comp_news).inserted_id
            print "DOCUMENT INSERTED IN TATA_SUBSCRIBER_NEWS AT :",str(inserted_id)
        except Exception as e:
            print "Error in mongoAccmltr :", traceback.format_exc()
            
    def mergeNtfgNews(self,dataToMongo,dataFromMongo):
        print "......MERGING REQUIRED......."
        merge = []
        try:
            mNews = dict(filter(None,map(lambda x: (x["company_id"],x) if x else (), dataFromMongo["comp_news"]))) if "comp_news" else {}
            cNews = dict(filter(None,map(lambda x: (x["company_id"],x) if x else (), dataToMongo["comp_news"]))) if "comp_news" else {}
            keys = list(set(sum([mNews.keys(),cNews.keys()],[])))
            joint = map(lambda k: (mNews.get(k,{}),cNews.get(k,{})),keys)
            for CNews,MNews in joint:
                company_id = CNews["company_id"] if "company_id" in CNews else MNews["company_id"] if "company_id" in MNews else ""
                company_name = CNews["company_name"] if "company_name" in CNews else MNews["company_name"] if "company_name" in MNews else ""
                company_domain = CNews["company_domain"] if "company_domain" in CNews else MNews["company_domain"] if "company_domain" in MNews else ""
                cnews = CNews["news"] if "news" in CNews else {}
                mnews = MNews["news"] if "news" in MNews else {}
                i_keys = list(set(sum([cnews.keys(),mnews.keys()],[])))
                temp_news = dict(map(lambda k: (k, list(set(sum([cnews.get(k,[]),mnews.get(k,[])],[])))),i_keys))
                if company_name or company_id or temp_news:
                    merge.append({"company_domain":company_domain,"company_id":company_id,"company_name":company_name,"news":temp_news})
        except Exception:
            print traceback.format_exc()
        if merge:
            dataToMongo["comp_news"] = merge
        return dataToMongo
        
    
    def mongoSubsNews(self,dataToMongo):
        subs_email = dataToMongo["subs_email"]
        source_collection = self.source_db["tata_subscribers_newsletter"]
        records = {}
        try:
            records = list(source_collection.aggregate([{'$match':{'$and':[{'subs_email':{'$eq': subs_email}},{ 'notified': { '$eq':"no" }}]}}]))
            records = records[0] if records else {}
            if "_id" in records : del records["_id"]
        except Exception:
            print traceback.format_exc()
        if records: dataToMongo = self.mergeNtfgNews(dataToMongo,records)    
        try:
            source_collection.update({"subs_email" : subs_email}, dataToMongo, upsert = True)
            print "NEWS UPDATED FOR :",subs_email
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
        accumulated,accumulated_status = self.reloadStatus()
        status = {"comp_calls":len(redis_keys),"comp_names":redis_keys} if not accumulated_status else accumulated_status
        return redis_keys,comp_subs,subs_comp,subs_time,status,accumulated
    
    def comprNews(self,str_news,ret_news):
        if str_news and ret_news:
            ret_news = filter(lambda n: n not in str_news,ret_news)
        if ret_news:
            ret_news = random.sample(ret_news,4) if len(ret_news)>4 else ret_news
            str_news.extend(ret_news)
        return ret_news
    
    def sentNews(self,subs_email):
        sent_news = []
        raw = self.mongoTrustee(subs_email)
        sent_news = sum(map(lambda x: sum(map(lambda y: sum(y["news"].values(),[]) if "news" in y and y["news"] else [],x["comp_news"]),[]) if "comp_news" in x and x["comp_news"] else [],raw),[])
        return sent_news
    
    def newsSelector(self,comp_news,sent_news):
        scomp_news = map(lambda n_d: dict(filter(lambda x: all(x),map(lambda (k,v):(k,self.comprNews(sent_news,v)),n_d.items()))),comp_news)
        return scomp_news
    
    def newsConsolidator(self,subs_email,subs_news):
        news = {"subs_email":subs_email,"comp_news":[]}
        sent_news = self.sentNews(subs_email)
        subs_news["news"] = self.newsSelector(subs_news["news"],sent_news)
        # news["comp_news"] = filter(None,map(lambda x: {"company_id":x[0],"company_name":x[1],"news":x[2]},list(zip(subs_news["company_ids"],subs_news["company_names"],subs_news["news"]))))
        news["comp_news"] = filter(None,map(lambda x: {"company_id":x[0],"company_domain":x[1],"company_name":x[2],"news":x[3]},list(zip(subs_news["company_ids"],subs_news["company_domains"],subs_news["company_names"],subs_news["news"]))))
        self.mongoAccmltr(deepcopy(news))
        return news
    
    
    
class NLNotifier(Helper):
    def __init__(self):
        super(NLNotifier, self).__init__()
        # self.accumulate = {}
        self.companies,self.comp_subs,self.subs_comp,self.subs_time,self.status,self.accumulate = self.subsComp()
        print "Waiting........."
        
    def subscribersNews(self,comp_news):
        comp_id = comp_news["company_data"][0]["id"]
        news =  comp_news["recent_development"]
        subscribers = comp_news["subscribers"]
        comp_name = comp_news["company_data"][0]["company_name"]
        comp_domain = re.search(r'www.(.+)',comp_news["company_data"][0]["company_url"]).groups()[0] if re.search(r'www.(.+)',comp_news["company_data"][0]["company_url"]) else ""
        comp_domain =  self.logo_crawler.image_link(comp_domain) if comp_domain else ""
        print "-----CALL RECEIVED FOR -------",comp_name
        print "-----ALL SUBSCRIBERS----------",subscribers
        print "-----NEWS---------------------","YES" if news else "NO"
        print "-----DOMAIN-------------------",comp_domain
        
        notified = []
        for subs_email in subscribers:
            dataToMongo = {}
            subs_time = self.subs_time[subs_email]
            # if subs_email not in self.accumulate:self.accumulate[subs_email] = {"news":[],"company_ids":[],"company_names":[]}
            if subs_email not in self.accumulate:self.accumulate[subs_email] = {"news":[],"company_ids":[],"company_names":[],"company_domains":[]}
            if comp_id not in self.accumulate[subs_email]["company_ids"]:
                self.accumulate[subs_email]["news"].append(news)
                self.accumulate[subs_email]["company_ids"].append(comp_id)
                self.accumulate[subs_email]["company_names"].append(comp_name)
                self.accumulate[subs_email]["company_domains"].append(comp_domain)
            elif comp_id in self.accumulate[subs_email]["company_ids"]:
                try:
                    index = self.accumulate[subs_email]["company_ids"].index(comp_id)
                    if len(self.accumulate[subs_email]["news"]) > index:
                        self.accumulate[subs_email]["news"][index] = news
                    else:self.accumulate[subs_email]["news"].append(news)
                except Exception as e: print "EXCEPTION IN SUBSCRIBERSNEWS :",e
            e_comp,e_status = self.getheredAll(subs_email,self.accumulate[subs_email]["company_ids"])
            if e_status and e_comp:
                notified.append(subs_email)
                dataToMongo = self.newsConsolidator(subs_email,deepcopy(self.accumulate[subs_email]))    
                if subs_email in self.accumulate : del self.accumulate[subs_email]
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
            self.companies,self.comp_subs,self.subs_comp,self.subs_time,self.status,self.accumulate = self.subsComp()
        if self.status["comp_calls"]:
            self.status["comp_calls"] -= 1
        comp_news = json.loads(g_data.data)
        notified = self.subscribersNews(comp_news)
        if notified : print "ALL REQUESTS ACCUMULATED FOR :",notified
        self.saveStatus(deepcopy(self.accumulate),deepcopy(self.status))
        return json.dumps({})
        
        
        


    
    
if __name__ == '__main__':

    NLNotifier().gm_worker.work()    
        
    