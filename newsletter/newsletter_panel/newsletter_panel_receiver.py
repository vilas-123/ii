import json
import time
import redis
import pickle
import datetime
import traceback

import pytz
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
    
    # def getTimezoneDiff(self,timezone_name):
    #     time_zone = ""
    #     if not timezone_name:
    #         timezone_name = "Asia/Kolkata"
    #     try:
    #         time_zone = datetime.datetime.now(pytz.timezone(timezone_name)).strftime('%z')
    #     except Exception as e:
    #         timezone_name = "Asia/Kolkata"
    #         time_zone = datetime.datetime.now(pytz.timezone(timezone_name)).strftime('%z')
    #         print "Got Unexpected Timezone: ", timezone_name, e
    #         print "setting Asia/Kolkata as default timezone.."    
    #     return time_zone
    
    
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
                if n_dict["headline"].lower() not in recent_comp and n_dict["link"].lower() not in recent_comp:
                    recent_unique.append(n_dict)
                recent_comp.extend([n_dict["headline"].lower(),n_dict["link"].lower()])
            except Exception as e:
                print e
        print "RA-A>>>>>>>", len(recent_unique)
        return recent_unique
    
    def responseFetchNewsletter(self,instant,mongo_data):
        response = {
            "socket_id" : instant["socket_id"],
            "newsletter_id":instant["newsletter_id"],
            "news_data": [],
            "count" : 0
        }
        if "category" in instant and instant["category"]:
            response["news_data"] = mongo_data["company_news"]
            if "search_by" in instant and instant["search_by"]:
                response["news_data"] = self.searchByOperation(instant["search_by"],response["news_data"])
        else:
            response["category_list"] = []
            map(lambda x : response["category_list"].append(x["category"]) if x["category"] not in response["category_list"] else [], mongo_data["company_news"])
            response["news_data"] = filter(lambda x: x["category"] == response["category_list"][0],mongo_data["company_news"]) if response["category_list"] else []
        response["news_data"] = self.removeAmbiguity(response["news_data"])
        response["count"] = len(response["news_data"])
        if response["news_data"]:
            offset = instant.get('offset',0)
            limit = instant.get('limit',10)
            response['news_data'] = response['news_data'][offset:offset+limit]
        socketIO.emit('send_newslist', response)    
        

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
        unq_timestamp = time.time() 
        for comp_id,comp_dict in company_details.items():
            i += 0.01
            timestamp = time.time() + i
            data_to_send = {
                "threads" : num_comps,"company_data" : [comp_dict],"socket_id" : instant["socket_id"],
                "req_obj_kable" : pickle.dumps(self.req_obj_kable),"req_obj_iv" : "",
                "req_obj_discover" : "","req_obj_agent3" : pickle.dumps(self.req_obj_agent3),
                "channel":"analyst_newsletter", "classifier":"", "timestamp" : timestamp,
                "query" : "","feedback_flag" : False,"ppt_flag": True,
                "recipient_id" : instant["recipient_id"],
                "newsletter_id" :instant["newsletter_id"],
                "accumulate_id" : str(instant["socket_id"]) +"_"+str(unq_timestamp)+"_"+ str(instant["newsletter_id"]),
                "newsletter_companys" : newsletter_for,
                "newsletter_time" : instant["cron_newsletter_time"] if "cron_newsletter_time" in instant else self.notifyOn(instant),
                "emitOnSocket" : False if "cron_newsletter_time" in instant else True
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
            "notified" : "no"
        }
        self.mongo_obj.sendNewsletter(set_by)
    
    def nLInterface(self,g_j,g_d):
        print "call received ....."
        instant = json.loads(g_d.data)
        print json.dumps(instant,indent=4)
        instant["channel"] = "analyst_newsletter"
        self.task_mapper[instant["operation"]](instant)
        print instant["operation"], "operation is done."
        return ""
        
if __name__ == '__main__':
    NewsletterPanel().gm_worker.work()
    

        
