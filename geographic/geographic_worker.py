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
        with open('./geographic/continent_company_syn.json') as f:
            self.master = json.load(f)
        self.iv_api = InsideViewApi()
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["geographic"]), self.getGeographicLocations )


    def getGeographicLocations(self, gjob, gdata):
        print "kable json"
        try:
            data_dict =  json.loads(gdata.data)
            kable_json = data_dict["summary_response"]
            socket_id = data_dict["socket_id"]
            
            # iv_json = self.iv_api.getFamilyTree(724468)
            kable_countries = []
            iv_countries = []
            final_country_list = ['India', 'China', 'Australia', 'Russia', 'Italy', 'Germany', 'US', 'Brazil', 'New Zealand']
            geographic_presence = self.arrangeCountry(final_country_list)
            # print geographic_presence , socket_id
            socketIO.emit('tata_geographic_presence', {'geographic_presence_data': geographic_presence, "sId" : socket_id})
        except:
            print traceback.format_exc()
        return json.dumps({})
    
    def arrangeCountry(self, country_list):

        arrange = {}
        for each in country_list:
            for continent, country_dicts in self.master.iteritems():
                for country, country_variations in country_dicts.iteritems():
                    if each in country_variations:
                        if not arrange.has_key(continent):  arrange[continent] = [country]
                        elif not each in arrange[continent]: arrange[continent].append(country)

        return arrange

if __name__ == '__main__':
    print "waiting for request:\n"
    gobj = GeographicPresence()
    # print gobj.arrangeCountry(['India', 'China', 'Australia', 'Russia', 'Italy', 'Germany', 'US', 'Brazil', 'New Zealand', 'LR'])
    gobj.gm_worker.work()         
            
    