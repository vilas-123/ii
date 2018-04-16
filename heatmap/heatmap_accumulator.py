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
        self.bot_sources = ["heatmap_excel", "heatmap_sfdc"]
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task("tata_heatmap_accumulator", self.main)
        self.all_calls_data={}
        self.key_people_flag, self.geographic_flag, self.overview_flag, self.ict_flag = False, False, False, False

    def main(self,g_j,g_d):
        instant = json.loads(g_d.data)
        unique_id = instant["unique_id"]
        crawler_data =  instant["data"]
        crawler_name = instant["crawler_name"]
        channel = instant["channel"]
        instant["endmost"] = False
        comp_name = instant["company_data"][0]["company_name"]
        dependent_sources = instant.get("dependent_sources",[])
        print "-----CALL RECEIVED FOR -------",unique_id," :: ",crawler_name
        self.all_calls_data.setdefault(unique_id, self.getRedisData(unique_id))["data"].update({crawler_name:crawler_data})
        instant[unique_id] = self.all_calls_data[unique_id]

        if crawler_name == 'heatmap_excel':
            self.all_calls_data[unique_id]['outer_main_keys'] = deepcopy(instant)
        #     if "overview" in dependent_sources: self.overview_flag = True
        #     if "geographic" in dependent_sources: self.geographic_flag = True
        #     if "ict" in dependent_sources: self.ict_flag = True
        #
        # if crawler_name == 'heatmap_sfdc':
        #     if "key_people" in dependent_sources: self.key_people_flag = True

        if channel in ["SFB","sfb_online"]:
            self.bot_sources.extend(dependent_sources)
            # if self.key_people_flag: self.bot_sources.append('key_people')
            # if self.overview_flag: self.bot_sources.append('overview')
            # if self.geographic_flag: self.bot_sources.append('geographic')
            # if self.ict_flag: self.bot_sources.append('ict')
            print "\tRemaining: ", list(set(self.bot_sources)-set(self.all_calls_data[unique_id]["data"].keys()))
            if len(list(set(self.bot_sources)-set(self.all_calls_data[unique_id]["data"].keys()))) == 0:
                print "\n\n---------- ALL --------",unique_id
                data_to_send = self.getSenderData(unique_id,instant)
                self.gm_client.submit_job("tata_heatmap_sender", json.dumps(data_to_send), background=True)
                del self.all_calls_data[unique_id]
                # self.key_people_flag, self.geographic_flag, self.overview_flag, self.ict_flag = False, False, False, False
                self.bot_sources = ["heatmap_excel", "heatmap_sfdc"]

        elif channel not in ["SFB","sfb_online"]:
            # if self.key_people_flag: self.total_sources.append('key_people')
            # if self.geographic_flag: self.total_sources.append('geographic')
            # if self.overview_flag: self.total_sources.append('overview')
            # if self.ict_flag: self.total_sources.append('ict')

            if len(list(set(self.total_sources)-set(self.all_calls_data[unique_id]["data"].keys()))) == 0:
                print "\n\n---------- ALL --------",unique_id
                instant["endmost"] = True
                self.gm_client.submit_job("tata_heatmap_sender", json.dumps(instant), background=True)
                del self.all_calls_data[unique_id]
                # self.key_people_flag, self.geographic_flag, self.overview_flag = False, False, False
                # self.total_sources = self.config["heatmap_sources"]
            elif not instant["endmost"]:
                self.gm_client.submit_job("tata_heatmap_sender", json.dumps(instant), background= True)
                print ":::call sent--------------->>>"

        self.setRedisData(self.all_calls_data.get(unique_id,{"data":{}}),unique_id)
        return ""

    def getRedisData(self, key_in_redis):
        redis_data = {"data":{}}
        try:
            if self.redis_obj.exists("tata_heatmap_accumulator"):
                redis_data_temp = json.loads(self.redis_obj.get("tata_heatmap_accumulator"))
                redis_data =  redis_data_temp[key_in_redis] if key_in_redis in redis_data_temp else redis_data
                del redis_data_temp
        except Exception:
            print "Exception in getRedisData",traceback.format_exc()
        return redis_data

    def setRedisData(self,redis_data,key_in_redis):
        try:
            redis_data_temp = {}
            if self.redis_obj.exists("tata_heatmap_accumulator"):
                redis_data_temp = json.loads(self.redis_obj.get("tata_heatmap_accumulator"))
            redis_data_temp[key_in_redis] = redis_data
            self.redis_obj.setex("tata_heatmap_accumulator", self.ttl, json.dumps(redis_data_temp))
            del redis_data_temp
        except Exception:
            print "Exception in setRedisData",traceback.format_exc()

    def getSenderData(self,unique_id,current_data):
        data_to_send = deepcopy(self.all_calls_data[unique_id]['outer_main_keys'])
        data_to_send[unique_id] = deepcopy(current_data[unique_id])
        data_to_send["endmost"] = True
        delete_keys = ['req_obj_iv','req_obj_kable','req_obj_discover','req_obj_agent3','dependent_sources','data']
        for key in delete_keys:
            if key in data_to_send:
                del data_to_send[key]
        return data_to_send


if __name__ == '__main__':
    Accumulator().gm_worker.work()
