import json
import redis
import gearman
from copy import deepcopy
import traceback

class ProfileFinderAccumulator(object):

    def __init__(self):
        print("Profile Finder Accumulator Running ....!")
        with open("./web/config.json") as filename : self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names : self.worker_names = json.load(worker_names)
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=1)
        self.all_calls_data = {}
        self.total_sources = self.config["profile_sources"]
        self.ttl = 800000
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task("tata_profile_finder_accumulator", self.main )

    def main(self, gjob, gdata):
        data_dict = json.loads(gdata.data)
        data = data_dict["data"]
        crawler_type = data_dict["crawler_type"]
        crawler_name = data_dict["crawler_name"]
        fresh_data = data_dict["fresh_data"]
        unique_id = data_dict["unique_id"]
        redis_data ={}
        try:
            redis_data = self.getRedisData(unique_id)
            if not redis_data: redis_data = {"fresh_data_keys": []}
            if fresh_data:
                if crawler_name not in redis_data["fresh_data_keys"]: redis_data["fresh_data_keys"].append(crawler_name)
            redis_data[crawler_name] = data

            data_dict[unique_id] = deepcopy(redis_data)
            data_dict["unique_id"] = unique_id
            print "\t"+ crawler_name + " Remaining: ",  list(set(self.total_sources) - set(redis_data.keys()))
            if len(list(set(self.total_sources)-set(redis_data))) == 0:
                data_dict["endmost"] = True
                self.gm_client.submit_job("tata_profile_finder_sender", json.dumps(deepcopy(data_dict)), background= True)
                print "Deleting redis_data...", unique_id
                self.redis_obj.delete(unique_id)
                print ":::-------ALL------->>>",unique_id
            else:
                self.redis_obj.setex(unique_id, self.ttl, json.dumps(redis_data))
        except Exception as e:
            print traceback.format_exc()
        self.redis_obj.setex("tata_profile_finder", self.ttl, json.dumps(redis_data))
        return json.dumps({})

    def getRedisData(self, key_in_redis):
        redis_data = {}
        if self.redis_obj.exists(key_in_redis):
            redis_data = json.loads(self.redis_obj.get(key_in_redis))
        return redis_data

if __name__ == '__main__':
    ProfileFinderAccumulator().gm_worker.work()
