import os
import re
import json
import pickle
import redis
import copy
import traceback
import time
import random
import threading
import pickle
from copy import deepcopy
from unidecode import unidecode
from pymongo import MongoClient
from tatabot.helper.fetch_name_org import Organisation
from gearman import GearmanClient, GearmanWorker
from tatabot.helper.log_reg_clf_multilab import LogisticClassifier
from tatabot.light_api.call_light_api import CallLightAPI
from tatabot.helper.get_feature import financeFeature, peopleFeature, handle_element, overviewFeature, strategyFeature, ictFeature, geographyFeature, swotFeature, recentDevFeatures, callProfileFinderActive, getFlattenDict, vendorFeature
from tatabot.extract_person_name.get_person import PersonFinder
from tatabot.helper.get_feature import personQueries
from tatabot.helper.contact_lists_reader import write_contacts
from tatabot.get_proxy import GetProxyClass
from nltk import word_tokenize, pos_tag
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
import itertools
from tatabot.worker.company_logo_crawler import LogoCrawler
from tatabot.helper.spell_corrector import SpellCorrector
from common.platform_redis import PlatfromCacheDb
from tatabot.proactive_feature.proactive_questions import SuggestQuest
from socketIO_client import SocketIO
socketIO = SocketIO('localhost', 8054, transports=['websocket'])

