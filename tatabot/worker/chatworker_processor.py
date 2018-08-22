import os
import re
import json
import pickle
import redis
import traceback
import time
import random
# import codecs
from copy import deepcopy
from pymongo import MongoClient
from gearman import GearmanClient, GearmanWorker
from tatabot.helper.log_reg_clf_multilab import LogisticClassifier
from tatabot.helper.contact_lists_reader import write_contacts
from tatabot.helper.horizontal_features import HorizontalQueries
from tatabot.helper.horizontal_excel import write_horizontal_results
from tatabot.get_proxy import GetProxyClass
from tatabot.worker.company_logo_crawler import LogoCrawler
from tatabot.helper.spell_corrector import SpellCorrector
from common.platform_redis import PlatfromCacheDb
from tatabot.proactive_feature.proactive_questions import SuggestQuest
from tatabot.worker.set_default_company import SetDefaultCompany
from tatabot.worker.city_comp_resolution import CityCompResolution
from tatabot.worker.common_scripts import CommonScripts
from socketIO_client import SocketIO
from helper.cleaner import Cleaner
from tatabot.telegram_alarm.telegram_alarm import TelegramAlarm
from tatabot.helper.feature_keywords import getBlacklist
from ppt.tcsppt import GenPPT
socketIO = SocketIO('localhost', 9054, transports=['websocket'])

