import json
import pdb
import sys
import gearman
import time
# import copy
from copy import deepcopy
import pickle
import time
from time import sleep
import traceback


class StrategyReceiver():
    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        with open("./web/ui_config.json") as ui_file:
            self.ui_config = json.load(ui_file)

        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker.register_task(str(self.worker_names["strategy"]), self.strategyReceiver)


    def strategyReceiver(self, gearman_job, gearman_data):
            data_dict = json.loads(gearman_data.data)
            self.gm_client.submit_job(str(self.worker_names["strategy_sec_crawl"]), json.dumps(data_dict), background = True)
            return json.dumps({})



if __name__ == '__main__':
    print "waiting for request:\n"

    StrategyReceiver().gm_worker.work()
  
