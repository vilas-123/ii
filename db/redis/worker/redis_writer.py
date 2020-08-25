import redis
import json
import traceback
from python3_gearman import GearmanWorker

class RedisWriter(object):

    def __init__(self):
        self.redis_5_obj = redis.StrictRedis(host='localhost', port=6379, db=5)
        self.redis_1_obj = redis.StrictRedis(host='localhost', port=6379, db=1)
        self.redis_3_obj = redis.StrictRedis(host='localhost', port=6379, db=3)
        self.ttl = 86400
        self.mapper = {
            "storeTabData":self.storeTabData,
            "storeASMIv3StatusData":self.storeASMIv3StatusData,
            "storeASMIv3AccumulatorData": self.storeASMIv3AccumulatorData,
            "deleteTabData":self.deleteTabData,
            "storeAlexaData":self.storeAlexaData,
            "deleteCode":self.deleteCode
        }
        self.gm_worker = GearmanWorker(["localhost:4730"])
        self.gm_worker.register_task("redis_writer", self.interface)
        print ("LOADED")

    def log_traceback(self,ex,ex_traceback = None):
        alert = {
            "alert": " :: REDIS WRITER ERROR :: ",
            "recipients" : ["vishwvir@lightinfosys.com"]
        }
        if ex_traceback is None:
            ex_traceback = ex.__traceback__
        alert["alert"] = alert["alert"] + "".join(traceback.format_exception(ex.__class__, ex, ex_traceback))
        self.gm_client.submit_job("alert_about_issues", json.dumps(alert), background= True)

    def storeTabData(self, parameter_dict):
        print  ("\nSAVING DATA IN REDIS FOR :",parameter_dict["module_name"],"\n")
        status = False
        data_to_store = {   "company_data": parameter_dict.get("company_data",{}),
                            "replica": parameter_dict.get("replica",{}),
                            "company_id" : parameter_dict["company_id"],
                            "crawled_timestamp_dict": parameter_dict.get("crawled_timestamp_dict",{}),
                            "geo_address_data" : parameter_dict.get("geo_address_data",{}),
                        }
        if parameter_dict["module_name"] in ["geographic"]:
            data_to_store["source_link"] = parameter_dict.get("source_link",[])
        try:
            redis_key = str(parameter_dict["company_id"]) + "_" + str(parameter_dict["module_name"])
            self.redis_5_obj.setex(redis_key, self.ttl, json.dumps(data_to_store))
            status = True
        except Exception as e:
            status = False
            self.log_traceback(e)
        return status

    def storeASMIv3StatusData(self, parameter_dict):
        print  ("\nSAVING DATA IN REDIS FOR :")
        status = False
        try:
            redis_key = str(parameter_dict["redis_key"])
            if parameter_dict["method"] == "delete":
                self.redis_3_obj.delete(redis_key)
            else:
                self.redis_3_obj.setex(redis_key, self.ttl, json.dumps(parameter_dict["redis_data"]))
            status = True
        except Exception as e:
            status = False
            self.log_traceback(e)
        return status


    def storeASMIv3AccumulatorData(self, parameter_dict):
        print  ("\nSAVING ASMI v3 DATA IN REDIS")
        status = False
        try:
            redis_key = str(parameter_dict["redis_key"])
            if parameter_dict["method"] == "delete":
                self.redis_1_obj.delete(redis_key)
            else:
                self.redis_1_obj.setex(redis_key, self.ttl, json.dumps(parameter_dict["redis_data"]))
            status = True
        except Exception as e:
            status = False
            self.log_traceback(e)
        return status

    def deleteTabData(self, parameter_dict):
        status = False
        try:
            redis_key = str(parameter_dict.get("company_id","")) + "_" + str(parameter_dict.get("module_name",""))
            if self.redis_5_obj.exists(redis_key):
                self.redis_5_obj.delete(redis_key)
            status = True
        except Exception as e:
            status = False
            self.log_traceback(e)
        return status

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

    def storeAlexaData(self, parameter_dict):
        print  ("\nSAVING DATA IN REDIS FOR :",parameter_dict["module_name"],"\n")
        status = False
        try:
            redis_key = parameter_dict.get("key","")
            if redis_key :
                self.redis_5_obj.setex(redis_key, self.ttl, json.dumps(parameter_dict.get("data",{})))
                status = True
        except Exception as e:
            status = False
            self.log_traceback(e)
        return status

    def deleteCode(self, parameter_dict):
        status = False
        try:
            redis_key = parameter_dict.get("key","")
            if self.redis_5_obj.exists(redis_key):
                self.redis_5_obj.delete(redis_key)
            status = True
        except Exception as e:
            status = False
            self.log_traceback(e)
        return status
if __name__ == '__main__':
    RedisWriter().gm_worker.work()
