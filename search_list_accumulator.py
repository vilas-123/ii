import json
import redis
import gearman
from common.mongo_get_store import MongoGetStore
from helper.filter import merger, mergeCaller, vascodafrog, specialMerger
from fuzzywuzzy.fuzz import ratio as similarity_ratio
from helper.multijob import Multitasker
from helper.cleaner import Cleaner
from copy import deepcopy
import base64
import pickle
import re

class SearchListAccumulator(object):

    def __init__(self, ):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["search_list_accumulator"]), self.searchListAccumulator)
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=1)
        self.all_calls_data = {}
        self.ttl = 800000
        self.total_sources = self.config["search_list_sources"]


    def searchListAccumulator(self, gjob, gdata):
        try:
            functionality_name = "tata_search_result"
            data_dict = json.loads(gdata.data)
            timestamp = data_dict["timestamp"]
            socket_id = data_dict["uId"]
            unique_id = functionality_name + "_" + socket_id + "_" + str(timestamp)
            redis_data = self.getRedisData(unique_id)
            # if unique_id not in self.all_calls_data: self.all_calls_data = redis_data
            # if unique_id not in redis_data: redis_data[unique_id] = {  }
            # if unique_id not in self.all_calls_data:  self.all_calls_data[unique_id] = { }

            redis_data.update(data_dict["search_resources"])
            # self.all_calls_data[unique_id].update(data_dict["search_resources"])
            # print len(self.total_sources), redis_data.keys()
            print data_dict['company_name'], "Remaining: ",  list(set(self.total_sources) - set(redis_data.keys()))
            if len(list(set(self.total_sources)-set(redis_data))) == 0:
                data_dict["search_resources"] = deepcopy(redis_data)
                self.gm_client.submit_job(str(self.worker_names["finalizer"]), json.dumps(data_dict), background= True)
                print "Deleting redis_data..." , unique_id
                self.redis_obj.delete(unique_id)
                print " >> Request Forwarded >> "
            else:
                self.redis_obj.setex(unique_id, self.ttl, json.dumps(redis_data))
            print "------"
        except Exception as e:
            print e
        return json.dumps({})

    def getRedisData(self, key_in_redis):
        redis_data = {}
        # if self.redis_obj.exists("tata_search_result"):
        #     redis_data = json.loads(self.redis_obj.get("tata_search_result"))
        if self.redis_obj.exists(key_in_redis):
            redis_data = json.loads(self.redis_obj.get(key_in_redis))
        return redis_data

if __name__ == '__main__':
    obj = SearchListAccumulator()
    print "search list SearchListAccumulator listening..."
    obj.gm_worker.work()
