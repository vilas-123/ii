import requests
import json
import sys
import pprint
import gearman
import traceback
from ict.ict_data_transformation import IctDataTransformation
from common.mongo_get_store import MongoGetStore
import os
import pickle
from ict.dataToDisplay import DisplayData
from common.get_proxy import GetProxyClass
import re
import time



class IctReceiver(object):

    def __init__(self):
        print "\nInside ICT Main Worker....."
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["ict"]), self.ictReceiver )

    def ictReceiver(self, job, gearman_job):
        data_dict = json.loads(gearman_job.data)
        print "\n inside ictReceiver ........",json.dumps(data_dict, indent = 4)
        try:
            self.gm_client.submit_job(str(self.worker_names["ict_kable"]), json.dumps(data_dict), background= True)
        except Exception as e:
            print "\n Error in ICT worker main : ", traceback.format_exc()
        return json.dumps({})
if __name__ == "__main__":
    IctReceiver().gm_worker.work()
