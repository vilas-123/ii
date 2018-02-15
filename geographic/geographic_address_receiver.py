import requests
import json
import gearman
from socketIO_client import SocketIO
import time
from time import sleep
import traceback
from copy import deepcopy
from common.mongo_get_store import MongoGetStore
from common.crawl_status_provider import retreiveCrawlStatus
from common.platform_redis import PlatfromCacheDb


class GeographicAddressReceiver():
    def __init__(self):
        
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["geographic_address"]), self.geographicAddressReceiver )
        
    def geographicAddressReceiver(self, gjob, gdata):
        # import pdb; pdb.set_trace()
        print "geographicAddressReceiver Called"
        data_dict_crawler = {}
        data_dict = json.loads(gdata.data)
        company_id = ""
        country_code = ""
        sId = ""
        # company_dict = data_dict["company_data"]
        # timestamp = data_dict["timestamp"]
        # socket_id = data_dict["socket_id"]
        # unique_id = socket_id + "_" + str(timestamp)
        # data_dict["unique_id"] = unique_id
        # data_dict[unique_id] = {}
        # data_dict["stored_data"] = []
        country_code = data_dict.get("country_code", "")
        company_id = data_dict.get("company_id", "")
        sId = data_dict.get("socket_id", "")
        print "data_dict>>", data_dict
        data_dict_crawler.update(data_dict)
        if country_code and company_id:
            self.gm_client.submit_job(str(self.worker_names["geographic_address_sender"]), json.dumps(data_dict_crawler), background= True)
            print ":::-----CALL TO SENDER SENT------::::\n\n\n"
        else:
            print "Invalid Company...\n\n\n"
            
        return json.dumps({})

if __name__ == '__main__':
    print "Waiting for request..."
    GeographicAddressReceiver().gm_worker.work()
    
    
    
    
    
    
    
    
    