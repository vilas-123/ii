import redis
import json
from common.crawl_status_provider import retreiveCrawlStatus
import traceback

class PlatfromCacheDb(object):

    def __init__(self):
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=5)
        self.ttl = 86400


    def storeTabData(self, tab_name, company_id, old_format, replica, crawled_timestamp_dict, source_link = []):
        data_to_store = {   "company_data": old_format,
                            "replica": replica,
                            "company_id" : company_id,
                            "crawled_timestamp_dict": crawled_timestamp_dict
                        }
        if tab_name in ["geographic"]:
            data_to_store["source_link"] = source_link
        try:
            redis_key = str(company_id) + "_" + str(tab_name)
            self.redis_obj.setex(redis_key, self.ttl, json.dumps(data_to_store))
        except Exception as e:
            print "Exception in storeTabData: ", e


    def getTabData(self, tab_name, company_id):

        redis_data = {}
        redis_key = str(company_id) + "_" + str(tab_name)
        try:
            if self.redis_obj.exists(redis_key):
                redis_data = json.loads(self.redis_obj.get(redis_key))
        except Exception as e:
            print "Exception in getTabData: ", e

        if redis_data and "crawled_timestamp_dict" in redis_data:
            for k, v in redis_data["crawled_timestamp_dict"].items():
                temp_dict = {"crawled_timestamp": v}
                redis_data["crawled_timestamp_dict"][k] = retreiveCrawlStatus(temp_dict, k, tab_name)

        return redis_data

    def getTabDataResearch(self, tab_name, company_id):
        
        redis_data = {}
        redis_key = str(company_id) + "_" + str(tab_name)
        try:
            if self.redis_obj.exists(redis_key):
                redis_data = json.loads(self.redis_obj.get(redis_key))
        except Exception as e:
            print "Exception in getTabData: ", e

        # import pdb; pdb.set_trace()
        try:
            if redis_data and "crawled_timestamp_dict" in redis_data:
                # new_tab_name = redis_data["company_data"]["source_specifier"]
                for k, v in redis_data["crawled_timestamp_dict"].items():
                    temp_dict = {"crawled_timestamp": v}
                    redis_data["crawled_timestamp_dict"][k] = retreiveCrawlStatus(temp_dict, k, tab_name.split("_")[0])
        except Exception as e:
            print "Exception in getTabData: ", e, traceback.format_exc()
        return redis_data

    def deleteTabData(self, company_id, tab_name):
        redis_key = str(company_id) + "_" + str(tab_name)

        if self.redis_obj.exists(redis_key):
            self.redis_obj.delete(redis_key)
