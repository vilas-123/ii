########################IMPORTS###############################
import json
import time
import gearman
import calendar
import traceback
from copy import deepcopy
from datetime import datetime
from pymongo import MongoClient
#from common.mongo_get_store import MongoGetStore
##############################################################

class Notifier(object):
    def __init__(self):
        with open("./web/config.json") as filename: self.config = json.load(filename)
        self.client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.source_db = self.client[str(self.config["mongo_data_dump_db"])]
        #self.mongo_obj = MongoGetStore()
    
    def slotRange(self):
        b_time = datetime.utcnow().strftime("%H:%M")
        p_minute = datetime.utcnow().strftime("%M")
        p_hour = datetime.utcnow().strftime("%H")
        only_date = datetime.utcnow().strftime("%d")
        day_str =  calendar.day_name[datetime.utcnow().weekday()].lower()
        if int(int(p_minute)+15) > 60:
            tp_minute = int(int(p_minute)+15)
            p_minute = str(tp_minute - 60)
            p_hour = "00" if int(int(p_hour) + 1)>23 else str(int(p_hour) + 1)
        else: p_minute = int(int(p_minute)+15)
        p_time = str(p_hour) + ":" + str(p_minute)
        return b_time,p_time,only_date,day_str
        
    
    def mongoAssistent(self):
        news, tmp_subs = [], []
        try:
            b_time,p_time,only_date,day_str = self.slotRange()
            print "SLOT RANGE : ", b_time, "<<--------->>", p_time
            news = list(self.source_db["tata_newsletter_panel"].aggregate([
                            {'$match':{'$and':[
                                { 'utc_time': { '$gt':b_time,"$lte":p_time }},
                                {
                                    '$or':[
                                        {'$and' : [
                                            {'frequency':{'$eq': "onetime"}},
                                            {'notified':{'$eq': "no"}}
                                         ]},
                                        {'$and' : [
                                            {'frequency':{'$eq': "daily"}}
                                         ]},
                                        {'$and' : [
                                            {'frequency':{'$eq': "weekly"}},
                                            {'day':{'$eq': day_str}}
                                         ]},
                                        {'$and' : [
                                            {'frequency':{'$eq': "monthly"}},
                                            {'date':{'$eq': only_date}}
                                         ]}
                                    ]
                                }
                                ]}},
                            {"$project" : { "company_news": { "$filter" : {
                                                "input": "$company_news",
                                                "as": "cnews",
                                                "cond": { "$and": [{ "$setIsSubset" : [["$$cnews.news_id"], {
                                                    "$switch": {
                                                       "branches": [
                                                          { "case": { "$gt": [ { "$size": "$selected_news" }, 0 ] }, "then": "$selected_news" }
                                                       ],
                                                       "default": ["$$cnews.news_id"]
                                                    }}]},{"$not": [{"$setIsSubset": [["$$cnews.news_id"],"$sent_news"]}]}]}}}
                                            ,"_id" : 0,"recipient_id" : 1,"newsletter_id" :1,"selected_news":1,"frequency":1}
                            }
                            ]))
            
            if news: self.mongoStandardiser(news)
        except Exception as e:
            print "EXCEPTION IN SUBSCRIBERS : ",e
        return news
    
    def mongoStandardiser(self,subs_notified):
        try:
            for subs_dict in subs_notified:
                temp_selected = []
                newsletter_id = subs_dict["newsletter_id"] if subs_dict and "newsletter_id" in subs_dict and subs_dict["newsletter_id"] else ""
                if not newsletter_id : continue
                if subs_dict["frequency"] in ["onetime"] and not subs_dict['selected_news'] and subs_dict["company_news"]:
                    subs_dict["company_news"] = []
                if (not subs_dict['selected_news'] and subs_dict["company_news"])  or (subs_dict["frequency"] in ["monthly","weekly","daily"]):
                    subs_dict['selected_news'] = map(lambda n: n["news_id"],subs_dict["company_news"])
                else:
                    temp_selected = subs_dict['selected_news']
                self.source_db["tata_newsletter_panel"].update({'newsletter_id': newsletter_id},{'$addToSet': {'sent_news': {'$each': subs_dict['selected_news']}},'$set': {"notified":"yes" , "selected_news" :temp_selected}})
        except Exception as e:
            print "Error in mongoAccmltr :", traceback.format_exc()
   
    def pingHTML(self,dataToHTML):
        print "-------- To Analyst Newsletter HTML ----------->\n"#,json.dumps(dataToHTML,indent = 4)
        self.gm_client.submit_job("tata_analyst_newsletter_html", json.dumps(dataToHTML), background= True)
    
    def nlNotifier(self):
        notify_to = []
        try:
            raw = self.mongoAssistent()
            notify_to = filter(None,map(lambda subs_dict:{"recipient_id":subs_dict["recipient_id"],"company_news":subs_dict["company_news"]} if "company_news" in subs_dict and subs_dict["company_news"] else {},raw))
            if notify_to: map(lambda e: self.pingHTML(e),notify_to)     
        except Exception as e:
           print "Exception while Notifing : ",e
        return ""    

if __name__ == '__main__':
    Notifier().nlNotifier()