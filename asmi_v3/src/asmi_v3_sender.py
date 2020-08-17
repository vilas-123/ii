import json
import redis
import requests
from copy import deepcopy
from python3_gearman import GearmanClient, GearmanWorker
from socketIO_client import SocketIO
socketIO = SocketIO('localhost', 9054, transports=['websocket'])
class ASMI_v3_ACCUMULATOR_SENDER():
    def __init__(self):
        self.gm_client = GearmanClient(["localhost:4730"])
        self.gm_worker = GearmanWorker(["localhost:4730"])
        self.gm_worker.register_task("asmi_v3_accumulator", self.interface)
        self.call_config = json.loads(self.gm_client.submit_job("config_reader", json.dumps({"config_name": "asmiv3_call_structure_config"})).result)
        self.ttl = 21600   #6 hours
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=1)
        print ("ready to receive ...")

    def getStoredData(self, key_in_redis):
        redis_data = {
            "asmi_v3_data": {},
            "asmi_v3_wigdet_paths_received": [],
            "asmi_v3_wigdet_paths_all": [],
            "asmi_v3_common_filter" : []
        }
        if self.redis_obj.exists(key_in_redis + "_asmi_v3_data_accumualtor"):
            redis_data = json.loads(self.redis_obj.get(key_in_redis+"_asmi_v3_data_accumulator"))
        return redis_data

    def getStoredCall(self, key_in_redis):
        redis_data = {}
        if self.redis_obj.exists(key_in_redis+"_asmi_v3_call_accumualtor"):
            redis_data = json.loads(self.redis_obj.get(key_in_redis+"_asmi_v3_call_accumualtor"))
        return redis_data

    def asmi_v3_senderData(self, instant, redis_data, job_config):
        response = {}

        response["section_filter"] = []
        response["section_data"] = {}
        response["section_data"]["sub_section_data"] = {}
        response["section_data"]["sub_section_data"]["widgets_data"] = []
        response["section_data"]["sub_section_data"]["sub_section_filter"] = []

        response["section_name"] = instant["asmi_v3_job"]["section_name"]
        response["call_type"] = instant.get("call_type", "fresh")
        response["sections_name"] = [instant["asmi_v3_job"]["section_name"]]
        response["sections_present"] = [instant["asmi_v3_job"]["section_name"]]

        response["section_data"]["sub_section_name"] = instant["asmi_v3_job"]["sub_section_name"]
        response["section_data"]["sub_sections_name"] = [instant["asmi_v3_job"]["sub_section_name"]]
        response["section_data"]["sub_sections_present"] = [instant["asmi_v3_job"]["sub_section_name"]]
        response["section_data"]["sub_section_data"]["widgets_name"] = [instant["asmi_v3_job"]["widget_name"]]
        response["section_data"]["sub_section_data"]["widgets_present"] = [instant["asmi_v3_job"]["widget_name"]]

        response["section_data"]["sub_section_data"]["widgets_data"] = self.set_wigdet_data(instant,redis_data,job_config)

        return response

    def set_wigdet_data(self, instant, redis_data, job_config):
        widgets_data = []
        for each_job in job_config:
            id_ = "__".join([each_job["section_name"], each_job["sub_section_name"], each_job["widget_name"]])
            widgets_data.append({
                "widget_name": instant["asmi_v3_job"]["widget_name"],
                "widget_data": redis_data["asmi_v3_data"][id_]["v3_data"],
                "widget_filter": redis_data["asmi_v3_data"][id_].get('filter', []),
                "widget_filter_opt": each_job["filter_opt"],
                "widget_offset": 0
                })
        return widgets_data

    def asmi_v3_sender(self, j_data, data_to_send):
        data_to_send["socket_id"] = j_data["socket_id"]
        data_to_send["account_id"] = j_data["account_id"]
        socketIO.emit('asmi_v3_emit', data_to_send)
        print(json.dumps(data_to_send, indent=4))
        print("SOCKET EMIT")

    def asmi_v3_accumulator(self, instant, job_config, asmi_v3_wigdet_paths):
        accumulated = False
        key_in_redis = instant["asmi_v3_unique_id"]
        section_name = instant["asmi_v3_job"]["section_name"]
        sub_section_name = instant["asmi_v3_job"]["sub_section_name"]
        widget_name = instant["asmi_v3_job"]["widget_name"]
        widget_path = "__".join([section_name, sub_section_name, widget_name])
        redis_data = self.getStoredData(key_in_redis)
        redis_data["asmi_v3_data"].update({widget_path: instant["asmi_v3_data"]})
        redis_data["asmi_v3_wigdet_paths_received"].append(widget_path)
        if not redis_data["asmi_v3_wigdet_paths_all"]:
            redis_data["asmi_v3_wigdet_paths_all"] = asmi_v3_wigdet_paths

        if set(redis_data["asmi_v3_wigdet_paths_received"]) == set(redis_data["asmi_v3_wigdet_paths_all"]):
            accumulated = True
            self.redis_obj.delete(key_in_redis + "_asmi_v3_data_accumualtor")
        else:
            self.redis_obj.setex(key_in_redis + "_asmi_v3_data_accumualtor", self.ttl, json.dumps(redis_data))
        return accumulated, redis_data

    def get_call_schema(self, j_data):
        section_name = j_data["asmi_v3_job"]["section_name"]
        sub_section_name = j_data["asmi_v3_job"].get("sub_section_name", "")
        widget_name = j_data["asmi_v3_job"].get("widget_name", "")
        asmi_v3_wigdet_paths = []
        job_config = deepcopy(self.call_config[section_name])
        if sub_section_name:
            job_config = [w_data for w_data in job_config if w_data['sub_section_name'] == sub_section_name]
        if widget_name:
            job_config = [w_data for w_data in job_config if w_data['widget_name'] == widget_name]

        asmi_v3_wigdet_paths = ["__".join([e["section_name"], e["sub_section_name"], e["widget_name"]]) for e in job_config]
        return job_config, asmi_v3_wigdet_paths

    def structure_job_data(self, each_job, j_data):
        struct_j_data = deepcopy(j_data)
        struct_j_data['asmi_v3_unique_id'] = "_".join([str(v) for v in [j_data["socket_id"], self.counter, j_data["account_id"], j_data["timestamp"]]])
        struct_j_data["asmi_v3_job"] = each_job
        return struct_j_data

    def receptionist(self, j_data):
        j_data['asmi_v3'] = True

    def accumulator_sender(self, j_data):
        # import pdb; pdb.set_trace()
        #self.receptionist(j_data)
        job_config, asmi_v3_wigdet_paths = self.get_call_schema(j_data)
        accumulated, redis_data = self.asmi_v3_accumulator(j_data, job_config, asmi_v3_wigdet_paths)
        if accumulated:
            data_to_send = self.asmi_v3_senderData(j_data, redis_data,job_config)
            self.asmi_v3_sender(j_data, data_to_send)

    def interface(self, _, j_d):
        j_data = json.loads(j_d.data)
        self.accumulator_sender(j_data)
        print ("DONE WITH THE JOB")
        return ""


if __name__ == '__main__':
    obj = ASMI_v3_ACCUMULATOR_SENDER()
    obj.gm_worker.work()


