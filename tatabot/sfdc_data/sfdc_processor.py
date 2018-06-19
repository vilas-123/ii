# -*- coding: utf-8 -*-
from gearman import GearmanClient, GearmanWorker
import json
from nltk import ngrams
from copy import deepcopy
from tatabot.sfdc_data.db.redis_handler import Sfdc
from tatabot.sfdc_data.sfdc_proactive import SFDCWorker
from tatabot.sfdc_data.feature_extractor import FeatureExtractor


class Sfdc_Processor(object):
    """docstring for Sfdc_Processor."""
    def __init__(self):
        with open("./web/config.json","r") as config_file:
            self.config = json.load(config_file)
        with open("tatabot/sfdc_data/db/diary_structure.json") as diary_json:
            self.diary = json.load(diary_json)
        self.get_features = FeatureExtractor()
        self.redis_ref = Sfdc()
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
                    print "EXIT SFDC FLOW"
            self.gm_client.submit_job("tatabot_response_decider", json.dumps(instant), background = True)
            print "Forwarded data to decider..!!"
            self.redis_ref.saveStatus(instant["session_id"],replica)

        except Exception:
            print "EXCEPTION IN MESSENGER"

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
        self.messenger(instant,replica,diary)
        return ""

    def processQuery(self, gearman_job, gearman_data):
        try:
            result, format_asked, match_dict, asked_info = [], [], {}, {}
            resp_text = ""
            proactive_json, redis_json = {}, {}
            data_dict = json.loads(gearman_data.data)
            redis_data = data_dict["processor_data"]["redis_data"]
            user_query = data_dict["processor_data"]["user_query"]
            person_name = redis_data.get('person_name', '')
            data_dict["channel"] = "sfdc"
            data_dict["diary"] = self.diary
            data_dict["diary"]["ngrams"] = self.grams(data_dict["query"])
            redis_json = self.redis_ref.reloadStatus(data_dict["sessionId"]).get("response", {})
            proactive_json = self.redis_ref.reloadStatus(data_dict["sessionId"]).get("proactive", {})

            if user_query in redis_json:
                resp_text = redis_json[user_query]
            else:
                resp_text, feature_found = self.get_features.feature_executor(user_query, person_name)
                data_dict["available_features"] = feature_found

            if resp_text:
                pro_resp_text = self.proactive_obj.interface(data_dict, redis_json, proactive_json)
                data_dict["response_text"] = resp_text + str('<br>'+pro_resp_text).encode('utf-8', 'ignore')
                self.gm_client.submit_job("tatabot_response_decider", json.dumps(data_dict), background = True)
            else:
                data_dict["response_text"] = resp_text
                self.responseFunction(data_dict)

        except Exception as e:
            print "error in feature_exctraction"

        return ""

if __name__ == '__main__':
    Sfdc_Processor().gm_worker.work()
