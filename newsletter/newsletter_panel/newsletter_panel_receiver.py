import json
import time
import pickle
import datetime
import traceback
from socketIO_client import SocketIO
from copy import deepcopy
from newsletter.newsletter_panel.receiver_helper import Helper
from newsletter.newsletter_panel.panel_notification import Notification
socketIO = SocketIO('localhost', 9054, transports=['websocket'])

        
class NewsletterPanel(Helper,Notification):
    def __init__(self):
        super(NewsletterPanel,self).__init__()
        self.task_mapper = {
            "create_newsletter" : self.createNewsletter,
            "create_fetch_newsletter" : self.createFetchNewsletter,
            "fetch_news" : self.fetchNewsletter,
            "preview_newsletter" : self.createPreview,
            "preview_last_newsletter" : self.createPreview,
            "add_edit_news" : self.editNewsletter,
            "selected_news" : self.editNewsletter,
            "removed_news"  : self.editNewsletter,
            "move_news" : self.editNewsletter,
            "newsletter_status" : self.editNewsletter,
            "send_news" : self.sendNewsletter,
            "panel_notification" : self.panelNotification
        }
        print "Loaded NewsletterPanel"

    def panelNotification(self,instant):
        try:
            search_by = {
                "operation" : "newsletter_select",
                "select_query" : "select id, name from newsLetterDb where id in ("+ ",".join(map(lambda n: str(n["newsletter_id"]) , instant["notification_raw"])) + ")"
            }
            instant["sql_data"] = dict(json.loads(self.gm_client.submit_job("get_set_mysql",json.dumps(search_by)).result))
        except Exception:
            instant["sql_data"] = {}
            print traceback.format_exc()
        if instant["sql_data"]:
           notifications = self.notifyInterface(instant)
           print "notifications :", json.dumps(notifications,indent = 4)
           socketIO.emit('panel_notification', notifications)
                   
    def createNewsletter(self,instant):
        self.checkLoginObj()
        company_details = self.mongo_obj.getcompanyDict(instant["company_ids"])
        newsletter_for = company_details.keys()
        print "Analyst has been requesting :\n", json.dumps(newsletter_for,indent = 4)
        unq_timestamp = self.current_milli_time()
        for comp_id,comp_dict in company_details.items():
            time.sleep(0.001)
            data_to_send = {
                "threads" : len(newsletter_for),"company_data" : [comp_dict],"socket_id" : instant["socket_id"],
                "req_obj_kable" : pickle.dumps(self.req_obj_kable),"req_obj_iv" : "",
                "req_obj_discover" : "","req_obj_agent3" : pickle.dumps(self.req_obj_agent3),
                "channel":"analyst_newsletter", "classifier":"", "timestamp" : self.current_milli_time(),
                "query" : "","feedback_flag" : False,"ppt_flag": True,
                "recipient_id" : instant["recipient_id"],
                "newsletter_id" :instant["newsletter_id"],
                "accumulate_id" : str(instant["socket_id"]) +"_"+str(unq_timestamp)+"_"+ str(instant["newsletter_id"]),
                "newsletter_time" : instant["cron_newsletter_time"] if "cron_newsletter_time" in instant else self.notifyOn(instant),
                "emitOnSocket" :  True if instant["operation"] not in ["create_fetch_newsletter"] else False
            }
            print "\nRequest sent for : ",comp_dict["company_name"]
            self.gm_client.submit_job(str(self.worker_names["recent_development"]), json.dumps(data_to_send), background = True)
        return ""
  
    def createFetchNewsletter(self,instant):
        # instant["newsletter_id"] = int(instant["newsletter_id"])
        try:
            newsletter_entry  = self.mongo_obj.getNewsletterEntry(instant)
            if newsletter_entry:
                instant.update({
                    "company_ids" : newsletter_entry.get("company_id",[]),
                    "recipient_id" : newsletter_entry["recipient_id"],
                    "newsletter_id" :newsletter_entry["newsletter_id"],
                    "cron_newsletter_time" : {
                        "utc_time" : newsletter_entry["utc_time"],
                        "day" : newsletter_entry["day"],
                        "date" : newsletter_entry["date"],
                        "frequency" : newsletter_entry["frequency"]
                    }
                })
                self.createNewsletter(instant)
            else:
                print "NEWSLETTER EITHER NOT CREATED OR DELETED"
        except Exception:
            print traceback.format_exc()
        
    def createPreview(self,instant):
        if instant["operation"] in ["preview_newsletter"]:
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
    
    def fetchNewsletter(self, instant):
        response = {
                "socket_id" : instant["socket_id"],
                "newsletter_id":instant["newsletter_id"],
                "news_data": [],
                "count" : 0,
                "total_count" : 0,
                "crawled_timestamp" : "",
                "category_count" : {},
                "company_count" : {},
                "category_list" : []
            }
        try:
            # if "category" in instant and instant["category"]:
            #     search_by["category"] = instant["category"]
            mongo_data = self.mongo_obj.getNewsletterPanel({"newsletter_id":instant["newsletter_id"]})
            #remove ambiguity
            mongo_data["company_news"] = self.removeAmbiguity(mongo_data["company_news"])
            #sort on date
            mongo_data["company_news"].sort(key=lambda x: datetime.datetime.strptime(x["date"], "%d/%m/%Y").date(), reverse=True)
            response["total_count"] = len(mongo_data["company_news"])
            response["crawled_timestamp"] = mongo_data.get("crawled_timestamp","")
            map(lambda x : (
                response["category_count"].update({x["category"]:response["category_count"].get(x["category"],0) + 1}),
                response["company_count"].update({x["company_name"]:response["company_count"].get(x["company_name"],0) + 1})
                # response["category_list"].append(x["category"]) if x["category"] not in response["category_list"] else None
                ),
                mongo_data["company_news"]
            )
            #sort category list
            # response["category_list"].sort()  #idealy it should be this
            response["category_list"] = response["category_count"].keys() #but keeping this ... node has limitation
            #filter by category or search
            if "category" in instant and instant["category"]:
                response["news_data"] = filter(lambda x: x["category"] == instant["category"] ,mongo_data["company_news"])
                #search operation
                if "search_by" in instant and instant["search_by"]:
                    response["news_data"] = self.searchByOperation(instant["search_by"],response["news_data"])
                    response["search_by"] = True
                del response["category_count"]
                del response["category_list"]
            else:
                if response["category_list"]:
                    response["news_data"] = filter(lambda x: x["category"] == response["category_list"][0],mongo_data["company_news"])
                
            #IMPORTANT
            response["count"] = len(response["news_data"])
            if response["news_data"]:
                offset = instant.get('offset',0)
                limit = instant.get('limit',10)
                response['news_data'] = response['news_data'][offset:offset+limit]
                #highlightnewly crawled
                self.highlightNews(response,mongo_data)
            # print json.dumps(response,indent =4)
        except Exception:
            print traceback.format_exc()
        socketIO.emit('send_newslist', response)
        
    def moveNews(self,instant):
        try:
            set_by = {
                "newsletter_id" : instant["newsletter_id"],
                "news_id" : instant["news_id"],
                "new_category" : instant["category"],
                "operation" : instant["operation"]
                }
            self.mongo_obj.newsletterPanelActions(set_by)
            self.fetchNewsletter(instant)
        except Exception:
            print traceback.format_exc()
            
    def editNewsletter(self,instant):
        try:
            if instant["operation"] in ["add_edit_news"] and instant.get("company_news",[]) and not instant.get("news_ids",[]):
                for index,c_news in enumerate(instant["company_news"]):
                    if not ("news_id" in c_news and c_news["news_id"]):
                        gen_id = "analyst_"+str(self.current_milli_time())+"_"+str(index)
                        instant.setdefault("news_ids",[]).append(gen_id)
                        c_news["news_id"] = gen_id
                        c_news["company_name"] = "analyst"
                        action_db = self.actionDbBasicStructure(instant,c_news)
                        action_db['action'] = "add"
                        action_db['basic'] = True
                        action_db['company_news'] = c_news
                        self.mongo_obj.newsletterActionDB(action_db)
                        c_news["date"] = datetime.datetime.today().strftime("%d/%m/%Y")
                    else:
                        instant.setdefault("news_ids",[]).append(c_news["news_id"])
                        action_db = self.actionDbBasicStructure(instant,c_news)
                        action_db['action'] = "edit"
                        action_db['basic'] = True
                        action_db['company_news'] = self.readEditNews(instant,c_news)
                        self.mongo_obj.newsletterActionDB(action_db)
                        action_db['basic'] = False
                        c_news["date"] = datetime.datetime.today().strftime("%d/%m/%Y")
                        action_db['company_news'] = c_news
                        self.mongo_obj.newsletterActionDB(action_db)
                    del action_db
                    instant["company_news"][index] = c_news
            if instant["operation"] in ["newsletter_status"]:
                set_by = {
                "newsletter_id" : instant["newsletter_id"],
                "newsletter_status" : instant["status"],
                "operation" : instant["operation"]
                }
                self.mongo_obj.newsletterPanelActions(set_by)
            elif instant["operation"] in ["move_news"]:
                set_by = {
                    "newsletter_id" : instant["newsletter_id"],
                    "news_id" : instant["news_id"],
                    "new_category" : instant["category"],
                    "operation" : instant["operation"]
                }
                self.mongo_obj.newsletterMoveNews(set_by)
            else:
                set_by = {
                    "newsletter_id" : instant["newsletter_id"],
                    "news_ids" : instant["news_ids"],
                    "company_news" : instant.get("company_news",[]),
                    "operation" : instant["operation"]
                }
                self.mongo_obj.newsletterPanelActions(set_by)
            if instant["operation"] in ["removed_news","move_news"]:
                instant["category"] = ""
                self.fetchNewsletter(instant)
        except Exception:
            print traceback.format_exc()
        
    def sendNewsletter(self,instant):
        try:
            set_by = {
                "newsletter_id" : instant["newsletter_id"],
                "notified" : "no"
            }
            self.mongo_obj.sendNewsletter(set_by)
        except Exception:
            print traceback.format_exc()
    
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
    

        
