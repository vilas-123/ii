import requests
import json
import gearman
from socketIO_client import SocketIO
import time
from time import sleep
from common.get_proxy import GetProxyClass
import traceback

class OverviewReceiver():
    def __init__(self):
        
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["overview"]), self.overviewReceiver )
        
    def overviewReceiver(self, gjob, gdata):
        data_dict = json.loads(gdata.data)
        print "overview crawler called"
        self.gm_client.submit_job(str(self.worker_names["overview_kable"]), json.dumps(data_dict), background= True)
        self.gm_client.submit_job(str(self.worker_names["overview_iv"]), json.dumps(data_dict), background= True)
        self.gm_client.submit_job(str(self.worker_names["overview_wikipedia"]), json.dumps(data_dict), background= True)
        self.gm_client.submit_job(str(self.worker_names["overview_bloomberg"]), json.dumps(data_dict), background= True)
        # self.gm_client.submit_job(str(self.worker_names["overview_ask_search"]), json.dumps(data_dict), background= True)
        
        return json.dumps({})

if __name__ == '__main__':
    OverviewReceiver().gm_worker.work()
    
    
    
    