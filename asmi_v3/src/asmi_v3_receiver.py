import json
import time
import requests
from copy import deepcopy
from python3_gearman import GearmanClient, GearmanWorker


class ASMI_v3_RECEIVER():
    def __init__(self):
        self.gm_client = GearmanClient(["localhost:4730"])
        self.gm_worker = GearmanWorker(["localhost:4730"])
        self.gm_worker.register_task("asmi_v3_receiver", self.interface)
        self.call_config = json.loads(
                self.gm_client.submit_job(
                    "config_reader", json.dumps({
                        "config_name": "asmiv3_call_structure_config"}
                        )).result)
        self.counter = 0
        self.rsh_server = "https://tataresearchstag.lightinfosys.com/asmi/"

    def filter_job_config(self, job_config, key, value, cond="=="):
        if cond == "==":
            job_config = [job for job in job_config if job[key] == value]
        elif cond == "!=":
            job_config = [job for job in job_config if job[key] != value]
        return job_config

    def receptionist(self, j_data):
        j_data['asmi_v3'] = True
        j_data['channel'] = "asmi_v3"
        j_data['timestamp'] = str(int(time.time()*1000))
        j_data["company_data"] = self.get_company_metadata(
                j_data["account_id"])
        j_data['asmi_v3_unique_id'] = "#@#".join([str(v) for v in [
            j_data["socket_id"],
            self.counter, j_data["account_id"],
            j_data["timestamp"]]])
        self.counter += 1
        set_data_job = bool(j_data["asmi_v3_call_type"] == "set_data_job")

        section_name = j_data["section_name"]
        sub_section_name = j_data["sub_section_name"]
        widget_name = j_data["widget_name"]
        if not section_name:
            section_name = "Home"
        job_config = deepcopy(self.call_config[section_name])
        redis_status_data = json.loads(
                self.gm_client.submit_job("redis_reader", json.dumps({
                    "operation": "getRedisData",
                    "expected_format": {},
                    "redis_db": "3",
                    "account_id": j_data["account_id"],
                    "redis_key": j_data["account_id"] + '__asmi_v3_status_data'
                    }), background=False).result)

        sub_sections_name = []
        for job in job_config:
            if job["sub_section_name"] not in sub_sections_name:
                sub_sections_name.append(job["sub_section_name"])
        sub_section_status = False
        if redis_status_data and section_name in redis_status_data:
            redis_section = redis_status_data[section_name]
            if redis_section and \
                    set(sub_sections_name) == \
                    set(redis_section["sub_sections_name"]):
                sub_section_status = True

        if sub_section_status or set_data_job:
            if not sub_section_name and \
                    sub_section_status and \
                    redis_section["sub_sections_present"]:
                sub_section_name = redis_section["sub_sections_present"][0]
            if sub_section_name:
                job_config = self.filter_job_config(
                        job_config,
                        "sub_section_name",
                        sub_section_name)
                if widget_name:
                    job_config = self.filter_job_config(
                        job_config,
                        "widget_name",
                        widget_name)
            if set_data_job:
                job_config = self.filter_job_config(
                        job_config,
                        "job_type",
                        "set_data_job")
                return job_config
            else:
                job_config = self.filter_job_config(
                        job_config,
                        "job_type",
                        "set_data_job",
                        cond="!=")

        asmi_v3_widgets_path = ["__".join([
            job["section_name"],
            job["sub_section_name"],
            job["widget_name"]]) for job in job_config]

        self.gm_client.submit_job('asmi_v3_accumulator', json.dumps({
            "account_id": j_data["account_id"],
            "asmi_v3_unique_id": j_data["asmi_v3_unique_id"],
            "asmi_v3_job": {
                "section_name": section_name,
                "sub_section_name": sub_section_name,
                "widget_name": widget_name,
                "asmi_v3_receiver": True
            },
            "asmi_v3_receiver": True,
            "sub_sections_name": sub_sections_name,
            "asmi_v3_widgets_path": asmi_v3_widgets_path,
            "asmi_v3_call_type": j_data["asmi_v3_call_type"]
            }), background=True)

        return job_config

    def send_gearman_call(self, job_config, j_data):
        for each_job in job_config:
            struct_j_data = self.structure_job_data(each_job, j_data)
            self.gm_client.submit_job(
                    each_job["gearman_worker_name"],
                    json.dumps(struct_j_data),
                    background=True)

    def send_rest_api_call(self, job_config, j_data):
        for each_job in job_config:
            struct_j_data = self.structure_job_data(each_job, j_data)
            research_server_data = self.get_research_server_data(struct_j_data)
            struct_j_data["asmi_v3_data"] = {
                    "v3_data": research_server_data["data"],
                    "v3_data_status": research_server_data["data_exists"]}
            self.gm_client.submit_job(
                    "asmi_v3_accumulator",
                    json.dumps(struct_j_data),
                    background=True)

    def structure_job_data(self, each_job, j_data):
        struct_j_data = deepcopy(j_data)
        struct_j_data["asmi_v3_job"] = each_job
        return struct_j_data

    def get_parmans_values(self, struct_j_data, method):
        params, payload = {}, {}
        for e_k, e_v in struct_j_data["asmi_v3_job"]["request_params"].items():
            value = struct_j_data[e_k]
            if method.lower() == "get":
                params[e_k] = value
            elif method.lower() == "post":
                payload[e_k] = value
        return params, payload

    def hit_request(self, url, method, **kwargs):
        research_data = {}
        if method.lower() == "get":
            response = requests.get(
                    url,
                    params=kwargs["params"],
                    timeout=120)
            if response.status_code == 200:
                research_data = response.json()

        if method.lower() == "post":
            response = requests.post(
                    url,
                    data=kwargs["payload"],
                    timeout=120)
            if response.status_code == 200:
                research_data = response.json()

        return research_data

    def get_research_server_data(self, struct_j_data):
        method = "GET"
        url = self.rsh_server + struct_j_data["asmi_v3_job"]["request_url"]
        if struct_j_data["asmi_v3_job"]["job_type"] == "set_data_job":
            method = "POST"
        params, payload = self.get_parmans_values(struct_j_data, method)
        research_data = self.hit_request(
                url,
                method,
                params=params,
                payload=payload)
        if not research_data:
            research_data = {
                "data": {},
                "data_exists": False
            }
        return research_data

    def get_company_metadata(self, account_id):
        company_data = json.loads(
                self.gm_client.submit_job("mongo_reader", json.dumps({
                    "account_id": account_id,
                    "company_id": "",
                    "operation": "getCompanyData",
                    "collection_name": "tata_company_search_sfdc"})).result)
        return company_data

    def main(self, j_data):
        print(json.dumps(j_data, indent=4))
        job_schema = self.receptionist(j_data)
        # print(json.dumps(job_schema, indent=4))
        if job_schema:
            if isinstance(job_schema, dict):
                job_schema = sum(job_schema.values(), [])
            gearman_jobs = self.filter_job_config(
                    job_schema,
                    "request_type",
                    "gearman")
            api_calls = self.filter_job_config(
                    job_schema,
                    "request_type",
                    "rest_api")
            if gearman_jobs:
                self.send_gearman_call(gearman_jobs, j_data)
            if api_calls:
                self.send_rest_api_call(api_calls, j_data)
        else:
            print("*"*5 + "NO JOB MAPPED" + "*"*5)

    def interface(self, _, j_d):
        j_data = json.loads(j_d.data)
        self.main(j_data)
        print("DONE WITH THE JOB")
        return ""


