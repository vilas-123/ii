from gearman import GearmanClient
import json 
gm_client = GearmanClient(["localhost:4730"])
company_data = [dict(pid = 1)]
json_data = dict(company_data = company_data)
result = gm_client.submit_job("tata_strategy",json.dumps(json_data))
print result.result
