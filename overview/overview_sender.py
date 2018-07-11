import json
import pdb
import sys
import pickle
import re
import  gearman
import redis
from copy import deepcopy
from bs4 import BeautifulSoup as bs
from common.mongo_get_store import MongoGetStore
from common.get_proxy import GetProxyClass
from common.crawl_status_provider import cleanData
import traceback
from socketIO_client import SocketIO
from common.data_analyzer import DataAnalyzer
from common.platform_redis import PlatfromCacheDb
from common.update_sourcelink import SourceLink
from tatabot.telegram_alarm.telegram_alarm import TelegramAlarm
socketIO = SocketIO('localhost', 9054, transports=['websocket'])


class OverviewSender(object):

    def __init__(self ):
        self.proxy_dict = GetProxyClass().getProxy()
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)

        self.threshold = -5
        self.cache_obj = PlatfromCacheDb()
        self.data_analyzer_obj = DataAnalyzer()
        self.mongo_obj = MongoGetStore()
        self.proxy_dict = GetProxyClass().getProxy()
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=12)
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["overview_sender"]), self.overviewSender )
        self.telegram_alarm = TelegramAlarm()

    def telegramAlert(self,error):
        error_dict = {"worker_name" : str(self.worker_names["overview_sender"]), "error_desc" : str(error)}
        if self.config["production_server"] :  self.telegram_alarm.telegramAlert(error_dict)

    def overviewSender(self, gjob, gdata):
        print "call received ..."
        data_dict = json.loads(gdata.data)
        unique_id = data_dict["unique_id"]
        timestamp = data_dict["timestamp"]
        skip_call = data_dict.get("skip_call", False)
        overview_dict = deepcopy(data_dict[unique_id])
        print "SOURCES : ",filter(lambda source : source in self.config["overview_sources"] ,overview_dict.keys())
        fresh_data_keys = deepcopy(data_dict[unique_id]["fresh_data_keys"])
        print "FRESH KEYS : ",fresh_data_keys
        data_dict = cleanData(data_dict, unique_id)
        ppt_found_flag = data_dict.get("ppt_found", False)
        acmlr_endmost_call = data_dict.get("endmost", True)
        company_dict = data_dict["company_data"]
        socket_id = data_dict["socket_id"]
        company_name , company_id = "" , ""
        feedback_flag = data_dict.get("feedback_flag", False)
        update_flag = False
        data_changed = []
        if feedback_flag: ppt_found_flag = False
        crawled_timestamp_dict = {}
        if company_dict:
            company_name = company_dict[0]["company_name"]
            company_id = company_dict[0]["id"]

        try:
            if not data_dict["platform_redis_data"]:
                try:
                    crawled_timestamp_dict, overview_dict = self.getCrawledTimestamp(overview_dict, crawled_timestamp_dict)

                    if fresh_data_keys:
                        overview_dict = self.dataConversionOverview(overview_dict, company_name, timestamp, fresh_data_keys)

                    overview_dict, data_changed = self.data_analyzer_obj.overviewAnalyzer(data_dict["stored_data"], overview_dict)
                    old_overview_json, final_merged, total_data, replica_json = self.mergeOverview(overview_dict)

                    if fresh_data_keys:
                        for data_key, data_val in overview_dict.items():
                            if data_key in fresh_data_keys:
                                crawled_timestamp_dict[data_key] = timestamp
                            # if data_key in fresh_data_keys and "overview" in data_val and (data_val["overview"] and any(value for value in data_val["overview"].values())):
                                self.mongo_obj.storeCompanyData({ "crawled_timestamp": timestamp, "collection_name": self.config["overview_collection"],
                                                                 "company_name": company_name, "company_id": company_id,
                                                                 "company_data": data_val, "source_name" : data_key})

                    self.cache_obj.storeTabData("overview", company_id, old_overview_json, replica_json, crawled_timestamp_dict)
                except Exception as er1:
                    print "Exception in overview merging", er1
                    self.telegramAlert(er1)

            else:
                old_overview_json = data_dict["platform_redis_data"]["company_data"]
                replica_json = data_dict["platform_redis_data"]["replica"]
                company_id = data_dict["platform_redis_data"]["company_id"]

        except Exception as e:
            print "Exception in overview sender", e
            self.telegramAlert(e)

        # print json.dumps(old_overview_json)
        source_link_list = old_overview_json.get('source_link',[])
        if source_link_list : old_overview_json['source_link'] = [SourceLink(link) for link in source_link_list]

        #print old_overview_json["overview"]["summarized_description"]
        
        
        
        if not self.config["source_link"]:
            print "Removing source link"
            old_overview_json['source_link'] = []
        
        

        try:
            modifing_old_overview_json = old_overview_json
            if "overview" in modifing_old_overview_json and "description" in modifing_old_overview_json["overview"] and modifing_old_overview_json["overview"]["description"]:
                tag_overview = modifing_old_overview_json["overview"]["description"]
                modifing_old_overview_json["overview"]["description"] = re.sub('<br>', '', tag_overview)
                #print old_overview_json["overview"]["description"]
                if "summarized_description" in modifing_old_overview_json["overview"]:
                    tag_description = modifing_old_overview_json["overview"]["summarized_description"]
                    modifing_old_overview_json["overview"]["summarized_description"] = re.sub('<br>', '', tag_description)
                old_overview_json = modifing_old_overview_json
        #print old_overview_json["overview"]["summarized_description"]
        except Exception as e:
            print "Exception in overview_tag", e

        if any(data_changed): update_flag = True

        if "bypass_crawler" in data_dict and data_dict["bypass_crawler"]:
            data_changed = [ True ]

        if (not ppt_found_flag and not "ppt_flag" in data_dict) and acmlr_endmost_call:

            overviewToPpt = deepcopy(old_overview_json)

            if not ("overview" in old_overview_json and (old_overview_json["overview"] and any(value  for value in old_overview_json["overview"].values()))):
                overviewToPpt = {}

            data_for_ppt = {
                        "data" : overviewToPpt,
                        "company_data": company_dict,
                        "ppt_name" : data_dict["timestamp"],
                        "tab_label" : "overview",
                        "channel" : data_dict["channel"],
                        "socket_id" : data_dict["socket_id"],
                        "req_obj_kable" : data_dict["req_obj_kable"],
                        "req_obj_iv" : data_dict["req_obj_iv"],
                        "req_obj_discover" : data_dict["req_obj_discover"],
                        "feedback_flag" : feedback_flag,
                        "update_flag": update_flag
                        }
            self.gm_client.submit_job(str(self.worker_names["tata_ppt"]), json.dumps(data_for_ppt), background= True)

        bot_data_dict = {"timestamp": data_dict["timestamp"],
                    "socket_id": data_dict["socket_id"],
                    "query": data_dict["query"],
                    "company_name": company_name,
                    "data": old_overview_json,
                    "replica_data": replica_json,
                    "company_id": company_id,
                    "tab_name": "overview",
                    "company_dict": company_dict,
                    "channel" :data_dict["channel"],
                    "query_details": data_dict.get("query_details",{})}
        data_dict["company_data"][0]["company_name"] = company_name

        heatmap_dict = {"timestamp": data_dict["timestamp"],
                    "socket_id": data_dict["socket_id"],
                    "query": data_dict["query"],
                    "data": old_overview_json,
                    "company_id": company_id,
                    "unique_id":data_dict["socket_id"]+"_"+str(data_dict["timestamp"]),
                    "tab_name": "overview",
                    "crawler_name": "overview",
                    "company_data": data_dict["company_data"],
                    "channel" :data_dict["channel"],
                    "query_details": data_dict.get("query_details",{})
        }

        data_status = False
        if "overview" in old_overview_json and (old_overview_json["overview"] and any(value for value in old_overview_json["overview"].values())) :
            data_status = True
            if data_dict["channel"] in ["SFB","sfb_online"] and "classifier" in data_dict and data_dict["classifier"] in ["overview"] and acmlr_endmost_call and not skip_call:
                # return json.dumps(old_overview_json)

                if "ppt_flag" in data_dict:

                    if "person_ppt_call" in data_dict:
                        bot_data_dict["person_ppt_call"] = True
                    socketIO.emit('platform_tab_data_bot', bot_data_dict)
		    print "====> Data emitted to BOT"
            elif data_dict["channel"] not in ["SFB","sfb_online"] and any(data_changed):
                # print "data", json.dumps(old_overview_json, indent=3)
                socketIO.emit('tata_overview', {"company_data" : old_overview_json,
                                                "replica" : {"company_data": replica_json, "company_name" : company_name } ,
                                                "company_name": company_name,
                                                "crawled_timestamp" : timestamp,
                                                "source_name" : "kable",
                                                "sId" : socket_id,
                                                "company_id" : company_id})

        elif data_dict["channel"] not in ["SFB","sfb_online"]:
            # if not filter(lambda source : source not in data_dict[unique_id] ,self.config["overview_sources"]):
            if acmlr_endmost_call and not skip_call:
                socketIO.emit('tata_overview', {"company_data" : {}, "sId" : socket_id,"company_id" : company_id})
            else:
                print "CALL NOT RECEIVED FROM ALL THE SOURCES"

        if data_dict["channel"] in ["SFB","sfb_online"] and "classifier" in data_dict and data_dict["classifier"] in ["overview"] and acmlr_endmost_call and not skip_call:
            # return json.dumps(old_overview_json)
            # socketIOBot = SocketIO('localhost', 8054, transports=['websocket'])
            if "ppt_flag" in data_dict:
                if "person_ppt_call" in data_dict:
                    bot_data_dict["person_ppt_call"] = True
                socketIO.emit('platform_tab_data_bot', bot_data_dict)
		print "====> Data emitted to BOT"
        if acmlr_endmost_call and not skip_call:
            self.gm_client.submit_job('tata_heatmap_accumulator',json.dumps(heatmap_dict), background=True)
            print 'data sent to heatmap'
        
        if acmlr_endmost_call and not skip_call and company_id and data_dict["channel"]=='ui':
            # coverage_channel = 'ui'
            # if data_dict.get('company_coverage',False) : coverage_channel='coverage'
            # if data_dict.get('query','') : self.gm_client.submit_job('tata_coverage_mongo_operations', json.dumps({'query':data_dict.get('query',''),'company_id': company_id,"company_name": company_name,'tab':'overview','data_status': data_status,'channel' : coverage_channel}), background= True)
            
            coverage_data= {'query':data_dict.get('query',''),'company_id': company_id,"company_name": company_name,'tab':'overview','data_status': data_status,'channel' : 'ui'}
            if data_dict.get('company_coverage',False) :
                coverage_data['channel'] ='coverage'
                coverage_data['source_file_name'] = data_dict.get("source_file_name","")
            self.gm_client.submit_job('tata_coverage_mongo_operations',json.dumps(coverage_data),background= True)
            
        return json.dumps({})

    def getCrawledTimestamp(self, overview_dict, crawled_timestamp_dict):
        for source, source_val in overview_dict.items():
            if "_crawled_timestamp" in source:
                temp_source = source.split("_crawled_timestamp")[0]
                crawled_timestamp_dict[temp_source] = source_val

        for k, v in overview_dict.items():
            if "_crawled_timestamp" in k:
                del overview_dict[k]


        return crawled_timestamp_dict, overview_dict

    def dataConversionOverview(self, total_data, mongo_company_name, timestamp, fresh_data_keys ):
        # total_data = {}
        # total_data["kable"] = data["kable"]
        # total_data["iv"] = data["iv"]
        # total_data["wikipedia"] = data["wiki"]
        # total_data["bloomberg"] = data["bloomberg"]
        i = 0
        for data_key, old_data in total_data.items():
            if "overview" in total_data[data_key] and data_key in fresh_data_keys:
                for k, v in total_data[data_key]["overview"].items():
                    i+=1
                    del total_data[data_key]["overview"][k]
                    k = k+"@#@upvote:0@#@downvote:0@#@net_result:0@#@id:"+str(timestamp)+"_"+str(data_key)+"_"+str(i)
                    total_data[data_key]["overview"][k] = v
        return total_data


    def mergeOverview(self, total_data):
        overview_json_format = json.load(open("./overview/overview.json", "r"))
        overview_json_format["overview"]["founder"] = ""
        overview_json_format["overview"]["geographic_presence"] = ""
        overview_json = deepcopy(overview_json_format)
        old_overview_json = deepcopy(overview_json_format)
        replica_json = deepcopy(overview_json_format)


        for k, v in overview_json_format["overview"].items():

            if k in ["summarized_description"]:
                continue

            sort_dict = {}
            for data_key, data in total_data.items():
                sort_dict[data_key] = {}
                if data_key in self.config["overview_sources"] and "overview" in data:
                    for inner_k, inner_v in data["overview"].items():

                        if k == re.sub(r"@#@upvote.*$", "", inner_k) and inner_v:
                            sort_dict[data_key][inner_k] = inner_v
                            break

            # print "before", sort_dict

            best_score_key, source_name, id_val, down_vote, upvote, net_result = self.sortOverview(sort_dict)


            source_link = ""
            # print "\nbest_score_key: ", best_score_key, "source_name", source_name
            element_dict = {  "id" : id_val,
                            "downvote": down_vote,
                            "net_result" : net_result,
                            "upvote": upvote,
                            "tab_name": "overview",
                            "source_name": source_name,
                            "source_link": source_link
                        }

            if best_score_key:
                del overview_json["overview"][k]
                overview_json["overview"][best_score_key] = sort_dict[source_name][best_score_key]
                old_overview_json["overview"][k] = sort_dict[source_name][best_score_key]
                source_link = "".join(total_data[source_name]["source_link"])
                if source_link: element_dict["source_link"] =  source_link
                if re.sub(r"@#@upvote.*$", "", best_score_key) == "description":
                    summ_des_key = "summarized_description"
                    summ_des_key_list = filter(lambda key : summ_des_key == re.sub(r"@#@upvote.*$", "", key) , total_data[source_name]["overview"].keys())
                    select_summ_des_key = summ_des_key_list[0] if summ_des_key_list else ""
                    if select_summ_des_key:
                        overview_json["overview"][select_summ_des_key] = total_data[source_name]["overview"][select_summ_des_key]
                        old_overview_json["overview"][summ_des_key] = total_data[source_name]["overview"][select_summ_des_key]
                        replica_json["overview"][summ_des_key] = element_dict

            replica_json["overview"][k] = element_dict



        for data_key, data in total_data.items():
            if data_key in self.config["overview_sources"] and "source_link" in data and data["source_link"]:
                all_links = filter(None,data["source_link"])
                overview_json["source_link"].extend(all_links)
                old_overview_json["source_link"].extend(all_links)
                replica_json["source_link"].extend(all_links)

        return old_overview_json, overview_json, total_data, replica_json

    def sortOverview(self, sort_dict):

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
            except Exception:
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
        except Exception:
            print "ERROR in getParameter : ",traceback.format_exc()
        return id_val, down_vote, net_result, upvote

if __name__ == '__main__':
    OverviewSender().gm_worker.work()
