import json
from copy import deepcopy
from python3_gearman import GearmanClient, GearmanWorker


class ASMI_v3_ACCUMULATOR():
    def __init__(self):
        self.gm_client = GearmanClient(["localhost:4730"])
        self.gm_worker = GearmanWorker(["localhost:4730"])
        self.gm_worker.register_task("asmi_v3_accumulator", self.accumulator_interface)
        self.call_config = json.loads(self.gm_client.submit_job("config_reader", json.dumps({"config_name": "asmiv3_call_structure_config"})).result)
        print ("ready to receive ...")

    def getStoredData(self, key_in_redis):
        redis_data = {
            "asmi_v3_data": {},
            "asmi_v3_job": {},
            "asmi_v3_receiver": False,
            "asmi_v3_call_type": "",
            "sub_sections_name" : [],
            "asmi_v3_widgets_path_received": [],
            "asmi_v3_widgets_path": [],
            "asmi_v3_common_filter": [],
        }
        redis_data_ = json.loads(self.gm_client.submit_job("redis_reader", json.dumps({
            "operation": 'getRedisData',
            "expected_format": {},
            "redis_db": "1",
            "redis_key": key_in_redis,
            }), background=False).result)
        if redis_data_:
            redis_data = redis_data_
        return redis_data

    def asmi_v3_sender(self, j_data, redis_data):
        data_to_send = {}
        data_to_send["socket_id"] = j_data["socket_id"]
        data_to_send["asmi_v3_unique_id"] = j_data["asmi_v3_unique_id"]
        data_to_send["account_id"] = j_data["account_id"]
        data_to_send["asmi_v3_job"] = redis_data["asmi_v3_job"]
        data_to_send["asmi_v3_call_type"] = redis_data["asmi_v3_call_type"]
        data_to_send["redis_data"] = redis_data
        self.gm_client.submit_job("asmi_v3_sender", json.dumps(data_to_send), background=True)
        # print(json.dumps(data_to_send, indent=4))
        print("SOCKET EMIT")

    def asmi_v3_accumulator(self, instant):
        accumulated = False
        data_key_in_redis = instant["asmi_v3_unique_id"] + "_asmi_v3_data_accumualtor"
        # status_key_in_redis = instant["account_id"] + "__asmi_v3_status_data"
        section_name = instant["asmi_v3_job"]["section_name"]
        sub_section_name = instant["asmi_v3_job"].get("sub_section_name", "")
        widget_name = instant["asmi_v3_job"].get("widget_name", "")

        redis_data = self.getStoredData(data_key_in_redis)
        if instant.get("asmi_v3_receiver", False):
            redis_data["asmi_v3_receiver"] = True
            redis_data["asmi_v3_job"] = instant["asmi_v3_job"]
            redis_data["asmi_v3_widgets_path"] = instant["asmi_v3_widgets_path"]
            redis_data["sub_sections_name"] = instant["sub_sections_name"]
            redis_data["asmi_v3_call_type"] = instant["asmi_v3_call_type"]

        else:
            widget_path = "__".join([section_name, sub_section_name, widget_name])
            redis_data["asmi_v3_data"].update({widget_path: instant["asmi_v3_data"]})
            redis_data["asmi_v3_widgets_path_received"].append(widget_path)

        if set(redis_data["asmi_v3_widgets_path_received"]) == set(redis_data["asmi_v3_widgets_path"]) and redis_data["asmi_v3_receiver"]:
            accumulated = True
            self.gm_client.submit_job("redis_writer", json.dumps({
                "operation": 'storeDataInRedis',
                "redis_db": "1",
                "redis_key": data_key_in_redis,
                "method": "delete"
                }), background=False)
        else:
            self.gm_client.submit_job("redis_writer", json.dumps({
                "operation": 'storeDataInRedis',
                "redis_db": "1",
                "redis_key": data_key_in_redis,
                "method": "save",
                "redis_data": redis_data
                }), background=False)
        return accumulated, redis_data

    def accumulator_interface(self, _, j_d):
        j_data = json.loads(j_d.data)
        redis_data = []
        # print(json.dumps(j_data["asmi_v3_job"],indent =4))
        accumulated, redis_data = self.asmi_v3_accumulator(j_data)
        if accumulated:
            self.asmi_v3_sender(j_data, redis_data)
        print ("DONE WITH THE JOB")
        return ""


if __name__ == '__main__':
    obj = ASMI_v3_ACCUMULATOR()
    obj.gm_worker.work()


