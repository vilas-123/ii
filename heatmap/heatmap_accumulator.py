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
        self.key_people_flag, self.geographic_flag, self.overview_flag = False, False, False

    def main(self,g_j,g_d):
        instant = json.loads(g_d.data)
        unique_id = instant["unique_id"]
        crawler_data =  instant["data"]
        crawler_name = instant["crawler_name"]
        channel = instant["channel"]
        comp_name = instant["company_data"][0]["company_name"]
        print "-----CALL RECEIVED FOR -------",crawler_name
        self.all_calls_data.setdefault(unique_id, self.getRedisData(unique_id))["data"].update({crawler_name : crawler_data})
        instant[unique_id] = self.all_calls_data[unique_id]

        if crawler_name == 'heatmap_excel':
            if not crawler_data or not crawler_data[0]['hq_region'] or not crawler_data[0]['industry']:
                self.overview_flag = True
            if not crawler_data or not crawler_data[0]['global_footprint'] or not crawler_data[0]['client_sites']:
                self.geographic_flag = True

        if crawler_name == 'heatmap_sfdc':
            if not crawler_data or not crawler_data[0].get("Contacts",{}):
                self.key_people_flag = True
                if channel in ["SFB","sfb_online"]:
                    self.bot_sources.append('key_people')
                    data_to_send = deepcopy(instant)
                    delete_keys = ['crawler_type','sfdc_flag','crawler_name','data']
                    for key in delete_keys:
                        if key in data_to_send:
                            del data_to_send[key]
                    data_to_send['classifier'] = "people"
		    data_to_send["ppt_found"] = False
	            data_to_send["feedback_flag"] = False
                    self.gm_client.submit_job("tata_people", json.dumps(data_to_send), background = True)
                    print "calling key people worker"

        if channel in ["SFB","sfb_online"]:
            if len(list(set(self.bot_sources)-set(self.all_calls_data[unique_id]["data"].keys()))) == 0:
               print "\n\n---------- ALL --------",unique_id
	       print json.dumps(instant,indent=4)
               instant["endmost"] = True
               self.gm_client.submit_job("tata_heatmap_sender", json.dumps(instant), background=True)
               del self.all_calls_data[unique_id]

        elif channel not in ["SFB","sfb_online"]:
            if not any([self.overview_flag, self.geographic_flag, self.key_people_flag]):
                if len(list(set(self.total_sources)-set(self.all_calls_data[unique_id]["data"].keys()))) == 0:
                    print "\n\n---------- ALL --------",unique_id
                    instant["endmost"] = True
                    self.gm_client.submit_job("tata_heatmap_sender", json.dumps(instant), background=True)
                    del self.all_calls_data[unique_id]
                    self.key_people_flag, self.geographic_flag, self.overview_flag = False, False, False

            if any([self.overview_flag, self.geographic_flag, self.key_people_flag]):
                if self.key_people_flag: self.total_sources.append('key_people')
                if self.geographic_flag: self.total_sources.append('geographic')
                if self.overview_flag: self.total_sources.append('overview')

                if len(list(set(self.total_sources)-set(self.all_calls_data[unique_id]["data"].keys()))) == 0:
                    print "\n\n---------- ALL --------",unique_id
                    instant["endmost"] = True
                    self.gm_client.submit_job("tata_heatmap_sender", json.dumps(instant), background=True)
                    del self.all_calls_data[unique_id]
                    self.key_people_flag, self.geographic_flag, self.overview_flag = False, False, False
                    self.total_sources = self.config["heatmap_sources"]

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


if __name__ == '__main__':
    Accumulator().gm_worker.work()
