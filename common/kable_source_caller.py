import json
import re
import redis
import gearman
import pickle
import traceback
from common.get_proxy import GetProxyClass
from tatabot.telegram_alarm.telegram_alarm import TelegramAlarm
from common.mongo_get_store import MongoGetStore
from common.network_IO_requests import Helper


class SourceCaller(Helper):

    def __init__(self):
        super(SourceCaller, self).__init__()
        with open("./web/config.json") as filename:
            self.config = json.load(filename)

        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=14)
        self.proxy_dict = GetProxyClass().getProxy()
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task("tata_kable_source_caller", self.sourceCaller )
        self.telegram_alarm = TelegramAlarm()
        self.ttl = 86400


    def telegramAlert(self,error):
        error_dict = {"worker_name" : "tata_source_caller", "error_desc" : str(error)}
        if self.config["production_server"] : self.telegram_alarm.telegramAlert(error_dict)

    def redisAccmtor(self,redis_key,redis_data):
        try:
            if redis_key:self.redis_obj.setex(redis_key, self.ttl, json.dumps(redis_data))
        except Exception as e:
            print "EXCEPTION IN REDISACCMTOR : ",e

    def redisTrustee(self,redis_key):
        redis_data = {}
        try:
            if redis_key and self.redis_obj.exists(redis_key):
                redis_data = json.loads(self.redis_obj.get(redis_key))
        except Exception as e:
            print "Exception in redisTrustee: ", e
        return redis_data

    def sourceCaller(self, gjob, gdata):
        data_dict =  json.loads(gdata.data)
        req_obj_kable = pickle.loads(data_dict["req_obj_kable"])
        company_data_list = data_dict["company_data"]
        company_dict = company_data_list[0] if company_data_list else {}
        company_id = data_dict["company_data"][0]["id"]
        unique_id = data_dict["unique_id"]
        summary_link, kable_source, summary_dict = "", "", {}
        redis_aquire = self.redisTrustee(unique_id)
        print company_id, "Fresh : ",data_dict["company_data"] and not redis_aquire
        if data_dict["company_data"] and not redis_aquire and company_id:
            node_name = company_dict["site_link"].get("kable", "")
            if node_name:
                summary_link = "https://technology.globaldata.com/ict-client-prospector/Summary?Id="+ str(node_name)
                kable_source = "https://technology.globaldata.com/ict-client-prospector/#/prospectorDetails?q="+str(company_dict["company_name"])+"&n="+str(company_dict["pid"])
                try:
                    _, status_code, resp = self.requestHandler('kable', summary_link, type_json=True,session_obj_needed=True)
                    # resp = req_obj_kable.get(summary_link, proxies = self.proxy_dict, timeout=15)
                    # if resp:
                    #     summary_dict = resp.json()
                except Exception as e:
                    print "Exception during extraction : : ", e
                    self.telegramAlert(e)
                redis_aquire = {"summary_link":summary_link,"kable_source":kable_source,"kable_json":summary_dict}
                self.redisAccmtor(unique_id,redis_aquire)

                # data_dict["summary_link"] = summary_link
                # data_dict["kable_source"] = kable_source
                # data_dict["kable_json"] = summary_dict
        if not redis_aquire:
            redis_aquire = {"summary_link":"","kable_source":"","kable_json":{}}
        return json.dumps(redis_aquire)
if __name__ == '__main__':
    SourceCaller().gm_worker.work()
