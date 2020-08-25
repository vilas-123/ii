import json
import redis
from python3_gearman import GearmanWorker,GearmanClient

class RedisReader(object):

    def __init__(self):
        self.redis_5_obj = redis.StrictRedis(host='localhost', port=6379, db=5)
        self.redis_3_obj = redis.StrictRedis(host='localhost', port=6379, db=3)
        self.redis_1_obj = redis.StrictRedis(host='localhost', port=6379, db=1)
        self.gm_worker = GearmanWorker(["localhost:4730"])
        self.gm_client = GearmanClient(["localhost:4730"])
        self.gm_worker.register_task("redis_reader", self.interface)
        self.mapper = {
            "getTabData":self.getTabData,
            "getRedis1KeyData":self.getRedis1KeyData,
            'getASMI_v3_status' :self.getASMI_v3_status
        }
        print ("Loaded")

    def getTabData(self,parameter_dict):
        print ("JOB RECEIVED")
        redis_data = {}
        redis_key = parameter_dict["redis_key"]
        try:
            if self.redis_5_obj.exists(redis_key):
                redis_data = json.loads(self.redis_5_obj.get(redis_key).decode('utf-8'))
        except Exception as e:
            print ("Error :" ,e)
        print ("DONE WITH THE JOB")
        return redis_data

    def getASMI_v3_status(self,parameter_dict):
        print('JOB RECEIVED')
        redis_data = {}
        redis_key = parameter_dict["redis_key"]
        try:
            if self.redis_3_obj.exists(redis_key):
                redis_data = json.loads(self.redis_3_obj.get(redis_key).decode('utf-8'))
        except Exception as e:
            print ("Error :" ,e)
        print ("DONE WITH THE JOB")
        return redis_data

    def getRedis1KeyData(self,parameter_dict):
        print('JOB RECEIVED')
        redis_data = []
        redis_key = parameter_dict["redis_key"]
        try:
            if self.redis_1_obj.exists(redis_key):
                redis_data = json.loads(self.redis_1_obj.get(redis_key).decode('utf-8'))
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
