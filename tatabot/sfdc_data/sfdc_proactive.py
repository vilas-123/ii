# -*- coding: utf-8 -*-
import json
import traceback
import random
import re
from nltk import ngrams
from copy import deepcopy
from unidecode import unidecode
from difflib import SequenceMatcher
from tatabot.sfdc_data.db.redis_handler import Sfdc
from tatabot.sfdc_data.feature_extractor import FeatureExtractor


class GenerateProactive(object):
    """docstring for GenerateProactive."""
    def __init__(self):
        super(GenerateProactive, self).__init__()
        self.redis_ref = Sfdc()
        with open("./web/config.json") as filename: self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names: self.worker_names = json.load(worker_names)
        self.get_features = FeatureExtractor()
        print "HELPER LOADED"

    def readProd(self,instant):
        prod_json, owner_json, reg_json, stage_json = {}, {}, {}, {}
        with open("tatabot/sfdc_data/data/question.json","r") as json_file:
            quest_json = json.load(json_file)
        if instant.get('product_type',[]):
            prod_json = quest_json["product"]
        if instant.get('person_name','') :
            owner_json = quest_json["account_owner"]
        if instant.get('region', ''):
            reg_json = quest_json["region"]
        if instant.get('stage_name', ''):
            stage_json = quest_json["stagename"]
        return prod_json, owner_json, reg_json, stage_json

    def htmlTable(self,json_frmt,o_k):
        try:
            return guest
            o_k = o_k if o_k else json_frmt.keys()
            resp= "<div class='table-responsive table_fixed_height'><table class='table table-bordered'> <tr><th>&nbsp;"+"<th>&nbsp;".join(map(lambda r : " ".join(r.splitlines()).upper(),o_k))+ "</tr>"
            v = map(lambda key:json_frmt[key],o_k)
            for row in zip(*v):
                resp += "<tr><td>"+"<td>".join(map(lambda r : " ".join(r.splitlines()),row))+ "</tr>"
            resp += "</table></div>"
        except Exception as e:
            print "Exception in HtmlTable : ",e
        return resp

    def htmlButton(self,question):
        return '''<input class= 'company_list'  id= ' ''' +question+ ''' ' comp-data= ' ''' +question+ ''' ' selection-type= sfdc_proactive'  comp-name= ' ''' +question+ ''' ' type="button" value = ' ''' +question+ ''' ' /><br>'''

    def htmlQuest(self,iv):
        resp = ""
        if isinstance(iv,dict):
            for k,v in iv.items(): resp += "&nbsp;&nbsp;&nbsp;<b>Question&nbsp;:&nbsp;</b>"+k+"<br>"+ "&nbsp;&nbsp;&nbsp;<b>Answer&nbsp;:&nbsp;</b>"+v+"<br>"
        else: resp = "&nbsp;&nbsp;"+iv+"<br>"
        return resp

    # def htmlGen(self,resp,prod_name):
    #     try:
    #         f_resp = ""
    #         if isinstance(resp,list):
    #             f_resp = "&nbsp;&nbsp;" + "&nbsp;&nbsp;".join(map(lambda v: self.htmlButton(v,prod_name),resp))
    #         elif isinstance(resp,dict):
    #             for k,v in resp.items(): f_resp += "&nbsp;&nbsp;<b>"+k.upper()+"&nbsp;&nbsp;:</b><br>"+ self.htmlQuest(v)
    #         else :f_resp = "<br>&nbsp;&nbsp;"+resp
    #     except Exception as e:
    #         print "Exception ",e
    #     return f_resp

    # def negotiator(self,resp,prod_name):
    #     response = {}.fromkeys(["chat_panel","panel","prefix"],"");
    #     k = self.selectKey(resp,prod_name)
    #     print "SELECTED KEY : ",k
    #     if k:
    #         try:
    #             if "table" in resp[k] and resp[k]["table"]:
    #                 response["panel"] = "<br><b>"+k.upper()+"&nbsp;:</b><br>"+self.htmlTable(resp[k]["table"],resp[k]["sequence"]) #self.htmlGen(resp[k]["table"],prod_name)
    #             if "text" in resp[k] and resp[k]["text"]:
    #                 response["panel"] = "<br><b>"+k.upper()+"&nbsp;:</b><br>"+self.htmlGen(resp[k]["text"],prod_name)
    #             if "suggestions" in resp[k] and resp[k]["suggestions"]:
    #                 response["chat_panel"] = "<b>Have Some Suggestions From "+ prod_name.title() +" :</b><br>" + self.htmlGen(resp[k]["suggestions"],prod_name)
    #             if response["panel"] and response["prefix"] in resp[k] and resp[k]["prefix"]:
    #                 response["prefix"] = resp[k]["prefix"] + "<br>"
    #         except Exception as e:
    #             print "Exception In Merchant : ",e
    #     map(lambda k:  response.update({k:str(unidecode(response[k]))}) if isinstance(response[k],unicode) else "",response.keys())
    #     return response
    #
    #
    # def merchant(self,instant):
    #     try:
    #         instant["source_name"] = "sfdc_proactive"
    #         # self.gm_client.submit_job("tatabot_response_decider", json.dumps(instant),background = True)
    #     except Exception:
    #         print "EXCEPTION DURING BUSINESS"
    #     print "REQUEST SENT"
    #



