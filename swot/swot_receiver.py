import json
from copy import deepcopy
import traceback
import gearman


class SWOTReceiver(object):
    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["swot"]), self.swotReceiver )

        
    def swotReceiver(self, gjob, gdata):
        data_dict = json.loads(gdata.data)
        self.gm_client.submit_job(str(self.worker_names["swot_kable"]), json.dumps(data_dict), background= True)
        print data_dict
        return json.dumps({})
    
    
if __name__ == '__main__':
    SWOTReceiver().gm_worker.work()

    