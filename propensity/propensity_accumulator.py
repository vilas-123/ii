import json
import redis
import traceback
from copy import deepcopy
from gearman import GearmanWorker, GearmanClient

class PropensityAccumulator(object):

    def __init__(self, ):
        self.gm_worker = GearmanWorker(["localhost:4730"])
        self.gm_client = GearmanClient(["localhost:4730"])
        self.gm_worker.register_task("propensity_page_accumulator", self.propensity_accumulator)
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=1)
        self.ttl = 800000
        self.total_sources = ["marketing_touch_data","sfdc_widgets"]

    def propensity_accumulator(self, gjob, gdata):
        try:
            functionality_name = "propensity_page"
            data_dict = json.loads(gdata.data)
            timestamp = data_dict["timestamp"]
            socket_id = data_dict["uId"]
            unique_id = functionality_name + "_" + socket_id + "_" + str(timestamp)
            redis_data = self.getRedisData(unique_id)
            redis_data.update(data_dict["propensity_data"])
            print "Received: ", data_dict["propensity_data"].keys(), "\tRemaining: ", list(set(self.total_sources)-set(redis_data))
            if len(list(set(self.total_sources)-set(redis_data))) == 0:
                data_dict["propensity_data"] = deepcopy(redis_data)
                self.gm_client.submit_job("propensity_page_sender", json.dumps(data_dict), background=True)
                print "Deleting redis_data...", unique_id
                self.redis_obj.delete(unique_id)
                print " >> Request Forwarded >> \n\n"
            else:
                self.redis_obj.setex(unique_id, self.ttl, json.dumps(redis_data))
        except Exception as e:
            print "Error in propensity_accumulator:\n", traceback.format_exc(),e
        return json.dumps({})

    def getRedisData(self, key_in_redis):
        redis_data = {}
        if self.redis_obj.exists(key_in_redis):
            redis_data = json.loads(self.redis_obj.get(key_in_redis))
        return redis_data

if __name__ == '__main__':
    obj = PropensityAccumulator()
    print "Witing for call.."
    obj.gm_worker.work()
