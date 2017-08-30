import gearman
import json
class PivotalClient():
    def __init__(self):
        self.gm_client = gearman.GearmanClient(["localhost:4730"])
        data = {
            "unique_id" : "123abc",
            "123abc" : {}
        }
        res = self.gm_client.submit_job("tata_vendor_pivotal", json.dumps(data))
        res = json.loads(res.result)
        print "response : ",json.dumps(res)
        
if __name__ == '__main__':
    PivotalClient()