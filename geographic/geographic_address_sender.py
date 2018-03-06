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

    def cCodeToCName(self,country_code):
        country_name = ""
        try:
            country_name = countries.get(alpha_2=str(country_code)).name
        except Exception:
            print traceback.format_exc()
        return country_name.lower()

    def mergeCities(self,ask_cities,craft_cities):
        map(lambda city: craft_cities.update({city:[]}) if city.lower() not in craft_cities and city not in craft_cities else "" ,ask_cities)
        return craft_cities

    def mergeCountry(self,ask_countryWiseCity,craft_countryWiseCity):
        merged_country = {}
        try:
            ask_countryWiseCityM = dict(filter(lambda p: p[0],map(lambda (k,v): (self.cCodeToCName(k), v), ask_countryWiseCity.items())))

            countries = set(sum([ask_countryWiseCityM.keys(),craft_countryWiseCity.keys()],[]))

            merged_country = dict(map(lambda cn: (cn.lower(),self.mergeCities(ask_countryWiseCityM.get(cn,[]),craft_countryWiseCity.get(cn,{}))), countries))
        except Exception:
            print traceback.format_exc()
        return merged_country

    def geographicAddressSender (self, gjob, gdata):
        data_dict = json.loads(gdata.data)
        # copy paste emit logic
        # company_dict = data_dict["company_data"]
        company_id = data_dict["company_id"]
        country_code = data_dict["country_code"]
        data_for_ui = {}
        response = {}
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
            craft_redis = self.cache_obj.getTabData("geographic_craft", company_id)
            ask_redis = self.cache_obj.getTabData("geographic_ask", company_id)
            craft_countryWiseCity = craft_redis["company_data"]["address_details"] if "company_data" in craft_redis and "address_details" in craft_redis["company_data"] else {}
            ask_countryWiseCity = ask_redis["company_data"]["countryWiseCityCount"] if "company_data" in ask_redis and "countryWiseCityCount" in ask_redis["company_data"] else {}
            merged_country = self.mergeCountry(ask_countryWiseCity,craft_countryWiseCity)
            for Key, Value in merged_country.get(country_name.lower(), {}).iteritems():
                response[Key.title()] = "<br>".join(Value)
                    # print "Values of address String >>>", country_response[Key]
        except Exception as e:
            traceback.format_exc()
            print e
        #print "data_for_ui>>>", data_for_ui
        if response:
            data_for_ui.update({"sId":data_dict.get("sId", ""), "address_details":response})
            socketIO.emit('get_address_details', json.dumps(data_for_ui))
            print "Correct Data Sent to Node\n\n\n"
        else:
            socketIO.emit('get_address_details', json.dumps({}))
            print "Empty Data Sent to Node\n\n\n"
        return json.dumps({})

if __name__ == '__main__':
    print "Waiting for request..."
    GeographicAddressSender().gm_worker.work()
