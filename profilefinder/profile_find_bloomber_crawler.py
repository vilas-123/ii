import json
import pdb
import sys
import gearman
from copy import deepcopy
from common.get_proxy import GetProxyClass
from common.mongo_get_store import MongoGetStore
import traceback
from people.bloomberg import Bloomberg

class ProfileBloombergCrawler(object):
    
    def __init__(self ):
        self.proxy_dict = GetProxyClass().getProxy()
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.mongo_obj = MongoGetStore()
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task("profile_finder_bloomberg",self.profileBloombergCrawler)
        self.bloomberg_obj = Bloomberg()
    
    def profileBloombergCrawler(self,gjob,gdata):
        print "call received"
        try:
            data_to_send={}
            data_dict = json.loads(gdata.data)
            data_dict.update({"crawler_type":'profile',"crawler_name":'profile_finder_bloomberg',"fresh_data":False,"data":{}})
            twitter_flag = data_dict.get('twitter_flag',False)          
            name = data_dict["name"]
            company = data_dict["company"]
            default_output = data_dict["default_output"]
            if not twitter_flag:
                data_to_send = self.bloomberg_obj.start(name,company, default_output)
                data_dict["data"] = data_to_send
                data_dict["fresh_data"] = True
            del data_dict["default_output"]
            
            self.gm_client.submit_job("tata_profile_finder_accumulator", json.dumps(data_dict), background= True)
            print "call to accumulator"
        except:
            print traceback.format_exc()
        return ""
    
if __name__ == '__main__':
    ProfileBloombergCrawler().gm_worker.work()