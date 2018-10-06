import json
import redis
from python3_gearman import GearmanWorker,GearmanClient

class RedisReader(object):

    def __init__(self):
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=5)
        self.gm_worker = GearmanWorker(["localhost:4730"])
        self.gm_client = GearmanClient(["localhost:4730"])
        self.gm_worker.register_task("redis_reader", self.interface)
        self.mapper = {
            "getTabData":self.getTabData,
        }
        print ("Loaded")

    def getTabData(self,parameter_dict):
        print ("JOB RECEIVED")
        redis_data = {}
        redis_key = parameter_dict["redis_key"]
        try:
            if self.redis_obj.exists(redis_key):
                redis_data = json.loads(self.redis_obj.get(redis_key).decode('utf-8'))
        except Exception as e:
            print ("Error :" ,e)
        print ("DONE WITH THE JOB")
        return redis_data

    def interface(self,_,gd):
        print ("RECEIVED")
        status = False
        try:
            instant = json.loads(gd.data)
            status = self.mapper[instant["operation"]](instant)
        except Exception as e:
            self.log_traceback(e)
        print ("DONE WITH " + str(instant["operation"]) + " JOB.")
        return json.dumps(status)

if __name__ == '__main__':
    RedisReader().gm_worker.work()
