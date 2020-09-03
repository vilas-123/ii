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
        self.call_config = json.loads(self.gm_client.submit_job("config_reader", json.dumps({"config_name": "asmiv3_call_structure_config"})).result)
        self.counter = 0

    def get_call_schema(self, j_data):
        section_name = j_data["section_name"]
        sub_section_name = j_data.get("sub_section_name", "")
        widget_name = j_data.get("widget_name", "")

        if not section_name:
            section_name = "Customer Intent"

        job_config = deepcopy(self.call_config[section_name])

        redis_status_data = json.loads(self.gm_client.submit_job("redis_reader", json.dumps({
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
            if redis_section and set(sub_sections_name) == set(redis_section["sub_sections_name"]):
                sub_section_status = True

        if sub_section_status:
            if not sub_section_name:
                sub_section_name = redis_section["sub_sections_present"][0] if redis_section["sub_sections_present"] else ""
            if sub_section_name:
                job_config = [job for job in job_config if job["sub_section_name"] == sub_section_name]
            if widget_name:
                job_config = [w_data for w_data in job_config if w_data['widget_name'] == widget_name]

        asmi_v3_widgets_path = ["__".join([job["section_name"], job["sub_section_name"], job["widget_name"]]) for job in job_config]

        print(json.dumps(sub_sections_name,indent = 4))
        self.gm_client.submit_job('asmi_v3_accumulator', json.dumps({
            "account_id": j_data["account_id"],
            "asmi_v3_unique_id": j_data["asmi_v3_unique_id"],
            "asmi_v3_job": {
                "section_name": section_name,
                "sub_section_name": sub_section_name,
                "widget_name": widget_name,
                "asmi_v3_receiver" : True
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
            #print(json.dumps(struct_j_data,indent = 4))
            self.gm_client.submit_job(each_job["gearman_worker_name"], json.dumps(struct_j_data), background=True) 

    def send_rest_api_call(self,job_config, j_data):
        for each_job in job_config:
            struct_j_data = self.structure_job_data(each_job, j_data)
            research_server_data = self.get_research_server_data(struct_j_data)
            struct_j_data["asmi_v3_data"] = {"v3_data" : research_server_data["data"], "v3_data_status" : research_server_data["data_exists"]}
            self.gm_client.submit_job("asmi_v3_accumulator", json.dumps(struct_j_data), background=True) 

    def structure_job_data(self, each_job, j_data):
        struct_j_data = deepcopy(j_data)
        struct_j_data["asmi_v3_job"] = each_job
        return struct_j_data

    def get_parmans_values(self,struct_j_data):
        params_str = ""
        for e_k,e_v in struct_j_data["asmi_v3_job"]["request_params"].items():
            if params_str: params_str += "&"
            params_str += e_k + '=' + struct_j_data[e_k]
        return params_str

    def hit_request(self, url,method,**kwargs):
        research_data = {}
        if method.lower() == "get":
            response = requests.get(url)
            if response.status_code == 200:
                research_data = response.json()
        return research_data

    def get_research_server_data(self,struct_j_data):
        url = "?".join([struct_j_data["asmi_v3_job"]["request_url"],self.get_parmans_values(struct_j_data)])
        research_data = self.hit_request(url,"GET")
        return research_data

    def get_company_metadata(self,account_id):
        company_data = json.loads(self.gm_client.submit_job("mongo_reader", json.dumps({
            "account_id":account_id,
            "company_id" : "",
            "operation":"getCompanyData",
            "collection_name" : "tata_company_search_sfdc"})).result)
        return company_data

    def receptionist(self, j_data):
        j_data['asmi_v3'] = True
        j_data['channel'] = "asmi_v3"
        j_data['timestamp'] = str(int(time.time()*1000))
        j_data["company_data"] = self.get_company_metadata(j_data["account_id"])
        j_data['asmi_v3_unique_id'] = "#@#".join([str(v) for v in [j_data["socket_id"], self.counter, j_data["account_id"], j_data["timestamp"]]])

    def main(self, j_data):
        print(json.dumps(j_data,indent = 4))
        self.counter += 1
        self.receptionist(j_data)
        job_schema = self.get_call_schema(j_data)
        if job_schema:
            if isinstance(job_schema, dict):
                job_schema = sum(job_schema.values(), [])
            job_schema_gearman = [job for job in job_schema if job["request_type"] == "gearman"]
            job_schema_rest_api = [job for job in job_schema if job["request_type"] == "rest_api"]
            if job_schema_gearman:
                self.send_gearman_call(job_schema_gearman, j_data)
            if job_schema_rest_api:
                self.send_rest_api_call(job_schema_rest_api, j_data)

    def interface(self, _, j_d):
        j_data = json.loads(j_d.data)
        self.main(j_data)
        print("DONE WITH THE JOB")
        return ""


if __name__ == '__main__':
    obj = ASMI_v3_RECEIVER()
    #obj.gm_worker.work()
    obj.main({
        "section_name": "Account Engagement",
        "sub_section_name": "Funnel Analysis",
        "widget_name": "",
        "asmi_v3_call_type": "filter",
        #"asmi_v3_call_type": "section_fresh_job",
        #"sub_section_filter": [
        #    {
        #        "filter_name": "LOB",
        #        "filter_selected":['Security']
        #    }
        #],
        #"widget_filter": [
        #    {
        #        "filter_name": "Status",
        #        "filter_selected": ['Attended', 'Invited', 'Registered']
        #    }
        #],
        "widget_filter": [
            {
                "filter_name": "LOB",
                "filter_selected": ['IPVPN', 'Voice_']
            },
            {
                "filter_name": "Opportunity Type",
                "filter_selected": ['Termination','New Order_', 'Positive MAC_']
            }

        ],
        'socket_id': 'vishwvir_singh',
        #"account_id": "0012000000BSom3AAD",
        "account_id": "0012000000E1z2PAAR",
        #"account_id": "0010O000026hyrOQAQ",
        })
