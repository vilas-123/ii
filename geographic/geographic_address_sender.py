import json
import pdb
import sys
from copy import deepcopy
import traceback
from recent_development.extract_source import GetSource
from common.iv_api import InsideViewApi
from common.mongo_get_store import MongoGetStore
from helper.country_abbr import nameChanger
from helper.getCountryLatLong import addCountryLatLong
# from geographic.bing_api import SearchBing
from socketIO_client import SocketIO
socketIO = SocketIO('localhost', 9054, transports=['websocket'])
import redis
import gearman
import re
from common.data_analyzer import DataAnalyzer
from common.crawl_status_provider import cleanData
from common.platform_redis import PlatfromCacheDb
from common.update_sourcelink import SourceLink
from tatabot.telegram_alarm.telegram_alarm import TelegramAlarm
class GeographicAddressSender(object):


    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        # self.bing_api_obj = SearchBing()
        self.iv_api = InsideViewApi()
        self.threshold = -5
        self.cache_obj = PlatfromCacheDb()
        self.data_analyzer_obj = DataAnalyzer()
        self.mongo_obj = MongoGetStore()
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=12)
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["geographic_address_sender"]), self.geographicAddressSender )
        self.telegram_alarm = TelegramAlarm()

    def telegramAlert(self,error):
        error_dict = {"worker_name" : str(self.worker_names["geographic_sender"]), "error_desc" : str(error)}
        if self.config["production_server"] : self.telegram_alarm.telegramAlert(error_dict)

    def geographicAddressSender (self, gjob, gdata):
        # import pdb; pdb.set_trace()
        data_dict = json.loads(gdata.data)
        # copy paste emit logic
        unique_id = data_dict["unique_id"]
        company_dict = data_dict["company_data"]
        country_name = data_dict["country_name"]
        city_name = data_dict["city_name"]
        fresh_data_keys = deepcopy(data_dict[unique_id]["fresh_data_keys"])
        data_dict = cleanData(data_dict, unique_id)
        timestamp = data_dict["timestamp"]
        socket_id = data_dict["socket_id"]
        channel = data_dict["channel"]
        if company_dict:
            company_name = company_dict[0]["company_name"]
            company_id = company_dict[0]["id"]

        try:
            redis_address_data = self.cache_obj.getTabData("geographic_craft", company_id)
            if redis_address_data:
                address_details = redis_address_data["address_details"]
                country_response = address_details[country_name]
        except Exception as e:
            print e
            
        

    
if __name__ == '__main__':
    GeographicSender().gm_worker.work()
