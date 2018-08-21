import requests
import json
import gearman
from socketIO_client import SocketIO
socketIO = SocketIO('localhost', 9054, transports=['websocket'])
import traceback
from copy import deepcopy
from common.platform_redis import PlatfromCacheDb
from geographic.common import getCountryDetails

class GeographicAddressReceiver():
    def __init__(self):        
        with open("./web/config.json") as filename: self.config = json.load(filename)
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task("tata_geographic_address", self.main )
        self.cache_obj = PlatfromCacheDb()
        
    def main(self, gjob, gdata):
        print "Waiting for request..."
        data_dict = json.loads(gdata.data)
        country_code = data_dict.get("country_code", "")
        company_id = data_dict.get("company_id", "")
        sId = data_dict.get("socket_id", "")
        response = {}
        if country_code and company_id:
            try:
                country_name = getCountryDetails(country_code).get('country')
                print ":::-----CALL FOR------::::",company_id,':::: country ::::',country_name
                address_details = self.cache_obj.getTabData("geographic_address_details", company_id)
                address_details = address_details.get('company_data',{}).get(country_code,{})
                for Key, Value in address_details.iteritems():
                    response[Key.title()] = "<br>".join(Value)
            except Exception as e:
                traceback.format_exc()
                print e               
        elif not company_id:
            print "Invalid Company...\n"
        else :
            print "Invalid country_code...\n"
        # print response
        if response:
            print "GOT DATA"
        if response: data_for_ui = {"sId":data_dict.get("sId", ""), "address_details":response}            
        else: data_for_ui = {}
        
        socketIO.emit('get_address_details', json.dumps(data_for_ui))
        print ":::-----Data Sent------::::"
        
        return json.dumps({}) 

if __name__ == '__main__':
    print "Waiting for request..."
    GeographicAddressReceiver().gm_worker.work()
    
    
    
    
    
    
    
    
    