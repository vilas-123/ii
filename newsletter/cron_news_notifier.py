########################IMPORTS###############################
import json
import time
import gearman
import calendar
import traceback
from copy import deepcopy
from datetime import datetime
from pymongo import MongoClient
##############################################################

class Notifier(object):
    def __init__(self):
        with open("./web/config.json") as filename: self.config = json.load(filename)
        self.client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.source_db = self.client[str(self.config["mongo_data_dump_db"])]
    
    def slotRange(self):
        b_time = datetime.utcnow().strftime("%H:%M")
        p_minute = datetime.utcnow().strftime("%M")
        p_hour = datetime.utcnow().strftime("%H")
        if int(int(p_minute)+15) > 60:
            tp_minute = int(int(p_minute)+15)
            p_minute = str(tp_minute - 60)
            p_hour = "00" if int(int(p_hour) + 1)>23 else str(int(p_hour) + 1)
        else: p_minute = int(int(p_minute)+15)
        p_time = str(p_hour) + ":" + str(p_minute)
        return b_time,p_time
        
    
    def mongoAssistent(self):
        news, tmp_subs = [], []
        try:
            day_str =  calendar.day_name[datetime.utcnow().weekday()].lower()
            b_time,p_time = self.slotRange()
            print "SLOT RANGE : ", b_time, "<<--------->>", p_time
            # b_time,p_time = "10:00","11:20"
            # print "SLOT RANGE : ", b_time, "<<--------->>", p_time
            news = list(self.source_db["tata_subscribers_newsletter"].aggregate([{'$match':{'$and':[{'notified':{'$eq': "no"}},{ 'time': { '$gte':b_time,"$lt":p_time }}]}}]))
            if news: self.mongoStandardiser(news)
        except Exception as e:
            print "EXCEPTION IN SUBSCRIBERS : ",e
        return news
    
    def mongoStandardiser(self,subs_notified):
        try:
            for subs_dict in subs_notified:
                uemail = subs_dict["subs_email"] if subs_dict and "subs_email" in subs_dict and subs_dict["subs_email"] else ""
                if not uemail : continue
                subs_dict["notified"] = "yes"
                source_collection = self.source_db["tata_subscribers_newsletter"]
                source_collection.update({"subs_email" : uemail}, subs_dict, upsert = True)
        except Exception as e:
            print "Error in mongoAccmltr :", traceback.format_exc()
   
    def pingHTML(self,dataToHTML):
        print "-------- To HTML ----------->\n",json.dumps(dataToHTML,indent = 4)
        self.gm_client.submit_job("newsletter_html_worker", json.dumps(dataToHTML), background= True)
    
    def nlNotifier(self):
        notify_to = {}
        try:
            raw = self.mongoAssistent()
            notify_to = dict(filter(None,map(lambda subs_dict: (subs_dict["subs_email"],subs_dict["comp_news"]) if "comp_news" in subs_dict and subs_dict["comp_news"] else (), raw)))
        except Exception as e:
            print "Exception in Notifier : ",e
        if notify_to:
            self.pingHTML(notify_to)
        return ""    

if __name__ == '__main__':
    Notifier().nlNotifier()