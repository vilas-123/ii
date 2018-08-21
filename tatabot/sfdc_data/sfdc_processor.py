# -*- coding: utf-8 -*-
import json
import MySQLdb
import re
import Levenshtein
import traceback
from itertools import chain
from nltk import ngrams
from copy import deepcopy
from gearman import GearmanClient, GearmanWorker
from fuzzywuzzy.fuzz import ratio as similarity_ratio
from tatabot.sfdc_data.db.redis_handler import Sfdc
from tatabot.sfdc_data.sfdc_proactive import SFDCWorker
from tatabot.sfdc_data.feature_extractor import FeatureExtractor
from nltk.corpus import stopwords
from pymongo import MongoClient
from heatmap.sfdc_authentication import checkAccess


class Sfdc_Processor(object):
    """docstring for Sfdc_Processor."""
    def __init__(self):
        with open("./web/config.json", "r") as config_file:
            self.config = json.load(config_file)
        with open("tatabot/sfdc_data/db/diary_structure.json") as diary_json:
            self.diary = json.load(diary_json)

        if self.config["mongo_security_flag"]:
            self.mongo_client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        else:
            self.mongo_client = MongoClient()
        self.get_features = FeatureExtractor()
        self.nltk_stopwords = stopwords.words('english')
        self.modified_stopwords = [stopword for stopword in self.nltk_stopwords if len(stopword)>1]
        self.redis_ref = Sfdc()
        self.sfdc_database = self.mongo_client["tata_sfdc_data"]
        self.deals_collection = self.sfdc_database["Deals"]
        self.mongo_db = self.mongo_client["tata_comm"]
        self.people_collection = self.mongo_db["tata_people_profile"]
        self.proactive_obj = SFDCWorker()
        self.gm_client = GearmanClient([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker = GearmanWorker([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker.register_task("tata_sfdc_bot_worker", self.processQuery)
        self.sqldb = MySQLdb.connect("localhost", "root", str(self.config["mysql_password"]), "tataDb", charset='utf8', use_unicode=True)
        self.sqldb.ping(True)
        self.sql_cursor = self.sqldb.cursor()

    def grams(self, query):
        q_grams = {}
        words_num = len(query.split())
        g_limit = words_num + 1
        q_grams = dict(map(lambda grams: (grams, map(lambda ngram: " ".join(ngram), ngrams(query.split(), grams))), range(1, g_limit, 1)))
        return q_grams

    def messenger(self, instant, replica, diary):
        try:
            instant["replica"] = replica
            instant["diary"] = diary
            print "*+*"*100
            instant["source_caller"] = instant["channel"]
            instant["selection_type"] = "sfdc"

            if not instant["response_text"]:
                if replica["exit_sfdc_flow"]:
                    instant["response_text"] = "I'm sorry, I don't seem to have any information on your input but you can keep asking to me."
                    replica["exit_sfdc_flow"] = False
                else:
                    replica["exit_sfdc_flow"] = True
                    buttons = ""
                    for btn_id, btn_name in enumerate(["Yes", "No"]):
                        show_btn_name = btn_name.replace("_", " ")
                        show_btn_name = show_btn_name.title()
                        buttons += '''<input class= 'company_list'  id= ' ''' + str(btn_id) + ''' ' comp-data= ' '''+str(btn_name) + ''' ' selection-type= 'classifier'  comp-name= ' ''' + str(show_btn_name) + ''' ' type="button" value = ' ''' + show_btn_name + ''' ' /> '''
                    response_text = "Are you still looking for answer from sfdc section?<br>" + buttons
                    instant["response_text"] = response_text
                    instant["outside_question"] = True
                    instant["exit_sfdc_flow"] = True
                    print "EXIT SFDC FLOW"
            # self.gm_client.submit_job("tatabot_response_decider", json.dumps(instant), background = True)
            print "Forwarded data to decider..!!"
            self.redis_ref.saveStatus(instant["session_id"], replica)
        except Exception:
            print "EXCEPTION IN MESSENGER"
        return instant

    def initialize(self, instant, replica, diary):
        instant["session_id"] = instant["uId"]
        instant["channel"] = "sfdc"
        instant["query"] = instant["query"].lower()
        replica.update(self.redis_ref.reloadStatus(instant["session_id"]))
        print "Initialized Diary : ", json.dumps(diary, indent=4)

    def receptionist(self, instant, replica, diary):
        operate = True
        if replica["exit_sfdc_flow"] and instant["query"].lower() in ["yes"]:
            operate, instant.setdefault("sfdc_response", [{"source_name": "sfdc_chatworker", "response": ""}])[0]["response"] = False, ""

        if replica["exit_sfdc_flow"] and not instant["query"].lower() in ["yes", "no"]:
            replica["exit_sfdc_flow"] = False

        if instant["selection_type"] == "show_sfdc_proactives":
            operate, instant.setdefault("sfdc_response", [{"source_name": "sfdc_chatworker", "response": ""}])[0]["response"] = False, replica["show_sfdc_proactives"]

        return operate

    def responseFunction(self, instant):
        diary, replica = deepcopy(self.diary), {}
        self.initialize(instant, replica, diary)
        operate = self.receptionist(instant,replica,diary) #handling chatworker direct call need to responder
        data_dict = self.messenger(instant, replica, diary)
        return data_dict

    def processQuery(self, gearman_job, gearman_data):
        try:
            result, format_asked, match_dict, asked_info = [], [], {}, {}
            resp_text = ""
            redis_json = {}
            sfdc_comp_dict = {}
            sql_list = []
            data_dict = json.loads(gearman_data.data)
            redis_data = data_dict["processor_data"]["redis_data"]
            user_query = data_dict["processor_data"]["user_query"]
            person_name = redis_data["person_name"]
            print "Person: ", person_name
            if redis_data["company_dict"]:
                sfdc_comp_dict = redis_data["company_dict"][0].get("site_link", {}).get('sfdc', {})
            company_dict = filter(None,filter(lambda x:x.lower() in user_query.lower(), sfdc_comp_dict.values()))
            if company_dict:
                company_name = company_dict[0]
            else:
                company_name = data_dict["company_name"]
            # company_name = ""
            access_flag = False
            print "person_name: ", person_name
            print "company_name: ", company_name
            user_id, query_id = data_dict['user_id'], data_dict['query_id']
            data_dict["channel"] = "sfdc"
            data_dict["diary"] = self.diary
            data_dict["diary"]["ngrams"] = self.grams(data_dict["query"])
            if not person_name:
                search_word = ["i", "mine", "my", "myself"]
                if set(search_word) & set(user_query.lower().split()):
                    fetch_query = "select firstName, lastName from userDb where id = "+str(user_id)
                    self.sql_cursor.execute(fetch_query)
                    sql_results = self.sql_cursor.fetchall()
                    self.sqldb.commit()
                    if sql_results:
                        person_name = " ".join(sql_results[0]) if all(sql_results[0]) else sql_results[0][0]
            # redis_json = self.redis_ref.reloadStatus(data_dict["sessionId"])

            # proactive_json = self.redis_ref.reloadStatus(data_dict["sessionId"]).get("proactive", {})
            # if user_query in redis_json:
            #     resp_text = redis_json[user_query]
            # else:
            # self.redis_ref.flush_proactive()
            # redis_json = {}
            # proactive_json = {}
            # if set(user_query.split()) & set(["this", "same", "similar", "the", "these"]):
            #     resp_text, feature_found = self.get_features.feature_executor(user_query, person_name, redis_json.get("available_features", {}))

            # else:
                # redis_json = {}
                # resp_text, feature_found = self.get_features.feature_executor(user_query, person_name, redis_json.get("available_features", {}))
            resp_text, feature_found = self.get_features.feature_executor(user_query, person_name,company_name, user_id, query_id)

                # redis_json["available_features"] = feature_found
            # self.redis_ref.saveStatus(data_dict["sessionId"], redis_json)

            if resp_text:
                access_flag = checkAccess(user_id)
                # access_flag = True
                if access_flag:
                    resp_text = resp_text.split()[0].title()+" " +" ".join(resp_text.split()[1:])
                    # pro_resp_text = self.proactive_obj.interface(data_dict, redis_json, proactive_json)
                    # data_dict["response_text"] = resp_text + str('<br>'+pro_resp_text).encode('utf-8', 'ignore')
                else:
                    resp_text = "Sorry. You do not have access to SFDC data."
                data_dict["response_text"] = resp_text

                # self.gm_client.submit_job("tatabot_response_decider", json.dumps(data_dict), background = True)
            else:
                data_dict["response_text"] = resp_text
                data_dict = self.responseFunction(data_dict)

        except Exception as e:
            print "Error in feature_exctraction:\n", traceback.format_exc(), e
        ############## changes for foreground gearman call #############
        return_dict = {"sfdc_response": data_dict.get("response_text") if not data_dict.get('exit_sfdc_flow',False) else ""}
        print "call returned.."
        print "-------"*15
        return json.dumps(return_dict)

if __name__ == '__main__':
    Sfdc_Processor().gm_worker.work()
