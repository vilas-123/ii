# -*- coding: utf-8 -*-
from gearman import GearmanClient, GearmanWorker
import json
from fuzzywuzzy.fuzz import ratio as similarity_ratio
import re
import Levenshtein
import traceback
from itertools import chain
from nltk import ngrams
from copy import deepcopy
from tatabot.sfdc_data.db.redis_handler import Sfdc
from tatabot.sfdc_data.sfdc_proactive import SFDCWorker
from tatabot.sfdc_data.feature_extractor import FeatureExtractor
from nltk.corpus import stopwords
from pymongo import MongoClient


class Sfdc_Processor(object):
    """docstring for Sfdc_Processor."""
    def __init__(self):
        with open("./web/config.json","r") as config_file:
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
        self.gm_client = GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task("tata_sfdc_bot_worker", self.processQuery)


    def grams(self,query):
        q_grams = {}
        words_num = len(query.split())
        g_limit = words_num + 1
        q_grams = dict(map(lambda grams: (grams,map(lambda ngram : " ".join(ngram),ngrams(query.split(), grams))),range(1,g_limit,1)))
        return q_grams

    def messenger(self,instant,replica,diary):
        try:
            instant["replica"] = replica
            instant["diary"] = diary
            print "*+*"*100
            instant["source_caller"] =  instant["channel"]
            instant["selection_type"] = "sfdc"
            attributes = {
                "json_type": "",
                "attributes_data": {
                    "inner_keys": []
                    }
            }

            if not instant["response_text"]:
                if replica["exit_sfdc_flow"]:
                    instant["response_text"] = "I'm sorry, I don't seem to have any information on your input but you can keep asking to me."
                    replica["exit_sfdc_flow"] = False
                else:
                    replica["exit_sfdc_flow"] = True
                    buttons = ""
                    for btn_id, btn_name in enumerate(["Yes","No"]):
                        show_btn_name = btn_name.replace("_", " ")
                        show_btn_name = show_btn_name.title()
                        buttons += '''<input class= 'company_list'  id= ' ''' +str(btn_id)+ ''' ' comp-data= ' '''+str(btn_name)+ ''' ' selection-type= 'classifier'  comp-name= ' ''' +str(show_btn_name) + ''' ' type="button" value = ' ''' +show_btn_name+ ''' ' /> '''
                    response_text = "Are you still looking for answer from sfdc section?<br>" + buttons
                    instant["response_text"] = response_text
                    instant["outside_question"] = True
                    instant["exit_sfdc_flow"] = True
                    print "EXIT SFDC FLOW"
            # self.gm_client.submit_job("tatabot_response_decider", json.dumps(instant), background = True)
            print "Forwarded data to decider..!!"
            self.redis_ref.saveStatus(instant["session_id"],replica)
        except Exception:
            print "EXCEPTION IN MESSENGER"
        return instant

    def initialize(self,instant,replica,diary):
        instant["session_id"] = instant["uId"]
        instant["channel"] = "sfdc"
        instant["query"] = instant["query"].lower()
        replica.update(self.redis_ref.reloadStatus(instant["session_id"]))
        print "Initialized Diary : ", json.dumps(diary,indent =4 )

    def receptionist(self,instant,replica,diary):
        operate = True
        if replica["exit_sfdc_flow"] and instant["query"].lower() in ["yes"]:
            operate, instant.setdefault("sfdc_response",[{"source_name":"sfdc_chatworker","response":""}])[0]["response"]= False,""

        if replica["exit_sfdc_flow"] and not instant["query"].lower() in ["yes", "no"]:
            replica["exit_sfdc_flow"] = False

        if instant["selection_type"] == "show_sfdc_proactives":
            operate, instant.setdefault("sfdc_response",[{"source_name":"sfdc_chatworker","response":""}])[0]["response"] = False, replica["show_sfdc_proactives"]

        return operate

    def responseFunction(self,instant):
        diary, replica = deepcopy(self.diary), {}
        self.initialize(instant,replica,diary)
        operate = self.receptionist(instant,replica,diary) #handling chatworker direct call need to responder
        data_dict = self.messenger(instant,replica,diary)
        return data_dict

    def find_ngrams(self, input_list, n):
        return zip(*[input_list[i:] for i in range(n)])

    def getQueryGrams(self, query, min_g, max_g):
        query = str(query).lower()
        filter_gram_list = []
        for i in range(min_g, (max_g+ 1)):
            ngrams_list = self.find_ngrams(query.split(), i)
            for _tuple in ngrams_list:
                if not all(map(lambda x:len(x)==1,_tuple)):
                    filter_gram_list.append(" ".join(_tuple))
        filter_gram_list = list(set(sorted(filter_gram_list)))
        filter_gram_list.sort(key=lambda x:len(x.split()), reverse= True)
        return filter_gram_list

    def matchPersonName(self, names_dict, query_grams, cleaned_query, match_levenshtein=False):
        person_name = ""
        names_to_check = {}
        partial_match_names = []
        for each in names_dict:
            if "name" in each and each["name"]:
                db_name = each["name"]
                db_name = db_name.strip().lower()
                cleaned_db_name = re.sub(r'\s+',' ',re.sub('[^a-z0-9 ]',' ',db_name))
                names_to_check[db_name] = db_name
                short_clean_name = " ".join([i for i in cleaned_db_name.split() if len(i)>1])
                if cleaned_db_name and db_name != cleaned_db_name:
                    names_to_check[cleaned_db_name] = db_name
                if short_clean_name and db_name != short_clean_name:
                    names_to_check[short_clean_name] = db_name

        sorted_check_names_list = names_to_check.keys()
        sorted_check_names_list.sort(key=lambda x:len(x.split()), reverse= True)

        for db_name in sorted_check_names_list:
            for each_gram in query_grams:
                diff_len = len(set(db_name.split()) - set(each_gram.split()))
                if each_gram == db_name:
                    person_name = names_to_check[db_name]
                elif set(each_gram.split()) <= set(db_name.split()) and diff_len <=1 and db_name.startswith(each_gram.split()[0]):
                    partial_match_names.append(names_to_check[db_name])
                    break
            if person_name:
                break
            if partial_match_names and not person_name:
                person_name = partial_match_names[0]
            if not person_name and sorted_check_names_list and match_levenshtein:
                for db_name in sorted_check_names_list:
                    for gram in query_grams:
                        partial_token_sort_ratio = similarity_ratio(gram, db_name)
                        if partial_token_sort_ratio > 90:
                            str_distance = Levenshtein.distance(str(gram), str(db_name))
                            if str_distance<=2 and db_name.startswith(gram[:2]):
                                person_name = names_to_check[db_name]
                                print "Matched in Levenshtein distance"
                                break
                    if person_name:
                        break
        return person_name

    def get_person_name(self, query):
        try:
            person_name = ""
            cleaned_query = re.sub(r'\s+',' ',re.sub('[^a-z0-9 ]',' ',query.strip().lower()))
            splitted_query = [re.escape(i.lower()) for i in query.split()]
            query_tokens = [i.strip() for i in re.split(r'\b(' + "|".join(self.modified_stopwords)+r')\b',query) if len(i.split())>1 and i.strip() not in self.modified_stopwords]
            query_grams = list(chain.from_iterable([self.getQueryGrams(substring,2,len(substring.split())) for substring in query_tokens]))
            if query_grams and not person_name:
                manager_cursor = self.deals_collection.find({"Account_Owner__c":{"$regex": "\\b("+"|".join(splitted_query)+")\\b", "$options":"i"}},{"Account_Owner__c":1, "Opportunity_Owner_Name__c":1})
                result = [[record["Account_Owner__c"], record["Opportunity_Owner_Name__c"]]for record in manager_cursor if record.get("Account_Owner__c", "")]
                account_owners = [each[0] for each in result]
                opportunity_owners = [each[1] for each in result]

                sfdc_names = [{"name": each} for each in set(account_owners + opportunity_owners)]
                people_cursor = self.people_collection.find({"name":{"$regex":"\\b("+"|".join(splitted_query)+")\\b", "$options":"i"}},{"name":1})
                person_name = self.matchPersonName(chain(sfdc_names, people_cursor), query_grams, cleaned_query)
        except Exception as e:
            print e, "error in getting person name"

        return person_name

    def processQuery(self, gearman_job, gearman_data):
        try:
            result, format_asked, match_dict, asked_info = [], [], {}, {}
            resp_text = ""
            redis_json = {}
            data_dict = json.loads(gearman_data.data)
            redis_data = data_dict["processor_data"]["redis_data"]
            user_query = data_dict["processor_data"]["user_query"]
            # person_name = self.get_person_name(user_query)
            person_name = data_dict["person_name"]
            company_name = data_dict["company_name"]
            company_name = ""
            print "person_name: ", person_name
            print "company_name: ", company_name
            user_id, query_id = data_dict['user_id'], data_dict['query_id']
            data_dict["channel"] = "sfdc"
            data_dict["diary"] = self.diary
            data_dict["diary"]["ngrams"] = self.grams(data_dict["query"])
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
                resp_text = resp_text.split()[0].title()+" " +" ".join(resp_text.split()[1:])
                # pro_resp_text = self.proactive_obj.interface(data_dict, redis_json, proactive_json)
                # data_dict["response_text"] = resp_text + str('<br>'+pro_resp_text).encode('utf-8', 'ignore')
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
