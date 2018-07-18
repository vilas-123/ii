import json
import traceback
import redis
import gearman
from copy import deepcopy

class Accumulator(object):
    def __init__(self):
        print("HEATMAP ACCUMULATOR Listining.............!!!")
        with open("./web/config.json") as filename: self.config = json.load(filename)
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=1)
        self.ttl = 800000
        self.total_sources = self.config["heatmap_sources"]
        self.redis_sources = ["recent_development", "key_people", "ict", "geographic", "overview", "heatmap_receiver"]
        self.total_sources.append('heatmap_receiver')
        self.bot_sources = ["heatmap_excel", "heatmap_sfdc"]
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task("tata_heatmap_accumulator", self.main)
        self.functionality_name = "tata_heatmap_accumulator"

    def main(self,g_j,g_d):
        instant = json.loads(g_d.data)
        unique_id = instant["unique_id"]
        crawler_data =  instant["data"]
        crawler_name = instant["crawler_name"]
        channel = instant["channel"]
        instant["endmost"] = False
        comp_name = instant["company_data"][0]["company_name"]
        dependent_sources = instant.get("dependent_sources",[])
        redis_key = self.functionality_name + "_" + unique_id
        print "-----CALL RECEIVED FOR -------",unique_id," :: ",crawler_name

        redis_data = self.getRedisData(redis_key)
        if dependent_sources: redis_data["dependent_sources"].extend(dependent_sources)
        # import pdb; pdb.set_trace()
        redis_data["data"].update({crawler_name:crawler_data})
        instant[unique_id] = deepcopy(redis_data)

        if crawler_name == 'heatmap_excel':
            redis_data['outer_main_keys'] = deepcopy(instant)

        if channel in ["SFB","sfb_online"]:
            # self.bot_sources.extend(dependent_sources)
            # print "\tRemaining: ", list(set(self.bot_sources) - set(redis_data["data"].keys()))
            if len(list(set(redis_data["dependent_sources"]) - set(redis_data["data"].keys()))) == 0:
                print "\n\n---------- ALL --------",unique_id
                data_to_send = self.getSenderData(unique_id,instant, redis_data)
                self.gm_client.submit_job("tata_heatmap_sender", json.dumps(data_to_send), background=True)
                print "Deleting redis_data...", redis_key
                self.redis_obj.delete(redis_key)
                # self.bot_sources = ["heatmap_excel", "heatmap_sfdc"]
            else:
                self.setRedisData(redis_data,redis_key)

        elif channel not in ["SFB","sfb_online"]:
            if "heatmap_receiver" in redis_data['data']:
                    
                if len(set(self.total_sources)-set(redis_data["data"].keys())) == 0:
                    print "\n\n---------- ALL --------",unique_id
                    instant["endmost"] = True
                    self.gm_client.submit_job("tata_heatmap_sender", json.dumps(instant), background=True)
                    del instant[unique_id]["data"]["heatmap_receiver"]
                    print "Deleting redis_data...", redis_key
                    self.redis_obj.delete(redis_key)
                
                elif not redis_data['data']["heatmap_receiver"]:
                    del instant[unique_id]["data"]["heatmap_receiver"]
                    self.gm_client.submit_job("tata_heatmap_sender", json.dumps(instant), background= True)
                    print ":::call sent--------------->>>"
                    self.setRedisData(redis_data,redis_key)
                
                elif len(set(self.redis_sources)-set(redis_data["data"].keys())) == 0:
                    print "\n\n---------- ALL --------",unique_id
                    del instant[unique_id]["data"]["heatmap_receiver"]
                    print "Deleting redis_data...", redis_key
                    self.redis_obj.delete(redis_key)
                else:
                    self.setRedisData(redis_data,redis_key)
                    
            else:
                self.setRedisData(redis_data,redis_key)
                
        return ""

    def getRedisData(self, key_in_redis):
        redis_data = {"data":{}, "dependent_sources":["heatmap_excel", "heatmap_sfdc"]}
        try:
            if self.redis_obj.exists(key_in_redis):
                redis_data = json.loads(self.redis_obj.get(key_in_redis))
        except Exception:
            print "Exception in getRedisData",traceback.format_exc()
        return redis_data

    def setRedisData(self,redis_data,key_in_redis):
        if "data" not in redis_data: redis_data = {"data":{}}
        try:
            self.redis_obj.setex(key_in_redis, self.ttl, json.dumps(redis_data))
        except Exception:
            print "Exception in setRedisData",traceback.format_exc()

    def getSenderData(self,unique_id,current_data, redis_data):
        data_to_send = deepcopy(redis_data['outer_main_keys'])
        data_to_send[unique_id] = deepcopy(current_data[unique_id])
        data_to_send["endmost"] = True
        delete_keys = ['req_obj_iv','req_obj_kable','req_obj_discover','req_obj_agent3','dependent_sources','data']
        for key in delete_keys:
            if key in data_to_send:
                del data_to_send[key]
        return data_to_send


if __name__ == '__main__':
    Accumulator().gm_worker.work()
