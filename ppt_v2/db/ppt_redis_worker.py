import json, redis, gearman
import traceback

class RedisReadWrite(object):
    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.gm_worker = gearman.GearmanWorker([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker.register_task("tata_ppt_redis", self.run)
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=15)
        self.ttl = 88000
        self.functionCall = {
            "getRedisKeys" : self.getRedisKeys,
            "setRedisData" : self.setRedisData,
            "getCompanyRedisData" : self.getCompanyRedisData,
            "getKeyRedisData":self.getKeyRedisData,
            "deleteRedisData" : self.deleteRedisData,
            # "setGenerateStatus": self.setPptStatus,
            # "getGenerateStatus":self.getPptStatus
        }
    
    def getRedisKeys(self, gm_data):
        redis_keys = []
        company_id = gm_data.get("company_id", "")
        try:
            if company_id:
                redis_keys = self.redis_obj.keys(pattern = company_id)
            else:
                print ("\nunable to get redis keys, company id missing.")
        except Exception:
            print ("ERROR in getRedisKeys : ",traceback.format_exc())
        return redis_keys
    
    def setRedisData(self, gm_data):
        company_id = gm_data.get("company_id", "")
        data_to_save = gm_data.get("data_to_save",{})
        try:
            if company_id and data_to_save:
                self.redis_obj.setex(company_id, self.ttl, json.dumps(data_to_save))
            else:
                print ("\ndata not saved in redis, one or more required parameters missing.\ncompany_id : ",company_id,"tab_lable : ",tab_lable,"data_to_save : ",data)
        except Exception:
            print ("ERROR in setRedisData : ",traceback.format_exc())
            
    def getCompanyRedisData(self, gm_data):
        output = {}
        company_id = gm_data.get("company_id", "")
        try:
            if company_id:
                output = json.loads(self.redis_obj.get(company_id))
            else:
                print ("\nunable to get redis data, company id missing.")
        except Exception:
            print ("ERROR in getCompanyRedisData : ",traceback.format_exc())
        return output
    
    # def setPptStatus(self,gm_data):
    #     company_id = gm_data.get("company_id", "")
    #     try:
    #         if company_id:
    #             self.redis_obj.setex(company_id+"generate_status", self.ttl,True)
    #     except Exception as e:
    #         print (e)
    # 
    # def getPptStatus(self,gm_data):
    #     generate_status =  False
    #     company_id = gm_data.get("company_id", "")
    #     try:
    #         if company_id:
    #             if self.redis_obj.exists(company_id + "generate_status"):
    #                 generate_status = self.redis_obj.get(company_id + "generate_status")           
    #     except Exception:
    #         print (e)
    #     return generate_status

    def deleteRedisData(self, gm_data):
        company_id = gm_data.get("company_id", "")
        try:
            if company_id:
                self.redis_obj.delete(company_id)
                print ("clearing data from redis for id : ",company_id)
            else:
                print ("\ndata not from redis, company_id missing.")
        except Exception:
            print ("ERROR in setRedisData : ",traceback.format_exc())
    
    def getKeyRedisData(self, gm_data):
        output = {}
        company_id = gm_data.get("company_id", "")       
        try:
            redis_keys = self.getRedisKeys(gm_data)
            if company_id in redis_keys:
                output = json.loads(self.redis_obj.get(company_id))
            else:
                print( "\nunable to get redis data, company id not found in redis.")
        except Exception:
            print ("ERROR in getCompanyRedisData : ",traceback.format_exc())
        return output

    def run(self, gearman_job, gearman_data):
        gm_data = json.loads(gearman_data.data)
        worker_function = gm_data.get("worker_function","")
        output = {"result" : None}
        try:
            if worker_function:
                output["result"] = self.functionCall[worker_function](gm_data)
        except Exception:
            print ("ERROR in redis worker",traceback.format_exc())
        return json.dumps(output)
        
        
    
if __name__ == '__main__':
    print ("working ...")
    RedisReadWrite().gm_worker.work()
    
