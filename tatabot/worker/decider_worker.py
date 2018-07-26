import redis
import gearman
import json
import traceback
import time
import random
import MySQLdb
import os
from bs4 import BeautifulSoup
from telegram_alarm.telegram_alarm import TelegramAlarm
from copy import deepcopy
from socketIO_client import SocketIO
socketIO = SocketIO('localhost', 9054, transports=['websocket'])

class Decider():
    def __init__(self):

        with open("../web/config.json") as filename:
            self.config = json.load(filename)
        with open("./worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        with open("proactive_feature/questions.json") as proactive_json:
            self.proactive_json = json.load(proactive_json)
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=2)
        self.skype_redis_obj = redis.StrictRedis(host='localhost', port=6379, db=12)
        self.ttl = 100000
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["decider"]), self.decider)
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.db = MySQLdb.connect("localhost", "root", str(self.config["mysql_password"]), "tataDb", charset='utf8', use_unicode=True)
        self.db.ping(True)
        self.cursor = self.db.cursor()
        self.emit_on = "response_decider"
        self.total_sources = 2
        self.suggestion = False
        self.no_response = "DONT_SEND_RESPONSE"
        self.telegram_alarm = TelegramAlarm()
        self.light_append = ["I have found the following from an external source.<br>","Here is some information from the external source.<br>"]
        self.light_meanwhile = ["Here you go. Meanwhile I've got following information from external sources:<br>",
                                "I found this on the internet<br>"]

        self.sharepoint_append = ["Please have a look at below document <br>",
                                  "I found the following document in my knowledge base <br>",
                                  "I think below document might be useful <br>",
                                  "Have a look at this <br>",
                                  "You may like this <br>",
                                  "I have this document for you to check <br>",
                                  "Have a quick glance at this <br>"]
        self.sharepoint_meanwhile = ["Here you go. Meanwhile I've got following information from sharepoint:<br>"]


    def getRedisData(self,key_in_redis):
        redis_data = {}
        if self.redis_obj.exists(key_in_redis):
            redis_data = json.loads(self.redis_obj.get(key_in_redis))
        return redis_data

    def deleteRedisData(self,key_in_redis):
        self.redis_obj.delete(key_in_redis)

    def telegramAlert(self,error):
        error_dict = {"worker_name" : str(self.worker_names["decider"]), "error_desc" : str(error)}
        if self.config["production_server"] : self.telegram_alarm.telegramAlert(error_dict)

    def storeRedisData(self,redis_key,data_source,data_to_store):
        redis_data = self.getRedisData(redis_key)
        redis_data[data_source] = data_to_store
        self.redis_obj.setex(redis_key, self.ttl, json.dumps(redis_data))
        return redis_data


    def deciderToEmit(self,data_to_send,data_dict,redis_data):
        platform = ""
        if data_dict["channel"] in ["SFB","sfb_online"]:
            platform = data_dict["channel"]
        elif data_dict["channel"] in ["sharepoint","product", 'sfdc']:
            main_channel = filter(lambda key : key in ["SFB","sfb_online"] , redis_data.keys())
            if main_channel:
                main_channel = main_channel[0]
                platform = main_channel
            else:
                platform = data_dict.get("source_caller","SFB")
        else:
            main_channel = filter(lambda key : key in ["SFB","sfb_online"] , redis_data.keys())
            if main_channel:
                main_channel = main_channel[0]
                platform = main_channel
        return platform

    def emitToUI(self, response_text, log_data, data_dict, redis_data, proactive_flag = False):
        # print "emitted to ui"
        # print "channel: ", log_data["channel"]
        # print "Response: ", response_text
        sessionId = data_dict.get("sessionId", "")
        suggestion = data_dict.get("suggestions",False)
        attributes = data_dict.get("attributes", {})
        data_json = data_dict.get("data_json", "")
        replica_json = data_dict.get("replica_data", "")
        company_id = data_dict.get("company_id", "")
        unique_id = data_dict.get("query_id","failed")
        wait_flag = data_dict.get("wait_flag", False)
        company_suggestions = data_dict.get("company_suggestions",False)

        ############ to seperate not this company button response from actual response #############
        main_channel = filter(lambda key : key in ["SFB","sfb_online"], redis_data.keys())
        if main_channel: main_channel = main_channel[0]
        not_this_comp_btn_resp = redis_data[main_channel].get("not_this_comp_btn_resp", "") if main_channel else ""
        if not_this_comp_btn_resp and not proactive_flag:
            data_to_send = {"response_text": not_this_comp_btn_resp, "sessionId": sessionId, "suggestions": suggestion, "attributes": attributes, "data_json": data_json, "qid": unique_id, "user_id":log_data['user_id'], "company_id": company_id,
            "replica_json": replica_json, "channel": log_data.get("channel",""), "user_type":data_dict.get("user_type", ""), "wait_flag":wait_flag, "company_suggestions":company_suggestions}
            if self.deciderToEmit(data_to_send,data_dict,redis_data) in ["sfb_online"]:
                self.emitResponse(data_to_send,data_dict,redis_data)
            else:
                print ":::::::: tata_bot_emit :::::::: "
                socketIO.emit(self.emit_on, data_to_send)
        #############################################################################################

        if not proactive_flag:
            print json.dumps(log_data, indent = 4)
        else:
            print ":::::::: Sent Proactive Questions ::::::::"
        data_to_send = {"response_text": response_text, "sessionId": sessionId, "suggestions": suggestion, "attributes": attributes, "data_json": data_json, "qid": unique_id, "user_id":log_data['user_id'], "company_id": company_id,
        "replica_json": replica_json, "channel": log_data.get("channel",""), "user_type":data_dict.get("user_type", ""), "wait_flag":wait_flag, "company_suggestions":company_suggestions}

        if response_text == "Please go through help section.":
            response_text = random.choice(["Always here to help you buddy. Go through the help section to get a better idea about what all I can do for you.","Here's what I can help you with."])
            data_to_send["response_text"] = response_text
            data_to_send.update({"help_flag":True})

        if self.deciderToEmit(data_to_send,data_dict,redis_data) in ["sfb_online"]:
            self.emitResponse(data_to_send,data_dict,redis_data)
        else:
            print ":::::::: tata_bot_emit :::::::: "
            socketIO.emit(self.emit_on, data_to_send)
        try:
            #redirection_resp_flag is for redirecting bot link with company id and tab name to bot setting contexts in flow
            print "REDIRECTION: ",data_dict.get("redirection_resp_flag", False)
            print "PROACTIVE:   ", data_dict.get("proactive_question_asked", False)
            if not any([data_dict.get("redirection_resp_flag", False), bool(data_dict.get("proactive_question_asked", False))]):
                #above condition is not to update sql db in case of redirection and also not to insert proactive_questions asked by bot as answer of user query
                data_for_dashboard = {
                    "qid": log_data["query_id"],
                    "answer": response_text,
                    "source": log_data["channel"]
                }
                socketIO.emit("update_answer_bot", data_for_dashboard)
                print "===> updating answer"
                self.identifyFailed(data_dict, data_for_dashboard)

        except Exception, e:
            print "Exception in update_answer_bot:\n", traceback.format_exc()
        print "------"*15


    def emitResponse(self,data_to_send,data_dict,redis_data):
        print " :::::::: skype_emit :::::::: "
        data_to_send["response_text"] = self.clearHTML(data_to_send["response_text"],data_dict,redis_data)
        self.gm_client.submit_job("skype_response_decider", json.dumps(data_to_send), background=True)

    def identifyFailed(self, data_dict, data_for_dashboard):
        selection_type = data_dict.get("selection_type", "")
        suggestion = data_dict.get("suggestions",False)
        data_for_dashboard["person_name"] = ""
        data_for_dashboard["company"] = ""
        data_for_dashboard["country"] = ""
        data_for_dashboard["city"] = ""
        if (selection_type not in ["sharepoint","product", 'sfdc'] and \
        data_for_dashboard["source"] not in ["SFB","sfb_online","random_bot"]\
        and not suggestion) or (selection_type in ["sharepoint"] and \
        data_for_dashboard["source"] != "sharepoint") or \
        (selection_type in ["product"] and data_for_dashboard["source"] != "product")\
        or (selection_type in ["sfdc"] and data_for_dashboard["source"] != "sfdc"):
            data_for_dashboard["flag"] = True
            socketIO.emit("update_query_bot", data_for_dashboard)
            print "===> updating failed query"
        else:
            data_for_dashboard["flag"] = False
            socketIO.emit("update_query_bot", data_for_dashboard)
            print "===> updating correct query"

    def writeChatLog(self,log_data):
        # [u'response_text', u'person_name', u'suggestions', u'sessionId', u'query_id', u'company_name', u'suggestion', u'query', u'data_json', u'attributes', u'channel']
        print "in writeChatLog"
        try:
            today = time.strftime("%d%m%Y")
            if not os.path.exists("logs/" + today):os.makedirs("logs/" + today)
            fs = open("logs/"+ today+"/querylog.txt", "a") if os.path.exists("logs/"+ today +"/querylog.txt") else open("logs/"+ today+ "/querylog.txt", "w+")

            # timestamp = int(log_data.get("query_id","").split("_")[-1])
            # timestamp = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(float(timestamp)/1000))
            # log_data["timestamp"] = timestamp
            stringtowrite = json.dumps(log_data)
            fs.write(stringtowrite.encode("utf-8")+"\n")
            fs.write("\n")
            fs.close()
        except Exception as e:
            print "Exception occurred", e
            print traceback.format_exc()

    def decider(self, gjob,gdata):
        data_dict = json.loads(gdata.data)
        print "call received", data_dict.get("channel","")
        log_data = {}
        try:
            sql_query_id = 0
            sessionId = data_dict.get("sessionId", "")
            channel = data_dict.get("channel","")
            person_name = data_dict.get("person_name","")
            company_name = data_dict.get("company_name","")
            suggestion = data_dict.get("suggestions",False)
            company_suggestions = data_dict.get("company_suggestions",False)
            channel_response = data_dict.get("response_text","")
            # unique_id = data_dict.get("unique_id","failed")
            user_id = data_dict.get("user_id",0)
            timestamp = data_dict.get("timestamp","")
            # unique_id = str(sessionId) + str(timestamp)
            send_flag_type = True
            # not_this_comp_btn_resp = data_dict.get("not_this_comp_btn_resp", "")
            unique_id = data_dict.get("query_id","failed")
            send_to_ui = data_dict.get("send_to_ui", False) #used in case of downvote feedback and person report
            selection_type = data_dict.get("selection_type", "")
            response_text = ""
            send_answer_flag = False
            append_light_resp = random.choice(self.light_append)
            meanwhile_resp = random.choice(self.light_meanwhile)

            append_sharepoint_resp=meanwhile_resp_sharepoint = ""
            if channel not in ["product", 'sfdc'] :
                append_sharepoint_resp = random.choice( self.sharepoint_append )
                meanwhile_resp_sharepoint = random.choice( self.sharepoint_meanwhile)
            redis_data = self.storeRedisData(unique_id, channel, data_dict)

            if company_name and ("company_name" not in redis_data) : redis_data["company_name"] = company_name.lower()
            if company_name and channel in ["SFB","sfb_online"] : redis_data["company_name"] = company_name.lower()
            if "data_to_ui" not in redis_data : redis_data["data_to_ui"] = False

            log_data = {
                "query": data_dict.get("query",""),
                "company_name": redis_data.get("company_name",company_name),
                "person_name": person_name,
                "query_id": unique_id,
                "user_id": user_id,
                "sessionId": sessionId,
                # "timestamp" : timestamp,
                "channel" : channel
            }
            # print json.dumps(log_data, indent=4)
            fetch_query = "SELECT id FROM queryDb WHERE channel = 'bot' and userId = " + str(user_id) + " Order by id DESC LIMIT 1"
            self.cursor.execute(fetch_query)
            sql_results = self.cursor.fetchall()
            self.db.commit()
            if sql_results and sql_results[0] and sql_results[0][0]:
                sql_query_id = int(sql_results[0][0])
            if channel in ["sfb_online"] : self.setSkypeRedis(user_id,unique_id,{})

            if channel in ["SFB","sfb_online"] and redis_data['data_to_ui'] and sql_query_id and sql_query_id == unique_id:
                #for sending updated data from workers to ui when user is in same context
                db_answer = ""
                answer_query = "SELECT answer FROM logDb WHERE source = 'SFB' and qid = " + str(sql_query_id) + " Order by id DESC LIMIT 1"
                self.cursor.execute(answer_query)
                sql_answer = self.cursor.fetchall()
                self.db.commit()
                if sql_answer and sql_answer[0] and sql_answer[0][0]:
                    db_answer = sql_answer[0][0]

                if channel_response.strip().lower() and channel_response != self.no_response and db_answer.strip().lower() != channel_response.strip().lower():
                    print "**** Sending multiple response of current context.."
                    send_to_ui = True

            if channel in ["SFB","sfb_online"] and channel_response == self.no_response:
                channel_response = ""
                if not redis_data["data_to_ui"]:
                    crawling_suffix = " Looking for information from external sources, this may take few minutes."
                    # channel_response = "Sorry. Currently, I dont have information you requested." + crawling_suffix
                    channel_response = crawling_suffix.strip()
                    tab_name = redis_data.get("SFB",{}).get("tab_name","")
                    if tab_name == "people": tab_name = "key executive"
                    if company_name and tab_name and tab_name != "person_profile":
                        # channel_response = "Sorry I dont have {} details of <b>".format(tab_name.replace("_"," ")) + company_name + "</b> in cache." + crawling_suffix
                        channel_response = "Looking for {0} details of <b>{1}</b>, this may take few minutes.".format(tab_name.replace("_"," "), company_name)
                    elif company_name:
                        # channel_response = "Sorry I dont have details of <b>" + company_name + "</b> in cache." + crawling_suffix
                        channel_response = "Looking for details of <b>{1}</b>, this may take few minutes.".format(company_name)
                company_suggestions = True
                if channel and channel in redis_data:
                    del redis_data[channel]

            if selection_type in ["proactive_question"]:
                response_text = channel_response

            if send_to_ui:
                response_text = channel_response
                if not redis_data["data_to_ui"]:
                    # response_text = not_this_comp_btn_resp + channel_response
                    response_text = channel_response
                redis_data["data_to_ui"] = True
                # if ("google" not in redis_data.get("company_name","")) and ("google" in response_text.lower()):response_text = "I'm sorry, but you got me stumped there. I don't seem to have any information on your input."
                self.emitToUI(response_text, log_data, data_dict,redis_data)
                log_data["channel"] = channel
                log_data["response_text"] = response_text
                self.writeChatLog(log_data)
                if not company_suggestions:
                    response_proactive, log_data_proactive = self.createProactiveButtons(redis_data, log_data,data_dict)
                    if response_proactive:
                        time.sleep(2)
                        data_dict["proactive_question_asked"] = True
                        self.writeChatLog(log_data_proactive)
                        self.emitToUI(response_proactive, log_data, data_dict,redis_data, proactive_flag=True)

            if company_suggestions and channel_response and channel in ["SFB","sfb_online"]:
                response_text = channel_response
                if channel == "light":
                    response_text = meanwhile_resp + response_text
                if channel == "light" and ("google" not in redis_data.get("company_name","")) and ("google" in response_text.lower()):
                    response_text = "I'm sorry, but you got me stumped there. I don't seem to have any information on your input."

                self.emitToUI(response_text, log_data, data_dict,redis_data)
                data_dict["response_text"] = ""
                log_data["channel"] = channel
                log_data["response_text"] = response_text
                self.writeChatLog(log_data)

            if not redis_data["data_to_ui"] and not company_suggestions:
                if channel in ["SFB","sfb_online"]:
                    if selection_type not in ["sharepoint","product", 'sfdc']:
                        if channel_response:
                            response_text = channel_response
                            send_answer_flag = True
                            log_data["channel"] = channel
                            log_data["response_text"] = response_text
                        elif not channel_response:
                            if (not redis_data.get("sharepoint",{}).get("response_text")) or (not redis_data.get("product",{}).get("response_text")):
                            # if ("sharepoint" in redis_data and not redis_data["sharepoint"]["response_text"]) or ("product" in redis_data and not redis_data["product"]["response_text"]):
                                if "light" in redis_data and redis_data["light"]["response_text"]:
                                    response_text = redis_data["light"]["response_text"]
                                    send_answer_flag = True
                                    # append_light_resp = redis_data[channel].get("not_this_comp_btn_resp", "") + append_light_resp
                                    response_text = append_light_resp + response_text
                                    log_data["channel"] = "light"
                                    log_data["response_text"] = response_text
                                elif "random_bot" in redis_data and redis_data["random_bot"]["response_text"]:
                                    response_text = redis_data["random_bot"]["response_text"]
                                    send_answer_flag = True
                                    log_data["channel"] = "random_bot"
                                    log_data["response_text"] = response_text

                elif channel in ["sharepoint","product", 'sfdc']:
                    main_channel = filter(lambda key : key in ["SFB","sfb_online"] , redis_data.keys())
                    if main_channel: main_channel = main_channel[0]
                    if main_channel and main_channel in redis_data:
                        if not redis_data[main_channel]["response_text"]:
                            if channel_response:
                                if selection_type in ["sharepoint","product", 'sfdc']:
                                    response_text = append_sharepoint_resp + channel_response
                                else:
                                    response_text = meanwhile_resp_sharepoint + channel_response
                                    send_flag_type = False
                                send_answer_flag = True
                                log_data["channel"] = channel
                                log_data["response_text"] = response_text
                            else:
                                if "light" in redis_data :
                                    if redis_data["light"]["response_text"]:
                                        response_text = redis_data["light"]["response_text"]
                                        log_data["channel"] = "light"
                                    else:
                                        response_text = "I'm sorry, but you got me stumped there. I don't seem to have any information on your input."
                                        log_data["channel"] = "light"
                                    send_answer_flag = True

                                    log_data["response_text"] = response_text
                    elif not any([True if ch in redis_data else False for ch in ["SFB","sfb_online"]]):#"SFB" not in redis_data:
                        if channel_response:
                            if selection_type in ["sharepoint","product", 'sfdc']:
                                response_text = append_sharepoint_resp + channel_response
                            else:
                                response_text = meanwhile_resp_sharepoint + channel_response
                                send_flag_type = False

                            send_answer_flag = True
                            log_data["channel"] = channel
                            log_data["response_text"] = response_text

                elif channel in ["light","random_bot"]:
                    main_channel = filter(lambda key : key in ["SFB","sfb_online"] , redis_data.keys())
                    if main_channel: main_channel = main_channel[0]
                    if main_channel and main_channel in redis_data and not redis_data[main_channel]["response_text"]:
                        selection_type = redis_data[main_channel].get("selection_type","")
                        if selection_type in ["sharepoint","product", 'sfdc']:
                            if selection_type in redis_data and not redis_data[selection_type]["response_text"]:
                                if channel_response:
                                    # append_light_resp = redis_data[main_channel].get("not_this_comp_btn_resp", "") + append_light_resp
                                    response_text = (append_light_resp if channel == "light" else "") + channel_response
                                else:
                                    # response_text = redis_data[main_channel].get("not_this_comp_btn_resp", "") + "I'm sorry, but you got me stumped there. I don't seem to have any information on your input."
                                    response_text = "I'm sorry, but you got me stumped there. I don't seem to have any information on your input."
                                send_answer_flag = True
                                log_data["channel"] = channel
                                log_data["response_text"] = response_text
                        elif selection_type not in ["not_this_company"]:
                            if channel_response:
                                # append_light_resp = redis_data[main_channel].get("not_this_comp_btn_resp", "") + append_light_resp
                                response_text = (append_light_resp if channel == "light" else "") + channel_response
                            else:
                                # response_text = redis_data[main_channel].get("not_this_comp_btn_resp", "") + "I'm sorry, but you got me stumped there. I don't seem to have any information on your input."
                                response_text = "I'm sorry, but you got me stumped there. I don't seem to have any information on your input."
                            send_answer_flag = True
                            log_data["channel"] = channel
                            log_data["response_text"] = response_text

            if send_answer_flag or selection_type in ["proactive_question"]:
                if send_flag_type: redis_data["data_to_ui"] = True
                if channel == "light" and ("google" not in redis_data.get("company_name","")) and ("google" in response_text.lower()):
                    response_text = "I'm sorry, but you got me stumped there. I don't seem to have any information on your input."

                self.emitToUI(response_text, log_data, data_dict,redis_data)
                self.writeChatLog(log_data)
                # if not company_suggestions and selection_type not in ["proactive_question"]:
                if data_dict.get("redirection_resp_flag",False):time.sleep(1)
                if not company_suggestions:
                    response_proactive, log_data_proactive = self.createProactiveButtons(redis_data, log_data,data_dict)
                    if response_proactive:
                        time.sleep(2)
                        data_dict["proactive_question_asked"] = True
                        self.writeChatLog(log_data_proactive)
                        self.emitToUI(response_proactive, log_data, data_dict,redis_data, proactive_flag=True)

            if any([True if ch in redis_data else False for ch in ["SFB","sfb_online"]]):#"SFB" in redis_data and redis_data["SFB"].get("suggestions", False):
                main_channel = filter(lambda key : key in ["SFB","sfb_online"] , redis_data.keys())
                if main_channel: main_channel = main_channel[0]
                if main_channel and redis_data[main_channel].get("suggestions", False):
                    redis_data["show_buttons"] = True
                    if not "classifier" in redis_data[main_channel]:
                        redis_data["data_to_ui"] = False

            if data_dict.get("redirection_resp_flag", False) or data_dict.get("outside_question",False):
                #outside_question flag is used to maintain context when we asked question from channel other than SFB/sfb_online
                #redirection_resp_flag is used to handle the scenario when bot is redirected by link containing company id for newsletter/calender notification etc
                redis_data["data_to_ui"] = False
            # print "Suggestion: ", suggestion
            # print "Company Suggestion: ", company_suggestions
            # print "REDIS ==>", redis_data["data_to_ui"]
            # print "******"*10

        except Exception as e:
            print "Error in Decider Worker:\n", traceback.format_exc()
            self.telegramAlert(e)
        finally:
            self.redis_obj.setex(unique_id, self.ttl, json.dumps(redis_data))

        return json.dumps({})

    def createProactiveButtons(self, redis_data, log_data,data_dict):
        response_text = ""
        skype_prod_dict = {}
        skype_prod_count = 0
        main_channel = filter(lambda key: key in ["SFB","sfb_online"], redis_data.keys())
        all_question_mapping = deepcopy(self.proactive_json['questions'])
        if main_channel: main_channel = main_channel[0]
        if main_channel and main_channel in redis_data and redis_data[main_channel] and "proactive_questions" in redis_data[main_channel] and redis_data[main_channel]["proactive_questions"]:
            person_name = redis_data[main_channel]["person_name"]
            tab_name = redis_data[main_channel].get("tab_name","")
            proactive_data = redis_data[main_channel]["proactive_questions"]
            #if not person_name: proactive_data = dict(filter(lambda x:x[1]["attributes"]["json_type"] != "person_profile", proactive_data.items()))
            if len(proactive_data)>2:
                priority_questions = dict(filter(lambda x:x[1]["attributes"]["json_type"] == tab_name, proactive_data.items()))
                other_questions = dict(filter(lambda x:x[0] not in priority_questions, proactive_data.items()))
                if len(priority_questions)>2: priority_questions = dict(random.sample(priority_questions.items(), 3))
                if len(other_questions)>2: other_questions = dict(random.sample(other_questions.items(), 3))
                proactive_data = dict((priority_questions.items() + other_questions.items())[:3])
            else:
                proactive_data = dict(proactive_data.items())

            sorted_questions = sorted(proactive_data.keys(),key=lambda x:len(x))
            # for question, answer in proactive_data.items():
            for question in sorted_questions:
                answer = proactive_data[question]
                if answer:
                    mapping_text = ""
                    for q_num, each_ques in all_question_mapping.items():
                        if q_num in self.proactive_json["all_questions"]["person_profile"]:
                            each_ques["key"] = each_ques["key"].format(person_name.title())
                            each_ques["key_var"] = map(lambda x:x.format(person_name.title()), each_ques["key_var"])
                        if question.strip().lower() == each_ques["key"].strip().lower():
                            mapping_text = each_ques["key_var"][0]
                            break
                    if main_channel in ["sfb_online"] :
                        skype_prod_count += 1
                        skype_prod_dict[skype_prod_count] = question
                    response_text += '''<input class= 'company_list'  id= ' ''' +question+ ''' ' comp-data= ' ''' +question+ ''' ' selection-type= 'proactive_question'  comp-name= ' ''' +question+ ''' ' type="button" value = ' ''' +question+ ''' 'data-value = ' ''' + mapping_text + ''' ' /><br>'''
        log_data["channel"] = main_channel
        if response_text:
            # heading = random.choice(["I have some suggestions for you: ","Here are a few suggestions you can look at: ","Meanwhile have a look at the following: ","You can have a look at the following: "])
            heading = random.choice(["Here are a few suggestions you can look at: ","However, I have found the following information: ","You can have a look at the following: "])
            response_text = heading + "<br>" + response_text
        log_data["response_text"] = response_text
        # self.getSetSkypeRedis(data_dict,redis_data,"proactive_question",skype_prod_dict)
        return response_text, log_data

    def clearHTML(self, response,data_dict,redis_data):
        soup = BeautifulSoup(response, "lxml")
        response = soup.text
        input_tags = soup.find_all("input")
        skype_redis_dict = {}
        for i,tag in enumerate(input_tags):
            if tag["comp-name"].strip().lower() == "not this company":
                response = "Type in 'Not This Company' to change selected company name.\n <br> \n" + response
            elif tag["selection-type"].strip().lower() == "classifier":
                response += "\n" + str("c_"+str(i+1)) + ". " + tag["comp-name"]+"\n"
                skype_redis_dict = self.buildSkypeDict(skype_redis_dict,"classifier",str("c_"+str(i+1)),tag["comp-name"])

            elif tag["selection-type"].strip().lower() == "proactive_question":
                response += "\n" + str(i+1) + ". " + tag["comp-name"]+"\n"
                skype_redis_dict = self.buildSkypeDict(skype_redis_dict,"proactive_question",str(i+1),tag["comp-name"])
            else:
                response += "\n" + str(i+1) + ". " + tag["comp-name"]+"\n"
        try:
            for key,value in skype_redis_dict.items():
                self.getSetSkypeRedis(data_dict,redis_data,key,value)
        except Exception as e:
            print "ERROR WHILE BUILDER SKYPE DICT IN REDIS",traceback.format_exc()
            self.telegramAlert(e)
        return response

    def buildSkypeDict(self,apartment,block,key,room):
        if block not in apartment: apartment[block] = {}
        if key not in apartment[block] : apartment[block][key] = room
        return apartment

    def getSetSkypeRedis(self,data_dict,redis_data,key,value):
        user_id =  data_dict.get("user_id",0)
        query_id = data_dict.get("query_id","failed")
        try:
            skype_redis_data = self.getSkypeRedis(user_id,query_id)
            if skype_redis_data and key in skype_redis_data and skype_redis_data[key]:
                skype_redis_data = {}
                skype_redis_data[key] = value
                skype_redis_data[key+str("_status")] = True
            elif key and value :
                skype_redis_data[key] = value
                skype_redis_data[key+str("_status")] = True
            self.setSkypeRedis(user_id,query_id,skype_redis_data)
        except:
            print "EXCEPTION IN GET SET SKYPE REDIS : ",traceback.format_exc()

    def setSkypeRedis(self,user_id,query_id,data_to_redis):
        try:
            # if user_id and self.skype_redis_obj.exists(user_id):
            #     redis_data_exits = json.loads(self.skype_redis_obj.get(user_id))
            #     # if redis_data_exits:
            #     #     redis_data_exits[query_id] = data_to_redis
            #     #     self.skype_redis_obj.setex(user_id, self.ttl, json.dumps(redis_data_exits))
            if user_id:
                # self.skype_redis_obj.setex(user_id, self.ttl, json.dumps({query_id:data_to_redis}))
                self.skype_redis_obj.setex(user_id, self.ttl, json.dumps(data_to_redis))
        except:
            print "EXCEPTION IN SET SKYPE REDIS : ",traceback.format_exc()

    def getSkypeRedis(self,user_id,query_id):
        try:
            redis_data = {}
            if self.skype_redis_obj.exists(user_id):
                redis_data = json.loads(self.skype_redis_obj.get(user_id))
            # if redis_data and query_id in redis_data:
            #     redis_data = redis_data[query_id]
            # else:
            #     redis_data = {}
        except:
            print "EXCEPTION IN SKYPE REDIS DATA READ : ",traceback.format_exc()
        return redis_data



if __name__ == '__main__':
    print "waiting for call.."
    Decider().gm_worker.work()
