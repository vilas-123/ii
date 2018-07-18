import json
import pdb
import sys
from copy import deepcopy
import traceback
import gearman
import redis
import re
import time
from common.mongo_get_store import MongoGetStore
from socketIO_client import SocketIO
from common.crawl_status_provider import cleanData
# from common.data_analyzer import DataAnalyzer
from common.platform_redis import PlatfromCacheDb
from swot.swot_analyzer import SwotAnalyzer
from common.update_sourcelink import SourceLink
from tatabot.telegram_alarm.telegram_alarm import TelegramAlarm
socketIO = SocketIO('localhost', 9054, transports=['websocket'])


class SWOTSender(object):

    def __init__(self):
        print "sender----------"
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.threshold = -5
        self.cache_obj = PlatfromCacheDb()
        self.data_analyzer_obj = SwotAnalyzer()
        self.mongo_obj = MongoGetStore()
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=12)
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["swot_sender"]), self.swotSender )
        self.telegram_alarm = TelegramAlarm()

    def telegramAlert(self,error):
        error_dict = {"worker_name" : str(self.worker_names["swot_sender"]), "error_desc" : str(error)}
        if self.config["production_server"] : self.telegram_alarm.telegramAlert(error_dict)

    def swotSender(self, gjob, gdata):
        data_dict = json.loads(gdata.data)
        print "call received"
        unique_id = data_dict["unique_id"]
        fresh_data_keys = data_dict[unique_id]["fresh_data_keys"]
        data_dict = cleanData(data_dict, unique_id)
        swot_format = json.load(open("./swot/swot_analysis.json", "r"))
        # swot_json = data_dict[unique_id].get("kable", swot_format)
        feedback_flag = data_dict.get("feedback_flag", False)
        swot_json = data_dict[unique_id]
        ppt_found_flag = data_dict.get("ppt_found", False)
        if feedback_flag: ppt_found_flag = False
        company_dict = data_dict["company_data"]
        acmlr_endmost_call = data_dict.get("endmost", True)
        timestamp = data_dict["timestamp"]
        socket_id = data_dict["socket_id"]
        update_flag = False
        bot_data_dict = {}
        company_name , company_id = "" , ""
        crawled_timestamp_dict = {}
        data_changed = []
        if company_dict:
            company_name = company_dict[0]["company_name"]
            print "company_name : ",company_name
            company_id = company_dict[0]["id"]

        try:
            if not data_dict["platform_redis_data"]:
                crawled_timestamp_dict, swot_json = self.getCrawledTimestamp(swot_json, crawled_timestamp_dict)

                if fresh_data_keys:
                    for skey, sval in swot_json.items():
                        if skey in fresh_data_keys:
                            swot_json[skey] = self.swotConversion(sval, timestamp,skey)

                if not ("bypass_crawler" in data_dict and data_dict["bypass_crawler"]):
                    swot_json, data_changed = self.data_analyzer_obj.analyzer(data_dict["stored_data"], swot_json)
                replica_swot, final_swot, old_swot = self.mergeSwot(swot_json)

                if fresh_data_keys:
                    for source_k, source_v in swot_json.items():
                        if source_k in fresh_data_keys:
                            crawled_timestamp_dict[source_k] = timestamp
                            self.mongo_obj.storeCompanyData({ "crawled_timestamp": timestamp, "collection_name" : self.config["swot_collection"],
                                                     "company_name" : company_name, "company_data" : source_v,
                                                     "company_id" : company_id,
                                                     "source_name" : source_k })

                self.cache_obj.storeTabData("swot", company_id, old_swot, replica_swot, crawled_timestamp_dict)
            else:
                old_swot = data_dict["platform_redis_data"]["company_data"]
                replica_swot = data_dict["platform_redis_data"]["replica"]

                company_id = data_dict["platform_redis_data"]["company_id"]

        except Exception as e:
            print "Exception in swot sender", traceback.format_exc()
            self.telegramAlert(e)

        # print json.dumps(old_swot)
        source_link_list = old_swot.get('source_link',[])
        if source_link_list : old_swot['source_link'] = [SourceLink(link) for link in source_link_list]
        
        
        if not self.config["source_link"]:
            print "Removing source link"
            old_swot['source_link'] = []

        if any(data_changed): update_flag = True

        if "bypass_crawler" in data_dict and data_dict["bypass_crawler"]:
            data_changed = [ True ]
        if (not ppt_found_flag and not "ppt_flag" in data_dict) and acmlr_endmost_call :

            if all(len(value)==0 for value in old_swot["swot"].values()):
                old_swot = {}

            data_for_ppt = {
                    "data" : old_swot,
                    "company_data": company_dict,
                    "ppt_name" : data_dict["timestamp"],
                    "tab_label" : "swot",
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
        if old_swot and not self.swotBlank(old_swot):
            data_status = True
            if data_dict["channel"] not in ["SFB","sfb_online"] and any(data_changed):
                socketIO.emit('tata_swot', {'swot_data': {"company_data" : old_swot},
                            "replica" : {"company_data": replica_swot, "company_name" : company_name },
                            "company_name": company_name,
                            "crawled_timestamp" : timestamp,
                            "source_name" : "kable",
                            "sId" : socket_id,
                            "company_id": company_id})

        elif data_dict["channel"] not in ["SFB","sfb_online"] and any(data_changed):
            socketIO.emit('tata_swot', {"company_data" : {}, "sId" : socket_id})

        if data_dict["channel"] in ["SFB","sfb_online"] and "classifier" in data_dict and data_dict["classifier"] in ["swot","strategy"] and any(data_changed):
            if "ppt_flag" in data_dict:
                bot_data_dict = {"timestamp": data_dict["timestamp"],
                        "socket_id": data_dict["socket_id"],
                        "query": data_dict["query"],
                        "company_name": company_name,
                        "data": old_swot,
                        "replica_data": replica_swot,
                        "company_id": company_id,
                        "tab_name": "swot",
                        "company_dict": company_dict,
                        "channel" : data_dict["channel"],
                        "query_details": data_dict.get("query_details",{})}
                socketIO.emit('platform_tab_data_bot', bot_data_dict)

        if acmlr_endmost_call and company_id and data_dict["channel"] == 'ui' :
            # coverage_channel = 'ui'
            # if data_dict.get('company_coverage',False) : coverage_channel='coverage'
            # if data_dict.get('query','') : self.gm_client.submit_job('tata_coverage_mongo_operations', json.dumps({'query':data_dict.get('query',''),'company_id': company_id,"company_name": company_name,'tab':'swot','data_status': data_status,'channel' : coverage_channel}), background= True)
                
            coverage_data = {'query':data_dict.get('query',''),'company_id': company_id,"company_name": company_name,'tab':'swot','data_status': data_status,'channel' : 'ui'}
            if data_dict.get('company_coverage',False) :
                coverage_data['channel'] ='coverage'
                coverage_data['source_file_name'] = data_dict.get("source_file_name","")
            self.gm_client.submit_job('tata_coverage_mongo_operations',json.dumps(coverage_data),background= True)

        return json.dumps({})

    def getCrawledTimestamp(self, swot_dict, crawled_timestamp_dict):
        for source, source_val in swot_dict.items():
            if "_crawled_timestamp" in source:
                temp_source = source.split("_crawled_timestamp")[0]
                crawled_timestamp_dict[temp_source] = source_val

        for k, v in swot_dict.items():
            if "_crawled_timestamp" in k:
                del swot_dict[k]
        return crawled_timestamp_dict, swot_dict


    def swotConversion(self, swot_json, timestamp,source):
        swot_replica = deepcopy(swot_json)
        i = 0
        if "swot" in swot_json:
            for k, v in swot_json["swot"].items():
                i+=1
                del swot_json["swot"][k]
                k = k+"@#@upvote:0@#@downvote:0@#@net_result:0@#@id:"+"_".join(str(timestamp).split("."))+"_"+str(i)+"_"+str(source)
                swot_json["swot"][k] = v

        if "summary" in swot_json:
            i+=1
            summary_value = swot_json["summary"]
            del swot_json["summary"]
            k = "summary"+"@#@upvote:0@#@downvote:0@#@net_result:0@#@id:"+"_".join(str(timestamp).split("."))+"_"+str(i)+"_"+str(source)
            swot_json[k] = summary_value
        return swot_json

    def sortSwot(self, sort_dict):

        all_keys = []
        source_name = ""
        for key_name in sort_dict :
            all_keys.extend(sort_dict[key_name].keys())

        tmp_dct = {}
        return_key = ""


        for k in all_keys:
            try:
                net_result = k.split("@#@")[3].split(":")[-1]
                if net_result not in tmp_dct :
                    tmp_dct[net_result] = [k]
                else:
                    tmp_dct[net_result].append(k)
            except:
                continue

        if tmp_dct:
            highest_score = max(tmp_dct.keys(), key=int)
            if int(highest_score) > self.threshold:
                return_key = tmp_dct[highest_score][0]
                for key_name, key_val in sort_dict.items():
                    if return_key in key_val:
                        source_name = key_name
                        break
        id_val = ""
        down_vote = ""
        net_result = ""
        upvote = ""

        if return_key:
            id_val, down_vote, net_result, upvote = self.getParameter(return_key)

        return return_key, source_name, id_val, down_vote, upvote, net_result

    def mergeSwot(self, swot_json):
        swot_format = json.load(open("./swot/swot_analysis.json", "r"))
        replica_swot = deepcopy(swot_format)
        old_swot = deepcopy(swot_format)
        new_swot = deepcopy(swot_format)

        swot_keys = swot_format["swot"].keys() + ["summary"]

        for swot_key in swot_keys:
            sort_dict = {}
            for skey, sval in swot_json.items():
                sort_dict[skey] = {}

                if swot_key in ["summary"]:
                    for inner_k, inner_v in sval.items():
                        if swot_key == re.sub(r"@#@upvote.*$", "", inner_k) and inner_v:
                            sort_dict[skey][inner_k] = inner_v
                            break
                elif "swot" in sval:
                    for inner_k, inner_v in sval["swot"].items():
                        if "_summarized" in inner_k:
                            continue
                        if swot_key == re.sub(r"@#@upvote.*$", "", inner_k) and inner_v:
                            sort_dict[skey][inner_k] = inner_v
                            break

            best_score_key, source_name, id_val, down_vote, upvote, net_result = self.sortSwot(sort_dict)

            if best_score_key:
                best_value = sort_dict[source_name][best_score_key]
                search_key = swot_key+"_summarized"
                select_sum_key = filter(lambda key : re.sub(r"@#@upvote.*$", "", key) == search_key,swot_json[source_name]["swot"].keys() )
                select_sum_value = []
                select_sum_key = "".join(select_sum_key)
                if select_sum_key:

                    select_sum_value = swot_json[source_name]["swot"][select_sum_key]


                source_link = "".join(swot_json[source_name]["source_link"])
                replica_element = {"id" : id_val,
                                    "downvote": down_vote,
                                    "net_result" : net_result,
                                    "upvote": upvote,
                                    "source_name": source_name,
                                    "tab_name": "swot",
                                    "source_link": source_link}

                if swot_key in ["summary"]:
                    del new_swot[swot_key]
                    new_swot[best_score_key] = best_value
                    old_swot[swot_key] = best_value
                    replica_swot[swot_key] = replica_element
                else:
                    del new_swot["swot"][swot_key]
                    new_swot["swot"][best_score_key] = best_value
                    old_swot["swot"][swot_key] = best_value
                    replica_swot["swot"][swot_key] = replica_element
                    summarized_key = swot_key+"_summarized"
                    new_swot["swot"][select_sum_key] = select_sum_value
                    old_swot["swot"][summarized_key] = select_sum_value
                    replica_swot["swot"][summarized_key] = replica_element

                old_swot["source_link"] = list(set( old_swot["source_link"] + swot_json[source_name]["source_link"] ))
                new_swot["source_link"] = list(set( new_swot["source_link"] + swot_json[source_name]["source_link"] ))
                replica_swot["source_link"] = list(set( replica_swot["source_link"] + swot_json[source_name]["source_link"] ))

        return replica_swot, new_swot, old_swot


    def getParameter(self, return_key):

        id_val = ""
        down_vote = ""
        net_result = ""
        upvote = ""
        try:
            splitted_val = return_key.split("@#@")
            id_val = splitted_val[4].split(":")[-1]
            down_vote = int(splitted_val[2].split(":")[-1])
            net_result = int(splitted_val[3].split(":")[-1])
            upvote = int(splitted_val[1].split(":")[-1])
        except:
            pass
        return id_val, down_vote, net_result, upvote

    def swotBlank(self,swot):
        bol_agent = True
        if "swot" in swot and filter(lambda k: swot["swot"][k], swot["swot"].keys()): bol_agent = False
        return bol_agent



# def sendSWOT(self, timestamp, kable_source, summary_link, socket_id, mongo_compnay_name, data_dict, req_obj_dict, ppt_found_flag, company_id):
    #     swot_json = {}
    #     swot_db = False
    #     mongo_result = self.getDataFromMongoSwot(mongo_compnay_name, self.config["swot_collection"], company_id)
    #     if not mongo_result:
    #         print "\n\t\t Function called for extractiion swot data from sources."
    #         swot_json = self.swot_obj.scrapSWOTKable(self.summary_dict, summary_link, kable_source)
    #         swot_json = self.getSummerizedSwot(deepcopy(swot_json))
    #         old_swot = deepcopy(swot_json)
    #         new_swot = self.swotConversion(swot_json, timestamp)
    #         replica_swot, final_swot, old_swot = self.mergeSwot(new_swot)
    #     else:
    #         swot_db = True
    #         new_swot = mongo_result
    #         replica_swot, final_swot, old_swot = self.mergeSwot(new_swot)
    #
    #     if all(len(value)==0 for value in old_swot["swot"].values()):
    #        old_swot = {}
    #
    #     if not ppt_found_flag:
    #         data_for_ppt = {
    #                 "data" : old_swot,
    #                 "ppt_name" : data_dict["timestamp"],
    #                 "tab_label" : "swot",
    #                 "channel" : req_obj_dict["channel"],
    #                 "socket_id" : socket_id,
    #                 "req_obj_kable" : req_obj_dict["req_obj_kable"],
    #                 "req_obj_iv" : req_obj_dict["req_obj_iv"],
    #                 "req_obj_discover" : req_obj_dict["req_obj_discover"]
    #                 }
    #         self.gm_client.submit_job(str(self.worker_names["tata_ppt"]), json.dumps(data_for_ppt), background= True)
    #
    #     if old_swot and not all(len(value)==0 for value in old_swot["swot"].values()):
    #         if data_dict["channel"] not in ["SFB"]:
    #             socketIO.emit('tata_swot', {'swot_data': {"company_data" : old_swot},
    #                         "replica" : {"company_data": replica_swot, "company_name" : mongo_compnay_name },
    #                         "company_name": mongo_compnay_name,
    #                         "crawled_timestamp" : timestamp,
    #                         "source_name" : "kable",
    #                         "sId" : socket_id})
    #         if not swot_db:
    #             self.mongo_obj.storeCompanyData({ "crawled_timestamp": timestamp, "collection_name" : self.config["swot_collection"],
    #                                              "company_name" : mongo_compnay_name, "company_data" : final_swot,
    #                                              "company_id" : company_id,
    #                                              "source_name" : "kable"})
    #     elif data_dict["channel"] not in ["SFB"]:
    #         socketIO.emit('tata_swot', {"company_data" : {}, "sId" : socket_id})
    #
    #     return old_swot

if __name__ == '__main__':
    SWOTSender().gm_worker.work()
