import json
import redis
import gearman
from common.mongo_get_store import MongoGetStore
from helper.filter import merger, mergeCaller, vascodafrog, specialMerger
from fuzzywuzzy.fuzz import ratio as similarity_ratio
from helper.multijob import Multitasker
from helper.cleaner import Cleaner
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
            data_dict = json.loads(gdata.data)
            timestamp = data_dict["timestamp"]
            socket_id = data_dict["uId"]
            unique_id = socket_id + "_" + str(timestamp)
            redis_data = self.getRedisData(unique_id)

            if unique_id not in self.all_calls_data: self.all_calls_data = redis_data
            if unique_id not in redis_data: redis_data[unique_id] = {  }
            if unique_id not in self.all_calls_data:  self.all_calls_data[unique_id] = { }

            redis_data[unique_id].update(data_dict["search_resources"])
            self.all_calls_data[unique_id].update(data_dict["search_resources"])
            print "Total: ", len(self.total_sources), self.all_calls_data[unique_id].keys(), list(set(self.total_sources) - set(self.all_calls_data[unique_id].keys()))
            if len(list(set(self.total_sources)-set(self.all_calls_data[unique_id]))) == 0:
                data_dict["search_resources"] = self.all_calls_data[unique_id]
                self.gm_client.submit_job(str(self.worker_names["finalizer"]), json.dumps(data_dict), background= True)
                print " >> Request Forwarded >> "
            self.redis_obj.setex("tata_search_result", self.ttl, json.dumps(redis_data))
        except Exception as e:
            print e
        return json.dumps({})

    def getRedisData(self, key_in_redis):
        redis_data = {}
        if self.redis_obj.exists("tata_search_result"):
            redis_data = json.loads(self.redis_obj.get("tata_search_result"))

        return redis_data

if __name__ == '__main__':
    obj = SearchListAccumulator()
    print "search list SearchListAccumulator listening..."
    obj.gm_worker.work()
