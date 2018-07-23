import sys # sys.setdefaultencoding() does not exist, here!
reload(sys) # Reload does the trick!
sys.setdefaultencoding('UTF8')
import json
import re
import sys
from copy import deepcopy
import traceback
import gearman
from common.mongo_get_store import MongoGetStore
from socketIO_client import SocketIO
from common.crawl_status_provider import cleanData
from common.platform_redis import PlatfromCacheDb
from tatabot.telegram_alarm.telegram_alarm import TelegramAlarm
from research.research_common import getCrawledTimestamp, makeFinalJson, getFinalData
socketIO = SocketIO('localhost', 9054, transports=['websocket'])

class ResearchShareholdingsSender(object):

    def __init__(self):
        with open("./web/config.json") as filename : self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names : self.worker_names = json.load(worker_names)
        self.cache_obj = PlatfromCacheDb()
        self.mongo_obj = MongoGetStore()
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["research_shareholding_sender"]), self.main )
        self.telegram_alarm = TelegramAlarm()
        self.crawler_list = ["moneycontrol_shareholdings", "smc_shareholdings", "annualreport_shareholdings"]

    def telegramAlert(self,error):
        error_dict = {"worker_name" : str(self.worker_names["research_shareholding_sender"]), "error_desc" : str(error)}
        if self.config["production_server"] : self.telegram_alarm.telegramAlert(error_dict)

    def main(self, gjob, gdata):
        try:
            print "called research_shareholding_sender"
            data_dict = json.loads(gdata.data)
            data_changed = []
            mongo_data = []
            channel = data_dict["channel"]
            unique_id = data_dict["unique_id"]
            recent_json = data_dict[unique_id]
            ppt_found_flag = data_dict.get("ppt_found", False)
            company_dict = data_dict["company_data"]
            acmlr_endmost_call = data_dict.get("endmost", True)
            timestamp = data_dict["timestamp"]
            socket_id = data_dict["socket_id"]
            feedback_flag = data_dict.get("feedback_flag", False)
            if feedback_flag: ppt_found_flag = False
            update_flag = False

            fresh_data_keys = list(set(deepcopy(data_dict[unique_id]["fresh_data_keys"])))
            data_dict = cleanData(data_dict, unique_id)
            crawled_timestamp_dict = {}

            recent_development = {}
            if company_dict:
                company_name = company_dict[0]["company_name"]
                company_id = company_dict[0]["id"]

            print "fresh_data_keys", fresh_data_keys
            try:
                if not data_dict["platform_redis_data"]:
                    crawled_timestamp_dict, recent_json = getCrawledTimestamp(recent_json, crawled_timestamp_dict)
                    mongo_data = self.mongo_obj.getCompanyData({"collection_name" : self.config["research_collection"],
                                              "company_name" : company_name,
                                              "company_id": company_id })

                    if mongo_data and fresh_data_keys:
                        for each_dict in mongo_data:
                            if "shareholdings" in each_dict["source_name"] and each_dict["source_name"] not in fresh_data_keys:
                                recent_json[str(each_dict["source_name"])] = each_dict["company_data"]        
                    final_json, replica_json = getFinalData(recent_json,[ "moneycontrol", "smc", "annualreport" ],'shareholdings')
                    if fresh_data_keys:
                        for nk, nv in recent_json.items():
                            if nk in fresh_data_keys:
                                crawled_timestamp_dict[nk] = timestamp
                                self.mongo_obj.storeCompanyData({ "collection_name" : self.config["research_collection"],
                                                         "crawled_timestamp" : timestamp, "source_name" : nk,
                                                         "company_name" : company_name, "company_data" : nv,
                                                         "company_id": company_id
                                                         })

                    self.cache_obj.storeTabData("research_shareholding", company_id, final_json, replica_json, crawled_timestamp_dict)
                else:
                    final_json = data_dict["platform_redis_data"]["company_data"]
                    replica_json = data_dict["platform_redis_data"]["replica"]
                    company_id = data_dict["platform_redis_data"]["company_id"]

            except Exception as e:
                print "Exception in recent sender", e, traceback.format_exc()
                self.telegramAlert(e)

            if any(data_changed): update_flag = True
            if ("bypass_crawler" in data_dict and data_dict["bypass_crawler"]) or fresh_data_keys:
                data_changed = [ True ]
            
            data_to_send = makeFinalJson(final_json, timestamp, replica_json, company_name, socket_id, company_id)
            if (not ppt_found_flag and not "ppt_flag" in data_dict) and acmlr_endmost_call:
                data_for_ppt = {
                    "data" : data_to_send,
                    "company_data": company_dict,
                    "ppt_name" : data_dict["timestamp"],
                    "tab_label" : "research_shareholding",
                    "channel" : data_dict["channel"],
                    "socket_id" : data_dict["socket_id"],
                    "req_obj_kable" : data_dict["req_obj_kable"],
                    "req_obj_iv" : data_dict["req_obj_iv"],
                    "req_obj_discover" : data_dict["req_obj_discover"],
                    "feedback_flag": feedback_flag,
                    "update_flag": update_flag,
                    "query_details": data_dict.get("query_details",{})
                    }
                self.gm_client.submit_job("tata_ppt", json.dumps(data_for_ppt), background= True)
                # import pdb;pdb.set_trace()
            bot_data_dict = {"timestamp": data_dict["timestamp"],
                            "socket_id": data_dict["socket_id"],
                            "query": data_dict["query"],
                            "company_name": company_name,
                            "data": data_to_send,
                            "replica_data": replica_json,
                            "company_id": company_id,
                            "tab_name": "research_shareholding",
                            "company_dict": company_dict,
                            "channel": channel,
                            "query_details": data_dict.get("query_details",{})}
            
            data_status = False
            if data_to_send.get('shareholding_pattern_table',[]) or data_to_send.get('shareholding_pattern_table_heading',{}) or data_to_send.get('shareholding_pattern','') : data_status = True
            else : data_to_send['shareholding_pattern'] = ''
            
            if channel in ["SFB","sfb_online"]:
                if "ppt_flag" in data_dict and data_dict["classifier"] == "research_shareholding":
                    socketIO.emit('platform_tab_data_bot', bot_data_dict)

            elif channel not in ["SFB","sfb_online"] and any(data_changed):
                socketIO.emit('company_details_accenture', json.dumps(data_to_send))
            elif any(data_changed):
                if "ppt_flag" in data_dict and data_dict["classifier"] == "research_shareholding":
                    socketIO.emit('platform_tab_data_bot', bot_data_dict)
            
            if acmlr_endmost_call and company_id and data_dict["channel"]=='ui' :
                # coverage_channel = 'ui'
                # if data_dict.get('company_coverage',False) : coverage_channel='coverage'
                # if data_dict.get('query','') : self.gm_client.submit_job('tata_coverage_mongo_operations', json.dumps({'query':data_dict.get('query',''),'company_id': company_id,"company_name": company_name,'tab':'research_shareholding','data_status': data_status,'channel' : coverage_channel}), background= True)
                
                coverage_data = {'query':data_dict.get('query',''),'company_id': company_id,"company_name": company_name,'tab':'research_shareholding','data_status': data_status,'channel' : 'ui'}
                if data_dict.get('company_coverage',False) :
                    coverage_data['channel'] ='coverage'
                    coverage_data['source_file_name'] = data_dict.get("source_file_name","")
                self.gm_client.submit_job('tata_coverage_mongo_operations',json.dumps(coverage_data),background= True)
                
        except Exception as e:
            print e
            self.telegramAlert(e)

        return json.dumps({})

if __name__ == '__main__':

    ResearchShareholdingsSender().gm_worker.work()