class TataChatClass(object):

    def __init__(self):
        self.ttl = 80000
        with open("./web/config.json","r") as config_file:
            self.config = json.load(config_file)
        with open("tatabot/worker_name.config","r") as config_file:
            self.worker_name_config = json.load(config_file)
        with open("tatabot/helper/pre_classifier_keys.json", "r") as fr1:
            self.pre_classifier_keys = json.load(fr1)
        with open("tatabot/helper/syn2.json", "r") as fr2:
            self.designation_keys = json.load(fr2)
        self.lemmatizer = WordNetLemmatizer()
        self.debug = 0
        self.proactive_obj = SuggestQuest()
        self.classifier_obj = LogisticClassifier()
        self.org_obj = Organisation()
        self.person_finder_obj = PersonFinder()
        self.light_api_obj = CallLightAPI()
        self.logo_crawler = LogoCrawler()
        self.proxy_dict = GetProxyClass().getProxy()
        self.callFeatureFunc = {"strategy" : strategyFeature, "finance": financeFeature, "overview": overviewFeature, "people": peopleFeature,
                                "ict":ictFeature, "geographic" : geographyFeature, "swot":swotFeature,"recent_development":recentDevFeatures,
                                "vendor": vendorFeature}
        self.gm_client = GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.redis_obj_comp_list = redis.StrictRedis(host='localhost', port=6379, db=9)
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=11)
        self.gm_worker.register_task(str(self.config["bot_chat_worker"]), self.gearmanMain)
        self.cache_obj = PlatfromCacheDb()

        self.req_obj_discover = pickle.dumps("")
        self.req_obj_iv = pickle.dumps("")
        self.req_obj_kable = pickle.dumps("")
        self.req_obj_agent3 = pickle.dumps("")
        self.checkLoginObj()
        self.no_response = "DONT_SEND_RESPONSE"
        self.spell_correct = SpellCorrector()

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

    def getPickleDumpsVal(self, value):
        if not value:
            value = pickle.dumps("")
        return value

    def gearmanMain(self, gearman_job, gearman_data):

        if self.debug : print "\n-=-=-=-=-=-=-=-Inside gearman main function-=-=-=-=-=-=-=-"
        try:
            json_data = json.loads(gearman_data.data)
            channel = json_data["channel"]
            response = { "response_text" : "", "sessionId" : json_data["sessionId"], "channel" : json_data["channel"] , "suggestions": False, "selection_type": ""}
            company_name = ""
            person_name = ""
            special_person = False
            session_id = json_data["uId"]
            user_query = json_data["query"]
            query_id = json_data["qid"]
            user_id = json_data["user_id"]
            redis_data = self.getRedisData(session_id)
            self.checkLoginObj()
            redis_data["session_id"] = session_id
            if self.debug : print "\n-=-=-=-=-=-=-=-Redis Data-=-=-=-=-=-=-=-", redis_data, "\n"
            if redis_data["person_name"]: person_name = redis_data["person_name"]
            if redis_data["company_name"]: company_name = redis_data["company_name"]

            sharepoint_query, user_query = self.checkSharepoint(user_query)
            
            if sharepoint_query: json_data["selection_type"] = "sharepoint"
            print "SHAREPOINT ===>", sharepoint_query

            if json_data["selection_type"] == "proactive_question":
                redis_data["show_not_this_company"] = False
                user_query = user_query.strip()
                if user_query in redis_data["proactive_questions"]:
                    response["response_text"] = redis_data["proactive_questions"][user_query]["answer_text"]
                    response["selection_type"] = "proactive_question"
                    redis_data["query_details"]["attributes"] = redis_data["proactive_questions"][user_query]["attributes"]
                    redis_data["query_details"]["data_json"] = redis_data["proactive_questions"][user_query]["json_data"]
                    redis_data["query_details"]["replica_data"] = redis_data["proactive_questions"][user_query]["replica_data"]
            elif redis_data["show_not_this_company"]:
                redis_data["show_not_this_company"] = False
                if json_data["query"].strip().lower() == "not this company":
                    user_query = redis_data["query_context"]
                    query_id = redis_data["query_context_id"]
                    redis_data["classifier_user_query"] = user_query
                    company_options = redis_data["searched_company"]
                    selected_company_id = redis_data["company_dict"][0]["id"]
                    remaining_companies = filter(lambda each_dict: each_dict["id"] != selected_company_id,company_options)
                    return_text = self.createCompanyOptions(remaining_companies)
                    response["suggestions"] = True
                    response["response_text"] = "I've found more than one entity related to your query. Do select the one you wish to know more about. " + return_text
                    redis_data["company_suggestion_asked"] = True
                    redis_data = self.resetCompanyContext(redis_data)
                    redis_data["fetched_data"]["person_profile"] = {}
                    redis_data = self.callLightAPI(user_query, redis_data, query_id, user_id)
                else:
                    redis_data, response, user_query = self.coreExtraction(json_data, redis_data, response, user_query, query_id, user_id)
                    redis_data["classifier_user_query"] = user_query
            elif redis_data["company_suggestion_asked"]:
                if self.debug : print "\n-=-=-=-=-=-=-=-In Company Selection Block-=-=-=-=-=-=-=-", redis_data, "\n"
                user_query = redis_data["query_context"]
                query_id = redis_data["query_context_id"]
                redis_data = self.resetCompanyContext(redis_data)
                redis_data["company_suggestion_asked"] = False
                try:
                    json_data["query"] = re.sub('"[A-Za-z]{1} ', " ", str(json_data["query"]))
                    redis_data["company_dict"] = [ json.loads(json_data["query"][1:-1]) ]
                    if redis_data["classifier_user_query"] == "company":
                        response["response_text"] = "Please specify, what do you want to know about this company?"
                        # redis_data["asked_company"] = False
                    else:
                        redis_data["classifier_user_query"] = redis_data["query_context"]
                except:
                    redis_data["query_context"] = json_data["query"]
                    user_query = redis_data["query_context"]
                    query_id = redis_data["query_context_id"]
                    redis_data["classifier_user_query"] = user_query
                    redis_data["classifier_label"] = ""

                    redis_data, response, user_query = self.coreExtraction(json_data, redis_data, response, user_query, query_id, user_id)
                if redis_data["company_dict"]:
                    company_name = redis_data["company_dict"][0]["company_name"]
                    redis_data["company_name"] = company_name
                    self.saveCompanySuggestions(redis_data["resolved_company_names"], company_name, True)
            elif redis_data["ask_classifier_label"]:
                if self.debug: print "\n-=-=-=-=-=-=-=-In ask_classifier_label Block-=-=-=-=-=-=-=-"
                redis_data["show_not_this_company"] = False
                redis_data["ask_classifier_label"] = False
                user_query = redis_data["query_context"]
                query_id = redis_data["query_context_id"]
                redis_data["classifier_user_query"] = user_query
                redis_data["classifier_label"] = ""
                label = json_data["query"].lower().strip()
                # self.userClassifiedQuery(user_query,label)
                if label in self.callFeatureFunc:
                    redis_data["classifier_label"] = label
                else:
                    user_query = label
                    redis_data["classifier_user_query"] = user_query
                    redis_data["classifier_label"] = ""

                    redis_data, response, user_query = self.coreExtraction(json_data, redis_data, response, user_query, query_id, user_id)
            elif redis_data["fetched_multiple_companies"]:
                user_query = redis_data["query_context"]
                query_id = redis_data["query_context_id"]
                redis_data["classifier_user_query"] = user_query
                redis_data["fetched_multiple_companies"] = False

                redis_data, response, user_query = self.coreExtraction(json_data, redis_data, response, user_query, query_id, user_id)

            else:
                if self.debug : print "\n-=-=-=-=-=-=-=-In Else Block of Main-=-=-=-=-=-=-=-", redis_data, "\n"
                redis_data, response, user_query = self.coreExtraction(json_data, redis_data, response, user_query, query_id, user_id )

            # if redis_data["asked_company"]:
            #     redis_data["asked_company"] = False
            #     check_name = self.orgPersonIdentifier(json_data['query'], redis_data)
            #     if not check_name[0]:
            #         user_query = redis_data["query_context"]
            #         redis_data['classifier_user_query'] = user_query
            #     elif check_name[0]:
            #         redis_data["query_context"] = user_query

            alice_response = "0"
            called_alice_flag = False
            if not response["response_text"] and not sharepoint_query:
                alice_response = self.callAlice(str(user_query))

            if not filter(lambda x:x in alice_response, ["0","AIML"]):
                if self.debug : print "\n-=-=-=-=-=-=-=-In Alice Response-=-=-=-=-=-=-=-", redis_data, "\n"
                response["response_text"] = alice_response
                redis_data["show_not_this_company"] = False
                called_alice_flag = True
                # redis_data = self.callLightAPI(user_query, redis_data,query_id)


            # if not called_alice_flag and redis_data["company_dict"]:
            #     self.update_company_dashboard(redis_data["company_dict"], query_id)

            person_name = redis_data["person_name"]
            company_name = redis_data["company_name"]



            if person_name:
                user_query = self.substitutePersonContex(user_query, person_name)
            redis_data["user_query"] = user_query

            redis_data["classifier_user_query"] = self.replaceCompanyName(redis_data, user_query)
            tmp_query_list = redis_data["classifier_user_query"].split()
            if len(list(set(tmp_query_list))) == 1 and list(set(tmp_query_list)) == ["company"]:
                response["response_text"] = "Please specify, what do you want to know about this company?"

            #added this bcoz sometimes bot_responder receives call before we save redis_data
            if user_query: redis_data["query_context"] = user_query
            self.redis_obj.setex(session_id, self.ttl, json.dumps(redis_data))
            if not response["response_text"] and not sharepoint_query and redis_data['company_dict']:
                if company_name or channel == "sharepointbot" :
                    # if not redis_data['classifier_label']:
                    #     print "\nCalling Light API..."
                    #     response["response_text"] = self.light_api_obj.callLight(user_query)
                    #     redis_data = self.resetPersonContext(redis_data)
                    #     redis_data = self.resetCompanyContext(redis_data)
                    # else:
                    #     if redis_data['new_person']:
                    #         response["response_text"] = "Sorry, the person is not available in this company, please mention the company name!"
                    #         redis_data['new_person'] = False
                    #     else:
                    #         response["response_text"] = self.askCompany()
                    #     redis_data["asked_company"] = True
                    #     redis_data["company_suggestion_asked"] = False
                    if self.checkReport(str(user_query)):
                        response["response_text"] = self.handleReport(json_data, redis_data)
                    else:
                        # if special_person or not redis_data["classification"]:
                        if person_name and company_name and self.checkPersonTypeQuery(user_query, person_name):
                            if self.checkWho(user_query):
                                response["response_text"], redis_data = self.handleClassifiedQuery(user_query, json_data, redis_data)
                                person_name = redis_data["person_name"]
                            else:
                                response["response_text"] = callProfileFinderActive(redis_data, user_query, session_id)
                        elif redis_data["classification"]:
                            # redis_data = self.resetPersonContext(redis_data)
                            response["response_text"], redis_data = self.handleClassifiedQuery(user_query, json_data, redis_data)
                            person_name = redis_data["person_name"]
            if redis_data["asked_company"] and redis_data["company_suggestion_asked"]:
                user_query = redis_data["query_context"]
                query_id = redis_data["query_context_id"]
            if redis_data["ask_classifier_label"] or redis_data["fetched_multiple_companies"] or redis_data["company_suggestion_asked"]:
                response["suggestions"] = True
                # redis_data["asked_company"] = False
            if person_name: redis_data["person_name"] = person_name
            if company_name: redis_data["company_name"] = company_name
            if user_query: redis_data["query_context"] = user_query
            if query_id : redis_data["query_context_id"] = query_id
            # if redis_data["company_dict"]:
            #     response["response_text"] = '''<br><input class= 'company_list'  id= ' ''' +str("NOT THIS COMPANY")+ ''' ' comp-data= ' '''+str("NOT THIS COMPANY")+ ''' ' selection-type= 'classifier'  comp-name= ' ''' +str("NOT THIS COMPANY") + ''' ' type="button" value = 'NOT THIS COMPANY'/><br>''' + response["response_text"]

            #to get fields required for background gearman call
            # response["user_query"] = user_query
            # response["comp_data"] = redis_data["company_dict"]

            #need to comment light api call
            # if not response["response_text"]:
            #     print "\nCalling Light API..."
            #     response["response_text"] = self.light_api_obj.callLight(user_query)
            #     redis_data = self.resetPersonContext(redis_data)
            #     redis_data = self.resetCompanyContext(redis_data)
            response["response_text"] = self.patternCleaner(response)
            response["query"] = redis_data["query_details"].get("query","")
            response["query_id"] = redis_data["query_details"].get("query_id","")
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

            if redis_data["show_not_this_company"] and channel != "sharepointbot":
                not_this_company_button = '''<input class= 'company_list'  id= ' ''' +str("NOT THIS COMPANY")+ ''' ' comp-data= ' '''+str("NOT THIS COMPANY")+ ''' ' selection-type= 'not_this_company'  comp-name= ' ''' +str("Not This Company") + ''' ' type="button" value = 'Not This Company'/>'''
                not_this_comp_btn_resp = "Showing you result for <b>" + redis_data["company_name"] + "</b>: " + not_this_company_button + "<br>"
                response["not_this_comp_btn_resp"] = not_this_comp_btn_resp
                if response["response_text"] and not response["response_text"].startswith("DONT_SEND_RESPONSE"):
                    response["response_text"] = not_this_comp_btn_resp + response["response_text"]

            redis_data["query_details"] = response
            try:
                company_domain = redis_data["company_dict"][0]["company_url"] if "company_dict" in redis_data and redis_data["company_dict"] and redis_data["company_dict"][0] and redis_data["company_dict"][0]["company_url"] else ""
                company_domain = re.search(r'www.(.+)',company_domain).groups()[0] if re.search(r'www.(.+)',company_domain) else ""
                redis_data["logo_path"] =  self.logo_crawler.image_link(company_domain) if company_domain else ""
            except Exception:
                redis_data["logo_path"] = ""

            print redis_data["logo_path"]

            print "Response ==>", response["response_text"]

            redis_data = self.getRecentRedisData(session_id, redis_data)

            self.redis_obj.setex(session_id, self.ttl, json.dumps(redis_data))
            # self.writeChatLog(json_data["query"], response["response_text"], redis_data, json_data["timestamp"], "localhost")
        except Exception as e:
            print "Exception type in worker is ", e
            print traceback.format_exc()
        return json.dumps(response)

    def getRecentRedisData(self, session_id, redis_data):
        updated_redis = self.getRedisData(session_id)
        updated_company_name = updated_redis["company_name"]
        updated_person_name = updated_redis["person_name"]
        if updated_company_name.strip():
            redis_data["company_name"] = updated_company_name
        if updated_person_name.strip():
            redis_data["person_name"] = updated_person_name
        modified_fetched_data = updated_redis["fetched_data"]
        for key,data in modified_fetched_data.items():
            if data:
                redis_data["fetched_data"][key] = data
        return redis_data

    def callLightAPI(self, user_query, redis_data,query_id, user_id):
        print "----"*10
        session_id = redis_data["session_id"]
        person_name = redis_data["person_name"]
        company_name = redis_data["company_name"]
        data_for_decider = {"query": user_query,
                          "query_id": query_id,
                          "timestamp" : str(int(time.time())),
                          "sessionId":session_id,
                          "person_name":person_name,
                          "company_name": company_name,
                          "user_id": user_id,
                          "company_suggestions": redis_data["company_suggestion_asked"],
                          "channel": "light"}
        if not self.allStopwordQuery(user_query):
            print "Background call to LightAPI"
            if person_name:
                user_query = self.substitutePersonContex(user_query, person_name)
            if company_name:
                user_query = self.substituteCompanyContext(user_query, company_name)
            data_for_decider["query"] = user_query
            self.gm_client.submit_job(str(self.worker_name_config["call_light_api"]), json.dumps(data_for_decider), background = True)
        else:
            print "All Stopwords query, calling RandomBot"
            data_for_decider["response_text"] = self.callRandomBot(user_query)
            data_for_decider["channel"] = "SFB"
            self.gm_client.submit_job(str(self.worker_name_config["decider"]), json.dumps(data_for_decider), background = True)
        redis_data["query_details"] = data_for_decider
        redis_data["query_details"]["channel"] = "SFB"
        print "----"*10
        return redis_data

    def allStopwordQuery(self,query):
        flag = True
        stop_on = set(stopwords.words('english'))
        if filter(lambda word: word not in stop_on,word_tokenize(query.lower())):flag = False
        return flag

    def coreExtraction(self, json_data, redis_data, response, user_query,query_id, user_id):
        
        redis_data = self.callLightAPI(user_query, redis_data,query_id, user_id)
        person_name = redis_data["person_name"]
        company_name = redis_data["company_name"]
        redis_data["resolved_company_names"] = []
        person_name_list, company_name_list, redis_data = self.orgPersonIdentifier(json_data['query'], redis_data)
        # if self.checkPersonTypeQuery(user_query, person_name):
        #     pass
        # else:
        #     if person_name_list and person_name_list[0] and person_name_list[0] != person_name:
        #         redis_data["person_name"] = ""
        print "Name extraction completed"
        if redis_data["fetched_data"]["key_people_dict"]:
            match_name_list = self.getMatchedNames(redis_data, user_query)
            if match_name_list:
                person_name_list = match_name_list
                #added this to give priority to key_peoples because company extraction is failing sometimes
                company_name = redis_data['company_name']
            # else:
            #     this is for matching first name
            #     key_people_first_names = { name.split()[0]: name for name in key_people_name }
            #     matching_name = re.findall(r'\b('+'|'.join(key_people_first_names.keys())+r')\b', user_query.lower())
            #     if matching_name:
            #         person_name_list = [key_people_first_names[matching_name[0]]]
            #         company_name = redis_data['company_name']
        #need to remove bypass_flag after improving person, company extraction
        print "Company List ==> ", company_name_list
        if company_name_list:
            # if redis_data['people_error_flag']:
            #     response["response_text"] = "Sorry, expected a person name but found company name. Please rephrase the search query."
            #     redis_data['people_error_flag'] = False
            if len(company_name_list)>1:
                redis_data["fetched_multiple_companies"] = True
                buttons = ""
                for btn_id, btn_name in enumerate(company_name_list):
                    show_btn_name = btn_name.title()
                    buttons += '''<br><input class= 'company_list'  id= ' ''' +str(btn_id)+ ''' ' comp-data= ' '''+str(btn_name)+ ''' ' selection-type= 'classifier'  comp-name= ' ''' +str(show_btn_name) + ''' ' type="button" value = ' ''' +show_btn_name+ ''' ' /><br>'''
                response["response_text"] = "I've found more than one entity related to your query. Do select the one you wish to know more about." + buttons
            else:
                if not company_name:
                    company_name = company_name_list[0]
                elif list(set(company_name.split()) - set(company_name_list)):
                    company_name = company_name_list[0]

                if redis_data["company_dict"] and company_name:
                    if not any(map(lambda x: x in redis_data["company_name"].split(), company_name.split())):
                        company_names = [company_name]
                        redis_data, response = self.getCompaniesList(redis_data, json_data, response, company_names, user_query)
                else:
                    company_names = [company_name]
                    redis_data, response = self.getCompaniesList(redis_data, json_data, response, company_names, user_query)

                if redis_data["company_name"] and company_name != redis_data["company_name"]:
                    redis_data = self.resetPersonContext(redis_data)
                    person_name = redis_data["person_name"]
        results = []

        if person_name_list:
            results = self.person_finder_obj.getCompany( person_name_list[0] )
        # else:
            # results = self.person_finder_obj.main(user_query)
        print "results: ", results
        
        if results:
            redis_data, response = self.nameCompanySetter(redis_data, results, response, json_data, user_query)

        if company_name and self.checkCompanyContactQuery(company_name, user_query) and not self.checkPersonTypeQuery(user_query, redis_data['person_name']):
            response = self.getContacts(company_name, response)
            redis_data["company_suggestion_asked"] = False
            redis_data["show_not_this_company"] = False
            redis_data["searched_company"] = {}
            if company_name != redis_data["company_name"]:
                redis_data["company_dict"] = {}
                # redis_data["company_name"] = company_name
                redis_data["company_name"] = ""
        data_for_sharepoint = deepcopy(json_data)
        data_for_sharepoint["query_id"] = data_for_sharepoint["qid"]
        data_for_sharepoint["query"] = user_query
        if redis_data["company_dict"]:
            data_for_sharepoint["company"] = redis_data["company_dict"][0].get("stripped_name","")
        else:
            data_for_sharepoint["company"] = user_query
            
        self.gm_client.submit_job("lsi_wmd_worker_sharepoint", json.dumps(data_for_sharepoint), background = True)

        ##############################spell corrector###########################################
        print "-"*100, "\nBefore : ",user_query
        user_query = self.spell_correct.master(user_query, redis_data["company_name"], redis_data["person_name"])
        print "After : ",user_query, "\n","-"*100
        #########################################################################
        return redis_data, response, user_query

    def nameCompanySetter(self, redis_data, results, response, json_data, user_query):
        person_name = redis_data["person_name"]
        company_name = redis_data["company_name"]
        if "name" in results[0] and results[0]["name"]:
            person_name = results[0]["name"]
            redis_data["fetched_data"]["person_profile"] = {}
            # redis_data["classification"] = False
            if redis_data["fetched_data"]['key_people_dict']:
                match_name_list = self.getMatchedNames(redis_data, person_name)
                if match_name_list:
                    company_name = redis_data["company_name"]
                else:
                    # redis_data['new_person'] = True
                    ### redis_data['new_person'] = True --> is only for good reply
                    redis_data = self.resetCompanyContext(redis_data)
                    company_name = ""
            elif person_name != redis_data["person_name"]:
                redis_data = self.resetCompanyContext(redis_data)
                company_name = ""

        if "company" in results[0] and results[0]["company"] and not redis_data["fetched_data"]['key_people_dict'] and not company_name:
            special_person = True
            # redis_data["classification"] = False
            company_list = [ each["company"].strip().lower() for each in results if "company" in each and each["company"] ]
            return_companies = ""
            if company_list:
                redis_data, response = self.getCompaniesList(redis_data, json_data, response, company_list, user_query)
                company_name = redis_data["company_name"]
            else:
                redis_data["company_suggestion_asked"] = False
        if "linkedin_id" in results[0] and results[0]["linkedin_id"]:
            pass
        redis_data["person_name"] = person_name
        redis_data["company_name"] = company_name
        return redis_data, response


    def orgPersonIdentifier(self, query, redis_data):
        redis_data["classifier_label"] = ""
        user_query = re.sub(' +',' ', re.sub('[^A-Za-z0-9 -&]', '', query.lower()))
        # person_name_list, company_name_list = self.org_obj.findOrgPrsn(user_query)
        to_check_query = " ".join([ self.lemmatizer.lemmatize(word) for word in user_query.split() ])
        matched_keyword = ""
        # if self.checkPersonTypeQuery( user_query, redis_data["person_name"]):
        #     redis_data["classifier_label"] = "people"
        to_check_desgn = [ each.strip().lower() for key in self.designation_keys.keys() for each in self.designation_keys[key] if key.strip().lower() != "president"]
        if re.findall(r'\b(' + '|'.join(to_check_desgn) + r')\b', to_check_query):
            redis_data["classifier_label"] = "people"
        if not redis_data["classifier_label"]:
            for topic, keywords in self.pre_classifier_keys.items():
                if keywords:
                    matched_keyword = re.search(r'(\b'+'|'.join(keywords)+r'\b)', to_check_query)
                    if matched_keyword:
                        matched_keyword = matched_keyword.groups()[0]
                        redis_data["classifier_label"] = topic
                        break
        if redis_data["classifier_label"] != "people":
            person_name_list, company_name_list = self.org_obj.findOrgPrsn(user_query)
        elif redis_data["classifier_label"] == "people":
            if matched_keyword:
                user_query = user_query.replace(matched_keyword,"keyword")
            person_name_list, company_name_list = self.org_obj.findOrgPrsn(user_query)
            # if not person_name_list and company_name_list:
            #     redis_data['people_error_flag'] = True
        # person_name_list, company_name_list = self.nameValidator(user_query, company_name_list, person_name_list)
        classifier_user_query = user_query
        if person_name_list and person_name_list[0]:
            classifier_user_query = classifier_user_query.replace(person_name_list[0], 'person')
        if company_name_list and company_name_list[0]:
            classifier_user_query = classifier_user_query.replace(company_name_list[0], 'company')
        redis_data['classifier_user_query'] = classifier_user_query
        return person_name_list, company_name_list, redis_data

    def checkReport(self, query):
        query = re.sub(r'[^a-z0-9 ]', ' ', query.lower())
        query = re.sub(r'\s+', ' ', query)
        query = query.strip()
        report_flag = False

        regex_pattern = [ ".* (report|ppt|presentation) (?:on|of|for|about) .*", ".* (detailed report|report)$",
                         ".* (ppt presentation on|ppt on|presentation on|detailed report|complete information|complete report|complete info|detailed information|detailed info|detailed document|documentation|downloadable) .*",
                         ".*(?:give me|gimme).*(report).*",
                         "report"]
        if re.search(r'' + '|'.join(regex_pattern), query):
            report_flag = True
        return report_flag
    
    def checkSharepoint(self, query):
        
        query = re.sub(r'\s+', ' ', query)
        query = query.strip()
        report_flag = False

        regex_pattern = [ "@sharepoint", "#sharepoint"]
        if re.search(r'' + '|'.join(regex_pattern), query):
            report_flag = True
            
        query = re.sub(r'(@\bsharepoint\b|#\bsharepoint\b)', "", query, flags = re.IGNORECASE)
        return report_flag, query
    

    def handleClassifiedQuery(self, user_query, json_data, redis_data):
        response_text = ""
        classifier_label = redis_data["classifier_label"]
        if not classifier_label and not self.checkWho(user_query):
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
                        "channel":"SFB", "classifier":classifier_label, "timestamp" : json_data["timestamp"],
                        "query" : user_query,
                        "ppt_flag": True

                    }
        if self.checkWho(user_query):
            response_text, redis_data = self.handlePersonTypeQuery(data_to_send, redis_data, user_query, json_data["uId"])
        elif self.worker_name_config[classifier_label] not in ["tata_people"]:
            # if self.worker_name_config[classifier_label] in ["tata_geographic", "tata_recent_development"]:
            #     node_name = ""
            #     summary_link = ""
            #     summary_response = {}
            #     kable_source = "https://technology.globaldata.com/ict-client-prospector/#/prospectorDetails?q=" + str(comp_data[0]["company_name"]) + "&n=" + str(comp_data[0]["pid"])
            #     if comp_data and "kable" in comp_data[0]["site_link"]:
            #         node_name = comp_data[0]["site_link"]["kable"]
            #     if node_name:
            #         summary_link = "https://technology.globaldata.com/ict-client-prospector/Summary?Id="+ str(node_name)
            #         summary_response = self.req_obj_kable.get(summary_link, proxies = self.proxy_dict).json()
            #
            #     data_to_send = { "kable_source": kable_source ,"summary_response" : summary_response, "summary_link" : summary_link, "socket_id" : json_data["uId"],
            #                   "company_dict" : comp_data,  "channel": "SFB", "req_obj_dict" : data_to_send,"timestamp" : json_data["timestamp"]}

            response_text, redis_data = self.callWorker(classifier_label, data_to_send, user_query, redis_data)

        elif self.worker_name_config[classifier_label] in ["tata_people"]:
            response_text, redis_data = self.handlePersonTypeQuery(data_to_send, redis_data, user_query, json_data["uId"])


        # if not response_text and not self.checkWho(user_query):
            # response_text = "Sorry I couldnt find the information you wanted " + "( "+classifier_label+" )"
            # response_text = self.no_response

        return response_text, redis_data

    def callWorker(self, classifier_label, data_to_send, user_query, redis_data):
        response_text = ""
        comp_data = redis_data["company_dict"]
        company_id = ""
        if comp_data: company_id = comp_data[0]["id"]
    
        platform_cache = self.cache_obj.getTabData(classifier_label, company_id)

        # if classifier_label in redis_data["fetched_data"] and redis_data["fetched_data"][classifier_label] and classifier_label in self.callFeatureFunc:
        if platform_cache:
            print "^-"*50, "data from platform cache"
            # data = redis_data["fetched_data"][classifier_label]
            # replica_data = redis_data["fetched_data"][classifier_label+"_replica"]
            data = platform_cache.get("company_data", {})
            if classifier_label == "finance" :
                replica_data = platform_cache["replica"].get("company_data",{})
            else:
                replica_data = platform_cache.get("replica", {})

            redis_data["query_details"]["company_id"] = company_id
            redis_data["query_details"]["data_json"] = data
            redis_data["query_details"]["replica_data"] = replica_data

            response_text, redis_data["query_details"]["attributes"], catched_keywords = self.callFeatureFunc[classifier_label](data, user_query, comp_data)
            redis_data["proactive_questions"] = self.proactive_obj.proactiveFeatures(classifier_label, company_id, comp_data, catched_keywords)
            redis_data["query_details"]["proactive_questions"] = redis_data["proactive_questions"]
        else:
            try:
                print "calling " + classifier_label +" worker..."
                worker_name = str(self.worker_name_config[classifier_label])
                if classifier_label in ["geographic", "recent_development", "overview", "swot"]:
                    worker_name = "tata_source_caller"
                    
                # if classifier_label not in ["strategy"]:
                self.gm_client.submit_job(worker_name, json.dumps(data_to_send), background = True)
                    
                # if classifier_label in ["swot" , "strategy"]:
                #     data_to_send_str = deepcopy(data_to_send)
                #     data_to_send_str["classifier"] = "strategy"
                #     # if classifier_label == "strategy":
                #     #     data_to_send_str["dependency_flag"] = False
                #     # else:
                #     #     data_to_send_str["dependency_flag"] = True
                #     # self.gm_client.submit_job("tata_strategy", json.dumps(data_to_send_str), background = True)
                
                response_text = self.no_response
                self.callRemainingWorkers(company_id, data_to_send, classifier_label)
            except Exception, e:
                print traceback.format_exc()
        # print classifier_label, response_text
        return response_text, redis_data

    def callAllWorkers(self, data_to_send):
        try:
            print "in multi job submit"
            useless_list = []
            list_of_jobs = []
            # print self.worker_name_config
            # for keys in set(self.worker_name_config.keys()) - set(["overview","swot","person"]):
            for keys in ["overview", "swot", "geographic", "recent_development", "finance", "ict", "strategy", "people", "client_relation", "vendor"]:

                data_to_send["classifier"] = keys
                worker_name = str(self.worker_name_config[keys])
                print keys
                if keys in ["geographic", "recent_development", "overview", "swot"]:
                    worker_name = "tata_source_caller"
                print "calling", worker_name
                # list_of_jobs.append(dict(task=worker_name, data=json.dumps(data_to_send)))

                self.gm_client.submit_job(worker_name, json.dumps(data_to_send), background= True)
            # print list_of_jobs
            # submitted_requests = self.gm_client.submit_multiple_jobs(list_of_jobs, wait_until_complete=False)
            # print submitted_requests
            # completed_requests = self.gm_client.wait_until_jobs_completed(submitted_requests, poll_timeout=15.0)
            # for completed_job_request in completed_requests:
            #     useless_list.append(completed_job_request.result)
            # print "multijob submit complete"
            # useless_list.append(self.gm_client.submit_job(str(self.worker_name_config["client_relation"]), json.dumps(data_to_send)).result)
        except Exception, e:
            print "Exception Occurred in gearman calls for calender", e
            data_present_flag = False
        # if not filter(None, useless_list):
        #     print "len(useless_list) and filtered useless_list", len(useless_list), len(list(filter(None, useless_list)))
        #     data_present_flag = False
        # else:
        #     data_present_flag = True
        # return data_present_flag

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
        all_worker_list = ["overview", "swot", "geographic", "recent_development", "finance", "ict", "strategy", "people", "client_relation", "vendor"]
        remaining_workers = list(set(all_worker_list) - set(existing_comp_data))
        for keys in remaining_workers:
            data_for_cache["classifier"] = keys
            worker_name = str(self.worker_name_config[keys])
            if keys in ["geographic", "recent_development", "overview", "swot"]:
                worker_name = "tata_source_caller"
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

    def handleReport(self, json_data, redis_data):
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
            "req_obj_kable" : pickle.dumps(self.req_obj_kable), "req_obj_iv" : pickle.dumps(self.req_obj_iv),
            "req_obj_discover" : pickle.dumps(self.req_obj_discover), "socket_id" : json_data["uId"],
            "channel": "SFB", "classifier": "", "timestamp" : json_data["timestamp"], "query" : ""
            }
        if not self.personReport( query, person_name, company_name):
            comp_name_gen = self.pptNameCreator(comp_data[0]["company_name"])
            # flag, pptname = self.pptExistenceVerifier(company_id)

            data_to_send = {
                            "company_data" : comp_data,
                            "req_obj_kable" : pickle.dumps(self.req_obj_kable), "req_obj_iv" : pickle.dumps(self.req_obj_iv),
                            "req_obj_discover" : pickle.dumps(self.req_obj_discover),
                            "req_obj_agent3" : pickle.dumps(self.req_obj_agent3),
                            "socket_id" : json_data["uId"],
                            "channel": "SFB", "classifier": "", "timestamp" : json_data["timestamp"], "query" : ""
            }

            # if flag:
            #     mod_company_id = company_id.replace("/","@FORWARD@")
            #     ppt_path = "http://" + str(self.config["serverip"]) + ":" + str("7054") +"/docs/All/" + mod_company_id + "/"+ pptname + ".pptx"
            #     response_text = "Please get the Report of <b>"+ company_name +"</b> here: " + ppt_path
            # else:
            print "Calling all workers to generate PPT"
            self.callAllWorkers(data_to_send)
            response_text = "We are generating your report, are there any queries on details pertaining to finance, key people, overview or the strategy of the company"
        else:
            ppt_flag, person_ppt_name = self.personPptExistenceVerifier(person_name, company_id)
            print "Person PPT found: ", ppt_flag, person_ppt_name
            if ppt_flag:
                response_text = "Please get the Report here : http://"+str(self.config["serverip"])+":"+str("7054")+"/docs/"+"".join(str(person_ppt_name).partition("profile_ppts")[1:]).replace(" ","%20")
            else:
                data_to_send["query"] = query
                data_to_send["ppt_flag"] = True
                data_to_send["person_ppt_call"] = True
                data_to_send["classifier"] = "overview"
                print "Calling overview worker for person ppt"
                self.gm_client.submit_job("tata_source_caller", json.dumps(data_to_send), background = True)
                response_text = "Data extraction has been started for <b>" + str(person_name) + "</b>"
        return response_text


    def askCompany(self):
        ask_query = random.choice(["Can you please provide company name?", "Please help me with a company name!","Please provide a company name!"])
        return ask_query

    def askClasifierLabel(self, label_options):
        buttons = ""
        for btn_id, btn_name in enumerate(label_options):
            show_btn_name = btn_name.replace("_", " ")
            show_btn_name = show_btn_name.title()
            buttons += '''<input class= 'company_list'  id= ' ''' +str(btn_id)+ ''' ' comp-data= ' '''+str(btn_name)+ ''' ' selection-type= 'classifier'  comp-name= ' ''' +str(show_btn_name) + ''' ' type="button" value = ' ''' +show_btn_name+ ''' ' /> '''

            # buttons += '''<br><input class= 'company_list'  id= ' ''' +str(btn_id)+ ''' ' comp-data= ' '''+str(btn_name)+ ''' ' comp-name= ' ''' +str(show_btn_name) + ''' ' type="button" value = ' ''' +show_btn_name+ ''' ' /><br>'''
        response_text = "Can you please specify the section you are looking for?<br>" + buttons
        return response_text


    # def orgThreadFunction(self, json_data, thread_result):
    #     # thread_result = { "org_data" : {}, "person_data" : {}}
    #     # org_thread = threading.Thread(target=self.orgThreadFunction, args=(json_data, thread_result, ))
    #     # person_thread = threading.Thread(target=self.personThreadFunction, args=(json_data, thread_result, ))
    #     # org_thread.daemon, person_thread.daemon = True , True
    #     # org_thread.start(); person_thread.start()
    #     # org_thread.join(); person_thread.join()
    #     thread_result["org_data"]["company_name"] = ""
    #     pass
    #
    # def personThreadFunction(self, json_data, thread_result):
    #     # user_query = self.substitutePersonContex(user_query, person_name)
    #     pass
    # if thread_result["person_data"]:
    #                 if person_name != thread_result["person_data"]["person_name"]:
    #                     person_name = thread_result["person_data"]["person_name"]
    #
    # def extractSpecialPersonData(self):
    #     pass

    def getCompaniesList(self, redis_data, json_data, response, company_names, user_query):
        new_json_data = deepcopy(json_data)
        redis_data = self.resetCompanyContext(redis_data)
        if self.debug : print "\n-=-=-=-=-=-=-=-In Companies List Processing Function-=-=-=-=-=-=-=-", redis_data, "\n"
        all_options = []
        redis_data["resolved_company_names"] = company_names
        for each_company in company_names:
            new_json_data["query"] = each_company
            company_results = self.gm_client.submit_job(str(self.config["chat_worker"]), json.dumps(new_json_data))
            return_text = ""
            if company_results.complete:
                print "tata_chat_worker Job finished!"
                return_response = json.loads(company_results.result)
                self.req_obj_kable = pickle.loads(return_response["req_objects"]["kable"])
                self.req_obj_iv = pickle.loads(return_response["req_objects"]["iv"])
                self.req_obj_discover = pickle.loads(return_response["req_objects"]["discover"])
                company_options = json.loads(self.redis_obj_comp_list.get(new_json_data["uId"]))
                print "Tata Worker: ==>", len(company_options)
                company_options = self.validateCompanyOptions(company_options, each_company)
                all_options.extend(company_options)
            elif company_results.timed_out:
                print "Job timed out!"
            elif company_results.state == JOB_UNKNOWN:
                print "Job connection failed!"
        if all_options and len(all_options)>1:
            redis_data["company_suggestion_asked"] = False
            redis_data["show_not_this_company"] = True
            redis_data["searched_company"] = all_options
            redis_data = self.setDefaultCompany(user_query, company_names, redis_data)
        elif all_options:
            redis_data["company_dict"] = all_options
            redis_data["company_name"] = all_options[0]["company_name"]
            redis_data["company_suggestion_asked"] = False
        else:
            redis_data["company_suggestion_asked"] = False
        return redis_data, response

    def setDefaultCompany(self, user_query, company_names, redis_data):
        all_options = redis_data["searched_company"]
        best_company_match = self.getBestCompanyMatch(all_options, user_query)
        matched_comp_name = self.getCompanySuggestions(company_names)
        matched_comp = []
        if matched_comp_name:
            matched_comp = [ comp for comp in all_options if comp["company_name"] == matched_comp_name]
        if matched_comp and len(matched_comp) == 1:
            redis_data["company_dict"] = matched_comp
            redis_data["company_name"] = matched_comp[0]["company_name"]
        elif best_company_match:
            redis_data["company_dict"] = best_company_match
            redis_data["company_name"] = best_company_match[0]["company_name"]
            self.saveCompanySuggestions(company_names, redis_data["company_name"])
        else:
            redis_data["company_dict"] = all_options[:1]
            redis_data["company_name"] = all_options[0]["company_name"]
            self.saveCompanySuggestions(company_names, redis_data["company_name"])
        return redis_data

    def saveCompanySuggestions(self, company_names, company_suggestion, update = False):
        try:
            mongo_obj = MongoClient()
            if len(company_names)>1:
                company_names = [{"company_name": each} for each in company_names]
                resolved_company_name = ""
                resolved_company_info = self.getBestCompanyMatch(company_names, company_suggestion)
                if resolved_company_info:
                    resolved_company_name = resolved_company_info[0].get("company_name","")
            else:
                resolved_company_name = company_names[0]
            if resolved_company_name:
                db = mongo_obj["tata_company_data"]
                suggestion_collection = db["tata_company_suggestion_collection"]
                data = { "company" : resolved_company_name, "suggestion" : company_suggestion }
                cursor = suggestion_collection.find({"company": resolved_company_name})
                if not cursor.count():
                    suggestion_collection.insert_one(data)
                    print "=====> Suggestion saved in mongo"
                elif update:
                    suggestion_collection.delete_many({"company": resolved_company_name})
                    suggestion_collection.insert_one(data)
                    print "=====> Suggestion saved in mongo"
        except Exception as e:
            print "Error in saveCompanySuggestions:\n", traceback.format_exc()

    def getCompanySuggestions(self, company_names):
        resolved_company_name = company_names[0]
        suggested_company = ""
        try:
            mongo_obj = MongoClient()
            db = mongo_obj["tata_company_data"]
            suggestion_collection = db["tata_company_suggestion_collection"]
            cursor = suggestion_collection.find({"company": resolved_company_name})
            if cursor.count():
                suggested_company = list(cursor)[0]["suggestion"]
        except Exception, e:
            print "Error in getCompanySuggestions:\n", traceback.format_exc()
        return suggested_company

    def createNgrams(self, splitted_data, n):
        z = (itertools.islice(splitted_data, i, None) for i in range(n))
        return zip(*z)

    def matchedCompanyByGrams(self, all_options, user_query, n):
        matched_comp = []
        user_query = re.sub(r'\s+', ' ', re.sub(r'[^A-Za-z ]', ' ',user_query))
        query_split = user_query.lower().strip().split()
        query_ngrams = self.createNgrams(query_split,n)
        for each_company in all_options:
            company = re.sub(r'\s+', ' ', re.sub(r'[^A-Za-z ]', ' ',each_company["company_name"]))
            company_split = company.lower().strip().split()
            company_ngrams = self.createNgrams(company_split,n)
            if set(query_ngrams) & set(company_ngrams):
                matched_comp.append(each_company)
                break
        return matched_comp

    def getBestCompanyMatch(self, all_options, user_query):
        matched_company = []
        matched_company = self.matchedCompanyByGrams(all_options, user_query,3)
        if not matched_company:
            matched_company = self.matchedCompanyByGrams(all_options, user_query,2)
        return matched_company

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

    def createCompanyOptions(self, company_options):
        return_text = ""
        i=0
        btn_id = 0

        for each_dict in company_options:
            try:
                each_dict["company_name"] = each_dict["company_name"].replace("'", "")
                company_info = str(each_dict)
                company_info = company_info.replace("u'", '\"')
                company_info = company_info.replace('u"', '\"')
                company_info = company_info.replace('"', '\"')
                company_info = company_info.replace("'", '\"')
                if each_dict["city"]:
                    show_comp_name = each_dict["company_name"] + ", " + each_dict["city"] + ", " + each_dict["country"]
                else:
                    show_comp_name = each_dict["company_name"] + ", " + each_dict["country"]
                btn_id = str(int(btn_id)+1)
                return_text += '''<br><input class= 'company_list'  id= ' ''' +btn_id+ ''' ' comp-data= ' '''+company_info+ ''' ' selection-type= 'company' comp-name= ' ''' +str(show_comp_name).title() + ''' ' type="button" value = ' ''' +show_comp_name+ ''' ' />'''

                # return_text += '''<br><input class= 'company_list'  id= ' ''' +btn_id+ ''' ' comp-data= ' '''+company_info+ ''' ' comp-name= ' ''' +str(show_comp_name).title() + ''' ' type="button" value = ' ''' +show_comp_name+ ''' ' /><br>'''
                i = i+1
            except:
                continue
        return return_text

    def classifyQuery(self, redis_data, user_query):
        user_query = redis_data['classifier_user_query']
        # query = self.replaceCompanyName(redis_data, user_query)
        print "Query: ", user_query
        if redis_data["person_name"]:
            user_query = user_query.replace(redis_data["person_name"], "person")
        classifier_label_list= self.classifier_obj.test(user_query)
        redis_data["query_context"] = user_query
        return classifier_label_list

    def replaceCompanyName(self, redis_data, user_query):
        query = user_query.strip().lower()
        query = re.sub(' +',' ', re.sub('[^A-Za-z0-9 ]', ' ', query))
        person = str(redis_data["person_name"]).strip().lower()
        company = str(redis_data["company_name"]).strip().lower()
        company = re.sub(' +',' ', re.sub('[^A-Za-z0-9 ]', ' ', company))
        if company:
            query = re.sub(r'\b(' + '|'.join(company.split()) + r')\b', "company", query)
        if person:
            query = re.sub(r'\b(' + '|'.join(person.split()) + r')\b', "person", query)
        return query

    def substituteCompanyContext(self, user_query, company_name):
        company_name_replaced = False
        if user_query.strip():
            query,tagged_token_dict = re.sub(" +", " ", user_query.strip()),{}
            prp_dict = {"possesive" : ["its", "it's"]}
            prp_check = {"possesive" : ["NN", "JJ", "JJS", "JJR", "NNP", "NNS", "NNPS"]}
            for tagged_token_tuple in pos_tag(word_tokenize(query)):tagged_token_dict[tagged_token_tuple[0]] = tagged_token_tuple[1]

            for prp_type, prp_type_val in prp_dict.items():
                for each_prp in prp_type_val:
                    if bool(re.search(r'\b' + each_prp + r'\b', query)):
                        token = "".join(re.split(r'\b'+ each_prp +r'\b', query)[-1].strip()).split(" ")[0]
                        if token:
                            if token in tagged_token_dict and tagged_token_dict[token] in prp_check[prp_type]:
                                user_query = re.sub(r'\b' + each_prp + r'\b', company_name, query)
                                company_name_replaced = True
                                break
                if company_name_replaced:
                    break
        if not company_name_replaced:
            words_in_query = ["this company", "company"]
            if filter(lambda words: bool(re.search(r'\b' + words + r'\b', query)), words_in_query):
                user_query =  "{0}, {1}".format(company_name, user_query)
        return user_query

    def checkPersonTypeQuery(self, user_query, person_name):
        person_found = False
        try:
            pronouns = ["he", "his", "him", "himself", "she", "her", "hers", "herself"]
            query = re.sub(" +", " ", user_query.strip())
            person_name = person_name.strip().lower()
            if person_name:
                cleaned_person_name = re.sub(r'\s+',' ',re.sub('[^a-z0-9 ]',' ',person_name))
                cleaned_name_regex = [re.escape(i) for i in cleaned_person_name.split() if len(i)>1]
                if person_name and re.search(r'\b'+ re.escape(person_name) + r'\b',query.lower()):
                    person_found = True
                elif person_name and re.search(r'\b'+ re.escape(cleaned_person_name) + r'\b',query.lower()):
                    person_found = True
                elif person_name and re.search(r'\b('+ '|'.join(cleaned_name_regex) +r')\b',query.lower()):
                    person_found = True
                elif any(map(lambda x: x in query.split(), pronouns)):
                    person_found = True
        except Exception, e:
            print "Error in checkPersonTypeQuery:\n", traceback.format_exc()
        return person_found

    def substitutePersonContex(self, user_query, person_name):
        if self.debug : print "-=-=-=-=-=-=inside substitutePersonContex-=-=-=-=-=-\n", user_query, person_name
        person_name_replaced = False
        if user_query.strip():
            query = re.sub(" +", " ", user_query.strip())

            prp_dict = {
                "subjective" : ["he", "she", "they"], # verb after this
                "objective" : ["him", "her", "them"], # conjunction  before this
                "possesive" : ["his", "hers", "their", "theirs"], # noun and adjective any form after this
            }

            prp_check = {
                "subjective" : ["NN","VB", "VBZ", "VBP", "VBN", "VBG", "VBD"],
                "objective" : ["IN"], #Preposition or subordinating conjunction
                "possesive" : ["NN", "JJ", "JJS", "JJR", "NNP", "NNS", "NNPS"],
            }

            tagged_token_dict = {}
            for tagged_token_tuple in pos_tag(word_tokenize(query)):
                tagged_token_dict[tagged_token_tuple[0]] = tagged_token_tuple[1]

            for prp_type, prp_type_val in prp_dict.items():
                for each_prp in prp_type_val:
                    if bool(re.search(r'\b' + each_prp + r'\b', query)):
                        if prp_type == "objective":
                            token = "".join(re.split(r'\b'+ each_prp +r'\b', query)[0].strip()).split(" ")[-1]
                        else:
                            token = "".join(re.split(r'\b'+ each_prp +r'\b', query)[-1].strip()).split(" ")[0]

                        if token:
                            if token in tagged_token_dict and tagged_token_dict[token] in prp_check[prp_type]:
                                user_query = re.sub(r'\b' + each_prp + r'\b', str(person_name).title(), query)
                                person_name_replaced = True
                                break
                        elif query.startswith("wh"):
                            user_query = re.sub(r'\b' + each_prp + r'\b', str(person_name).title(), query)
                            person_name_replaced = True
                            break
                if person_name_replaced:
                    break
        if self.debug : print "-=-=-=-=-=-end of substitutePersonContex-=-=-=-=-=-", user_query
        return user_query

    def readRedisJson(self):
        with open("tatabot/db/redis_config_bot.json", "r") as f:
            return json.load(f)

    def getRedisData(self, session_id):
        redis_data = self.readRedisJson()
        redis_keys = self.redis_obj.keys(pattern = session_id)
        if session_id not in redis_keys:
            self.redis_obj.setex(session_id, self.ttl, json.dumps(redis_data))
        else:
            redis_data = json.loads(self.redis_obj.get(session_id))
        return redis_data

    def callAlice(self, query, topic = "unknown"):
        result = "0"
        query = re.sub("\!", "", query)
        user_data = {'query':query, 'topic':topic}
        job_request = self.gm_client.submit_job(str(self.config["alice"]), json.dumps(user_data))
        if job_request and job_request.complete:
            result = job_request.result
        return result

    def callRandomBot(self, query, topic = "unknown"):
        result = "0"
        query = re.sub("\!", "", query)
        user_data = {'query':query, 'topic':topic}
        job_request = self.gm_client.submit_job(str(self.config["random_bot"]), json.dumps(user_data))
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
        mongo_obj = MongoClient()
        db = mongo_obj[str(self.config["ppt_names_mongodb"])]["ppt_company_list"]
        mongo_doc = db.find_one({"company_id":company_id})
        mongo_obj.close()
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

    def personPptExistenceVerifier(self, name, company_id):
        flag = False
        ppt_link = ""
        try:
            mongo_obj = MongoClient()
            coll_obj = mongo_obj["tata_company_data"]["person_ppt"]
            name = re.sub("[^A-Za-z0-9]","_",name.strip().lower())
            return_value = coll_obj.find_one(dict(name = name, company_id = company_id))
            mongo_obj.close()
            if return_value:
                flag = True
                ppt_link = return_value["link"]
        except Exception as e:
            print "Error in personPptExistenceVerifier:\n", traceback.format_exc()
        return flag, ppt_link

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

    def handlePersonTypeQuery(self, data_to_send, redis_data, user_query, session_id):
        response_text = self.no_response
        company_id = ""
        if "company_dict" in redis_data and redis_data["company_dict"]:
            company_id = redis_data["company_dict"][0]["id"]

        platform_cache = self.cache_obj.getTabData("people", company_id)

        if platform_cache and "company_data" in platform_cache and platform_cache["company_data"]:
        # if redis_data["fetched_data"]["key_people_dict"]:

            try:
                ppl_dict = platform_cache["company_data"]["people_data"]["company_data"]
            except Exception as e:
                ppl_dict = {}


            redis_data["query_details"]["company_id"] = company_id
            redis_data["query_details"]["data_json"] = ppl_dict
            redis_data["query_details"]["replica_data"] = platform_cache["replica"]

            response_text, redis_data, catched_keywords = personQueries(ppl_dict, redis_data, user_query, session_id)

            redis_data["proactive_questions"] = self.proactive_obj.proactiveFeatures("people", company_id, redis_data["company_dict"], catched_keywords, session_id, redis_data)
            redis_data["query_details"]["proactive_questions"] = redis_data["proactive_questions"]
        else:
            print "------------------Submitting job to getKeyPeople--------"
            self.gm_client.submit_job("tata_people", json.dumps(data_to_send), background = True)
            self.callRemainingWorkers(company_id, data_to_send, "people")
        return response_text, redis_data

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

    def resetPersonContext(self, redis_data):
        redis_data["person_name"] = ""
        redis_data["fetched_data"]["person_profile"] = {}
        return redis_data

    def resetCompanyContext(self, redis_data):
        redis_data["company_name"] = ""
        redis_data["company_dict"] = []
        redis_data["fetched_data"] = {
            "person_profile":{},
            "key_people_dict" : {},
            "overview": {},
            "geographic": {},
            "recent_development":{},
            "swot": {},
            "strategy":{},
            "finance":{},
            "ict":{}
        }
        return redis_data

    def nameValidator(self, query, company_list, person_list):
        print "name Validator"
        right_temp_list = []
        left_temp_list = []
        if company_list:
            tagged_list = pos_tag(word_tokenize(query))
            words = [each[0] for each in tagged_list]
            check_name = company_list[0].strip().split()[0]
            if check_name in words and company_list[0].strip() in query and len(query.split())>1:
                i = words.index(check_name)
                for val in tagged_list[i-1::-1]:
                    if val[1] in [ "NN", "NNS", "NNP", "JJ"]:
                        left_temp_list.append(val[0])
                    else:
                        break
                for val in tagged_list[i+1:]:
                    if val[1] in [ "NN", "NNS", "NNP" , "JJ"]:
                        right_temp_list.append(val[0])
                    else:
                        break
                left_temp_list = left_temp_list[::-1]
                temp_name = ' '.join(left_temp_list + [check_name] + right_temp_list)
                if temp_name != company_list[0].strip():
                    person_list = [temp_name]
                    company_list = []
        return person_list, company_list

    def update_company_dashboard(self, company_dict, qid):
        try:
            data_for_dashboard = {
                "company": company_dict[0]["company_name"],
                "country": company_dict[0]["country"],
                "city": company_dict[0]["city"],
                "qid": qid,
                "flag": False
            }
            socketIO.emit("update_query_bot", data_for_dashboard)
        except Exception, e:
            print "Exception in update_company_dashboard:\n", traceback.format_exc()


    def getCleanedKeyPeopleList(self, key_people_dict):
        key_people_list = list(itertools.chain.from_iterable(key_people_dict.values()))
        key_people_names = [ re.sub(r'\s+',' ',re.sub('[^a-z0-9 ]',' ',val['fullName'].strip().lower())) for val in key_people_list if val['fullName']]
        key_people_short_names = [" ".join([i for i in name.split() if len(i)>1]) for name in key_people_names]
        key_peoples = list(set(key_people_names + key_people_short_names))
        return key_peoples

    def getMatchedNames(self, redis_data, user_query):
        key_people_dict = redis_data["fetched_data"]["key_people_dict"]
        final_matched_names = []
        cleaned_user_query = re.sub(r'\s+',' ',re.sub('[^a-z0-9 ]',' ',user_query.strip().lower()))

        key_people_list = list(itertools.chain.from_iterable(key_people_dict.values()))
        processed_key_people = {}
        for each_person in key_people_list:
            person_name = each_person['fullName'].strip().lower()
            cleaned_name = re.sub(r'\s+',' ',re.sub('[^a-z0-9 ]',' ',person_name))
            short_name = " ".join([i for i in cleaned_name.split() if len(i)>1])
            processed_key_people[person_name] = list(set([person_name,cleaned_name,short_name]))

        for name, variations in processed_key_people.items():
            match = re.findall(r'\b('+'|'.join(variations)+r')\b', cleaned_user_query)
            if match:
                final_matched_names.append(name)
                break

        if not final_matched_names:
            matched_by_grams = {}
            query_grams = cleaned_user_query.split()
            query_grams = [i for i in query_grams if len(i)>1]
            for word in query_grams:
                matched_by_grams[word] = []
                for name, variations in processed_key_people.items():
                    match = re.findall(r'\b('+word+r')\b', ' '.join(variations))
                    if match:
                        matched_by_grams[word].append(name)

            if matched_by_grams:
                # print json.dumps(matched_by_grams, indent=4)
                matched_sets = [set(i) for i in matched_by_grams.values() if i ]
                if matched_sets:
                    final_matched_names = list(set.intersection(*matched_sets))
                    person_name = redis_data["person_name"]
                    if person_name and person_name in final_matched_names:
                        final_matched_names = [person_name]

        # print json.dumps(processed_key_people, indent=4)

        # key_people_names = [ re.sub(r'\s+',' ',re.sub('[^a-z0-9 ]',' ',val['fullName'].strip().lower())) for val in key_people_list if val['fullName']]
        # key_people_short_names = [" ".join([i for i in name.split() if len(i)>1]) for name in key_people_names]
        # key_peoples = list(set(key_people_names + key_people_short_names))
        return final_matched_names

    def checkCompanyContactQuery(self, company_name, query):
        
        flag = False
        company_name = re.sub(r'\s+', ' ', re.sub(r'[^a-z0-9 ]',' ',company_name.strip().lower()))
        query = re.sub(r'\s+', ' ', re.sub(r'[^a-z0-9 ]',' ',query.strip().lower()))
        if company_name:
            query = re.sub(r'\b'+re.escape(company_name) + '\b',' ',query)
        # keywords = {
        #     "contact": ["contact", "contacts"],
        #     "email": ["email", "mail"],
        #     "mobile": ["mobile number", "mobile numbers", "mobile no", "mobile nos", "mobile num", "mobile nums", "mob number", "mob numbers", "mob no", "mob nos", "mob nums", "mob num", "cell number", "cell numbers", "cell no", "cell nos", "cell nums", "cell num"],
        #     "phone": ["phone number", "phone numbers", "phone no", "phone nos", "phone num", "phone nums", "telephone number", "telephone numbers", "telephone no", "telephone nos", "telephone nums", "telephone num", "landline number", "landline numbers", "landline no", "landline nos", "landline nums", "landline num"]
        #     
        # }
        # phrases = list(itertools.chain.from_iterable(keywords.values()))
        # phrase_pat = [
        #     "(?:provide|give|show|fetch|get|tell) ?(?:me|) ?(?:list|details?|) ?(?:of|) ?(?:contacts?|phone|telephone|mobile|mob|cell|e?mails?) ?(?:numbers?|no|num|add|addresse?s?|) ?(?:of|for|) ?(?:persons?|people|executives?)",
        #     "(?:list|details?) ?(?:of|) ?(?:persons?|people|executives?) ?(?:to) ?(?:contacts?|phone|telephone|mobile|mob|cell|e?mails?) ?(?:numbers?|no|num|add|addresse?s?|) ?(?:of|for|)",
        #     "(?:persons?|people|executives?) to (?:contact|approach)",
        #     "(?:provide|give|show|fetch|get|tell) ?(?:me|) ?(?:contacts?|phone|telephone|mobile|mob|cell|e?mails?) ?(?:numbers?|no|num|add|addresse?s?|)",
        #     "(?:contacts?|phone|telephone|mobile|mob|cell|e?mails?) ?(?:numbers?|nos|num|add|addresse?s?|) ?(?:details?|list|info|information)"
        # ]
        
        
        phrase_pat=  [
            "(?:provide|give|show|fetch|get|tell) ?(?:me|) ?(?:list|details?|) ?(?:of|for|) ?(?:contacts?|arrange|phone|telephone|mobile|mob|cell|e?mails?) ?(?:numbers?|no|num|nos|no.|add|addresse?s?|) ?(?:of|for|) ?(?:persons?|people|executives?)",
            "(?:list|details?) ?(?:of|for|) ?(?:persons?|people|executives?) ?(?:to) ?(?:contacts?|arrange|phone|telephone|mobile|mob|cell|e?mails?) ?(?:numbers?|no|num|nos|no.|add|addresse?s?|) ?(?:of|for|)",
            "(?:persons?|arrange|people|executives?|administrator|boss|chief|manager|heade|somebody) to (?:contact|approach)",
            "(?:provide|give|show|fetch|get|tell) ?(?:me|) ?(?:contacts?|arrange|phone|telephone|mobile|mob|cell|e?mails?) ?(?:numbers?|no|num|nos|no.|add|addresse?s?|)",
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
            mongo_obj = MongoClient()
            people_db = mongo_obj["tata_comm"]
            people_collection = people_db["tata_people_profile"]
            check_keys = ["email", "mobile","phone","fax","address"]
            valid_profiles = []
            res_profiles = people_collection.find({"company":{'$regex':r"^"+company_name+r"$", "$options":'i'}})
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
                    # if len(valid_profiles)>20:
                    #     break
            print "Contact List =====>", len(valid_profiles)
            if valid_profiles:
                attributes["attributes_data"]["inner_keys"].append("contacts")
                data_json = {
                    "contacts": valid_profiles
                }
                header = "These are some contacts of <b>"+str(company_name).title()+"</b>: "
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
                    excel_resp = '<br><a href="' + excel_path + '"><img src="images/bot/excel.png" alt="Download Contacts" /></a><br><b><a href="' + excel_path + '">' + excel_link + '</a></b>'
                response_text = header + "<br>" + contacts_resp + excel_resp
            del mongo_obj
        except Exception, e:
            print "Error in getContacts:\n", traceback.format_exc()
        response["response_text"] = response_text
        response["attributes"] = attributes
        response["data_json"] = data_json
        return response

    # def companyNameMatcher(self, searched_name, fetched_name):
    #     matched_flag = False
    #     searched_comp = self.cleaner_obj.synonymsMatch(searched_name, True)
    #     fetched_comp = self.cleaner_obj.synonymsMatch(fetched_name, True)
    #     if partial_ratio(searched_comp, fetched_comp) > 70:
    #         matched_flag = True
    #     return matched_flag

if __name__ == '__main__':
    obj = TataChatClass()
    print "waiting for call"
    obj.gm_worker.work()
