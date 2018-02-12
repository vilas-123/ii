import sys # sys.setdefaultencoding() does not exist, here!
reload(sys) # Reload does the trick!
sys.setdefaultencoding('UTF8')
import json
import pdb
import re
import sys
from copy import deepcopy
import traceback
import gearman
import redis
from recent_development.extract_source import GetSource
from common.mongo_get_store import MongoGetStore
from socketIO_client import SocketIO
from nltk.stem.porter import PorterStemmer
from common.crawl_status_provider import cleanData
from common.data_analyzer import DataAnalyzer
from common.platform_redis import PlatfromCacheDb
from tatabot.telegram_alarm.telegram_alarm import TelegramAlarm
from research.technology_merger import TechnologyMerger
socketIO = SocketIO('localhost', 9054, transports=['websocket'])


class ResearchTechnologySender(object):

    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.extract_source_obj = GetSource()
        self.threshold = -1
        self.cache_obj = PlatfromCacheDb()
        self.mongo_obj = MongoGetStore()
        self.data_analyzer_obj = DataAnalyzer()
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=12)
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["research_technology_sender"]), self.technologyDevSender )
        self.porter_stemmer = PorterStemmer()
        with open("recent_development/keyword.json","r") as main:
            self.keywords = json.load(main)
        self.telegram_alarm = TelegramAlarm()
        self.technology_merger = TechnologyMerger()

    def telegramAlert(self,error):
        error_dict = {"worker_name" : str(self.worker_names["recent_sender"]), "error_desc" : str(error)}
        if self.config["production_server"] : self.telegram_alarm.telegramAlert(error_dict)

