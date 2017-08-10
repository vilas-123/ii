import json
import pdb
import sys
from copy import deepcopy
import traceback
import redis
import gearman

class IctAccumulator(object):

    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.ttl = 9999
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=1)
        self.all_calls_data = {}
        self.total_sources = 1
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["ict_accumulator"]), self.IctAccumulator )


    def IctAccumulator(self, gjob, gdata):
        try:
            data_dict = {}
            data_to_send = {}
            print "working........"
            data_dict = json.loads(gdata.data)
            # data = data_dict["data"]
            crawler_type = data_dict["crawler_type"]
            crawler_name = data_dict["crawler_name"]
            fresh_data = data_dict["fresh_data"]
            timestamp = data_dict["timestamp"]
            socket_id = data_dict["socket_id"]
            unique_id = str(socket_id) + "_" + str(timestamp)
            print "Data received from source : ", crawler_name
            redis_data = self.getRedisData(unique_id)

            if unique_id not in self.all_calls_data: self.all_calls_data = redis_data
            if unique_id not in redis_data: redis_data[unique_id] = {}
            if unique_id not in self.all_calls_data:  self.all_calls_data[unique_id] = {}


            redis_data[unique_id][crawler_name] = data_dict
            self.all_calls_data[unique_id][crawler_name] = data_dict
            self.redis_obj.setex("tata_ict", self.ttl, json.dumps(redis_data))
            if len(self.all_calls_data[unique_id].keys()) == self.total_sources:
                data_to_send[unique_id] = self.all_calls_data[unique_id]
                data_to_send["unique_id"] = unique_id
                self.gm_client.submit_job(str(self.worker_names["ict_sender"]), json.dumps(data_to_send), background= True)

        except Exception as e:
            print "\n error in ict Accumulator : ",traceback.format_exc()
        return json.dumps({})

    def getRedisData(self, key_in_redis):
        try:
            redis_data = {}
            if self.redis_obj.exists("tata_ict"):
                redis_data = json.loads(self.redis_obj.get("tata_ict"))
        except Exception as e:
            print "\n error in getRedisData : ",traceback.format_exc()
        return redis_data



if __name__ == '__main__':
    IctAccumulator().gm_worker.work()
