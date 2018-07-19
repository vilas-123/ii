import json
import sys
import gearman
import time
# import copy
from copy import deepcopy
import pickle
from socketIO_client import SocketIO
import time
import re
from time import sleep
import traceback
from common.mongo_get_store import MongoGetStore
from strategy.ScrapEdgar import ScrapEdgar
from strategy.strategy_analyzer import StrategyAnalyzer
# from common.data_analyzer import DataAnalyzer
from common.platform_redis import PlatfromCacheDb
from common.crawl_status_provider import cleanData
from common.update_sourcelink import SourceLink
from tatabot.telegram_alarm.telegram_alarm import TelegramAlarm
socketIO = SocketIO('localhost', 9054, transports=['websocket'])


class StrategySender():
    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        with open("./web/ui_config.json") as ui_file:
            self.ui_config = json.load(ui_file)
        self.cache_obj = PlatfromCacheDb()
        # self.data_analyzer_obj = DataAnalyzer()
        self.data_analyzer_obj = StrategyAnalyzer()
        self.mongo_obj = MongoGetStore()
        self.scrapedgar = ScrapEdgar()
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker.register_task(str(self.worker_names["strategy_sender"]), self.strategySender)
        self.telegram_alarm = TelegramAlarm()

        with open("./strategy/pid.json") as pidfile:
            self.json_dict = json.load(pidfile)

    def telegramAlert(self,error):
        error_dict = {"worker_name" : str(self.worker_names["strategy_sender"]), "error_desc" : str(error)}
        if self.config["production_server"] : self.telegram_alarm.telegramAlert(error_dict)

    def strategySender(self, gearman_job, gearman_data):
        try:
            print "\n inside strategySender : "
            data_dict = json.loads(gearman_data.data)
            page_number = ""
            company_name = ""
            clean_data = {}
            channel = data_dict["channel"]
            unique_id = data_dict["unique_id"]
            acmlr_endmost_call = data_dict.get("endmost", True)
            fresh_data_keys = deepcopy(data_dict[unique_id]["fresh_data_keys"])
            data_dict = cleanData(data_dict, unique_id)
            ppt_found_flag = data_dict.get("ppt_found", False)
            feedback_flag = data_dict.get("feedback_flag", False)
            crawled_time = data_dict["timestamp"]
            timestamp = data_dict["timestamp"]
            bot_data_dict = {}
            data_changed = []
            crawled_timestamp_dict = {}
            if data_dict["company_data"]:
                company_name = data_dict["company_data"][0]["company_name"]
                company_id = data_dict["company_data"][0]["id"]


            try:
                if not data_dict["platform_redis_data"]:
                    crawled_timestamp_dict = self.getCrawledTimestamp(data_dict[unique_id], crawled_timestamp_dict)

                    data_dict[unique_id], data_changed = self.data_analyzer_obj.parser(data_dict["stored_data"], data_dict[unique_id])
                    print "Difference status ::::: ",data_changed

                    #######patch to merge data ######
                    strategy_json = self.mergeData(data_dict[unique_id])
                    clean_data, replica = self.getTranformedData(strategy_json)

                    if fresh_data_keys:
                        for data_key, data_val in data_dict[unique_id].items():
                            if data_key in fresh_data_keys:
                                crawled_timestamp_dict[data_key] = timestamp
                                self.mongo_obj.storeCompanyData({ "collection_name" : self.config["strategy_collection"],
                                                         "company_name" : company_name,
                                                         "company_data" : data_dict[unique_id][data_key],
                                                         "crawled_timestamp":crawled_time,
                                                         "company_id" : company_id,
                                                         "source_name": data_key})

                    self.cache_obj.storeTabData("strategy", company_id, clean_data, replica, crawled_timestamp_dict)
                else:
                    clean_data = data_dict["platform_redis_data"]["company_data"]
                    replica = data_dict["platform_redis_data"]["replica"]
                    company_id = data_dict["platform_redis_data"]["company_id"]

            except Exception as e:
                print traceback.format_exc()
                print "Exception in strategy", e
                self.telegramAlert(e)
            clean_data = self.cleanBr(clean_data)
            # print json.dumps(clean_data)
            source_link_list = clean_data.get('source_link',[])
            if source_link_list : clean_data['source_link'] = [SourceLink(link) for link in source_link_list]
            
            if not self.config["source_link"]:
                print "Removing source link"
                clean_data['source_link'] = []

            # data_changed = [ True ]
            update_flag = False
            if data_changed:
                update_flag = data_changed[0]

            if "bypass_crawler" in data_dict and data_dict["bypass_crawler"]:
                data_changed = [ True ]

            if (not ppt_found_flag and not "ppt_flag" in data_dict) and acmlr_endmost_call:
                data_for_ppt = {
                            "data" : clean_data,
                            "company_data": data_dict.get("company_data",[]),
                            "ppt_name" : data_dict["timestamp"],
                            "tab_label" : "strategy",
                            "channel" : data_dict["channel"],
                            "socket_id" : data_dict["socket_id"],
                            "req_obj_kable" : data_dict["req_obj_kable"],
                            "req_obj_iv" : data_dict["req_obj_iv"],
                            "req_obj_discover" : data_dict["req_obj_discover"],
                            "feedback_flag": feedback_flag,
                            "update_flag": update_flag,
                            "query_details": data_dict.get("query_details",{})
                            }
                self.gm_client.submit_job(str(self.worker_names["tata_ppt"]), json.dumps(data_for_ppt), background= True)
            
            data_status = False
            if clean_data.get('data',[]): data_status = True
            if clean_data and any(data_changed):
                crawled_time = data_dict["timestamp"]
                strategy_data_dct = {"company_name" : company_name,
                                 "company_data" : clean_data,
                                 "crawled_timestamp": crawled_time,
                                 "source_name": "sec",
                                 "replica": replica,
                                 "company_id": company_id
                                 }
                socketIO.emit('tata_strategy', {'strategy_data': strategy_data_dct, "sId" : data_dict["socket_id"]})

            elif data_dict["channel"] not in ["SFB","sfb_online"] and any(data_changed):
                socketIO.emit('tata_strategy', {'strategy_data': {}, "sId" : data_dict["socket_id"]})


            if data_dict["channel"] in ["SFB","sfb_online"] and any(data_changed):
                if "ppt_flag" in data_dict: #and not "dependency_flag" in data_dict:
                    bot_data_dict = {"timestamp": data_dict["timestamp"],
                        "socket_id": data_dict["socket_id"],
                        "query": data_dict["query"],
                        "company_name": company_name,
                        "data": clean_data,
                        "replica_data": replica,
                        "company_id": company_id,
                        "tab_name": "strategy",
                        "company_dict": data_dict["company_data"],
                        "channel" : data_dict["channel"],
                        "query_details": data_dict.get("query_details",{})}
                    # socketIOBot = SocketIO('localhost', 8077, transports=['websocket'])
                    socketIO.emit('platform_tab_data_bot', bot_data_dict)
                    # del socketIOBot
            
            if acmlr_endmost_call and company_id and data_dict["channel"]=='ui' :
                # coverage_channel = 'ui'
                # if data_dict.get('company_coverage',False) : coverage_channel='coverage'
                # if data_dict.get('query','') : self.gm_client.submit_job('tata_coverage_mongo_operations', json.dumps({'query':data_dict.get('query',''),'company_id': company_id,"company_name": company_name,'tab':'strategy','data_status': data_status,'channel' : coverage_channel}), background= True)
                
                coverage_data = {'query':data_dict.get('query',''),'company_id': company_id,"company_name": company_name,'tab':'strategy','data_status': data_status,'channel' : 'ui'}
                if data_dict.get('company_coverage',False) :
                    coverage_data['channel'] ='coverage'
                    coverage_data['source_file_name'] = data_dict.get("source_file_name","")
                self.gm_client.submit_job('tata_coverage_mongo_operations',json.dumps(coverage_data),background= True)
                
        except Exception as e:
            print "\n Error in Strategy main : ", traceback.format_exc()
            self.telegramAlert(e)
        print "Response send"

        return json.dumps(clean_data)

    def getCrawledTimestamp(self, strategy_dict, crawled_timestamp_dict):
        for source, source_val in strategy_dict.items():
            if "_crawled_timestamp" in source:
                temp_source = source.split("_crawled_timestamp")[0]
                crawled_timestamp_dict[temp_source] = source_val
        return crawled_timestamp_dict

    def cleanBr(self,tag_dict):
        try:
            if tag_dict["data"]:
                if isinstance(tag_dict["data"], list) and len(tag_dict["data"])!=0:
                    if "subtext" in tag_dict["data"][0]:
                       if "subtext" in tag_dict["data"][0]["subtext"]:
                            sub_data1 =tag_dict["data"][0]["subtext"]["subtext"]
                            if isinstance(sub_data1, list) and len(sub_data1)!=0:
                                if "subtext" in sub_data1[0]:
                                    sub_data2 = sub_data1[0]["subtext"]
                                    if isinstance(sub_data2, list) and len(sub_data2)!=0:
                                        tag_strategy = sub_data2[0]
                                        sub_data2[0] = re.sub('<br>', '', tag_strategy)
                                        # print sub_data2[0]
        except Exception as e1:
            print "\n Error in Clean br : ", traceback.format_exc()
        return tag_dict

    def getTranformedData(self,record):
        record_0 = deepcopy(record)
        replica =  {
            "id" : "",
            "downvote": 0,
            "net_result" : 0,
            "upvote": 0,
            "source_name": "",
            "source_link": "",
            "tab_name":"strategy"
            }
        replica_dict = {}
        result = {}
        # print record_0
        strategy_data = record_0["data"]
        source_link = record_0["source_link"]
        for data in strategy_data:
            temp_replica = deepcopy(replica)
            text = data["text"]
            #first value is always the text not the key:value pair
            list_of_values = text.split("@#@")
            data["text"] = list_of_values[0]
            key_value_list = text.split("@#@")[1:]
            temp_replica["upvote"] =  int(key_value_list[0].split(":")[1])
            temp_replica["downvote"] = int(key_value_list[1].split(":")[1] )
            temp_replica["net_result"] = int(key_value_list[2].split(":")[1])
            temp_replica["id"] = key_value_list[3].split(":")[1]
            source_name = ""
            try:
               source_name = "_".join(temp_replica["id"].split("_")[2:])
            except Exception as f:
                "Exception in source name extraction: ",f
            temp_replica["source_name"] = source_name
            temp_replica["source_link"] = source_link
            replica_dict[data["text"]] = temp_replica
        result = record_0
        return result,replica_dict

    def mergeData(self,gross_dict):
        temp_dict ={ "data" : [], "source_link" : [] }
        try:
            for key in ["sec","investor_release","annual_report_strategy"]:
                if key in gross_dict:
                    sl = filter(lambda link : link not in temp_dict["source_link"],gross_dict[key].get("source_link", ""))
                    temp_dict["source_link"].extend(sl)
                    temp_dict["data"].extend(gross_dict[key]["data"])
        except Exception as e:
            print traceback.format_exc()

        return temp_dict


if __name__ == '__main__':
    StrategySender().gm_worker.work()
