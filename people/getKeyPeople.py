import json
import gearman
import requests
import pickle
import traceback
import re, time
from copy import deepcopy
from people.traverse_tree import TraverseTree
from people.discoverPeople import KeyPeopleDiscover
from people.kablePeople import KeyPeopleKable
from people.zaubaPeople import KeyPeopleZauba
from people.insideView import InsideViewEmployees
from people.insideViewApi import InsideViewApi
from people.constructTree import ConstructTree
from bs4 import BeautifulSoup
from common.mongo_get_store import MongoGetStore
from socketIO_client import SocketIO
from common.bloombergCompanyInfo import BloombergCrawl
socketIO = SocketIO('localhost', 8054, transports=['websocket'])


class SocketConnection(object):
    def connect(self):
        socketIO.emit('authenticate', {'token': 'bot'})

    def disconnect(self):
        socketIO.disconnect()

class KeyPeople(object):
    def __init__(self):
        self.net_threshold = -5
        self.send_to_aws = False
        self.tree_obj = ConstructTree()
        self.traverse_tree_obj = TraverseTree()
        self.obj_discover = KeyPeopleDiscover()
        self.obj_kable = KeyPeopleKable()
        self.obj_zauba = KeyPeopleZauba()
        self.obj_insideview = InsideViewEmployees()
        self.obj_iv_api = InsideViewApi()
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as filename:
            self.worker_config = json.load(filename)
        self.mongo_obj = MongoGetStore()
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_config["people"]),self.getKeyPeople)
        self.bloom_obj = BloombergCrawl()

    def getKeyPeople(self, gearman_job, job):
        discover_url = ""
        iv_url = ""
        kable_url = ""
        discover_session = ""
        iv_session = ""
        kable_session = ""
        print "in getKeyPeople worker run"
        data_dict = json.loads(job.data)
        print "*"*30
        print json.dumps(data_dict, indent = 4)
        print "*"*30
        try:
            company_dict = []
            country_code = ""
            ticker = ""
            socket_id = data_dict["socket_id"]
            if "company_data" in data_dict and data_dict["company_data"]:
                company_dict = data_dict["company_data"]

            if "req_obj_discover" in data_dict:
                discover_session = pickle.loads(data_dict["req_obj_discover"])
            if "req_obj_kable" in data_dict:
                kable_session = pickle.loads(data_dict["req_obj_kable"])

            if company_dict:
                if "stripped_country" in company_dict[0] and company_dict[0]["stripped_country"]:
                    country_code = company_dict[0]["stripped_country"]

                if "ticker" in company_dict[0] and company_dict[0]["ticker"]:
                    ticker = company_dict[0]["ticker"]

                if "discover" in company_dict[0]["site_link"]:
                    discover_url = company_dict[0]["site_link"]["discover"]
                # if "iv" in company_dict[0]["site_link"]:
                #     iv_url = company_dict[0]["site_link"]["iv"]
                if "kable" in company_dict[0]["site_link"]:
                    kable_url = company_dict[0]["site_link"]["kable"]

                total_calls = self.getTotalCalls(country_code,ticker, discover_url, discover_session, kable_url, kable_session)
                ppt_found_flag = data_dict.get("ppt_found", False)
                data_to_send = {
                        "company_dict" : company_dict,
                        "socket_id": socket_id,
                        "timestamp" : data_dict["timestamp"],
                        "total_calls": total_calls,
                        "channel": data_dict["channel"],
                        "ppt_found" : ppt_found_flag,
                        "ppt_flag" : data_dict.get("ppt_flag", False)
                    }

                print "submitting request to insideview"
                self.gm_client.submit_job(str(self.worker_config["people_insideview"]), json.dumps(data_to_send), background = True)
                if country_code == "IN":
                    print "submitting request to zauba"
                    self.gm_client.submit_job(str(self.worker_config["people_zauba"]), json.dumps(data_to_send), background = True)
                if country_code and ticker:
                    print "submitting request to bloomberg"
                    self.gm_client.submit_job(str(self.worker_config["people_bloomberg"]), json.dumps(data_to_send), background = True)

                if discover_url and discover_session:
                    print "submitting request to discover"
                    data_to_send["session"] = pickle.dumps(discover_session)
                    self.gm_client.submit_job(str(self.worker_config["people_discover"]), json.dumps(data_to_send), background = True)
                
                if kable_url and kable_session:
                    print "submitting request to kable"
                    data_to_send["session"] =  pickle.dumps(kable_session)
                    self.gm_client.submit_job(str(self.worker_config["people_kable"]), json.dumps(data_to_send), background = True)

        except Exception:
            print "Error in getKey People:\n", traceback.format_exc()
        return json.dumps({})

    def getTotalCalls(self,country_code,ticker, discover_url, discover_session, kable_url, kable_session):
        counter = 1 #iv call is fixed
        if country_code == "IN":
            counter +=1
        if country_code and ticker:
            counter +=1
        if discover_url and discover_session:
            counter +=1
        if kable_url and kable_session:
            counter +=1
        return counter

        

if __name__ == '__main__':
    try:
        SocketConnection().connect()
        KeyPeople().gm_worker.work()
    except Exception:
        print traceback.format_exc()
        SocketConnection().disconnect()