if __name__ == '__main__':
    obj = ASMI_v3_RECEIVER()
    #obj.gm_worker.work()
    obj.main({
        "email": "vishwvir@lightinfosys.com",
        "username": "vishwvir",
        "userId": 0,
        "section_name": "Potential Opportunities",
        "sub_section_name": "",
        "widget_name": "",
        # "asmi_v3_call_type": "filter",
        "asmi_v3_call_type": "section_fresh_job",
        # "asmi_v3_call_type": "sub_section_fresh_job",
        # "asmi_v3_call_type": "set_data_job",
        "set_asmi_v3_data": {
            "insight_id": "69"
            },
        # "sub_section_filter": [
        #     {
        #         "filter_name": "LOB",
        #         "filter_selected":['Security']
        #     }
        # ],
        # "widget_filter": [
        #     {
        #         "filter_name": "Status",
        #         "filter_selected": ['Attended', 'Invited', 'Registered']
        #     }
        # ],
        # "widget_filter": [
        #     {
        #         "filter_name": "LOB",
        #         "filter_selected": ['IPVPN', 'Voice_']
        #     },
        #     {
        #         "filter_name": "Opportunity Type",
        #         "filter_selected": ['Termination', 'Positive MAC_']
        #     }
        # ],
        'socket_id': 'vishwvir_singh',
        # "account_id": "0012000000BSom3AAD",
        "account_id": "0012000000E1z2PAAR",
        # "account_id": "0010O000026hyrOQAQ",
        })
