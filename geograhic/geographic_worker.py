import requests
import json
import pdb
import sys
import gearman
import pickle
import time
import traceback
from copy import deepcopy
from socketIO_client import SocketIO
from time import sleep
from common.iv_api import InsideViewApi
reload(sys)
sys.setdefaultencoding('utf-8')
socketIO = SocketIO('localhost', 8054, transports=['websocket'])

class GeographicPresence(object):
    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.iv_api = InsideViewApi()
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["geographic"]), self.getGeographicLocations )


    def getGeographicLocations(self, gjob, gdata):
        kable_json =  json.loads(gdata.data)
        print "kable json"
        print self.iv_api.getFamilyTree(724468)
        return json.dumps({})

if __name__ == '__main__':
    print "waiting for request:\n"
    GeographicPresence().gm_worker.work()         
            
    