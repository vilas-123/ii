import json
from copy import deepcopy
import traceback
import gearman
import redis

class FinancialAnalysisAccumulator(object):
    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)

        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=1)
        # self.all_calls_data = {}
        self.total_sources = self.config["research_financial_analysis_sources"]
        self.ttl = 800000
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task("tata_research_financial_analysis_accumulator", self.financialAnalysisAccumulator )

    def financialAnalysisAccumulator(self, gjob, gdata):
        data_dict = json.loads(gdata.data)
        import pdb; pdb.set_trace()

        data = data_dict["data"]
        crawler_type = data_dict["crawler_type"]
        crawler_name = data_dict["crawler_name"]
        timestamp = data_dict["timestamp"]
        socket_id = data_dict["socket_id"]
        unique_id = socket_id + "_" + str(timestamp)
        data_dict["unique_id"] = unique_id

        print "received for ", crawler_name
        redis_data = self.getRedisData(unique_id)
        redis_data[crawler_name] = data
        data_dict[unique_id]["data"] = redis_data
        if len(list(set(self.total_sources)-set(redis_data.keys()))) == 0:
            print ":::--------ALL------->>>"
            data_dict["endmost"] = True
            self.gm_client.submit_job("tata_research_financial_analysis_sender", json.dumps(data_dict), background= True)
            self.redis_obj.delete(unique_id+"_tata_fin_analysis")

        else:
            data_dict["endmost"] = False
            self.gm_client.submit_job("tata_research_financial_analysis_sender", json.dumps(data_dict), background= True)
            print ":::------------------>>>"
            self.redis_obj.setex(unique_id+"_tata_fin_analysis", self.ttl, json.dumps(redis_data))

        return json.dumps({})

    def getRedisData(self, key_in_redis):
        redis_data = {}
        if self.redis_obj.exists(key_in_redis+"_tata_fin_analysis"):
            redis_data = json.loads(self.redis_obj.get(key_in_redis+"_tata_fin_analysis"))
        return redis_data

if __name__ == '__main__':
    FinancialAnalysisAccumulator().gm_worker.work()
