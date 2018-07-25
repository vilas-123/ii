import json
import time
import redis
import pickle
import gearman
import datetime
from common.mongo_get_store import MongoGetStore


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
        self.current_milli_time = lambda: int(round(time.time() * 1000))
        self.redis_obj_comp_list = redis.StrictRedis(host='localhost', port=6379, db=9)
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["analyst_newsletter"]), self.nLInterface)
        print "Loaded Helper"
               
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
    
    def get_ngrams(self,words, n):
        ngrams = []
        try:
            words = words.lower()
            words_list = [x for x in words.split(" ") if x.strip() != ""]
            for i in range(1, n+1):
                for j in range(0, len(words_list) - i+1):
                    ngrams.append(words_list[j:i+j])
        except Exception:
            print traceback.format_exc()
        return ngrams
    
    def searchByOperation(self,pattern, data):
        data_list = []
        try:
            ngrams_list = self.get_ngrams(pattern, len(pattern))
            ngrams_list.reverse()
            indexed_ngrams_list = list(enumerate(ngrams_list))
            ngrams_headlines_dict = {}
            indexed_data = list(enumerate(data))
            for i, t in indexed_ngrams_list:
                for j, d in indexed_data:
                    headline = d['headline'].lower()
                    if headline == t or headline.find(" ".join(t)) != -1:
                        ngrams_headlines_dict[i] = ngrams_headlines_dict.get(i, []) + [j]
            matched_records_indices = []
            for i in sorted(ngrams_headlines_dict.keys()):
                for each in ngrams_headlines_dict[i]:
                    if each not in matched_records_indices:
                        matched_records_indices.append(each)
            print("matched_records_indices: ", matched_records_indices)
            indexed_data = dict(indexed_data)
            for index in matched_records_indices:
                data_list.append(indexed_data[index])
        except Exception:
            print traceback.format_exc()
        return data_list
    
    def getUtcTime(self,user_time,time_diff):
        mod_time = ""
        total_day_minutes = 1440
        try:
            time_diff_minutes = (int(time_diff[:3]) * 60) + int(time_diff[0]+time_diff[3:])
            user_time_fmt = datetime.datetime.strptime(user_time, '%H:%M')
            user_time_minutes = user_time_fmt.hour*60 +user_time_fmt.minute
            utc_time_minutes = user_time_minutes - time_diff_minutes
            if utc_time_minutes < 0:
                utc_time_minutes = total_day_minutes + utc_time_minutes
            if utc_time_minutes >= total_day_minutes:
                utc_time_minutes = utc_time_minutes % total_day_minutes
            mod_time = str((utc_time_minutes/60).__format__("2"))+":"+str((utc_time_minutes%60).__format__("2"))
            mod_time = mod_time.replace(' ','0')
            if mod_time == "00:00": mod_time = "24:00"
        except Exception,e:
            print e
            mod_time = user_time
        return mod_time
    
    def notifyOn(self,instant):
        fdd = instant["frequency"].split("_")
        newsletter_time = {
            "utc_time" : self.getUtcTime(instant["time"],instant.get("timezone","")),
            "day" : "",
            "date" : "",
            "frequency" : fdd[0].lower()
        }
        if fdd[1:]:  
            newsletter_time["date" if fdd[1].isdigit() else "day"] = fdd[1].lower()
        return newsletter_time
        
    def removeAmbiguity(self, recent_data):
        recent_comp = []
        recent_unique = []
        print "RA-B>>>>>>>" ,len(recent_data)
        for n_dict in recent_data:
            try:
                # if n_dict["headline"].lower() not in recent_comp and n_dict["link"].lower() not in recent_comp:
                #     recent_unique.append(n_dict)
                # recent_comp.extend([n_dict["headline"].lower(),n_dict["link"].lower()])
                if n_dict["headline"].lower() not in recent_comp:
                    recent_unique.append(n_dict)
                recent_comp.extend([n_dict["headline"].lower()])
            except Exception as e:
                print e
        print "RA-A>>>>>>>", len(recent_unique)
        return recent_unique
    
    def readEditNews(self,instant,news):
        response = {}
        try:
            set_by = {
                    "newsletter_id" : instant["newsletter_id"],
                    "news_id" : news["news_id"]
            }
            response = self.mongo_obj.readNewNewsletter(set_by)
            if response:
                response = response[0]                                 #currently getting only one  ..... #IMP need to optimize this
                map(lambda (k,v) : news.update({k:v}) if k not in news else {},response.items())
        except Exception:
            print traceback.format_exc()
        return response
            
    def highlightNews(self,response,mongo_data):
        try:
            if not mongo_data.get("new_crawl_news"): mongo_data["new_crawl_news"] = []
            map(lambda x:
                    (x.update({"highlight":"latest"}),
                     mongo_data["new_crawl_news"].pop(mongo_data["new_crawl_news"].index(x["news_id"]))
                    ) if x["news_id"] in mongo_data["new_crawl_news"]
                    else x.update({"hightlight":"antique"}),
                    response["news_data"]
                )
            ##reset new_crawl_news in mongo
            set_by = {
                "newsletter_id" : response["newsletter_id"],
                "operation" : "set_new_crawl_news",
                "new_crawl_news" : mongo_data["new_crawl_news"]
            }
            self.mongo_obj.newsletterPanelActions(set_by)
        except Exception:
            print traceback.format_exc()
            
    def actionDbBasicStructure(self,instant,news):
        action_db = {
                    "newsletter_id" : instant["newsletter_id"],
                    "timestamp" : self.current_milli_time(),
                    'news_id': news['news_id'],
                }
        return action_db
            
        