###########################################
import re
import json
import time
import redis
import gearman
import traceback
from copy import deepcopy
from socketIO_client import SocketIO
from common.mongo_get_store import MongoGetStore
from tatabot.worker.company_logo_crawler import LogoCrawler

socketIO = SocketIO('localhost', 9054, transports=['websocket'])
###########################################

class Accumulator(object):
    def __init__(self):
        self.ttl = 800000
        self.mongo_obj = MongoGetStore()
        self.logo_crawler = LogoCrawler()
        self.current_milli_time = lambda: int(round(time.time() * 1000))
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=1)
        with open("./web/config.json") as filename: self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names: self.worker_names = json.load(worker_names)
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["analyst_newsletter_accumulator"]), self.interface)
        print "Waiting for requests ........"
    
    def interface(self,g_j,g_d):
        try:
            instant = json.loads(g_d.data)
            threads = instant["threads"]
            recipient_id = instant["recipient_id"]
            newsletter_id = instant["newsletter_id"]
            accumulate_id = instant["accumulate_id"]
            comp_id = instant["company_data"][0]["id"]
            recent_news =  instant["recent_development"]
            comp_name = instant["company_data"][0]["company_name"]
            company_domain = self.setCompanyLogo(instant["company_data"])
            key_in_redis = "tata_analyst_newsletter_accumulator"+accumulate_id
            redis_data = self.getRedisData(key_in_redis,recipient_id,newsletter_id)
            if comp_id not in redis_data["company_id"]:
                redis_data["company_name"].append(comp_name)
                redis_data["company_id"].append(comp_id)
                redis_data["threads"] +=1
            else: print " ------ SAME COMPANY CALL MULTIPLE TIMES ------"
    
            print "newsletter_id : ",newsletter_id
            print "company_name : ",comp_name
            print "accumulate_id : ",accumulate_id
            print "total_threads : ",threads
            print "received_threads : ",redis_data["threads"]
            
            map(lambda d: d.update({"company_id":comp_id,"company_name":comp_name,"company_domain":company_domain}),recent_news)
            redis_data["news"].extend(recent_news)
            if redis_data["threads"] == threads:
                print "--- RECEIVED ALL ----"
                instant[accumulate_id] = redis_data
                self.saveNewsletter(instant)
                self.redis_obj.delete(key_in_redis)
            else:self.redis_obj.setex(key_in_redis, self.ttl, json.dumps(redis_data))
            del instant
        except Exception:
            print traceback.format_exc()
        return ""
    
    def getRedisData(self, key_in_redis,recipient_id,newsletter_id):
        redis_data = {"recipient_id":recipient_id,"news":[],"threads":0,"newsletter_id":newsletter_id,"company_name" : [],"company_id":[]}
        try:
            if self.redis_obj.exists(key_in_redis):
                redis_data = json.loads(self.redis_obj.get(key_in_redis))
        except Exception:
            print "Exception in getRedisData"
        return redis_data
    
    def setCompanyLogo(self,company_data):
        company_logo = ""
        try:
            company_domain = company_data[0]["company_url"]
            company_domain = re.search(r'www.(.+)',company_domain).groups()[0] if re.search(r'www.(.+)',company_domain) else ""
            company_logo = self.logo_crawler.image_link(company_domain) if company_domain else ""
        except Exception:
            print traceback.format_exc()
        return company_logo
    
            
    def saveNewsletter(self,instant):
        try:
            crawled_timestamp = str(self.current_milli_time())
            news_letter_status = {
                "crawled_status" : "ready",
                "fresh_news_count": 0,
                "last_notified_time":"",
                "crawled_timestamp" : crawled_timestamp,
            } 
            accumulate_id = instant["accumulate_id"]
            mongo_data = {
                "recipient_id" : instant[accumulate_id]["recipient_id"],
                "newsletter_id" : instant[accumulate_id]["newsletter_id"],
                "company_news" : instant[accumulate_id]["news"],
                "company_name" : instant[accumulate_id]["company_name"],
                "sent_news" : [] ,
                "selected_news" : [],
                "deleted_news" : [],
                "company_id" : instant[accumulate_id]["company_id"],
                "utc_time" : instant["newsletter_time"]["utc_time"],
                "day" : instant["newsletter_time"]["day"],
                "date" : instant["newsletter_time"]["date"],
                "frequency" : instant["newsletter_time"]["frequency"],
                "crawled_timestamp" : crawled_timestamp,
                "status" : "active",
                "new_crawl_news" : []
            }
            
            self.mongo_obj.storeNewsletterPanel(mongo_data,news_letter_status)
            try:
                news_letter_status["operation"] = "newsletter_sent_status"
                news_letter_status["newsletter_id"] = mongo_data["newsletter_id"]
                self.gm_client.submit_job("get_set_mysql",json.dumps(news_letter_status),background = True)
            except Exception:
                print traceback.format_exc()
            
            try:
                del instant[accumulate_id]
                del instant["company_data"]
                del instant["threads"]
                del instant["recent_development"]
                del instant["accumulate_id"]
            except Exception:
                print traceback.format_exc()
                
            if instant["emitOnSocket"]:
                instant["news_letter_status"] = news_letter_status
                socketIO.emit('news_letter_status', instant)
                print "Socket call Sent ..."
            else:
                instant["operation"] = "fetch_news"
                self.gm_client.submit_job("tata_analyst_newsletter",json.dumps(instant),background = True)
                print "newsletter receiver call sent.... "
                
            # if news_letter_status["fresh_news_count"]:
            #     receiver_instant = {
            #                 "operation" : "panel_notification",
            #                 "notification_raw" : [
            #                         {
            #                         "type" : "new_crawl_news",
            #                         "recipient_id": mongo_data["recipient_id"],
            #                         "newsletter_id" : mongo_data["newsletter_id"],
            #                         "fresh_news_count" : news_letter_status["fresh_news_count"]
            #                         }
            #                 ]
            #             }
            #     self.gm_client.submit_job("tata_analyst_newsletter",json.dumps(receiver_instant),background = True)
            #     print "Notification call Sent ..."

            
            
        except Exception:
            print traceback.format_exc()
            

if __name__ == '__main__':
    Accumulator().gm_worker.work()
        