class TataChatProcessor(object):

    def __init__(self):
        self.ttl = 80000
        with open("./web/config.json","r") as config_file:
            self.config = json.load(config_file)
        with open("tatabot/worker_name.config","r") as config_file:
            self.worker_name_config = json.load(config_file)
        with open("./common/worker_name.config") as worker_names:
            self.common_worker_names = json.load(worker_names)
        with open('tatabot/extractor/company_abbreviations.json') as fr:
            self.company_abbreviations = json.load(fr)
        if self.config["mongo_security_flag"]:
            mongo_obj = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        else:
            mongo_obj = MongoClient()
        self.heatmap_excel_collection = mongo_obj["tata_company_data"]["tata_heatmap_excel_collection"]
        self.company_ppt_collection = mongo_obj["tata_company_data"]["ppt_company_list"]
        self.person_ppt_collection = mongo_obj["tata_company_data"]["person_ppt"]
        self.people_collection = mongo_obj["tata_comm"]["tata_people_profile"]
        self.debug = 0
        self.default_company_obj = SetDefaultCompany()
        self.city_comp_obj = CityCompResolution()
        self.proactive_obj = SuggestQuest()
        self.classifier_obj = LogisticClassifier()
        self.cleaner_obj = Cleaner()
        self.logo_crawler = LogoCrawler()
        self.proxy_dict = GetProxyClass().getProxy()
        self.common_scripts = CommonScripts()
        self.horizontal_obj = HorizontalQueries()
        self.feature_keywords = getBlacklist(only_features=True)
        self.gm_client = GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.redis_obj_comp_list = redis.StrictRedis(host='localhost', port=6379, db=9)
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=11)
        self.gm_worker.register_task(str(self.worker_name_config["chatworker_bot_processor"]), self.processorMain)
        self.cache_obj = PlatfromCacheDb()
        self.req_obj_discover = pickle.dumps("")
        self.req_obj_iv = pickle.dumps("")
        self.req_obj_kable = pickle.dumps("")
        self.req_obj_agent3 = pickle.dumps("")
        self.checkLoginObj()
        self.no_response = "DONT_SEND_RESPONSE"
        self.spell_correct = SpellCorrector()
        self.telegram_alarm = TelegramAlarm()
        self.tcsppt_obj = GenPPT()

    def telegramAlert(self,error):
        error_dict = {"worker_name" : str(self.worker_name_config["chatworker_bot_processor"]), "error_desc" : str(error)}
        if self.config["production_server"] : self.telegram_alarm.telegramAlert(error_dict)

    def userClassifiedQuery(self,user_query,label):
        try:
            path = "user_classified_labels/" + str(label+".txt")
            with open(path,'a') as manually_classified_query_file:
                manually_classified_query_file.write(user_query+"\n")
        except Exception as e:
            print traceback.format_exc()
            print "Exception, while storing manually classified queries"

    def checkLoginObj(self):
        login_obj = {}
        if "LOGIN_REQ_OBJECTS" in self.redis_obj_comp_list.keys():
            login_obj = json.loads(self.redis_obj_comp_list.get("LOGIN_REQ_OBJECTS"))
            self.req_obj_discover = pickle.loads(self.getPickleDumpsVal(login_obj.get("discover","")))
            self.req_obj_iv = pickle.loads(self.getPickleDumpsVal(login_obj.get("iv","")))
            self.req_obj_kable = pickle.loads(self.getPickleDumpsVal(login_obj.get("kable","")))
            self.req_obj_agent3 = pickle.loads(self.getPickleDumpsVal(login_obj.get("agent3","")))
        self.gm_client.submit_job(str(self.config["login_request"]), json.dumps({}), background= True)

    def getPickleDumpsVal(self, value):
        if not value:
            value = pickle.dumps("")
        return value

    def processorMain(self, gearman_job, gearman_data):
        print "-----------"*10
        if self.debug : print "\n-=-=-=-=-=-=-=-Inside gearman main function-=-=-=-=-=-=-=-"
        try:
            json_data = json.loads(gearman_data.data)
            session_id = json_data["uId"]
            channel = json_data["channel"]
            comp_search_flag = json_data["processor_data"]["comp_search_flag"]
            redis_data = json_data["processor_data"]["redis_data"]
            user_query, _, _ = self.city_comp_obj.remove_existing_city_country(json_data["processor_data"]["user_query"])
            query_id = json_data["processor_data"]["query_id"]
            user_id = json_data["processor_data"]["user_id"]
            response = json_data["processor_data"]["response"]
            company_name = json_data["processor_data"]["company_name"]
            previous_company_name = json_data["processor_data"].get("previous_company_name","")
            previous_company_dict = json_data["processor_data"].get("previous_company_dict",[])
            current_person_name = json_data["processor_data"].get("current_person_name","")
            resolved_comp_dict = json_data["processor_data"].get("resolved_comp_dict",{})
            sharepoint_query = json_data["processor_data"].get("sharepoint_query",False)
            product_query = json_data["processor_data"].get("product_query",False)
            sfdc_query = json_data["processor_data"].get("sfdc_query",False)
            #sfdc_query = False
            user_type = json_data.get("user_type", "analyst")  ########Adding user type for analyst and normal
            redis_data["sfdc_authentication"] = json_data["processor_data"]["sfdc_authentication"]
            called_alice_flag = False
            if sharepoint_query: json_data["selection_type"] = "sharepoint"
            print "SHAREPOINT ===>", sharepoint_query
            print "PRODUCT ======>", product_query
            print "SFDC =========>", sfdc_query
            addition_needs = {"channel":channel,"sfdc_authentication":redis_data["sfdc_authentication"]}
            self.checkLoginObj()
            if comp_search_flag:
                # all_options = json.loads(self.redis_obj_comp_list.get(json_data["uId"]))
                all_options = json_data.get("searched_results",[])
                # all_options = self.sortCompanyOptions(json_data.get("searched_results",[]), redis_data['resolved_company_names'])
                response, redis_data, removed_options = self.city_comp_obj.checkCityComp(json_data, response, redis_data)
                # all_options
                print "Tata Worker: ==>", len(all_options)
                # company_options = self.validateCompanyOptions(company_options, each_company)
                # all_options.extend(company_options)
                if not response["response_text"]:
                    if all_options and len(all_options)>1:
                        redis_data["company_suggestion_asked"] = False
                        redis_data["searched_company"] = all_options
                        redis_data = self.default_company_obj.setDefaultCompany([user_query], redis_data["resolved_company_names"], redis_data)
                        if not previous_company_dict or (previous_company_dict and redis_data["company_dict"] and previous_company_dict[0].get("id") != redis_data["company_dict"][0].get("id") ):
                            redis_data["show_not_this_company"] = True
                            print json.dumps(redis_data["company_dict"],indent=4)
                    elif all_options:
                        redis_data["company_dict"] = all_options
                        redis_data["company_name"] = all_options[0]["company_name"]
                        redis_data["company_suggestion_asked"] = False
                        print json.dumps(redis_data["company_dict"],indent=4)
                    else:
                        redis_data["company_suggestion_asked"] = False
                    if not current_person_name and previous_company_name and company_name and company_name != previous_company_name:
                        redis_data = self.common_scripts.resetPersonContext(redis_data)
                        person_name = redis_data["person_name"]
                if previous_company_dict and redis_data["company_dict"] and previous_company_dict[0].get("id") == redis_data["company_dict"][0].get("id"):
                    redis_data["proactive_questions"] = json_data["processor_data"].get("previous_proactive_questions",{})
                    redis_data["proactive_selected"] = json_data["processor_data"].get("previous_proactive_selected",[])
                    redis_data["proactive_selected_person"] = json_data["processor_data"].get("previous_proactive_selected_person",[])

            if redis_data["asked_company"] and not sfdc_query and not sharepoint_query and not product_query:
                redis_data["asked_company"] = False
                if redis_data["company_dict"]:
                    if self.replaceCompanyName(redis_data, json_data, user_query, resolved_comp_dict) == "company":
                        user_query = redis_data["query_context"]
                        query_id = redis_data["query_context_id"]
                    if self.common_scripts.checkNewsletter(user_query):
                        _, response, redis_data = self.common_scripts.newsletter_subscribe_bot_flow(user_query, json_data, redis_data, response, True, "")
                    else:
                        redis_data["classifier_label"],_ = self.common_scripts.preClassification(user_query)
                        redis_data["classifier_user_query"] = user_query

            if not json_data["selection_type"] == "proactive_question":
                if user_query.strip().lower() == "help":
                    response["response_text"] = "Please go through help section."

                ############################## alice section ############################
                alice_response = "0"
                print "alice response :: ", bool(not response["response_text"] and not sfdc_query and not sharepoint_query and not (product_query and self.checkYesConfirm(user_query)))
                if not response["response_text"] and not sharepoint_query and not ((product_query or sfdc_query) and self.checkYesConfirm(user_query)) :
                    alice_response = self.callAlice(str(user_query))

                if not filter(lambda x:x in alice_response, ["0","AIML"]):
                    if self.debug : print "\n-=-=-=-=-=-=-=-In Alice Response-=-=-=-=-=-=-=-", redis_data, "\n"
                    response["response_text"] = alice_response
                    redis_data["show_not_this_company"] = False
                    redis_data["proactive_questions"] = {}
                    called_alice_flag = True
                    if comp_search_flag:
                        redis_data = self.common_scripts.resetCompanyContext(redis_data)
                        redis_data['company_name'] = previous_company_name
                        redis_data['company_dict'] = previous_company_dict
                ########################### alice section ends ############################

                ##############################spell corrector############################
                if not any([called_alice_flag,product_query,sfdc_query, response["response_text"]]):
                    print "Spell corrector:"
                    print "\tBefore : ",user_query
                    current_query_companies = deepcopy(redis_data.get("resolved_company_names",[]))
                    current_query_companies.append(redis_data["company_name"])
                    current_query_companies.extend(resolved_comp_dict.keys())
                    current_query_companies = " ".join(filter(None, current_query_companies))
                    user_query = self.spell_correct.master(user_query, current_query_companies, redis_data["person_name"])
                    print "\tAfter : ",user_query
                #########################################################################

                if self.checkHorizontalQuery(user_query) and not self.common_scripts.checkPersonTypeQuery(user_query, redis_data['person_name']) and not sfdc_query:
                    response = self.getHorizontalResults(user_query, response)

                if company_name and self.checkCompanyContactQuery(company_name, user_query) and not self.common_scripts.checkPersonTypeQuery(user_query, redis_data['person_name']):
                    response = self.getContacts(company_name, response)
                    redis_data["company_suggestion_asked"] = False
                    redis_data["show_not_this_company"] = False
                    redis_data["searched_company"] = {}

                ############################ sharepoint section ##########################
                data_for_sharepoint = deepcopy(json_data)
                if "company_name" in data_for_sharepoint: del data_for_sharepoint['company_name']
                data_for_sharepoint["query_id"] = data_for_sharepoint["qid"]
                data_for_sharepoint["query"] = user_query
                redis_data = self.common_scripts.callLightAPI(user_query, redis_data,query_id, user_id, json_data)
                if redis_data["company_dict"]:
                    data_for_sharepoint["company"] = redis_data["company_dict"][0].get("stripped_name","")
                else:
                    data_for_sharepoint["company"] = user_query

                if not called_alice_flag and (sharepoint_query or not redis_data['company_dict'] or (comp_search_flag and redis_data["company_name"].strip().lower() and (redis_data["company_name"].strip().lower() != previous_company_name.strip().lower()))) and not product_query and not sfdc_query:
                    if self.config["production_server"] :
                        self.gm_client.submit_job("lsi_wmd_worker_sharepoint", json.dumps(data_for_sharepoint), background = True)
                        print ":"*4,"Background call to Sharepoint..!!",":"*4
                    else: print ":"*4,"Background call to sharepoint is blocked ....!!",":"*4

                ###################### product subsection #####################
                if not response["response_text"] and not called_alice_flag and not sfdc_query and product_query:
                    json_data["selection_type"] = "product"    #added after modifications
                    data_for_sharepoint["product_name"] = redis_data["product_name"]
                    data_for_sharepoint["customer_name"] = redis_data["product_comp_name"]
                    self.gm_client.submit_job(str(self.common_worker_names["product_chatworker"]), json.dumps(data_for_sharepoint), background = True)
                ################### product subsection ends #####################

                ################### SFDC subsection #####################
                if not response["response_text"] and not called_alice_flag and not product_query and sfdc_query:
                    json_data["selection_type"] = "sfdc"    #added after modifications
                    print ":"*4,"Foreground call to SFDC...!!!"
                    data_for_sharepoint["company_name"] = redis_data["company_name"]
                    data_for_sharepoint["person_name"] = redis_data["person_name"]
                    sfdc_result = self.gm_client.submit_job("tata_sfdc_bot_worker", json.dumps(data_for_sharepoint))
                    if str(sfdc_result.state) == "COMPLETE":
                        response["response_text"] = json.loads(sfdc_result.result).get("sfdc_response","")
                        print "-------"*10
                        print "==== SFDC ====>", response["response_text"]
                        print "-------"*10
                        sfdc_query = False  #need to remove all sfdc flags below this code
                        json_data["selection_type"] = ""
                        # if not response["response_text"]:
                        #     redis_data["SFDC_context"] = True
                        # else:
                        #     redis_data = self.common_scripts.resetCompanyContext(redis_data)
                        #     redis_data = self.common_scripts.resetPersonContext(redis_data)
                        #     redis_data["show_not_this_company"] = False
                ################### SFDC subsection ends #####################

            if not called_alice_flag and redis_data["company_dict"] and not json_data.get("redirection_resp_flag",False):
                self.update_company_dashboard(redis_data["company_dict"], redis_data["person_name"], query_id)

            person_name = redis_data["person_name"]
            company_name = redis_data["company_name"]
            if person_name:
                user_query = self.common_scripts.substitutePersonContex(user_query, person_name)
            redis_data["user_query"] = user_query

            redis_data["classifier_user_query"] = self.replaceCompanyName(redis_data, json_data, user_query, resolved_comp_dict)
            tmp_query_list = redis_data["classifier_user_query"].split()
            if not response["response_text"] and redis_data["company_dict"] and list(set(tmp_query_list)) == ["company"] and not sharepoint_query and not product_query and not called_alice_flag:
                response["response_text"], redis_data = self.create_feature_buttons(company_name, session_id, redis_data, addition_needs)

            if not response["response_text"] and not redis_data['company_dict'] and self.feature_exists(user_query, redis_data) and not sharepoint_query and not product_query and not sfdc_query:
                redis_data["asked_company"] = True
                random_comp_resp = random.choice(["Please help me with a company name","Please provide a company name"])
                if self.checkReport(user_query):
                    if person_name and self.personReport(user_query, person_name, company_name):
                        response["response_text"] = random_comp_resp + " to give you report of {}.".format(person_name)
                    else:
                        response["response_text"] = random_comp_resp + " to give you report."
                elif self.common_scripts.checkNewsletter(user_query):
                    response["response_text"] = random.choice(["Please help me with a company name","Please provide a company name"]) + " to receive newsletter in your inbox."
                # elif person_name:
                #     response["response_text"] = random_comp_resp + " to give you details of {}.".format(person_name)
                else:
                    classifier_label,_ = self.common_scripts.preClassification(user_query)
                    if not classifier_label: classifier_label = self.classifier_obj.test(user_query)[0]
                    response["response_text"], user_query = self.common_scripts.createFeatureResp(user_query,classifier_label, addition_needs)


            #added this bcoz sometimes bot_responder receives call before we save redis_data
            if user_query: redis_data["query_context"] = user_query
            redis_data["query_details"]["timestamp"] = json_data["timestamp"]
            self.redis_obj.setex(session_id, self.ttl, json.dumps(redis_data))

            if not response["response_text"] and not sharepoint_query and not sfdc_query and not product_query and redis_data['company_dict'] and not self.common_scripts.allStopwordQuery(user_query):
                if company_name or channel == "sharepointbot":
                    if self.checkReport(str(user_query)):
                        response = self.handleReport(json_data, redis_data, response)
                    # else:
                    #     # if special_person or not redis_data["classification"]:
                    #     if person_name and company_name and self.common_scripts.checkPersonTypeQuery(user_query, person_name):
                    #         if self.checkWho(user_query):
                    #             response["response_text"], redis_data = self.handleClassifiedQuery(user_query, json_data, redis_data)
                    #             person_name = redis_data["person_name"]
                    #         else:
                    #             response["response_text"], redis_data["wait_flag"] = self.common_scripts.feature_obj.callProfileFinderActive(redis_data, user_query, session_id, channel)
                    #             response["tab_name"] = "person_profile"
                    #     elif redis_data["classification"]:
                    else:
                            # redis_data = self.common_scripts.resetPersonContext(redis_data)
                            response["response_text"], redis_data = self.handleClassifiedQuery(user_query, json_data, redis_data)
                            person_name = redis_data["person_name"]

            # if redis_data["classifier_label"] == "recent_development" and response["response_text"] and response["response_text"] != self.no_response and not redis_data['newsletter_subscription']:
            #     redis_data, response = self.common_scripts.askNewsletterSub(redis_data, response, user_id)
            if redis_data["asked_company"] and redis_data["company_suggestion_asked"]:
                user_query = redis_data["query_context"]
                query_id = redis_data["query_context_id"]
            if redis_data["ask_classifier_label"] or redis_data["fetched_multiple_companies"] or redis_data["company_suggestion_asked"] or redis_data["asked_company"]:
                response["suggestions"] = True
                # redis_data["asked_company"] = False
            if person_name: redis_data["person_name"] = person_name
            if company_name: redis_data["company_name"] = company_name
            if user_query: redis_data["query_context"] = user_query
            if query_id: redis_data["query_context_id"] = query_id
            self.logoToUI(deepcopy(redis_data), session_id)
            response["response_text"] = self.patternCleaner(response)
            response["query"] = redis_data["query_details"].get("query","")
            # response["query_id"] = redis_data["query_details"].get("query_id","")
            response["query_id"] = query_id
            if not response.get("attributes",{}):
                response["attributes"] = redis_data["query_details"].get("attributes",{})
            if not response.get("data_json",{}):
                response["data_json"] = redis_data["query_details"].get("data_json",{})
            response["company_suggestions"] = redis_data["company_suggestion_asked"]
            response["replica_data"] = redis_data["query_details"].get("replica_data",{})
            response["company_id"] = redis_data["query_details"].get("company_id","")
            response["proactive_questions"] = redis_data["query_details"].get("proactive_questions", {})
            response["person_name"] = person_name
            response["company_name"] = company_name
            response["user_id"] = redis_data["query_details"].get("user_id",0)
            response["redirection_resp_flag"] = json_data.get("redirection_resp_flag",False)
            response["selection_type"] = json_data.get("selection_type","")
            if "tab_name" not in response: response["tab_name"] = redis_data["classifier_label"]
            if "wait_flag" in redis_data:
                response["wait_flag"] = redis_data["wait_flag"]
                del redis_data["wait_flag"]

            if redis_data["show_not_this_company"] and channel != "sharepointbot":
                not_this_company_button = '''<input class= 'company_list'  id= ' ''' +str("NOT THIS COMPANY")+ ''' ' comp-data= ' '''+str("NOT THIS COMPANY")+ ''' ' selection-type= 'not_this_company'  comp-name= ' ''' +str("Not This Company") + ''' ' type="button" value = 'Not This Company'/>'''
                not_this_comp_btn_resp = "Showing you result for <b>" + redis_data["company_name"] + "</b> " + not_this_company_button
                response["not_this_comp_btn_resp"] = not_this_comp_btn_resp
                # if response["response_text"] and not response["response_text"].startswith("DONT_SEND_RESPONSE") and not response["response_text"].startswith("DONT_SEND_TO_DECIDER"):
                #     response["response_text"] = not_this_comp_btn_resp + response["response_text"]

            redis_data["query_details"] = response

            # print "Response ==>", response["response_text"]
            if response["response_text"] in [self.no_response,"DONT_SEND_TO_DECIDER"]:
                response["wait_flag"] = True
                redis_data = self.getRecentRedisData(session_id, redis_data)
            self.redis_obj.setex(session_id, self.ttl, json.dumps(redis_data))
            # self.writeChatLog(json_data["query"], response["response_text"], redis_data, json_data["timestamp"], "localhost")
            if not response["response_text"] == "DONT_SEND_TO_DECIDER":
                print "Response sent to decider"
                self.gm_client.submit_job(str(self.worker_name_config["decider"]), json.dumps(response), background = True)
        except Exception as e:
            print "Exception type in worker is ", e
            print traceback.format_exc()
            self.telegramAlert(e)

        if response["channel"] == "Calendar":
            socketIO.emit('resp_message_outlook', response)
        return json.dumps({})

    def logoToUI(self, redis_data, session_id):
        try:
            company_domain = redis_data["company_dict"][0]["company_url"] if "company_dict" in redis_data and redis_data["company_dict"] and redis_data["company_dict"][0] and redis_data["company_dict"][0]["company_url"] else ""
            company_domain = re.search(r'www.(.+)',company_domain).groups()[0] if re.search(r'www.(.+)',company_domain) else ""
            redis_data["logo_path"] =  self.logo_crawler.image_link(company_domain) if company_domain else ""
        except Exception as e :
            print "exception in logo ", e
            redis_data["logo_path"] = ""
        socketIO.emit("contexts_name_to_ui_processor", redis_data, session_id)

    def getRecentRedisData(self, session_id, redis_data):
        updated_redis = self.common_scripts.getRedisData(session_id)
        updated_company_name = updated_redis["company_name"]
        updated_person_name = updated_redis["person_name"]
        updated_proactive = updated_redis["proactive_questions"]
        updated_newsletter_sub = updated_redis["newsletter_subscription"]
        if updated_company_name.strip():
            redis_data["company_name"] = updated_company_name
        if updated_person_name.strip():
            redis_data["person_name"] = updated_person_name
        if updated_proactive:
            redis_data["proactive_questions"] = updated_proactive
        if updated_newsletter_sub:
            redis_data["newsletter_subscription"] = updated_newsletter_sub
        modified_fetched_data = updated_redis["fetched_data"]
        for key,data in modified_fetched_data.items():
            if data:
                redis_data["fetched_data"][key] = data
        return redis_data

    def checkReport(self, query):
        query = re.sub(r'[^a-z0-9 ]', ' ', query.lower())
        query = re.sub(r'\s+', ' ', query)
        query = query.strip()
        report_flag = False

        regex_pattern = [ ".* (report|ppt|presentation|slides?) (?:on|of|for|about) .*", ".* (detailed report|report)$",
                         ".* (ppt presentation on|ppt on|presentation on|detailed report|complete information|complete report|complete info|detailed information|detailed info|detailed document|documentation|downloadable) .*",
                         ".*(?:give me|gimme).*(report).*",
                         "(reports?|ppts?|presentations?|slides?)"]
        if re.search(r'\b(' + '|'.join(regex_pattern)+r')\b', query):
            report_flag = True
        return report_flag

    def handleClassifiedQuery(self, user_query, json_data, redis_data):
        response_text = ""
        person_name = redis_data["person_name"]
        company_name = redis_data["company_name"]
        classifier_label = redis_data["classifier_label"]
        channel = json_data["channel"]
        who_type_query = self.checkWho(user_query)
        if person_name and company_name and self.common_scripts.checkPersonTypeQuery(user_query, person_name):
            if who_type_query:
                classifier_label = "people"
            else:
                classifier_label = "person_profile"
        elif not classifier_label:
            classifier_label_list = self.classifyQuery(redis_data, user_query)
            if len(classifier_label_list)>1:
                response_text = self.askClasifierLabel(classifier_label_list)
                redis_data["ask_classifier_label"] = True
                print "asking for classifier label"
                return response_text, redis_data
            else:
                classifier_label = classifier_label_list[0]

        print "CLASSIFIER LABEL ==>", classifier_label
        comp_data = redis_data["company_dict"]
        data_to_send = {
                        "company_data" : comp_data,
                        "req_obj_kable" : pickle.dumps(self.req_obj_kable), "req_obj_iv" : pickle.dumps(self.req_obj_iv),
                        "req_obj_discover" : pickle.dumps(self.req_obj_discover),
                        "req_obj_agent3" : pickle.dumps(self.req_obj_agent3),
                        "socket_id" : json_data["uId"],
                        "channel":channel, "classifier":classifier_label, "timestamp" : json_data["timestamp"],
                        "query" : user_query,
                        "ppt_flag": True,
                        "query_details": redis_data["query_details"]
                    }

        # if self.checkWho(user_query):
        #     response_text, redis_data = self.handlePersonTypeQuery(data_to_send, redis_data, user_query, json_data["uId"])
        # elif self.worker_name_config[classifier_label] not in ["tata_people"]:
        #     response_text, redis_data = self.callWorker(classifier_label, data_to_send, user_query, redis_data)
        # elif self.worker_name_config[classifier_label] in ["tata_people"]:
        #     response_text, redis_data = self.handlePersonTypeQuery(data_to_send, redis_data, user_query, json_data["uId"])

        if classifier_label == "person_profile":
            response_text, redis_data = self.personProfileQuery(classifier_label, data_to_send, user_query, redis_data)
        else:
            response_text, redis_data = self.callWorker(classifier_label, data_to_send, user_query, redis_data)
        return response_text, redis_data

    def personProfileQuery(self, classifier_label, data_to_send, user_query, redis_data):
        person_name = redis_data["person_name"]
        comp_data = redis_data["company_dict"]
        company_id = comp_data[0]["id"] if comp_data else ""
        redis_data["classifier_label"] = classifier_label
        session_id = redis_data.get("session_id","")
        addition_needs = {"channel": data_to_send["channel"],"sfdc_authentication":redis_data["sfdc_authentication"]}
        redis_key = company_id + "_person_profile_" + person_name.strip().lower().replace(" ","_")
        redis_person_profile = self.cache_obj.redis_obj.get(redis_key)
        redis_person_profile = json.loads(redis_person_profile) if redis_person_profile else {}
        if redis_person_profile:
            print "^-"*50, "data from platform cache"
            redis_data["query_details"]["company_id"] = company_id
            redis_data["query_details"]["data_json"] = redis_person_profile
            redis_data["query_details"]["replica_data"] = redis_person_profile
            response_text, catched_keywords, redis_data["query_details"]["attributes"], _ = self.common_scripts.callFeatureFunc[classifier_label](user_query, redis_data, redis_person_profile)
            redis_data = self.proactive_obj.proactiveFeatures(classifier_label, company_id, comp_data, catched_keywords, session_id, redis_data,addition_needs)
            redis_data["query_details"]["proactive_questions"] = redis_data["proactive_questions"]
        else:
            response_text, redis_data["wait_flag"] = self.common_scripts.feature_obj.callProfileFinderActive(redis_data, user_query, session_id, data_to_send["channel"])
        return response_text, redis_data

    def callWorker(self, classifier_label, data_to_send, user_query, redis_data):
        session_id = redis_data.get("session_id","")
        response_text = ""
        comp_data = redis_data["company_dict"]
        company_id = ""
        addition_needs = {"channel": data_to_send["channel"],"sfdc_authentication":redis_data["sfdc_authentication"]}
        redis_data["classifier_label"] = classifier_label
        if comp_data: company_id = comp_data[0]["id"]
        platform_cache = self.cache_obj.getTabData(classifier_label, company_id)

        if platform_cache:
            print "^-"*50, "data from platform cache"
            data = platform_cache.get("company_data",{}).get("people_data",{}).get("company_data",{}) if classifier_label == "people" else platform_cache.get("company_data", {})
            replica_data = platform_cache["replica"].get("company_data",{}) if classifier_label == "finance" else platform_cache.get("replica", {})

            redis_data["query_details"]["company_id"] = company_id
            redis_data["query_details"]["data_json"] = data
            redis_data["query_details"]["replica_data"] = replica_data
            if classifier_label in ["people", "recent_development"]:
                response_text, redis_data, catched_keywords, redis_data["query_details"]["data_json"],redis_data["query_details"]["attributes"] = self.common_scripts.callFeatureFunc[classifier_label](data, redis_data, user_query, session_id, addition_needs)
            elif classifier_label in ["geographic","heatmap"]:
                response_text, redis_data["query_details"]["attributes"], catched_keywords,redis_data["query_details"]["data_json"] = self.common_scripts.callFeatureFunc[classifier_label](data, user_query, comp_data,addition_needs)
            else:
                response_text, redis_data["query_details"]["attributes"], catched_keywords = self.common_scripts.callFeatureFunc[classifier_label](data, user_query, comp_data,addition_needs)
            redis_data = self.proactive_obj.proactiveFeatures(classifier_label, company_id, comp_data, catched_keywords, session_id, redis_data,addition_needs)
            redis_data["query_details"]["proactive_questions"] = redis_data["proactive_questions"]
        else:
            try:
                print "calling " + classifier_label +" worker..."
                worker_name = str(self.worker_name_config[classifier_label])
                # if classifier_label in ["geographic", "recent_development", "overview", "swot"]:
                #     worker_name = "tata_source_caller"
                if classifier_label in ["research_expansion","research_finance","research_locations","research_product","research_shareholding","research_technology"]:
                    worker_name = "tata_research_tab_reciever"
                self.gm_client.submit_job(worker_name, json.dumps(data_to_send), background = True)
                response_text = self.no_response
                self.callRemainingWorkers(company_id, data_to_send, classifier_label)
            except Exception, e:
                print "Error in callWorker:\n", traceback.format_exc(), e
        return response_text, redis_data

    def callAllWorkers(self, data_to_send):
        try:
            print "in multi job submit"
            for keys in ["overview", "swot", "geographic", "recent_development", "finance", "ict", "strategy", "people", "client_relation", "vendor","research_expansion","research_finance","research_locations","research_product","research_shareholding","research_technology","heatmap"]:
                data_to_send["classifier"] = keys
                worker_name = str(self.worker_name_config[keys])
                print keys
                # if keys in ["geographic", "recent_development", "overview", "swot"]:
                #     worker_name = "tata_source_caller"
                if keys in ["research_expansion","research_finance","research_locations","research_product","research_shareholding","research_technology"]:
                    worker_name = "tata_research_tab_reciever"
                print "calling", worker_name
                self.gm_client.submit_job(worker_name, json.dumps(data_to_send), background= True)
            self.gm_client.submit_job("lsi_wmd_worker_sharepoint", json.dumps(data_to_send), background = True)
        except Exception, e:
            print "Exception Occurred in callAllWorkers:\n", traceback.format_exc(), e

    def callRemainingWorkers(self, company_id, data_for_gjob, current_worker):
        print "calling remaining workers to fetch and store company data in redis"
        redis_obj_platform_data = redis.StrictRedis(host='localhost', port=6379, db=5)
        all_redis_keys = redis_obj_platform_data.keys()
        existing_comp_data = [re.sub(r''+company_id+r'_','',key) for key in all_redis_keys if re.findall(r''+company_id+r'_',key)]
        existing_comp_data.append(current_worker)
        data_for_cache = deepcopy(data_for_gjob)
        data_for_cache["query"] = ""
        data_for_cache["channel"] = "save_cache"
        data_for_cache["ppt_found"] = False
        data_for_cache["feedback_flag"] = False
        all_worker_list = ["overview", "swot", "geographic", "recent_development", "finance", "ict", "strategy", "people", "client_relation", "vendor","research_expansion","research_finance","research_locations","research_product","research_shareholding","research_technology","heatmap"]
        remaining_workers = list(set(all_worker_list) - set(existing_comp_data))
        for keys in remaining_workers:
            data_for_cache["classifier"] = keys
            worker_name = str(self.worker_name_config[keys])
            # if keys in ["geographic", "recent_development", "overview", "swot"]:
            #     worker_name = "tata_source_caller"
            if keys in ["research_expansion","research_finance","research_locations","research_product","research_shareholding","research_technology"]:
                worker_name = "tata_research_tab_reciever"
            print "\tcalling", keys,"worker"
            self.gm_client.submit_job(worker_name, json.dumps(data_for_cache), background= True)
        del redis_obj_platform_data

    def personReport(self, query, person_name, company_name):
        query_split, person_name_split = [],[]
        query, person_name = query.lower(),person_name.lower()
        query = re.sub('[^A-Za-z]+', ' ', re.sub(''''s''', '', re.sub('\s+', ' ', query)))
        all_keys,specific_keys = ["he", "she", "her", "his", "him", "their"], ["employees","employee","staff","chairmain","chairperson","person","people","peoples","persons","members","member","workers","worker", "executive"]
        query_split.extend(query.split()),person_name_split.extend(person_name.split())
        person_info = True if (person_name and ((person_name in query) or list(set(query_split).intersection(person_name_split)) or list(set(query_split).intersection(all_keys)))) else True if (list(set(query_split).intersection(specific_keys))) else False
        return person_info

    def handleReport(self, json_data, redis_data, response):
        channel = json_data["channel"]
        if redis_data["query_context"]:
            query = redis_data["query_context"]
        else:
            query = json_data["query"]
        comp_data = redis_data["company_dict"]
        company_id = comp_data[0]["id"]
        company_name = comp_data[0]["company_name"]
        person_name = redis_data["person_name"]
        data_to_send = {
            "company_data" : comp_data,
            "user_type":json_data.get("user_type", ""),
            "req_obj_kable" : pickle.dumps(self.req_obj_kable), "req_obj_iv" : pickle.dumps(self.req_obj_iv),
            "req_obj_discover" : pickle.dumps(self.req_obj_discover), "socket_id" : json_data["uId"],
            "channel": channel, "classifier": "", "timestamp" : json_data["timestamp"], "query" : ""
            }
        if not self.personReport( query, person_name, company_name):
            comp_name_gen = self.pptNameCreator(comp_data[0]["company_name"])
            # flag, pptname = self.pptExistenceVerifier(company_id)

            data_to_send = {
                            "company_data" : comp_data,
                            "user_type":json_data.get("user_type", ""),
                            "req_obj_kable" : pickle.dumps(self.req_obj_kable), "req_obj_iv" : pickle.dumps(self.req_obj_iv),
                            "req_obj_discover" : pickle.dumps(self.req_obj_discover),
                            "req_obj_agent3" : pickle.dumps(self.req_obj_agent3),
                            "socket_id" : json_data["uId"],
                            "channel": channel, "classifier": "", "timestamp" : json_data["timestamp"],
			    "query": query,
                            "query_details": redis_data["query_details"]
            }
            # if flag:
            #     mod_company_id = company_id.replace("/","@FORWARD@")
            #     ppt_path = "http://" + str(self.config["serverip"]) + ":" + str("7054") +"/docs/All/" + mod_company_id + "/"+ pptname + ".pptx"
            #     response_text = "Please get the Report of <b>"+ company_name +"</b> here: " + ppt_path
            # else:
            print "Calling all workers to generate PPT"
            self.callAllWorkers(data_to_send)
            response_text = random.choice(["I am generating your report, are there any queries on details pertaining to finance, key people, overview or the strategy of the company", "I am generating your report. Let me know if there are queries regarding details of finance, key people, overview or the strategy of the company."])
            response["wait_flag"] = True
        else:
            person_ppt_name = self.tcsppt_obj.personPptExistenceVerifier(person_name, company_id)
            if person_ppt_name:
                url_link = "docs/" + "".join(str(person_ppt_name).partition("profile_ppts")[1:]).replace(" ","%20")
                ppt_name_show = url_link.split("/")[-1]
                # download_ppt = '<br><a href="' + url_link + '"><img src="images/bot/ppt.png" alt="Download PPT" /></a><br><b><a href="' + url_link + '">' + "Download PPT" + '</a></b>'
                # response_text = "Please get the Report here : <a href='javascript:void(0)' class='iframe_open' data_file=" + re.sub("pptx?$","pdf", url_link) + ">" + str(ppt_name_show) + "</a>"
                # response_text = response_text + download_ppt
                heading = '<h3 class="documentHeading">Please get the Report here :</h3>'
                msg = "<div class='document_msg'><a href='javascript:void(0)' class='docName iframe_open' data_file=" + re.sub("pptx?$","pdf", url_link) + ">" + str(ppt_name_show) + '</a><div class="downloadDoc"><a href="' + url_link + '"></a></div><div class="clear"></div></div>'
                response_text = heading + msg
            else:

                data_to_send["query"] = query
                data_to_send["ppt_flag"] = True
                data_to_send["person_ppt_call"] = True
                data_to_send["classifier"] = "overview"

                # person_report_data = {
                #     "name": person_name,
                #     "user_type":json_data.get("user_type", "analyst"),
                #     "company": company_name,
                #     "query": redis_data["query_details"],
                #     "session_id": json_data["uId"],
                #     "company_id": comp_data[0].get("id",""),
                #     "background": True,
                #     "person_ppt_call": True,
                #     "channel": channel,
                #     "overview_receiver_data": data_to_send
                # }
                # print "Calling profile_finder_active to get person_ppt..."
                # self.gm_client.submit_job(str(self.worker_name_config["person_2"]), json.dumps(person_report_data), background=True)

                print "Calling overview worker for person ppt"
                worker_name = str(self.worker_name_config["overview"])
                self.gm_client.submit_job(worker_name, json.dumps(data_to_send), background = True)
                person_ppt_resp = random.choice(["Data extraction has been started for {}","Please wait while I extract data for {}","Sit back and relax while I extract data of {}"])
                response_text = person_ppt_resp.format("<b>" + str(person_name) + "</b>.")
                response["wait_flag"] = True
        response["response_text"] = response_text
        return response

    def askClasifierLabel(self, label_options):
        buttons = ""
        for btn_id, btn_name in enumerate(label_options):
            show_btn_name = btn_name.replace("_", " ")
            show_btn_name = show_btn_name.title()
            buttons += '''<input class= 'company_list'  id= ' ''' +str(btn_id)+ ''' ' comp-data= ' '''+str(btn_name)+ ''' ' selection-type= 'classifier'  comp-name= ' ''' +str(show_btn_name) + ''' ' type="button" value = ' ''' +show_btn_name+ ''' ' /> '''

            # buttons += '''<br><input class= 'company_list'  id= ' ''' +str(btn_id)+ ''' ' comp-data= ' '''+str(btn_name)+ ''' ' comp-name= ' ''' +str(show_btn_name) + ''' ' type="button" value = ' ''' +show_btn_name+ ''' ' /><br>'''
        response_text = random.choice(["Can you please specify the section you are looking for?","Hey, I got confused. Do you mind specifying the section you are looking for.","That was very confusing for me. Could you please specify the section you are looking for."]) + "<br>" + buttons
        return response_text

    def validateCompanyOptions(self, company_list, company):
        company = re.sub(r'\s+', ' ', re.sub(r'[^A-Za-z ]', ' ',company))
        company_info_list = company_list
        if len(company_list)>1:
            if len(company.split())>1:
                company_split = company.strip().lower().split()
                bigrams = [" ".join(word) for word in zip(company_split, company_split[1:])]
                company_info_list = [ each for each in company_list if any(map(lambda x: x in re.sub(r'\s+', ' ', re.sub(r'[^A-Za-z ]', ' ',each["company_name"])), bigrams))]
            else:
                company_info_list = [each for each in company_list if company in re.sub(r'\s+', ' ', re.sub(r'[^A-Za-z ]', ' ',each["company_name"]))]
        return company_info_list

    def classifyQuery(self, redis_data, user_query):
        user_query = redis_data['classifier_user_query']
        # query = self.replaceCompanyName(redis_data, user_query)
        if redis_data["person_name"]:
            user_query = user_query.replace(redis_data["person_name"], "person")
        user_query = re.sub(r'(company) \1',"company",user_query.lower())
        print "Query: ", user_query
        classifier_label_list= self.classifier_obj.test(user_query)
        redis_data["query_context"] = user_query
        return classifier_label_list

    def replaceCompanyName(self, redis_data, json_data, query, resolved_comp_dict):
        query = re.sub("\s+", " ",re.sub("[^A-Za-z0-9&\s]", " ",re.sub("\'s", " ", query))).strip()
        if not redis_data["company_suggestion_asked"]:
            company_name_list = []
            query = self.cleaner_obj.synonymsMatch(query)
            cleaned_query = self.cleaner_obj.synonymsMatch(query,True)
            person = str(redis_data["person_name"]).strip().lower()
            company_name_list.append(str(redis_data["company_name"]))
            company_name_list.extend(resolved_comp_dict.keys())
            company_name_list.extend(sum(resolved_comp_dict.values(),[]))
            company_name_list = filter(None,list(set(map(lambda x: self.cleaner_obj.synonymsMatch(x), company_name_list))))
            if query in self.company_abbreviations:
                query = "company"
            if company_name_list and query != "company":
                query = re.sub(r'\b(' + '|'.join(company_name_list) + r')\b', "company", cleaned_query)
            if company_name_list and query != "company":
                query = re.sub(r'\b(' + '|'.join(company_name_list) + r')\b', "company", query)
            if person:
                query = re.sub(r'\b(' + '|'.join(person.split()) + r')\b', "person", query)
        else:
            query = redis_data["classifier_user_query"]
        if json_data.get("comp_selected_from_list",""): query = redis_data["classifier_user_query"]
        print "CLASSIFIER QUERY ==>>>> ", query
        return query

    def callAlice(self, query, topic = "unknown"):
        result = "0"
        hi_words = ["hi","hii","hiii","hai","hey","hello","hay","heyy","hellllo","helllloo","helooo"]
        query = re.sub("\!", "", query)
        query = re.sub(r'\s+', ' ', re.sub(r'[^a-z0-9 ]',' ',query.strip().lower()))
        if re.search(r'^('+r'|'.join(hi_words)+r')\b',query) and len(query.split())<=3:
            query = "hi"
        user_data = {'query':query, 'topic':topic}
        job_request = self.gm_client.submit_job(str(self.config["alice"]), json.dumps(user_data))
        if job_request and job_request.complete:
            result = job_request.result
        return result

    def pptNameCreator(self,pptName):
        pptName = re.sub(r'[^A-Za-z0-9 ]',r'_',pptName)
        # pptName = re.sub(r'\s',r'',pptName)
        return pptName

    def pptExistenceVerifier(self, company_id):
        found_ppt = False
        ppt_name = ""
        mongo_doc = self.company_ppt_collection.find_one({"company_id":company_id})
        mod_company_id = company_id.replace("/","@FORWARD@")
        if mongo_doc:
            ppt_path = "web/docs/All/"+mod_company_id
            if not os.path.exists(ppt_path) : os.makedirs(ppt_path)
            if str(mongo_doc["ppt_name"])+".pptx" in os.listdir(ppt_path+"/"):
                found_ppt = True
                ppt_name = mongo_doc["ppt_name"]
            else:
                _ = db.delete_one({"company_id":company_id})
            if not os.listdir(ppt_path+"/"):
                os.rmdir(ppt_path)
        return found_ppt, ppt_name

    def getpptName(self,company_name):
        pptName = re.sub(r'[^A-Za-z0-9 ]',r'_',company_name)
        pptName = pptName.strip("_").replace(" ", "_") + "_BGR"
        return pptName

    def writeChatLog(self, query, response, redis_data , timestamp, remote_ip = ""):
        print "in writeChatLog"
        try:
            today = time.strftime("%d%m%Y")
            if not os.path.exists("logs/" + today):
                os.makedirs("logs/" + today)
            if os.path.exists("logs/"+ today +"/querylog.txt"):
                fs = open("logs/"+ today+"/querylog.txt", "a")
            else:
                fs = open("logs/"+ today+ "/querylog.txt", "w+")
            if redis_data["company_dict"]:
                log_name = redis_data["company_dict"][0]["company_name"]
            else:
                log_name = ""
            timestamp = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(float(timestamp)/1000))
            log_data = {"query":query,
                        "ip":remote_ip,
                        "timestamp":timestamp,
                        "response":response,
                        "company_name":log_name,
                        "person":redis_data["person_name"]}
            stringtowrite = json.dumps(log_data)
            fs.write(stringtowrite.encode("utf-8")+"\n")
            fs.write("\n")
            fs.close()
        except Exception as e:
            print "Exception occurred", e
            print traceback.format_exc()

    # def handlePersonTypeQuery(self, data_to_send, redis_data, user_query, session_id):
    #     response_text = self.no_response
    #     company_id = ""
    #     addition_needs = {"channel":data_to_send["channel"],"sfdc_authentication":redis_data["sfdc_authentication"]}
    #     if "company_dict" in redis_data and redis_data["company_dict"]:
    #         company_id = redis_data["company_dict"][0]["id"]
    #
    #     platform_cache = self.cache_obj.getTabData("people", company_id)
    #
    #     if platform_cache and "company_data" in platform_cache and platform_cache["company_data"]:
    #         try:
    #             ppl_dict = platform_cache["company_data"]["people_data"]["company_data"]
    #         except Exception as e:
    #             ppl_dict = {}
    #         redis_data["query_details"]["company_id"] = company_id
    #         redis_data["query_details"]["data_json"] = ppl_dict
    #         redis_data["query_details"]["replica_data"] = platform_cache["replica"]
    #         response_text, redis_data, catched_keywords, ppl_dict,redis_data["query_details"]["attributes"] = self.common_scripts.callFeatureFunc["people"](ppl_dict, redis_data, user_query, session_id,addition_needs)
    #         redis_data["query_details"]["data_json"] = ppl_dict
    #         redis_data = self.proactive_obj.proactiveFeatures("people", company_id, redis_data["company_dict"], catched_keywords, session_id, redis_data,addition_needs)
    #         redis_data["query_details"]["proactive_questions"] = redis_data["proactive_questions"]
    #     else:
    #         print "------------------Submitting job to getKeyPeople--------"
    #         self.gm_client.submit_job("tata_people", json.dumps(data_to_send), background = True)
    #         self.callRemainingWorkers(company_id, data_to_send, "people")
    #     return response_text, redis_data

    def checkWho(self, query):
        return_flag = False
        query = query.lower()
        query = re.sub(r'\s+', ' ', query)
        query = query.strip()
        who_list = [ 'can you tell me who', 'tell me who', 'tell who', 'can you tell who']
        if (query.startswith('who') or re.search(r''+'|'.join(who_list), query)):
            return_flag = True
        return return_flag

    def patternCleaner(self, response, channel = "ui"):
        patternResponse = response["response_text"]
        patternResponse = patternResponse.replace('([(','<')
        patternResponse = patternResponse.replace(')])','>')
        if "@" not in response["sessionId"]:
            patternResponse = patternResponse.replace('\n', '<br>')
        else:
            patternResponse = patternResponse.replace('<br>','\n')
        return patternResponse

    def update_company_dashboard(self, company_dict, person_name, qid):
        try:
            if company_dict:
                data_for_dashboard = {
                    "person_name": person_name,
                    "company": company_dict[0]["company_name"],
                    "country": company_dict[0]["country"],
                    "city": company_dict[0]["city"],
                    "qid": qid,
                    "flag": False
                }
                print json.dumps(data_for_dashboard, indent=4)
                socketIO.emit("update_query_bot", data_for_dashboard)
        except Exception, e:
            print "Exception in update_company_dashboard:\n", traceback.format_exc()

    def checkHorizontalQuery(self,query):
        flag = False
        re_patterns = [
                "(companies|accounts?).+?(?:having|whom|with|which|who|whose).+",
                "(companies|accounts?) ?(?:operating|working)? ?(?:in|from)"
            ]
        existance_dict = self.horizontal_obj.getExistanceFlags(query)
        if existance_dict.values().count(True) > 1:
            flag = True
        if not flag:
            flag = any(map(lambda pattern:re.search(pattern,query,flags=re.I), re_patterns))
        return flag

    def getHorizontalResults(self, query, response):
        response_text = ""
        results = []
        mongo_query, resp = self.horizontal_obj.getMongoQuery(query)
        if mongo_query:
            response_text = "This is what I extracted from your query:" + resp
            results = self.getMatchedCompanies(mongo_query)
            if results:
                excel_name = write_horizontal_results(results)
                if excel_name:
                    excel_path = "docs/horizontal_results/" + excel_name
                    header = "<br><br>These are the results for your requirement"
                    excel_resp = "<div class='document_msg'><span class='docName' data_file=" + excel_path + ">" + str(excel_name) + '</span><div class="downloadDoc"><a href="' + excel_path + '"></a></div><div class="clear"></div></div>'
                    response_text += header + "<br><b>No. of companies found: </b>" + str(len(results)) + "<br>" + excel_resp
            else:
                response_text += "<br><br>We don't find any results matching your criteria"
        response["response_text"] = response_text
        return response

    def getMatchedCompanies(self,mongo_query):
        results = []
        revenue_results = []
        operator_map = {"$gte":">=","$gt":">","$lte":"<=","$lt":"<","$eq":"=="}
        try:
            revenue_condition = mongo_query.get("company_revenue","")
            if "company_revenue" in mongo_query: del mongo_query["company_revenue"]
            results = list(self.heatmap_excel_collection.find(mongo_query))
            for each_dict in results:
                recent_revenue = 0
                if "company_revenue" in each_dict:
                    recent_revenue = each_dict["company_revenue"][max(each_dict["company_revenue"].keys())]
                each_dict["company_revenue"] = recent_revenue
                if revenue_condition and recent_revenue and all(map(lambda x: eval(str(int(recent_revenue)) + operator_map[x[0]] + str(x[1])),revenue_condition.items())):
                    revenue_results.append(each_dict)
        except Exception as e:
            print "Error in getHorizontalCompanies:\n", traceback.format_exc(), e
        if revenue_condition:
            results = deepcopy(revenue_results)
        return results

    def checkCompanyContactQuery(self, company_name, query):
        flag = False
        company_name = re.sub(r'\s+', ' ', re.sub(r'[^a-z0-9 ]',' ',company_name.strip().lower()))
        query = re.sub(r'\s+', ' ', re.sub(r'[^a-z0-9 ]',' ',query.strip().lower()))
        if company_name:
            query = re.sub(r'\b'+re.escape(company_name) + '\b',' ',query)
        phrase_pat=  [
            "(?:provide|give|show|fetch|get|tell) ?(?:me|) ?(?:list|details?|) ?(?:of|for|) ?(?:contacts?|arrange|phone|telephone|mobile|mob|cell|e?mails?) ?(?:numbers?|no|num|nos|no.|add|addresse?s?|) ?(?:of|for|) ?(?:persons?|people|executives?)",
            "(?:list|details?) ?(?:of|for|) ?(?:persons?|people|executives?) ?(?:to) ?(?:contacts?|arrange|phone|telephone|mobile|mob|cell|e?mails?) ?(?:numbers?|no|num|nos|no.|add|addresse?s?|) ?(?:of|for|)",
            "(?:persons?|arrange|people|executives?|administrator|boss|chief|manager|heade|somebody) to (?:contact|approach)",
            "(?:provide|give|show|fetch|get|tell) ?(?:me|) ?(?:any|some|all|few|) ?(?:contacts?|arrange|phone|telephone|mobile|mob|cell|e?mails?) ?(?:numbers?|no|num|nos|no.|add|addresse?s?|)",
            "(?:contacts?|arrange|phone|telephone|mobile|mob|cell|e?mails?) ?(?:numbers?|no|num|nos|no|add|addresse?s?|) ?(?:details?|list|of|for|info|information)"
        ]
        for pattern in phrase_pat:
            if re.search(pattern,query):
                flag = True
                break
        return flag

    def getContacts(self, company_name, response):
        response_text = ""
        data_json = {}
        attributes = {
                "json_type": "contacts_list",
                "attributes_data": {
                    "inner_keys": []
                }
            }
        try:

            check_keys = ["email", "mobile","phone","fax","address"]
            valid_profiles = []
            res_profiles = self.people_collection.find({"company":{'$regex':r"^"+company_name+r"$", "$options":'i'}})
            for each in res_profiles:
                contact_field = each["info"]["contact"]
                if "address_dict" in contact_field:
                    del contact_field["address_dict"]
                present_valz = {k: ", ".join(v) if isinstance(v, list) else v for k,v in contact_field.items() if k in check_keys}
                if present_valz:
                    present_valz.update({"name":each["name"], "position": each["info"]["profile"]["position"]})
                    try:
                        if any(map(lambda x: present_valz[x] if x in present_valz else "", check_keys)):
                            valid_profiles.append(present_valz)
                    except Exception as e:
                        continue
            print "Contact List =====>", len(valid_profiles)
            if valid_profiles:
                attributes["attributes_data"]["inner_keys"].append("contacts")
                data_json = {
                    "contacts": valid_profiles
                }
                header = random.choice(["These are some contacts of <b>"+str(company_name).title()+"</b>: ","Here are contacts of people from <b>"+str(company_name).title()+"</b>: ","I got you a list having contact details of people from <b>"+str(company_name).title()+"</b>: "])
                contacts_resp = ""
                excel_resp = ""
                for person in valid_profiles[:3]:
                    for contact_key, contact_value in person.items():
                        if contact_value:
                            contacts_resp += "<br><b>" + str(contact_key).title() + "</b>: " + contact_value
                    contacts_resp += "<br>"

                excel_link = write_contacts(company_name, valid_profiles)
                if excel_link:
                    # old_path = "http://" + str(self.config["serverip"]) + ":" + str("7054") +"/"
                    excel_path = "docs/contacts/" + excel_link
                    # excel_resp = '<br><a href="' + excel_path + '"><img src="images/bot/excel.png" alt="Download Contacts" /></a><br><b><a href="' + excel_path + '">' + excel_link + '</a></b>'

                    excel_resp = "<div class='document_msg'><a href='javascript:void(0)' class='docName' data_file=" + excel_path + ">" + str(excel_link) + '</a><div class="downloadDoc"><a href="' + excel_path + '"></a></div><div class="clear"></div></div>'

                response_text = header + "<br>" + contacts_resp + excel_resp
        except Exception as e:
            print "Error in getContacts:\n", traceback.format_exc()
            self.telegramAlert(e)
        response["response_text"] = response_text
        response["attributes"] = attributes
        response["data_json"] = data_json
        return response

    def checkYesConfirm(self, query):
        yes_flag = False
        if re.search("(yes|yeah|yup)", query, re.I):
                yes_flag = True
        return yes_flag

    def feature_exists(self,query, redis_data):
        query = query.strip().lower()
        matched_features = re.findall(r'\b(' + "|".join(map(lambda x:re.escape(x),self.feature_keywords)) + r')\b', query, flags=re.I)
        if not matched_features and self.common_scripts.checkNewsletter(query):
            matched_features.append("newsletter")
        if not matched_features and self.checkReport(query):
            matched_features.append("report")
        if not matched_features and query == redis_data['person_name']:
            matched_features.append("person")
        return matched_features

    def create_feature_buttons(self, company_name, session_id, redis_data, addition_needs):
        try:
            response_text = random.choice(["Please specify, what do you want to know about this company?","What would you like to know about " + company_name + "?", "What information regarding " + company_name + " are you looking for?"])
            redis_data = self.proactive_obj.proactiveFeatures("overview", redis_data["company_dict"][0]["id"], redis_data["company_dict"], [], session_id, redis_data,addition_needs)
            redis_data["query_details"]["proactive_questions"] = redis_data["proactive_questions"]
            # if not redis_data["proactive_questions"]:
            #     queries = ["Overview","Financial Insights","SWOT Information","ICT details","Recent News","Strategy","Heatmap","Key People","Geographical Presence","Subsidiaries"]
            #     queries = ["Financial Insights","SWOT Information","Geographical Presence"]
            #     buttons = ""
            #     for btn_id, btn_name in enumerate(random.sample(queries,3)):
            #         buttons += '''<input class= 'company_list'  id= ' ''' +str(btn_id)+ ''' ' comp-data= ' '''+str(btn_name)+ ''' ' selection-type= 'classifier'  comp-name= ' ''' +str(btn_name) + ''' ' type="button" value = ' ''' +btn_name+ ''' ' /> '''
            #     response_text = response_text + "<br>" + buttons
        except Exception as e:
            print "Error in create_feature_buttons:\n", traceback.format_exc(), e
        return response_text, redis_data

    # def sortCompanyOptions(self, comp_options, resolved_comp_name):
    #     all_options_names = []
    #     comp_options = {comp_dict['id']:comp_dict for comp_dict in comp_options}.values()
    #     for each_comp in resolved_comp_name:
    #         current_comp_options = [each["company_name"] for each in comp_options if each["search_term"] == each_comp]
    #         print "COMPANY: ", each_comp, len(current_comp_options)
    #         startswith_comp = [ i for i in current_comp_options if re.search(r'^\b'+each_comp+r'\b', i)]
    #         startswith_comp.sort()
    #         print "\tstartswith_comp: ", len(startswith_comp)
    #         other_comp = list(set(current_comp_options) - set(startswith_comp))
    #         other_comp.sort()
    #         print "\tother_comp: ", len(other_comp)
    #         all_options_names.extend(startswith_comp + other_comp)
    #     all_options = []
    #     for company_name in all_options_names:
    #         all_options.extend(filter(lambda x: x["company_name"] == company_name, comp_options))
    #     return all_options

if __name__ == '__main__':
    obj = TataChatProcessor()
    print "waiting for call"
    obj.gm_worker.work()