##### change the merge and dumping logic
    def technologyDevSender(self, gjob, gdata):
        try:
            print "called research"
            data_dict = json.loads(gdata.data)
            # copy paste emit logic
            data_changed = []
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
                # import pdb; pdb.set_trace()
                if not data_dict["platform_redis_data"]:

                    crawled_timestamp_dict, recent_json = self.getCrawledTimestamp(recent_json, crawled_timestamp_dict)

                    # if fresh_data_keys:
                    #     for sk, sv in recent_json.items():
                    #         if sk in fresh_data_keys and sk not in ["bloomberg", "prnews", "agent3", "kable", "press_release","economic_times"]:
                    #             sv = self.extract_source_obj.getSource(kable_source, sv, company_name, summary_link)
                    #
                    #         recent_json[sk] = self.recentConversion(sv, timestamp,sk)

                    ##### new and old data analysis
                    # recent_json, data_changed = self.data_analyzer_obj.recentGeoAnalyzer(data_dict["stored_data"], recent_json, "recent_development")
                    ###merge and prioritize data
                    final_json, replica_json = self.technology_merger.main(recent_json)

                    if fresh_data_keys:
                        for nk, nv in recent_json.items():
                            if nk in fresh_data_keys:
                                crawled_timestamp_dict[nk] = timestamp
                                self.mongo_obj.storeCompanyData({ "collection_name" : self.config["research_collection"],
                                                         "crawled_timestamp" : timestamp, "source_name" : nk,
                                                         "company_name" : company_name, "company_data" : nv,
                                                         "company_id": company_id
                                                         })

                    self.cache_obj.storeTabData("research_technology", company_id, final_json, replica_json, crawled_timestamp_dict)
                else:
                    final_json = data_dict["platform_redis_data"]["company_data"]
                    replica_json = data_dict["platform_redis_data"]["replica"]
                    company_id = data_dict["platform_redis_data"]["company_id"]

            except Exception as e:
                print "Exception in recent sender", e
                self.telegramAlert(e)

            if any(data_changed): update_flag = True
            if ("bypass_crawler" in data_dict and data_dict["bypass_crawler"]) or fresh_data_keys:
                data_changed = [ True ]


            if (not ppt_found_flag and not "ppt_flag" in data_dict) and acmlr_endmost_call:
                ## TODO call to ppt
                pass

                # data_for_ppt = {
                #     "data" : recent_dev_ppt,
                #     "company_data": company_dict,
                #     "ppt_name" : data_dict["timestamp"],
                #     "tab_label" : "recent_development",
                #     "channel" : data_dict["channel"],
                #     "socket_id" : data_dict["socket_id"],
                #     "req_obj_kable" : data_dict["req_obj_kable"],
                #     "req_obj_iv" : data_dict["req_obj_iv"],
                #     "req_obj_discover" : data_dict["req_obj_discover"],
                #     "feedback_flag": feedback_flag,
                #     "update_flag": update_flag
                #     }
                # self.gm_client.submit_job(str(self.worker_names["tata_ppt"]), json.dumps(data_for_ppt), background= True)
            data_to_send = self.makeFinalJson(final_json, timestamp, replica_json, company_name, socket_id, company_id)
            bot_data_dict = {"timestamp": data_dict["timestamp"],
                        "socket_id": data_dict["socket_id"],
                        "query": data_dict["query"],
                        "company_name": company_name,
                        "data": data_to_send,
                        "replica_data": replica_json,
                        "company_id": company_id,
                        "tab_name": "research_technology",
                        "company_dict": company_dict,
                        "channel": channel,
                        "query_details": data_dict.get("query_details",{})}

            # if any(len(val)>0  for k, val in recent_development.iteritems()) and any(data_changed):
            #     if channel in ["SFB","sfb_online"]:
            #         # return json.dumps(recent_development)
            #         if "ppt_flag" in data_dict:
            #             socketIO.emit('platform_tab_data_bot', bot_data_dict)
            #     else:
            #         data_to_send = self.makeFinalJson(final_json, timestamp, replica_json, company_name, socket_id, company_id)
            #         socketIO.emit('company_details_accenture', json.dumps(data_to_send))
            if channel in ["SFB","sfb_online"]:
                if "ppt_flag" in data_dict and data_dict["classifier"] == "research_technology":
                    socketIO.emit('platform_tab_data_bot', bot_data_dict)

            elif channel not in ["SFB","sfb_online"] and any(data_changed):
                # data_to_send = self.makeFinalJson(final_json, timestamp, replica_json, company_name, socket_id, company_id)
                socketIO.emit('company_details_accenture', json.dumps(data_to_send))
            elif any(data_changed):
                # return json.dumps(recent_development)

                if "ppt_flag" in data_dict and data_dict["classifier"] == "research_technology":
                    socketIO.emit('platform_tab_data_bot', bot_data_dict)

        except Exception as e:
            print e
            self.telegramAlert(e)

        return json.dumps({})

    def makeFinalJson(self, input_json, timestamp, replica_json, company_name, socket_id, company_id):
        try:
            input_json["replica"] = {"company_data": replica_json, "company_name" : company_name }
            input_json["company_name"] = company_name
            input_json["crawled_timestamp"] = timestamp
            input_json["sId"] = socket_id
            input_json["company_id"] = company_id
        except Exception as e:
            print "\nError in makeFinalJson", traceback.format_exc(), e
        return input_json

    def getCrawledTimestamp(self, recent_dict, crawled_timestamp_dict):
        for source, source_val in recent_dict.items():
            if "_crawled_timestamp" in source:
                temp_source = source.split("_crawled_timestamp")[0]
                crawled_timestamp_dict[temp_source] = source_val

        for k, v in recent_dict.items():
            if "_crawled_timestamp" in k:
                del recent_dict[k]

        return crawled_timestamp_dict, recent_dict

    def dataMerger(self, recent_json):
        final_dict = {}
        kable_data = recent_json.get("kable", {})
        iv_data = recent_json.get("iv", {})
        bloomberg_data = recent_json.get("bloomberg", {})
        try:
            for key in set().union(kable_data, iv_data, bloomberg_data):
                if key in kable_data: final_dict.setdefault(key, []).extend(kable_data[key])
                if key in iv_data: final_dict.setdefault(key, []).extend(iv_data[key])
                if key in bloomberg_data: final_dict.setdefault(key, []).extend(bloomberg_data[key])

            for year in final_dict:
                history_list = list(set(final_dict[year]))
                history_list.sort()
                final_dict[year] = history_list

        except:
            print traceback.format_exc()

        if len(final_dict.keys()) > 1:
            for years in sorted(final_dict.keys(), reverse = True)[1:]:
                del final_dict[years]

        return final_dict

    def intoOldRecent(self, recent_development):
        old_recent = {}
        for year, info_list in recent_development.items():
            for each in info_list:

                each = re.sub(r"@#@upvote.*$", "", each)
                if year not in old_recent:
                    old_recent[year] = [each]
                elif year in old_recent:
                    old_recent[year].append(each)
        # print json.dumps(old_recent, indent = 4)

        return old_recent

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

    def replicaJson(self, recent_data):
        # print "before replica", recent_data
        replica_json = {}
        ref_dict = {}
        for year, news_list in recent_data.items():
            if year not in ref_dict : ref_dict[year] = 0
            for each in news_list:
                ref_dict[year]+=1
                recent_id = year + "_" + str(ref_dict[year])
                id_val = ""
                down_vote = ""
                net_result = ""
                upvote = ""
                try:
                    splitted_val = each.split("@#@")
                    data_val = splitted_val[0]
                    id_val = splitted_val[4].split(":")[-1]
                    down_vote = int(splitted_val[2].split(":")[-1])
                    net_result = int(splitted_val[3].split(":")[-1])
                    upvote = int(splitted_val[1].split(":")[-1])
                except Exception:
                    print "ERROR IN REPLICA JSON ::: ",traceback.format_exc()
                    continue

                dct = {
                    "upvote" : upvote,
                    "downvote" : down_vote,
                    "source_name" : "kable",
                    "source_link" : "kable.com",
                    "id" : id_val ,
                    "tab_name": "recent_development",
                    "net_result" : net_result
                }

                replica_json[recent_id] = dct
        # print json.dumps(replica_json, indent = 4)
        return replica_json

    def recentConversion(self, recent_development, timestamp,source_name):
        new_data = {}
        i = 0
        for year, info_list in recent_development.items():
            for each in info_list:
                i+=1
                if "@#@net_result" not in each:
                    each = each+"@#@upvote:0@#@downvote:0@#@net_result:0@#@id:"+str(timestamp)+"_"+str(source_name)+"_"+str(i)
                if year not in new_data:
                    new_data[year] = [each]
                elif year in new_data:
                    new_data[year].append(each)

        return new_data



if __name__ == '__main__':
    ResearchTechnologySender().gm_worker.work()
