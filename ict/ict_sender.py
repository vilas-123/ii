import requests
import json
import sys
import pprint
import gearman
import traceback
from ict.ict_data_transformation import IctDataTransformation
from common.mongo_get_store import MongoGetStore
import os
import pickle
from copy import deepcopy
from ict.dataToDisplay import DisplayData
from socketIO_client import SocketIO
socketIO = SocketIO('localhost', 9054, transports=['websocket'])
from common.get_proxy import GetProxyClass
import re
import time
from common.platform_redis import PlatfromCacheDb
from common.crawl_status_provider import cleanData
# from common.data_analyzer import DataAnalyzer
from ict.ict_analyzer import IctAnalyzer
from common.update_sourcelink import SourceLink
from tatabot.telegram_alarm.telegram_alarm import TelegramAlarm
class SocketConnection(object):
    def connect(self):
        socketIO.emit('authenticate', {'token': 'bot'})

    def disconnect(self):
        socketIO.disconnect()

class IctSender(object):

    def __init__(self):
        print "\nInside ICT Sender Worker....."
        self.gm_worker = gearman.GearmanWorker(["localhost:4730"])
        with open("./common/worker_name.config", "r") as cj:
            self.worker_names = json.load(cj)
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.mongo_obj = MongoGetStore()
        self.cache_obj = PlatfromCacheDb()
        # self.data_analyzer_obj = DataAnalyzer()
        self.data_analyzer_obj = IctAnalyzer()
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["ict_sender"]), self.main)
        self.proxy_dict = GetProxyClass().getProxy()
        self.telegram_alarm = TelegramAlarm()


    def createSubReplica(self, key_name, source_name):
        try:
            sub_replica = {"upvote" : 0, "downvote" : 0, "id" : "", "net_result" : 0}
            broken_key_list = key_name.split("@#@")
            sub_replica["upvote"] = int(broken_key_list[1].split("upvote:")[1])
            sub_replica["downvote"] = int(broken_key_list[2].split("downvote:")[1])
            sub_replica["net_result"] = int(broken_key_list[3].split("net_result:")[1])
            sub_replica["id"] = broken_key_list[4].split("id:")[1]
            sub_replica["source_name"] = source_name
            sub_replica["tab_name"] = "ict"
        except Exception as e:
            print "\n Error in createSubReplica : ", traceback.format_exc()
        return sub_replica

    def cleanData(self, input_dict, source_name):
        try:
            replica_dict = {}
            data_Visualize_dict = {}
            for key in input_dict:
                replica_dict[key.split("@#@")[0]] = self.createSubReplica(key, source_name)
                data_Visualize_dict = input_dict[re.search(r"ict@#@upvote:[0-9]+@#@downvote:[0-9]+@#@net_result:[0-9\-]+@#@id:[0-9\.]+_" + source_name, key).group()]
        except Exception as e:
            print "\n Error in cleanData", traceback.format_exc()
        return  data_Visualize_dict, replica_dict

    def sortData(self, di):
        source_name, data_dict = "",{}
        try:
            result = []
            if "kable" in di and "pivotal" in di and di["kable"] and di["pivotal"]:
                if di["kable"].values() and di["pivotal"].values() and di["kable"].keys()[0].split("net_result:")[1].split("@#@")[0] != di["pivotal"].keys()[0].split("net_result:")[1].split("@#@")[0] and all(di["pivotal"].values()[0].values()) and any(di["kable"].values()[0].values()):
                    result = sorted(di.items(), key = lambda x : int(x[1].keys()[0].split("net_result:")[1].split("@#@")[0] if isinstance(x[1],dict) else -int(str(x[1]))), reverse = True)
                    source_name, data_dict = result[0][0], result[0][1]
                elif di["kable"].values() and di["pivotal"].values() and di["kable"].keys()[0].split("net_result:")[1].split("@#@")[0] != di["pivotal"].keys()[0].split("net_result:")[1].split("@#@")[0] and any(di["pivotal"].values()[0].values()) and any(di["kable"].values()[0].values()):
                    result = sorted(di.items(), key = lambda x : int(x[1].keys()[0].split("net_result:")[1].split("@#@")[0] if isinstance(x[1],dict) else -int(str(x[1]))), reverse = True)
                    source_name, data_dict = result[0][0], result[0][1]
                    if source_name in ["pivotal"]:
                        pivotal_key = filter(lambda key : "@#@" in key ,di["pivotal"].keys())
                        if pivotal_key:
                            pivotal_key = pivotal_key[0]
                            empty_keys = filter(lambda key : key in data_dict[pivotal_key] and not data_dict[pivotal_key][key],['byFunction','bySegment', 'byChannel'])
                            # data_dict[pivotal_key].update(dict(map(lambda key:(key,di["kable"].values()[0][key]) if key in di["kable"].values()[0] else (key, di["pivotal"].values()[0][key]),empty_keys)))
            # print json.dumps(di, indent = 4)
            # for key in di:

            if not result:
                if "kable" in di and di["kable"] and di["kable"].values() and any(di["kable"].values()[0].values()):
                    source_name, data_dict = "kable", di["kable"]
                elif "pivotal" in di and di["pivotal"] and di["pivotal"].values() and any(di["pivotal"].values()[0].values()):
                    pivotal_key = filter(lambda key : "@#@" in key ,di["pivotal"].keys())
                    if pivotal_key:
                        pivotal_dict = di["pivotal"][pivotal_key[0]]
                        pivotal_selected_keys = filter(lambda key:pivotal_dict[key] or key in ["source_link"],pivotal_dict.keys())
                        di["pivotal"][pivotal_key[0]] = dict(list(map(lambda selected_key : (selected_key,pivotal_dict[selected_key]),pivotal_selected_keys)))
                        source_name, data_dict = "pivotal", di["pivotal"]
        except Exception as e:
            print "\n Error in sort Data : ", traceback.format_exc()
        return source_name, data_dict

    def onSourceChanges(self,data_dict,source_name):
        print "INSIDE onSourceChanges"
        try:
            data_key = filter(lambda key : "ict@#@upvote:" in key , data_dict.keys())
            diff_proc = ["country_segment_list"]
            ignore_it = ["source_link","country_segment_list"]
            if data_key:
                data_key = data_key[0]
                for key in data_dict[data_key]:
                    if key not in ignore_it:
                        data_dict[data_key][key] = self.changeFormat(data_dict[data_key][key])
                    elif key in diff_proc:
                        for index,each_dict in enumerate(data_dict[data_key][key]):
                            if "company_data" in each_dict:
                                for each_key in each_dict["company_data"]:
                                    data_dict[data_key][key][index]["company_data"][each_key] = self.changeFormat(each_dict["company_data"][each_key]) if each_key not in ignore_it else each_dict["company_data"][each_key]
        except Exception:
            print "EXCEPTION IN ON SELECTED SOURCES CHANGES REQUIRED",traceback.format_exc()
        return data_dict

    def desidedict(self,td):
        sel_dict = td
        try:
            if "y" in td:
                value = td["y"]
                if td["y"] and not (isinstance(td["y"],str) or isinstance(td["y"],unicode)):
                    value =  float(td["y"])/1000000
                    if (str(value).startswith("0.000") or "e" in str(value).lower()) and td["y"]: value = float(td["y"])/1000
                sel_dict = {"y": value ,"name": td["name"]}
            elif "value" in td:
                value = td["value"]
                if td["value"] and not (isinstance(td["value"],str) or isinstance(td["value"],unicode)):
                    value = float(td["value"])/1000000
                    if (str(value).startswith("0.000") or "e" in str(value).lower() ) and td["value"]: value = float(td["value"])/1000
                sel_dict =  {"value": value ,"name": td["name"]}
        except Exception:
            print "EXCEPTION IN DESIDE DICT", traceback.format_exc()
        return sel_dict

    def changeFormat(self,key_data):
        try:
            ignore_it = ["source_link","country_segment_list"]
            if isinstance(key_data,dict):
                sel_keys = filter(lambda key : key not in ignore_it , key_data)
                if sel_keys:
                    for each_key in sel_keys:
                        if "value" in key_data[each_key] and key_data[each_key]["value"]:
                            value = key_data[each_key]["value"]
                            if not (isinstance(value,str) or isinstance(value,unicode)):
                                value =  float(value)/1000000
                                if (str(value).startswith("0.000") or "e" in str(value).lower()): value = float(key_data[each_key]["value"])/1000
                            key_data[each_key]["value"] = value
                        if "subSegment" in key_data[each_key] and key_data[each_key]["subSegment"]: key_data[each_key]["subSegment"] = self.changeFormat(key_data[each_key]["subSegment"])
            if isinstance(key_data,list):
                key_data =  map(lambda td: self.desidedict(td) if "name" in td and (td["name"] in ["Total ICT Expenditure"] or "value" in td) else td , key_data)
        except Exception:
            print "EXCEPTION IN CHANGE FORMAT",traceback.format_exc()
        return key_data

    def telegramAlert(self,error):
        error_dict = {"worker_name" : str(self.worker_names["ict_sender"]), "error_desc" : str(error)}
        if self.config["production_server"] : self.telegram_alarm.telegramAlert(error_dict)

    def main(self, job, gearman_job):
        print "working................"
        try:
            data_changed = []
            json_data = json.loads(gearman_job.data)

            unique_id = json_data["unique_id"]
            timestamp = json_data["timestamp"]
            fresh_data_keys = deepcopy(json_data[unique_id]["fresh_data_keys"])
            json_data = cleanData(json_data, unique_id)

            ppt_found_flag = json_data.get("ppt_found", False)
            crawled_timestamp_dict = {}
            feedback_flag = json_data.get("feedback_flag", False)
            comp_id = ""
            mongo_company_name = ""
            original_company_name = ""
            data_Visualize_dict = {}
            replica_dict = {}
            if json_data["company_data"]:
                if "stripped_name" in json_data["company_data"][0]: mongo_company_name = json_data["company_data"][0]["stripped_name"]
                if "company_name" in json_data["company_data"][0]: original_company_name = json_data["company_data"][0]["company_name"]
                if "id" in json_data["company_data"][0]: comp_id = str(json_data["company_data"][0]["id"])

            try:
                if not json_data["platform_redis_data"]:
                    # json_data[unique_id], data_changed = self.data_analyzer_obj.ictAnalyzer(json_data["stored_data"], json_data[unique_id])
                    if not ("bypass_crawler" in json_data and json_data["bypass_crawler"]):
                        json_data[unique_id], data_changed = self.data_analyzer_obj.analyzer(json_data["stored_data"], json_data[unique_id])
                    crawled_timestamp_dict = self.getCrawledTimestamp(json_data[unique_id], crawled_timestamp_dict)
                    if "kable" in json_data[unique_id] and "pivotal" in json_data[unique_id]:
                        source_name, source_data = self.sortData(json_data[unique_id])
                        if source_name and source_data:
                            source_data =  self.onSourceChanges(source_data,source_name) if source_data and source_name in ["pivotal"] else source_data
                            data_Visualize_dict, replica_dict  = self.cleanData(source_data, source_name)
                    elif "kable" in json_data[unique_id] or "pivotal" in json_data[unique_id]:
                        source_name, source_data = ("kable",json_data[unique_id]["kable"]) if "kable" in json_data[unique_id] else ("pivotal" ,json_data[unique_id]["pivotal"])
                        if source_name and source_data:
                            source_data =  self.onSourceChanges(source_data,source_name) if source_data and source_name in ["pivotal"] else source_data
                            data_Visualize_dict, replica_dict  = self.cleanData(source_data, source_name)
                    # if "pivotal" in json_data[unique_id]:
                    #     pivotal = json_data[unique_id]["pivotal"]
                    #     pivotal_data_Visualize_dict, pivotal_replica_dict = self.cleanData(json_data[unique_id]["pivotal"], "pivotal")
                    #add sort and merge logic
                    # {"results" : data_Visualize_dict}
                    #print "\n data inside main...", json.dumps(json_data, indent = 4

                    if fresh_data_keys:
                        for data_key, data_val in json_data[unique_id].items():
                            if data_key in fresh_data_keys:
                                crawled_timestamp_dict[data_key] = timestamp
                    self.cache_obj.storeTabData("ict", comp_id, data_Visualize_dict, replica_dict, crawled_timestamp_dict)
                else:
                    data_Visualize_dict = json_data["platform_redis_data"]["company_data"]
                    replica_dict = json_data["platform_redis_data"]["replica"]

                    comp_id = json_data["platform_redis_data"]["company_id"]

            except Exception as e:
                print "Exception in ict sender",traceback.format_exc()
                self.telegramAlert(e)

            # print json.dumps(data_Visualize_dict)
            source_link_list = data_Visualize_dict.get('source_link',[])
            if source_link_list : data_Visualize_dict['source_link'] = [SourceLink(link) for link in source_link_list]
            
            if not self.config["source_link"]:
                print "Removing source link"
                data_Visualize_dict['source_link'] = []

            update_flag = False
            if data_changed:
                update_flag = data_changed[0]

            if "bypass_crawler" in json_data and json_data["bypass_crawler"]:
                data_changed = [ True ]

            bot_data_dict = {"timestamp": json_data["timestamp"],
                    "socket_id": json_data["socket_id"],
                    "query": json_data.get("query",""),
                    "company_name": json_data["company_data"][0]["company_name"] if json_data["company_data"] else "" ,
                    "tab_name": "ict",
                    "replica_data": replica_dict,
                    "company_id": comp_id,
                    "company_dict": json_data["company_data"],
                    "channel":json_data["channel"],
                    "query_details": json_data.get("query_details",{})}

            if len(json_data["company_data"]) >= 0:
                if "stripped_name" in json_data["company_data"][0]: mongo_company_name = json_data["company_data"][0]["stripped_name"]
                if "company_name" in json_data["company_data"][0]: original_company_name = json_data["company_data"][0]["company_name"]
                if "id" in json_data["company_data"][0]: comp_id = str(json_data["company_data"][0]["id"])
            # print json.dumps(json_data, indent = 4)
            ppt_found_flag = json_data.get("ppt_found", False)

            if not ppt_found_flag and not "ppt_flag" in json_data:

                data_for_ppt = {
                            "data" : data_Visualize_dict,
                            "company_data": json_data.get("company_data",[]),
                            "ppt_name" : json_data["timestamp"],
                            "tab_label" : "ict",
                            "channel" : json_data["channel"],
                            "socket_id" : json_data["socket_id"],
                            "req_obj_kable" : json_data["req_obj_kable"],
                            "req_obj_iv" : json_data["req_obj_iv"],
                            "req_obj_discover" : json_data["req_obj_discover"],
                            "feedback_flag": feedback_flag,
                            "update_flag": update_flag,
                            "query_details": json_data.get("query_details",{})
                            }
                self.gm_client.submit_job(str(self.worker_names["tata_ppt"]), json.dumps(data_for_ppt), background= True)

            data_status = False
            if data_Visualize_dict:
                data_status = True
                if json_data["channel"] in ["SFB","sfb_online"] and any(data_changed):
                    # return json.dumps(data_Visualize_dict)
                    if "ppt_flag" in json_data:
                        bot_data_dict["data"] = data_Visualize_dict
                        print "Response sent ..."
                        socketIO.emit('platform_tab_data_bot', bot_data_dict)


                elif any(data_changed):
                    # print json.dumps(data_Visualize_dict["kable"], indent = 4)
                    # ui_data = {"company_data" : {}, "company_name" : "", "crawled_timestamp" : "", "source_name" : "", "replica" : {}}
                    ui_data = {"channel":json_data["channel"],
                               "company_id": comp_id,
                               "company_data" : data_Visualize_dict,
                               "company_name" : original_company_name,
                               "crawled_timestamp" : json_data["timestamp"],
                               "source_name" : "kable", "replica" : {"company_data" : replica_dict}}
                    # print json.dumps({'ict_data': ui_data, "sId" : json_data["socket_id"]},indent =4)
                    # raw_input("--------")
                    print "Response sent ...."
                    socketIO.emit('tata_ict', {'ict_data': ui_data, "sId" : json_data["socket_id"]})
            elif json_data["channel"] not in ["SFB","sfb_online"] and any(data_changed):
                print "\n inside blank response : ", data_Visualize_dict
                print "Response sent ....."
                socketIO.emit('tata_ict', {'ict_data': data_Visualize_dict, "sId" : json_data["socket_id"],"company_id": comp_id})
            elif any(data_changed):
                # return json.dumps(data_Visualize_dict)
                if "ppt_flag" in json_data:
                    bot_data_dict["data"] = data_Visualize_dict
                    print "Response sent ......"
                    socketIO.emit('platform_tab_data_bot', bot_data_dict)
            heatmap_dict = {
                        "timestamp": json_data["timestamp"],
                        "socket_id": json_data["socket_id"],
                        "query": json_data["query"],
                        "data": data_Visualize_dict,
                        "company_id": comp_id,
                        "unique_id":json_data["socket_id"]+"_"+str(json_data["timestamp"]),
                        "tab_name": "ict",
                        "crawler_name": "ict",
                        "company_data": json_data["company_data"],
                        "channel" :json_data["channel"],
                        "query_details": json_data.get("query_details",{})

            }
            
            self.gm_client.submit_job('tata_heatmap_accumulator',json.dumps(heatmap_dict), background=True)
            print "Called Heatmap Accumulator........."
            
            if comp_id and json_data["channel"]=='ui':
                # coverage_channel = 'ui'
                # if json_data.get('company_coverage',False) : coverage_channel='coverage'
                # if json_data.get('query','') : self.gm_client.submit_job('tata_coverage_mongo_operations', json.dumps({'query':json_data.get('query',''),'company_id': comp_id,"company_name" : original_company_name,'tab':'ict','data_status': data_status,'channel' : coverage_channel}), background= True)
            
                coverage_data= {'query':json_data.get('query',''),'company_id': comp_id,"company_name" : original_company_name,'tab':'ict','data_status': data_status,'channel' : 'ui'}
                if json_data.get('company_coverage',False) :
                    coverage_data['channel'] ='coverage'
                    coverage_data['source_file_name'] = json_data.get("source_file_name","")
                self.gm_client.submit_job('tata_coverage_mongo_operations',json.dumps(coverage_data),background= True)
            
        except Exception as e:
            print "\n Error in ICT sender main  : ", traceback.format_exc()
            self.telegramAlert(e)

        return json.dumps({})

    def getCrawledTimestamp(self, ict_dict, crawled_timestamp_dict):
        for source, source_val in ict_dict.items():
            if "_crawled_timestamp" in source:
                temp_source = source.split("_crawled_timestamp")[0]
                crawled_timestamp_dict[temp_source] = source_val
        return crawled_timestamp_dict

if __name__ == "__main__":
    IctSender().gm_worker.work()
