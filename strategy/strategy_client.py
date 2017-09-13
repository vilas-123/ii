from gearman import GearmanClient
import json

with open("./web/config.json") as filename:
    config = json.load(filename)
with open("./common/worker_name.config") as worker_names:
    worker_names = json.load(worker_names)

gm_client = GearmanClient(["localhost:4730"])

json_data = {
                "company_data" : [{"company_name" : "nucor corp",
                "stripped_name" : "nucor corp",
                "company_url" : "",
                "company_stripped_url" : ""}]
            }
result = gm_client.submit_job(str(worker_names["strategy_annual_report_crawl"]),json.dumps(json_data))
print result.result