class SFDCWorker(GenerateProactive):
    def __init__(self):
        try:
            super(SFDCWorker,self).__init__()

        except Exception:
            print "EXCEPTION :", traceback.format_exc()

    def grams(self,query):
        q_grams = {}
        words_num = len(query)
        g_limit = words_num if words_num > 7 else words_num
        q_grams = dict(map(lambda grams: (grams,map(lambda ngram : " ".join(ngram),ngrams(query.split(), grams))),range(1,g_limit,1)))
        return q_grams

    def get_data_proactive_quest(self, questions_to_ask, feature_found):
        response = {}
        val_map = {'prod': 'product_type', 'reg': 'region', 'stg': 'stage_name', 'acc':'person_name'}
        val_ask = {'mrc': 'Opportunity_MRC__c', 'region': 'Region_GES__c',\
        'product':'Product_Type', 'lob':'Product_Line_of_Business', \
        'opp_own': 'Opportunity_Owner_Name__c', 'account_owner': 'Account_Owner__c'}

        key_feature = {'mrc': 'revenue', 'region': 'region', 'product':'product_type',\
        'lob':'line_of_business', 'opp_own': 'person_name', 'account_owner': 'person_name'}
        agg_flag = False
        asked_attribute = []

        for key, val in questions_to_ask.items():
            resp_text = ""
            new_features = {}
            new_features['asked_info'] = []
            splitted_key = key.split("_")
            val_to_ask, val_found = "_".join(splitted_key[:-1]), splitted_key[-1]
            if val_map[val_found] in feature_found and \
            val_ask[val_to_ask] in feature_found["asked_info"]:
                continue

            if val_map[val_found] in feature_found:
                if val_ask[val_to_ask] in ["Opportunity_Owner_Name__c"]:
                    if val_ask[val_to_ask] in feature_found:
                        del feature_found[val_ask[val_to_ask]]
                    new_features = feature_found
                else:
                    new_features[val_map[val_found]] = feature_found[val_map[val_found]]
                new_features['asked_info'].append(val_ask[val_to_ask])
            if set(['total', 'all']) & set(val[0].split()):
                agg_flag = True
            resp_text, match_dict = self.get_features.build_mongo_query(new_features, agg_flag, asked_attribute, val[0])
            if resp_text and not resp_text in ["No record found"]:
                response[val[0]] = resp_text
        return response

    def interface(self,instant, redis_json, proactive_json):
        response = {}

        suggest, questions_to_ask = {}, {}
        replica = {}
        instant["selection_type"] = "sfdc"
        user_query = instant["processor_data"]["user_query"]
        q_grams = deepcopy(instant["diary"]["ngrams"])#self.grams(instant["query"])

        if not proactive_json and user_query not in redis_json:
            prod_json, owner_json, reg_json, stage_json = self.readProd(instant.get('available_features', {}))
            struct_json = dict(prod_json.items()+ owner_json.items()+ reg_json.items()+ stage_json.items())

            response = self.get_data_proactive_quest(struct_json, instant.get('available_features', {}))
            replica["response"] = response
            replica["proactive"] = response
            replica["exit_sfdc_flow"] = False

        else:
            replica["proactive"] = proactive_json
            replica["response"] = redis_json
            if user_query in proactive_json:
                del proactive_json[user_query]
            response = proactive_json

        self.redis_ref.saveStatus(instant["sessionId"], replica)

        if len(response)>3: suggest = random.sample(response,3)
        else: suggest = response

        return_reply = ""
        if response: return_reply = "<br><b>Some suggestions for you :</b><br>"
        for each in suggest:
            return_reply += self.htmlButton(each)
        print "Data found : ",json.dumps(return_reply,indent = 4)
        return return_reply


if __name__ == '__main__':
    SFDCWorker().gm_worker.work()
