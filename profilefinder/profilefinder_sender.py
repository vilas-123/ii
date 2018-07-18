import json
import re
import gearman
import redis
from copy import deepcopy
from common.get_proxy import GetProxyClass
from common.crawl_status_provider import cleanData
import traceback
from tatabot.telegram_alarm.telegram_alarm import TelegramAlarm
from people.mongodb_query import DBQuery
from ppt.profile_ppt import PersonProfile
from ppt.tcsppt import GenPPT
import time
import random
import socket
import os
from pymongo import MongoClient
from socketIO_client import SocketIO
socketIO = SocketIO('localhost', 9054, transports=['websocket'])

class ProfileFinderSender(object):

    def __init__(self ):
        self.ttl = 80000
        print("Profile Finder Sender Running ....!")
        self.proxy_dict = GetProxyClass().getProxy()
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.tcsppt_obj = GenPPT()
        self.ppt_obj = PersonProfile()
        self.threshold = -5
        self.mongo_obj = DBQuery()
        self.proxy_dict = GetProxyClass().getProxy()
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=5)
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task("tata_profile_finder_sender", self.main )
        self.telegram_alarm = TelegramAlarm()

    def botPPTgen(self, ppl_data, data_dict):
        link = ""
        resp = ""
        session_id = data_dict["session_id"]
        ppl_name = data_dict["name"]
        ppl_data = json.loads(ppl_data)
        if "data_info" in ppl_data:
            ppt_data = ppl_data["data_info"]
        else:
            ppt_data = ppl_data

        # if "company_id" not in ppt_data or not ppt_data["company_id"]:
        ppt_data["company_id"] = data_dict.get("company_id", "")

        if "company" in ppl_data and not ppl_data["company"]:
            ppl_data["company"] = "direct_person"
        link = self.ppt_obj.run(ppt_data)

        if link:
            url_link = "docs/" + "".join(str(link).partition("profile_ppts")[1:]).replace(" ","%20")
            ppt_name_show = url_link.split("/")[-1]
            heading = '<h3 class="documentHeading">' + random.choice(["Please get the Report here:","Your report is ready. Get it here: ", "Your wait is over. Here is the report: "]) + '</h3>'
            msg = "<div class='document_msg'><a href='javascript:void(0)' class='docName iframe_open' data_file=" + re.sub("pptx?$","pdf", url_link) + ">" + str(ppt_name_show) + '</a><div class="downloadDoc"><a href="' + url_link + '"></a></div><div class="clear"></div></div>'
            resp = heading + msg
        else:
            resp = random.choice(["Sorry, I couldn't find information for " + ppl_name,"Sorry. I dont have the information of the person your are looking for."])
        data_to_decider = data_dict["query"]
        data_to_decider["response_text"] = resp
        data_to_decider["send_to_ui"] = True
        self.gm_client.submit_job("tatabot_response_decider", json.dumps(data_to_decider), background = True)

    def mergeOldData(self, data_to_send, old_data):
        final_data = {}
        ignore_keys_list = ["link","period","description","institute_logo","location","company_industry","company_logo","relationship","authority_logo","contributors","inventors","image_link","linkedin_link","num_likes","num_comments","num_shares"]
        outer_keys = old_data.keys()
        crawled_timestamp = old_data.get("crawled_timestamp",int(time.time()))
        if "info" in outer_keys: outer_keys.remove("info")
        if "crawled_timestamp" in outer_keys: outer_keys.remove("crawled_timestamp")
        for key in outer_keys:
            final_data[key] = old_data[key]
        crawled_data = deepcopy(data_to_send["info"])
        db_data = deepcopy(old_data["info"])
        try:
            for section, details in crawled_data.items():
                if isinstance(details, dict):
                    for k,v in details.items():
                        if not v and (isinstance(v, str) or isinstance(v, unicode)):
                            if section in db_data and db_data[section] and k in db_data[section] and db_data[section][k]:
                                crawled_data[section][k] = db_data[section][k]
                        elif isinstance(v, list):
                            if section in db_data and db_data[section] and k in db_data[section] and db_data[section][k]:
                                if isinstance(db_data[section][k][0],str) or isinstance(db_data[section][k][0],unicode):
                                    crawled_data[section][k].extend(db_data[section][k])
                                    crawled_data[section][k] = list(set(crawled_data[section][k]))
                                elif isinstance(db_data[section][k][0], dict):
                                    old_data_keys = db_data[section][k][0].keys()
                                    for ignore_key in ignore_keys_list:
                                        if ignore_key in old_data_keys: old_data_keys.remove(ignore_key)
                                    to_compared_dicts = [{k:v for k,v in d.items() if k in old_data_keys} for d in crawled_data[section][k]]
                                    newly_added_keys = []
                                    if section in crawled_data and crawled_data[section] and k in crawled_data[section] and crawled_data[section][k]:
                                        newly_added_keys = list(set(crawled_data[section][k][0].keys()) - set(old_data_keys))
                                    for each_dict in db_data[section][k]:
                                        for ignore_key in ignore_keys_list:each_dict.pop(ignore_key,None)
                                        if each_dict not in to_compared_dicts:
                                            each_dict.update({k:"" for k in newly_added_keys})
                                            crawled_data[section][k].append(each_dict)
                        elif isinstance(v, dict):
                            if k in ["most_retweeted", "hashtags_most_used"]:
                                if section in db_data and db_data[section] and k in db_data[section] and db_data[section][k]:
                                    retweet_hasgtag_data = deepcopy(db_data[section][k])
                                    retweet_hasgtag_data.update(crawled_data[section][k])
                                    crawled_data[section][k] = deepcopy(retweet_hasgtag_data)
                            for v, inner_v in v.items():
                                if not inner_v and (isinstance(inner_v, str) or isinstance(inner_v, unicode)):
                                    if section in db_data and db_data[section] and k in db_data[section] and db_data[section][k] and v in db_data[section][k] and db_data[section][k][v]:
                                        crawled_data[section][k][v] = db_data[section][k][v]

                if isinstance(details, list):
                    if section in db_data and db_data[section]:
                        if isinstance(db_data[section][0], str) or isinstance(db_data[section][0], unicode):
                            crawled_data[section].extend(db_data[section])
                            crawled_data[section] = list(set(crawled_data[section]))
                        elif isinstance(db_data[section][0], dict):
                            old_data_keys = db_data[section][0].keys()
                            for ignore_key in ignore_keys_list:
                                if ignore_key in old_data_keys: old_data_keys.remove(ignore_key)
                            to_compared_dicts = [{k:v for k,v in d.items() if k in old_data_keys} for d in crawled_data[section]]
                            newly_added_keys = []
                            if section in crawled_data and crawled_data[section] and k in crawled_data[section] and crawled_data[section]:
                                newly_added_keys = list(set(crawled_data[section][0].keys()) - set(old_data_keys))
                            for each_dict in db_data[section]:
                                for ignore_key in ignore_keys_list:each_dict.pop(ignore_key,None)
                                if each_dict not in to_compared_dicts:
                                    each_dict.update({k:"" for k in newly_added_keys})
                                    crawled_data[section].append(each_dict)
            crawled_timestamp = int(time.time())
            print "---- Successfully merged old data with recently crawled data ----"
        except Exception as e:
            print "Error in merging:\n", traceback.format_exc(), e
            crawled_data = db_data
        final_data["info"] = crawled_data
        final_data["crawled_timestamp"] = crawled_timestamp
        return final_data

    def telegramAlert(self,error):
        error_dict = {"worker_name" : "tata_profile_finder_sender", "error_desc" : str(error)}
        if self.config["production_server"] :  self.telegram_alarm.telegramAlert(error_dict)

    def main(self, gjob, gdata):
        try:
            print "call received ..."
            profile_name =''
            data_dict = json.loads(gdata.data)
            unique_id = data_dict["unique_id"]
            timestamp = data_dict["timestamp"]
            data_dict = cleanData(data_dict, unique_id)
            acmlr_endmost_call = data_dict.get("endmost", False)
            bypass_crawler  = data_dict.get("bypass_crawler", False)
            company = data_dict.get("company","")
            company_id = data_dict.get("company_id",'')
            name = data_dict.get("name",'')
            socket_id = data_dict["socket_id"]
            call_from_tatabot = data_dict.get("call_from_tatabot",False)
            crawled_data = data_dict.get(unique_id, {})
            if bypass_crawler:
                data_to_send = crawled_data.get('mongo_data', {})
                emit_result = data_to_send
            elif not bypass_crawler and acmlr_endmost_call:
                bloomberg_data = crawled_data.get('profile_finder_bloomberg', {})
                linkdin_data = crawled_data.get('profile_finder_LinkedIn', {})
                ask_data = crawled_data.get('profile_finder_AskSearch', {})
                old_data = data_dict.get('old_data', {})
                if old_data and data_dict.get("twitter_flag",False) or data_dict.get("update_profile",False):
                    linkdin_data = self.mergeOldData(linkdin_data, old_data)
                if linkdin_data.get("info",{}) and self.resultExists(linkdin_data["info"]):
                    data_to_send = deepcopy(linkdin_data)
                else:
                    data_to_send = deepcopy(bloomberg_data)

                if ask_data and data_to_send:
                    data_to_send = self.mergeOldData(ask_data, data_to_send)

                if old_data and data_to_send.get('info',{}):
                    old_news = []
                    if data_to_send['info']['news'] and old_data['info']['news']:
                        old_news = deepcopy(old_data['info']['news'])
                        old_data['info']['news'] = []
                    data_to_send = self.mergeOldData(data_to_send, old_data)
                    old_data['info']['news'] = old_news


                if not data_dict.get('twitter_flag',False):
                    data_to_send.update({"crawled_timestamp":int(time.time()),"news_crawled_timestamp":int(time.time())})
                else:
                    if old_data.get("crawled_timestamp",0):c_timestamp = old_data['crawled_timestamp']
                    else:c_timestamp = int(time.time())
                    data_to_send.update({"crawled_timestamp":c_timestamp,"news_crawled_timestamp":int(time.time())})

                profile_name = data_to_send.get('info',{})
                profile_name = profile_name.get('profile',{})
                profile_name = profile_name.get('name','')
                data_to_send.update({"name":name,"company":company})
                if data_to_send and "info" in data_to_send and profile_name :
                    data_to_send["info"]["company_overview"] = self.addCompanyOverview(data_dict.get("company_overview",{}))
                    self.mongo_obj.insert(data_to_send)
                    emit_result = data_to_send
                else :
                    print "no data found for :",name,",",company
                    print "\nEntering data to blank collection in mongo"
                    data_to_send["crawled_timestamp"] = int(time.time())
                    self.mongo_obj.insertBlankProfile(data_to_send)
                    emit_result = {}

            if data_to_send.get("info",{}) and name:
                if "_id" in data_to_send: del data_to_send["_id"]
                redis_key = company_id + "_person_profile_" + name.strip().lower().replace(" ","_")
                self.redis_obj.setex(redis_key, self.ttl, json.dumps(data_to_send))
                print "====> Saved in redis"
        except Exception as e:
                print "Exception in tata_profile_finder sender",traceback.format_exc(), e
                self.telegramAlert(e)

        if "_id" in data_to_send.keys():del data_to_send['_id']
        try:
            if "background" not in data_dict and profile_name:
                data_to_send["company_id"] = company_id
                ppt_link = self.ppt_obj.run(data_to_send)
                if ppt_link.strip():
                    data_to_send["ppt_link"] = ppt_link
        except Exception, e:
            print traceback.format_exc()

        if "channel" in data_dict and data_dict["channel"] == "ui_p":
            ip = ""
            try:
                ip = socket.gethostbyname(socket.gethostname())
            except:
                print "socketError"
            #if ip in ["10.0.1.4", "127.0.1.1", "10.133.215.3"]:
            if ip:
                print "emitting to :",ip
                # socketIO = SocketIO('localhost', 9054, transports=['websocket'])
                socketIO.emit('tata_profile', {'profile_data': emit_result, "sId" : data_dict["socket_id"]})
                # socketIO.disconnect()
                # del socketIO
        if not profile_name: profile_name = data_dict.get("name","")
        if "background" in data_dict and profile_name:
            output = { "data_info" : data_to_send, "company": company, "name" : name}
            self.botPPTgen(json.dumps(output), data_dict)

        if call_from_tatabot and not "person_ppt_call" in data_dict:
            # if not data_to_send:
            #     data_to_send["name"] = name
            #     data_to_send["company"] = company
            # feature_data = {
            #     "query": data_dict.get("query",''),
            #     "person_info": data_to_send,
            #     "session_id": data_dict["session_id"],
            #     "redis_data": data_dict.get("redis_data",{}),
            #     "send_to_ui" : True
            # }
            # print "submitting to tata_person_features"
            # self.gm_client.submit_job( "tatabot_person_features",json.dumps( feature_data ), background = True)
            bot_responder_data = {
                    "timestamp": data_dict["timestamp"],
                    "socket_id": data_dict["socket_id"],
                    "query": data_dict["query"]["query"],
                    "company_name": company,
                    "data": data_to_send,
                    "replica_data": {},
                    "company_id": company_id,
                    "tab_name": "person_profile",
                    "company_dict": data_dict["redis_data"]["company_dict"],
                    "channel": data_dict["channel"],
                    "query_details": data_dict["redis_data"]["query_details"]
                }
            print "submitting to bot_responder..."
            if data_dict.get("update_profile",False) or data_dict.get("twitter_details",False):
                bot_responder_data["data"]["update_profile"] = True
                if not data_dict["bypass_crawler"]: bot_responder_data["old_data"] = data_dict["old_data"]
            socketIO.emit('platform_tab_data_bot', bot_responder_data)
        print ">>>>>>>>",name,company
        return json.dumps({})

    def addCompanyOverview(self, company_data):
        output = {}
        try:
            if "overview" in company_data and company_data["overview"]:
                output = company_data["overview"]
            if "key_financials" in company_data and company_data["key_financials"]:
                if "revenue" in company_data["key_financials"] and company_data["key_financials"]["revenue"]:
                    output["revenue"] = company_data["key_financials"]["revenue"]
        except Exception:
            print traceback.format_exc()
        return output

    def resultExists(self, final_result):
        result = deepcopy(final_result)
        flag = False
        try:
            result["profile"] = {key: result["profile"][key] for key in result["profile"] if key in ["exec_summary"]}
            result["contact"] = {key: result["contact"][key] for key in result["contact"] if key in ["twitter_id"]}
            del result["interests"]
            del result["skills"]
            for topic in result:
                if isinstance(result[topic], dict):
                    for each in result[topic]:
                        if result[topic][each]:
                            flag = True
                            break
                    if flag:
                        break
                else:
                    if result[topic]:
                        flag = True
                        break
        except Exception as e:
            print "Error in resultExists:\n", traceback.format_exc(),e
        return flag

if __name__ == '__main__':
    ProfileFinderSender().gm_worker.work()
