import json
from copy import deepcopy
from socketIO_client import SocketIO
socketIO = SocketIO('localhost', 9054, transports=['websocket'])
import redis
import gearman
import traceback
from pycountry import countries
from common.platform_redis import PlatfromCacheDb

class GeographicAddressSender(object):
    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        # self.bing_api_obj = SearchBing()
        self.cache_obj = PlatfromCacheDb()
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=12)
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["geographic_address_sender"]), self.geographicAddressSender )


    def geographicAddressSender (self, gjob, gdata):
        # import pdb; pdb.set_trace()
        data_dict = json.loads(gdata.data)
        # copy paste emit logic
        # company_dict = data_dict["company_data"]
        company_id = data_dict["company_id"]
        country_code = data_dict["country_code"]
        data_for_ui = {}
        # city_name = data_dict["city_name"]
        # fresh_data_keys = deepcopy(data_dict[unique_id]["fresh_data_keys"])
        # timestamp = data_dict["timestamp"]
        # socket_id = data_dict["socket_id"]
        # channel = data_dict["channel"]
        # if company_dict:
        #     company_name = company_dict[0]["company_name"]
        #     company_id = company_dict[0]["id"]

        try:
            country_name = countries.get(alpha_2=str(country_code)).name
            redis_address_data = self.cache_obj.getTabData("geographic_craft", company_id)
            if redis_address_data:
                address_details = redis_address_data.get("company_data", {"address_details": {}})["address_details"]
                country_response = address_details.get(country_name.lower(), {})
                for Key, Value in country_response.iteritems():
                    country_response[Key] = "<br>".join(Value)
                    # print "Values of address String >>>", country_response[Key]
        except Exception as e:
            traceback.format_exc()
            print e
        data_for_ui.update({"sId":data_dict.get("sId", ""), "address_details":country_response})
        #print "data_for_ui>>>", data_for_ui
        if country_response:
            socketIO.emit('get_address_details', json.dumps(data_for_ui))
            print "Correct Data Sent to Node\n\n\n"
        else:
            socketIO.emit('get_address_details', json.dumps({}))
            print "Empty Data Sent to Node\n\n\n"
        
        return json.dumps({})
if __name__ == '__main__':
    print "Waiting for request..."
    GeographicAddressSender().gm_worker.work()
