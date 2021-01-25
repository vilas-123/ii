import json
from copy import deepcopy
from python3_gearman import GearmanClient, GearmanWorker
from socketIO_client import SocketIO
socketIO = SocketIO('localhost', 9054, transports=['websocket'])
class ASMI_v3_SENDER():
    def __init__(self):
        self.gm_client = GearmanClient(["localhost:4730"])
        self.gm_worker = GearmanWorker(["localhost:4730"])
        self.gm_worker.register_task("asmi_v3_sender", self.sender_interface)
        self.call_config = json.loads(self.gm_client.submit_job("config_reader", json.dumps({"config_name": "asmiv3_call_structure_config"})).result)
        print ("ready to receive ...")

    def getSetStoredStatus(self, j_data, method="Get", set_redis_data=[]):
        redis_data = {}
        if method == "Get":
            redis_data = json.loads(self.gm_client.submit_job("redis_reader", json.dumps({
                "operation": 'getRedisData',
                "expected_format": {},
                "redis_db" : "3",
                "redis_key": j_data["account_id"] + '__asmi_v3_status_data'
                }), background=False).result)
            if j_data["asmi_v3_job"]["section_name"] not in redis_data:
                redis_data[j_data["asmi_v3_job"]["section_name"]] = {
                        "sub_sections_name": [],
                        "sub_sections_present": [],
                        "operated": False
                        }
        if method == "Set":
            self.gm_client.submit_job("redis_writer", json.dumps({
                "operation": "storeDataInRedis",
                "redis_db": "3",
                "method": "save",
                "redis_key": j_data["account_id"] + '__asmi_v3_status_data',
                "redis_data": set_redis_data
                }), background=True)
        return redis_data

    def get_job_config(self, j_data):
        section_name = j_data["asmi_v3_job"]["section_name"]
        sub_section_name = j_data["asmi_v3_job"]["sub_section_name"]
        widget_name = j_data["asmi_v3_job"]["widget_name"]

        job_config = deepcopy(self.call_config[section_name])
        if j_data["asmi_v3_call_type"] == "section_fresh_job":
            sub_section_name, widget_name = self.apply_section_fresh_job_rule(j_data,section_name,sub_section_name, widget_name)
            j_data["asmi_v3_job"]["sub_section_name"] = sub_section_name
        if sub_section_name:
            job_config = [w_data for w_data in job_config if w_data['sub_section_name'] == sub_section_name]
            if widget_name:
                job_config = [w_data for w_data in job_config if w_data['widget_name'] == widget_name]
        
        #print (json.dumps([section_name,sub_section_name,widget_name],indent =4))
        return job_config

    def apply_section_fresh_job_rule(self, j_data, section_name, sub_section_name, widget_name):
        if not sub_section_name or not any(j_data["asmi_v3_diary"]["sub_section_data_status"].get(sub_section_name).values()):
            for _id in j_data["redis_data"]["asmi_v3_widgets_path"]:
                _section_name, _sub_section_name, _widget_name = _id.split("__")
                if any(j_data["asmi_v3_diary"]["sub_section_data_status"][_sub_section_name].values()):
                    print("SUB SECTION CHANGED FOR {} TO {}".format(sub_section_name,_sub_section_name))
                    sub_section_name = _sub_section_name
                    widget_name = ""
                    break
        return sub_section_name, widget_name


    def asmi_v3_response(self, j_data, redis_status):
        sub_sections_present, widgets_name, widgets_present, widgets_data = self.set_wigdet_data(j_data, redis_status)

        response = {}
        response["section_filter"] = []
        response["section_data"] = {}
        response["section_data"]["sub_section_data"] = {}
        response["section_data"]["sub_section_data"]["widgets_data"] = []
        response["section_data"]["sub_section_data"]["sub_section_filter"] = []

        response["section_name"] = j_data["asmi_v3_job"]["section_name"]
        #response["asmi_v3_call_type"] = j_data.get("asmi_v3_call_type", "fresh")
        response["sections_name"] = list(self.call_config.keys())
        response["sections_present"] = list(self.call_config.keys())

        response["section_data"]["sub_section_name"] = j_data["asmi_v3_job"]["sub_section_name"]
        response["section_data"]["sub_sections_name"] = j_data["redis_data"]["sub_sections_name"]
        response["section_data"]["sub_sections_present"] = sub_sections_present
        response["section_data"]["sub_section_data"]["widgets_name"] = widgets_name
        response["section_data"]["sub_section_data"]["widgets_present"] = widgets_present
        response["section_data"]["sub_section_data"]["widgets_data"] = widgets_data

        return response

    def set_wigdet_data(self, j_data, redis_status):
        widgets_data = []
        sub_sections_present, widgets_name, widgets_present = [], [], []
        job_config = self.get_job_config(j_data)
        #print (json.dumps(job_config,indent =4))
        for each_job in job_config:
            id_ = "__".join([each_job["section_name"], each_job["sub_section_name"], each_job["widget_name"]])
            widgets_data.append({
                "widget_name": each_job["widget_name"],
                "widget_data": j_data["redis_data"]["asmi_v3_data"][id_]["v3_data"],
                "widget_data_status": j_data["redis_data"]["asmi_v3_data"][id_]["v3_data_status"],
                "widget_filter": j_data["redis_data"]["asmi_v3_data"][id_].get('filter', []),
                "widget_filter_opt": each_job["filter_opt"],
                "widget_offset": 0
                })
            if j_data["redis_data"]["asmi_v3_data"][id_]["v3_data_status"]:
                widgets_present.append(each_job["widget_name"])
            widgets_name.append(each_job["widget_name"])

        if not redis_status[each_job["section_name"]]["operated"]:
            redis_status[j_data["asmi_v3_job"]["section_name"]]["sub_sections_name"] = j_data["redis_data"]["sub_sections_name"]
            _sub_sections_present = [k for k, v in j_data["asmi_v3_diary"]["sub_section_data_status"].items() if any(v.values())]
            redis_status[j_data["asmi_v3_job"]["section_name"]]["sub_sections_present"] = [ k for k in j_data["redis_data"]["sub_sections_name"] if k in _sub_sections_present]

            redis_status[j_data["asmi_v3_job"]["section_name"]]["operated"] = True
            self.getSetStoredStatus(j_data, method="Set", set_redis_data=redis_status)

        sub_sections_present = redis_status[j_data["asmi_v3_job"]["section_name"]]["sub_sections_present"]

        print(json.dumps({
                "sub_sections_present": sub_sections_present,
                "sub_section_name": j_data["asmi_v3_job"]["sub_section_name"],
                "widgets_present": widgets_present,
                "data_status": j_data["asmi_v3_diary"]["sub_section_data_status"]
            }, indent=4))

        return sub_sections_present, widgets_name, widgets_present, widgets_data

    def asmi_v3_emitter(self, j_data, data_to_send):
        data_to_send["socket_id"] = j_data["socket_id"]
        data_to_send["account_id"] = j_data["account_id"]
        socketIO.emit('asmi_v3_emit', data_to_send)
        # print(json.dumps(data_to_send, indent=4))
        print("SOCKET EMIT")

    def asmi_v3_sender(self, j_data):
        j_data["asmi_v3_diary"] = {}
        j_data["asmi_v3_diary"]["sub_section_data_status"] = {}

        redis_status = self.getSetStoredStatus(j_data, method="Get")

        for _id in j_data["redis_data"]["asmi_v3_data"]:
            _section_name, _sub_section_name, _widget_name = _id.split("__")
            if _sub_section_name not in j_data["asmi_v3_diary"]["sub_section_data_status"]:
                j_data["asmi_v3_diary"]["sub_section_data_status"][_sub_section_name] = {}
            j_data["asmi_v3_diary"]["sub_section_data_status"][_sub_section_name][_widget_name] = j_data["redis_data"]["asmi_v3_data"][_id]["v3_data_status"]

        response = self.asmi_v3_response(j_data, redis_status)
        return response

    def sender_interface(self, _, j_d):
        j_data = json.loads(j_d.data)
        data_to_send = self.asmi_v3_sender(j_data)
        self.asmi_v3_emitter(j_data, data_to_send)
        print ("DONE WITH THE JOB")
        return ""

if __name__ == '__main__':
    obj = ASMI_v3_SENDER()
    obj.gm_worker.work()


