###########################################
import re
import json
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
        self.accumulator = {}
        with open("./web/config.json") as filename: self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names: self.worker_names = json.load(worker_names)
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=1)
        self.ttl = 800000
        self.mongo_obj = MongoGetStore()
        self.logo_crawler = LogoCrawler()
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["analyst_newsletter_accumulator"]), self.interface)
        print "Waiting for requests ........"
    
    def interface(self,g_j,g_d):
        instant = json.loads(g_d.data)
        accumulate_id = instant["accumulate_id"]
        threads = instant["threads"]
        comp_id = instant["company_data"][0]["id"]
        company_domain = self.setCompanyLogo(instant["company_data"][0]["company_url"])
        recent_news =  instant["recent_development"]
        recipient_id = instant["recipient_id"]
        newsletter_id = instant["newsletter_id"]
        comp_name = instant["company_data"][0]["company_name"]
        print "-----CALL RECEIVED FOR.. -------",comp_name,threads
        map(lambda d: d.update({"company_id":comp_id,"company_name":comp_name,"company_domain":company_domain}),recent_news)
        self.accumulator.setdefault(accumulate_id, self.getRedisData(accumulate_id,recipient_id,newsletter_id))["news"].extend(recent_news)
        self.accumulator[accumulate_id]["threads"] +=1
        if self.accumulator[accumulate_id]["threads"] == threads:
            print "\n\n---------- ALL --------",accumulate_id
            instant[accumulate_id] = self.accumulator[accumulate_id]
            self.saveNewsletter(instant)
            del self.accumulator[accumulate_id]
        self.setRedisData(deepcopy(self.accumulator.get(accumulate_id,{})),accumulate_id)
        return ""
    
    def getRedisData(self, key_in_redis,recipient_id,newsletter_id):
        redis_data = {"recipient_id":recipient_id,"news":[],"threads":0,"newsletter_id":newsletter_id}
        try:
            if self.redis_obj.exists("tata_analyst_newsletter_accumulator"):
                redis_data_temp = json.loads(self.redis_obj.get("tata_analyst_newsletter_accumulator"))
                redis_data =  redis_data_temp[key_in_redis] if key_in_redis in redis_data_temp and redis_data_temp[key_in_redis] else redis_data
                del redis_data_temp
        except Exception:
            print "Exception in getRedisData"
        return redis_data
    
    def setRedisData(self,redis_data,key_in_redis):
        try:
            redis_data_temp = {}
            if self.redis_obj.exists("tata_analyst_newsletter_accumulator"):
                redis_data_temp = json.loads(self.redis_obj.get("tata_analyst_newsletter_accumulator"))
            redis_data_temp[key_in_redis] = redis_data
            self.redis_obj.setex("tata_analyst_newsletter_accumulator", self.ttl, json.dumps(redis_data_temp))
            del redis_data_temp
        except Exception:
            print "Exception in setRedisData",traceback.format_exc()
            
    
    def setCompanyLogo(self,company_domain):
        company_logo = ""
        company_domain = re.search(r'www.(.+)',company_domain).groups()[0] if re.search(r'www.(.+)',company_domain) else ""
        company_logo = self.logo_crawler.image_link(company_domain) if company_domain else ""
        return company_logo
    
            
    def saveNewsletter(self,instant):
        try:
            accumulate_id = instant["accumulate_id"]
            mongo_data = {
                "recipient_id" : instant[accumulate_id]["recipient_id"],
                "newsletter_id" : instant[accumulate_id]["newsletter_id"],
                "company_news" : instant[accumulate_id]["news"],
                "sent_news" : [] ,
                "selected_news" : [],
                "newsletter_companys" : instant["newsletter_companys"],
                "utc_time" : instant["newsletter_time"]["utc_time"],
                "day" : instant["newsletter_time"]["day"],
                "date" : instant["newsletter_time"]["date"],
                "frequency" : instant["newsletter_time"]["frequency"]
            }
            self.mongo_obj.storeNewsletterPanel(mongo_data)
            instant["news_letter_status"] = "ready"
            if instant["emitOnSocket"]:
                socketIO.emit('news_letter_status', instant)
                print "Socket call Sent ..."
            else: print "Skipped socket call"
        except Exception:
            print traceback.format_exc()
            

if __name__ == '__main__':
    Accumulator().gm_worker.work()
        
