import json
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
            section_name = "customer_intent"
        job_config = deepcopy(self.call_config[section_name])
 
        if not sub_section_name:
            sub_section_name = job_config[0]["sub_section_name"]

        if sub_section_name:
            job_config = [job for job in job_config if job["sub_section_name"] == sub_section_name]
        if widget_name:
            job_config = [w_data for w_data in job_config if w_data['widget_name'] == widget_name]
        return job_config

    def send_gearman_call(self, job_config, j_data):
        print("Gearman call received")
        for each_job in job_config:
            struct_j_data = self.structure_job_data(each_job, j_data)
            print(json.dumps(struct_j_data,indent = 4))
            self.gm_client.submit_job(each_job["gearman_worker_name"], json.dumps(struct_j_data), background=True) 

    def send_rest_api_call(self,job_config, j_data):
        print("rest api call received")
        for each_job in job_config:
            struct_j_data = self.structure_job_data(each_job, j_data)
            research_server_data = self.get_research_server_data(struct_j_data)
            self.gm_client.submit_job("asmi_v3_accumulator", json.dumps(research_server_data), background=True) 

    def structure_job_data(self, each_job, j_data):
        struct_j_data = deepcopy(j_data)
        struct_j_data['asmi_v3_unique_id'] = "#@#".join([str(v) for v in [j_data["socket_id"], self.counter, j_data["account_id"], j_data["timestamp"], each_job["section_name"], each_job["sub_section_name"]]])
        struct_j_data["asmi_v3_job"] = each_job
        return struct_j_data

    def receptionist(self, j_data):
        j_data['asmi_v3'] = True
        j_data['account_id'] = j_data["company_data"][0]["SFAccounts_Id"]

    def main(self, j_data):
        # section_name = j_data["section_name"]
        # sub_section_name = j_data.get("sub_section_name","")
        # widget_name = j_data.get("widget_name","")
        # import pdb; pdb.set_trace()
        self.receptionist(j_data)
        job_schema = self.get_call_schema(j_data)
        self.counter += 1
        if job_schema:
            if isinstance(job_schema, dict):
                job_schema = sum(job_schema.values(), [])
            job_schema_gearman = [job for job in job_schema if job["request_type"] == "gearman"]
            job_schema_rest_api = [job for job in job_schema if job["request_type"] == "rest_api"]
        if job_schema_gearman:
            self.send_gearman_call(job_schema_gearman, j_data)

        if job_schema_rest_api:
            self.send_rest_api_call(job_schema_rest_api, j_data)

        return {}

    def interface(self, _, j_d):
        j_data = json.loads(j_d.data)
        self.main(j_data)
        return ""


if __name__ == '__main__':
    obj = ASMI_v3_RECEIVER()
    obj.main({
        "section_name" : "customer_intent",
        "sub_section_name" : "",
        "widget_name" : "",
        'socket_id': 'vishwvir_singh',
        'timestamp': '12345678986',
        "company_data" : [{
                    "company_url" : "www.oracle.com",
                    "pid" : "782",
                    "abbreviation" : "",
                    "duns" : 5536698,
                    "search_term" : "oracle",
                    "SFAccounts_Id" : "0012000000BSqMpAAL",
                    "id" : "b3JhY2xlIGNvcnBfcmVkd29vZCBjaXR5X3VuaXRlZCBzdGF0ZXMgb2YgYW1lcmljYQ==",
                    "SFAccounts_Name" : "Oracle",
                    "city" : "redwood city",
                    "stripped_country" : "US",
                    "social_media_links" : {
                        "twitter" : "http://twitter.com/oracle",
                        "facebook" : "https://www.facebook.com/oracle",
                        "linkedin" : "www.linkedin.com/company/oracle"
                    },
                    "company_name" : "oracle corp",
                    "timestamp" : 1540531545,
                    "merged_entities" : [ 
                        {
                            "company_name" : "oracle corp",
                            "crawler_name" : "kable",
                            "account_name" : "oracle"
                        }, 
                        {
                            "company_name" : "oracle corporation",
                            "crawler_name" : "discover",
                            "account_name" : "oracle"
                        }, 
                        {
                            "company_name" : "oracle usa, inc.",
                            "crawler_name" : "pivotal",
                            "account_name" : "oracle"
                        }, 
                        {
                            "company_name" : "oracle corp",
                            "crawler_name" : "reuters",
                            "account_name" : "oracle"
                        }, 
                        {
                            "company_name" : "oracle",
                            "crawler_name" : "mbaskool",
                            "account_name" : "oracle"
                        }, 
                        {
                            "company_name" : "oracle corporation",
                            "crawler_name" : "yahoo_finance",
                            "account_name" : "oracle"
                        }
                    ],
                    "stripped_url" : "oracle.com",
                    "address" : "500 oracle parkway,redwood city,california,united states of america",
                    "result_page" : 1,
                    "ticker" : "nyse:orcl, orcl.d, orcl.k, orcl.h, orcl.n, orcl.p, orcl.z, orcl.f, orcl:nyse, orcl.mx, orclc.ba, nyse.orcl, orcl.mu, orcl.mw, orcl.ph, orcl.df, orcl.de, orcld.ba, orcl.be, orcl, orcl.ba, orcl.nyse, orc.f",
                    "country" : "united states of america",
                    "stripped_name" : "oracle",
                    "site_link" : {
                        "mbaskool" : "/brandguide/it-technology/364-oracle.html",
                        "pivotal" : "pivotal",
                        "discover" : "https://go.discoverydb.com/eui/api/rest/companies/5424",
                        "kable" : "oracle_corporation"
                    }
            }]

        })
