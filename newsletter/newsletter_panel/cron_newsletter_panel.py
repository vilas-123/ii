########################IMPORTS###############################
import json
import time
import random
from gearman import GearmanClient
import calendar
import traceback
import datetime
from common.mongo_get_store import MongoGetStore
# from newsletter.newsletter_panel.newsletter_panel_receiver import NewsletterPanel
##############################################################

class Notifier(object):
    def __init__(self):
        try:
            self.mongo_obj = MongoGetStore()
            # self.newsletter_panel_receiver =  NewsletterPanel()
            self.current_milli_time = lambda: int(round(time.time() * 1000))
            with open("./web/config.json") as filename: self.config = json.load(filename)
            self.randon_number = ["1","2","3","4","5","6","7","8","9","0"]
            self.randon_socket = ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h', 'i', 'j', 'k', 'l', 'm', 'n', 'o', 'p', 'q', 'r', 's', 't', 'u', 'v', 'w', 'x', 'y', 'z','A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J', 'K', 'L', 'M', 'N', 'O', 'P', 'Q', 'R', 'S', 'T', 'U', 'V', 'W', 'X', 'Y', 'Z']
            self.gm_client = GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        except Exception:
            print traceback.format_exc()
    
    def slotRange(self,notify_analyst = False):
        try:
            utc_time = datetime.datetime.utcnow() + datetime.timedelta(minutes = 15 if notify_analyst else 0)
            later_utc_time = utc_time + datetime.timedelta(minutes = 15)
            rule_notify = {
                "b_time" : utc_time.strftime("%H:%M"),
                "p_time" : later_utc_time.strftime("%H:%M"),
                "only_date" : utc_time.strftime("%d"),
                "day_str" : calendar.day_name[utc_time.weekday()].lower(),
                "updateNl" : True if "01:00" <= utc_time.strftime("%H:%M") < "01:15" and not notify_analyst else False,
                "notify_analyst" : notify_analyst
            }
            print json.dumps(rule_notify,indent =4)

        except Exception:
            print traceback.format_exc()
        return rule_notify
    
    def callrecentdevelopment(self,notified_newsletter):
        try:
            for e_nl in notified_newsletter:
                instant = {
                    "operation" : "create_newsletter",
                    "company_ids" : e_nl.get("company_id",[]),
                    "socket_id" : "".join(random.sample(self.randon_socket,10))+ "".join(random.sample(self.randon_number,7)) + "".join(random.sample(sum([self.randon_number,self.randon_socket],[]) ,4)),
                    "recipient_id" : e_nl["recipient_id"],
                    "newsletter_id" :e_nl["newsletter_id"],
                    "cron_newsletter_time" : {
                        "utc_time" : e_nl["utc_time"],
                        "day" : e_nl["day"],
                        "date" : e_nl["date"],
                        "frequency" : e_nl["frequency"]
                    }
                 }
                print "update newsletter call sent : ",e_nl["newsletter_id"]
                self.gm_client.submit_job("tata_analyst_newsletter",json.dumps(instant),background = True)
            print "RECRAWLING CALL SENT ...."
        except Exception:
            print traceback.format_exc()
    
    
    def dbInterface(self,sent_status):
        try:
            sent_status["last_notified_time"] = str(self.current_milli_time())
            sent_status["operation"] = "newsletter_sent_status"
            sent_status['recent_sent_news'] = sent_status["selected_news"]
            if sent_status["company_news"]:
                sent_status['recent_sent_news'] = map(lambda d: d["news_id"], sent_status["company_news"])
                self.gm_client.submit_job("get_set_mysql",json.dumps(sent_status),background = True)
                print "call sent to update last_notified_time in mysql for newsletter_id : " ,sent_status["newsletter_id"]

            ###null fresh_news_count:
            sent_status['fresh_news_count'] = 0
            self.gm_client.submit_job("get_set_mysql",json.dumps(sent_status),background = True)
            print "call sent to update fresh_news_count in mysql for newsletter_id : " ,sent_status["newsletter_id"]
            
            self.mongo_obj.newsletterSentStatus(sent_status)
            print "call sent to update newsletterSentStatus in mongo for newsletter_id : " ,sent_status["newsletter_id"]
            del sent_status['fresh_news_count']
            del sent_status["last_notified_time"]
            del sent_status["operation"]
            del sent_status['recent_sent_news']
        except Exception:
            print traceback.format_exc()
        return sent_status
            
   
    def pingHTML(self,dataToHTML):
        print "-------- To Analyst Newsletter HTML ----------->\n"#,json.dumps(dataToHTML,indent = 4)
        self.gm_client.submit_job("tata_analyst_newsletter_html", json.dumps(dataToHTML), background= True)
        
    def mongoAssistent(self):
        notify_newsletter = []
        notify_analyst = []
        try:
            rule_notify = self.slotRange()
            rule_analyst = self.slotRange(True)
            notify_newsletter = map(lambda d: self.dbInterface(d),self.mongo_obj.notifyNewsletter(rule_notify))
            notify_analyst = self.mongo_obj.notifyNewsletter(rule_analyst)
            if rule_notify["updateNl"]: self.callrecentdevelopment(self.mongo_obj.recrawlNewsletter(rule_notify))
        except Exception as e:
            print "EXCEPTION IN SUBSCRIBERS : ",e
        return notify_newsletter,notify_analyst
        
    def nlNotifier(self):
        notification_raw = []
        try:
            to_notify,to_analyst = self.mongoAssistent()
            
            ##### send newsletter
            map(lambda e:
                self.pingHTML(e),
                map(lambda d:
                    (
                        {
                        "recipient_id":d["recipient_id"],
                        "company_news":d["company_news"],
                        "newsletter_id" : d["newsletter_id"]
                        },
                        notification_raw.append({
                        "type" : "newsletter_sent" if d["company_news"] else "newsletter_skipped",
                        "recipient_id": d["recipient_id"],
                        "newsletter_id" : d["newsletter_id"]})
                    )[0]
                    ,to_notify)
            )
            
            
            ##### notification on panel
            # try:
            #     map(lambda d:
            #         notification_raw.append({
            #             "type" : "no_newsletter",
            #             "recipient_id": d["recipient_id"],
            #             "newsletter_id" : d["newsletter_id"]})
            #         ,to_analyst
            #     )
            #     
            #     if notification_raw:
            #         receiver_instant = {
            #             "operation" : "panel_notification",
            #             "notification_raw" : notification_raw
            #         }
            #         self.gm_client.submit_job("tata_analyst_newsletter",json.dumps(receiver_instant),background = True)
            # except Exception:
            #     print traceback.format_exc()

            
            
        except Exception as e:
           print "Exception while Notifing : ",e
        return ""    

if __name__ == '__main__':
    Notifier().nlNotifier()