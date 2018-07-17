import json
import re
import time
import traceback
from copy import deepcopy
from datetime import datetime
import gearman
import base64
import many_stop_words
import numpy as np
from nltk.corpus import stopwords
from pymongo import MongoClient
from common.platform_redis import PlatfromCacheDb
from helper.cleaner import Cleaner
from tatabot.lsi_wmd_on_ppts.bigram import Grams
from tatabot.lsi_wmd_on_ppts.dump_ngrams import DBQuery
import redis
import pickle

class UpdateFeedback(object):

    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("tatabot/worker_name.config","r") as config_file:
            self.bot_worker_name_config = json.load(config_file)
        if self.config["mongo_security_flag"]:
            mongo_client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        else:
            mongo_client = MongoClient()
        self.cln_obj = Cleaner()
        self.cache_db = PlatfromCacheDb()
        print "\n Inside UpdateFeedback Worker....."
        self.gearman_worker = gearman.GearmanWorker(["localhost:4730"])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        with open("./common/worker_name.config", "r") as cj:
            self.worker_names_dict = json.load(cj)
        self.gearman_worker.register_task("feedback_new", self.run)
        self.gearman_worker.register_task("sharepoint_feedback", self.sharepointFeedback)
        self.company_db = mongo_client["tata_company_data"]
        self.feedback_collection = self.company_db["feedback_collection"]
        self.sharepoint_fdk_coll = self.company_db["sharepoint_feedback_statistic"]
        self.sharepoint_fdk_score = self.company_db["sharepoint_feedback"]
        self.db_query = DBQuery()
        self.bi_grams_obj = Grams()
        self.stop_words = stopwords.words("english")
        self.many_stop_words_list = list(set(many_stop_words.get_stop_words("en")))
        self.stop_words = list(set(self.stop_words).union(set(self.many_stop_words_list)))
        self.mapping_dict = {"ict" : "tata_ict_collection", "swot" : "tata_swot_collection", "overview" : "tata_overview_collection",
        "strategy" : "tata_strategy_collection", "people" : "tata_people_collection", "geographic" : "tata_geographic_collection", "recent_development" : "tata_recent_development_collection",
        "finance" : "tata_finance_collection",
        "vendor" : "tata_vendor_collection", "research" : "tata_research_collection"}
        print "LOADED"

    def updateVote(self, key, dump_doc):
        try:
            new_key = ""
            downvote = re.search("(?<=@#@downvote:)(\d+)", key)
            upvote = re.search("(?<=@#@upvote:)(\d+)", key)
            net_result = re.search("(?<=@#@net_result:)-?[\d]+", key)
            if downvote and upvote and net_result:
                downvote = int(downvote.group())
                upvote = int(upvote.group())
                net_result = int(net_result.group())
                if int(dump_doc["sentiment"]) < 0:
                    dump_doc["downvote"] =  str(int(downvote) + 1)
                    dump_doc["upvote"] =  str(int(upvote))
                    new_key = key.replace("@#@downvote:" + str(downvote), "@#@downvote:" + str(int(dump_doc["downvote"])))
                if int(dump_doc["sentiment"]) > 0:
                    dump_doc["upvote"] =  str(int(upvote) + 1)
                    dump_doc["downvote"] =  str(int(downvote))
                    new_key = key.replace("@#@upvote:" + str(upvote), "@#@upvote:" + str(int(dump_doc["upvote"])))
                dump_doc["net_result"] = str(int(dump_doc["upvote"]) - int(dump_doc["downvote"]))
                new_key = new_key.replace("@#@net_result:" + str(net_result), "@#@net_result:" + str(dump_doc["net_result"]))
            else:
                new_key = key
        except Exception as e:
            print "\n error in get count : ", traceback.format_exc()
        return new_key, dump_doc

    def SpecialCase(self, data_dict, dump_doc, ict_update_flag):
        try:
            # print data_dict
            delete_key = ""
            temp_val = {}
            if "company_data" in data_dict:
                for key in data_dict["company_data"]:
                    if isinstance(key, dict) and dump_doc["tab_name"] == "people":
                        #if "fullName" in key and "@#@id:" + dump_doc["id"] in key["fullName"]:
                        if "fullName" in key and str("id:" + dump_doc["id"]) in key["fullName"].split("@#@"):
                            # key["fullName"] = key["fullName"].split("@#@")[0] + "@#@upvote:" + str(int(dump_doc["upvote"])) + "@#@downvote:" + str(int(dump_doc["downvote"])) + "@#@net_result:" + str(int(dump_doc["net_result"])) + "@#@id:" + str(dump_doc["id"])
                            key["fullName"], dump_doc = self.updateVote(key["fullName"], dump_doc)
                            ict_update_flag = True
                            break  
                    #elif (isinstance(key, str) or isinstance(key, unicode)) and "@#@id:" + dump_doc["id"] in key:
                    elif (isinstance(key, str) or isinstance(key, unicode)) and str("id:" + dump_doc["id"]) in key.split('@#@'):
                        delete_key = key
                        temp_val = data_dict["company_data"][key]
                        # new_key = key.split("@#@")[0] + "@#@upvote:" + str(int(dump_doc["upvote"])) + "@#@downvote:" + str(int(dump_doc["downvote"])) + "@#@net_result:" + str(int(dump_doc["net_result"])) + "@#@id:" + str(dump_doc["id"])
                        new_key, dump_doc = self.updateVote(key, dump_doc)
                        ict_update_flag = True
                        break
                    elif (isinstance(key, str) or isinstance(key, unicode)) and key in ["data"] and dump_doc["tab_name"] == "recent_development":
                        # temp_list = filter(lambda d: filter(lambda k: "@#@id:" in k  and "@#@id:" + dump_doc["id"] in k ,d),data_dict["company_data"]["data"])
                        # if temp_list:
                        key = ""
                        for recent_dict in data_dict["company_data"]["data"]:
                            #tmp_key = filter(lambda k: "@#@id:" in k  and "@#@id:" + dump_doc["id"] in k ,recent_dict)
                            tmp_key = filter(lambda k: "id:" in k  and str("id:" + dump_doc["id"]) in k.split('@#@'),recent_dict)
                            if tmp_key:
                                key = tmp_key[0]
                                break
                        if key:
                            new_key, dump_doc = self.updateVote(key, dump_doc)
                            # ict_update_flag = True
                            break

                if ict_update_flag and dump_doc["tab_name"] in ["ict", "research"]:
                    if new_key not in data_dict["company_data"]:
                        data_dict["company_data"][new_key] = temp_val
                    if delete_key in data_dict["company_data"]:
                        del data_dict["company_data"][delete_key]
            # print "\n in special case : " + "ict_update_flag : " + str(ict_update_flag)
        except Exception as e:
            print "\n Error in in Special Case : ", traceback.format_exc(), e
        return data_dict, ict_update_flag, dump_doc

    def flatten_items(self, items, dump_doc, flag, sep, prefix):
        try:
            _items = []
            temp_val = ""
            delete_key = ""
            tmp_dict = {}
            for i, valz in enumerate(items):
                key = valz[0]
                value = valz[1]
                _prefix = "{}{}".format(prefix, key)
                # print i, key, value
                if isinstance(value, list):
                    _items.extend(self.flatten_items(list(enumerate(value)),dump_doc,flag, sep=sep, prefix=_prefix+sep))
                elif isinstance(value, dict):
                    if flag == "get_flatten_dict":
                        if "id" in value and value["id"] and "upvote" in value:
                            for key in value:
                                if key in dump_doc:
                                    #if key == 'source_name':
                                    #    import pdb;pdb.set_trace()
                                    dump_doc[key] = value[key]
                                    print("##################################")
                                    print(dump_doc)
                                    print("##################################")
                    if flag == "update_company_data" and "id" in dump_doc and dump_doc["id"]:
                        for key in value:
                            if isinstance(value[key], dict):
                                tmp_dict = value[key]
                                #if tmp_dict:
                                #    import pdb;pdb.set_trace()
                                for k in value[key]:
                                    #if "@#@id:" + dump_doc["id"] in k:# or "@#@id : " + dump_doc["id"] in k:
                                    if str("id:" + dump_doc["id"]) in k.split("@#@"):
                                        temp_val = value[key][k]
                                        # new_key = k.split("@#@")[0] + "@#@upvote:" + str(int(dump_doc["upvote"])) + "@#@downvote:" + str(int(dump_doc["downvote"])) + "@#@net_result:" + str(int(dump_doc["net_result"])) + "@#@id:" + str(dump_doc["id"])
                                        # value[key][new_key] = temp_val
                                        new_key, dump_doc = self.updateVote(k, dump_doc)
                                        delete_key = k
                                        self.update_flag = True
                                        break

                                if self.update_flag: #due to ref issue
                                # print "---"",delete_key
                                    if delete_key in tmp_dict:
                                        print "Before : ", value[key]
                                        del tmp_dict[delete_key]
                                        tmp_dict[new_key] = temp_val
                                        value[key] = tmp_dict
                                        print "after : ", value[key]
                                        print "\n 7777777777"
                                    # company_flag = False
                                        # break
                            elif isinstance(value[key], str) or isinstance(value[key], unicode):
                                #if "@#@id:" + dump_doc["id"] in value[key]:
                                if str("id:" + dump_doc["id"]) in value[key].split("@#@"):
                                    # value[key] = value[key].split("@#@")[0] + "@#@upvote:" + str(int(dump_doc["upvote"])) + "@#@downvote:" + str(int(dump_doc["downvote"])) + "@#@net_result:" + str(int(dump_doc["net_result"])) + "@#@id:" + str(dump_doc["id"])
                                    value[key], dump_doc = self.updateVote(value[key], dump_doc)
                                    self.update_flag = True
                            elif isinstance(value[key], list):
                                for i_ind, v in enumerate(value[key]):
                                    if (isinstance(v, str) or isinstance(v, unicode)) and str("id:" + dump_doc["id"]) in v.split("@#@"):
                                        # new_val = v.split("@#@")[0] + "@#@upvote:" + str(int(dump_doc["upvote"])) + "@#@downvote:" + str(int(dump_doc["downvote"])) + "@#@net_result:" + str(int(dump_doc["net_result"])) + "@#@id:" + str(dump_doc["id"])
                                        new_val, dump_doc = self.updateVote(v, dump_doc)
                                        value[key][value[key].index(v)] = new_val
                                        self.update_flag = True
                                        value[key] = value[key]
                                        break
                                    elif isinstance(v, dict) and dump_doc["tab_name"] == "recent_development":
                                        key_rd = ""
                                        #tmp_key_rd = filter(lambda k: "@#@id:" in k  and "@#@id:" + dump_doc["id"] in k ,v)
                                        #tmp_key_rd = filter(lambda k: "@#@id:" in k and str("id:" + dump_doc["id"]) in k.split('@#@'),v)
                                        #tmp_key_rd = filter(lambda k: "@#@id:" in k and str("id:" + dump_doc["id"]) in k,v)
                                        tmp_key_rd = filter(lambda k: (False, str("id:" + dump_doc["id"]) in k.split("@#@") )[bool("@#@" in k)] ,v)
                                        if tmp_key_rd: key_rd = tmp_key_rd[0]
                                        if key_rd:
                                            new_val, dump_doc = self.updateVote(key_rd, dump_doc)
                                            self.update_flag = True
                                            if key_rd in v:
                                                print "Before : ", key_rd
                                                temp_val = v[key_rd]
                                                del v[key_rd]
                                                v[new_val] = temp_val
                                                value[key][i_ind] = v
                                                print "after : ", new_val
                                                print "\n Recent !!!!!!!!"
                                            break
                                            # company_flag = False
                                        # break


                    _items.extend(self.flatten_items(value.items(),dump_doc, flag, sep=sep,prefix=_prefix+sep))
                else:
                    _items.append((_prefix, value))
                    # if key in dump_doc: dump_doc[key] = value
        except Exception:
            print "---->",traceback.format_exc()

        return _items, dump_doc

    def flatten_dict(self, d, dump_doc, flag, sep='#'):
        data, dump_doc = self.flatten_items(d.items(), dump_doc, flag, sep=sep, prefix="")
        # print data
        return data, dump_doc

    def updateFeedbackCollection(self, dump_doc):
        try:
            self.feedback_collection.insert_one(dump_doc)
            # if not self.feedback_collection.find({"company_name": dump_doc["company_name"].lower().strip(), "tab_name" : dump_doc["tab_name"].lower().strip(), "id" : dump_doc["id"], "company_id" : dump_doc["company_id"]}).count():
            #     print "company not exist in db insert document.....!!"
            #     if "feedback_text" in dump_doc:
            #         dump_doc["feedback_text"] = [dump_doc["feedback_text"]]
            #         self.feedback_collection.insert_one(dump_doc)
            #     print "tab_name :  ", dump_doc["tab_name"].lower().strip()

            #     print "data dumped :  ", dump_doc
            if "_id" in dump_doc:
                del dump_doc["_id"]
            print "\n inserted data successfully in mongo for company: " + dump_doc["company_name"].lower().strip() + "tab_name : ", dump_doc["tab_name"].lower().strip()
            # else:
            #     self.feedback_collection.update({"company_name": dump_doc["company_name"].lower().strip(), "tab_name" : dump_doc["tab_name"].lower().strip(), "id" : dump_doc["id"], "company_id" : dump_doc["company_id"]},{ "$push": { "feedback_text": dump_doc["feedback_text"] }})
            #     self.feedback_collection.update({"company_name": dump_doc["company_name"].lower().strip(), "tab_name" : dump_doc["tab_name"].lower().strip(), "id" : dump_doc["id"], "company_id" : dump_doc["company_id"]},{ "$set": { "upvote": dump_doc["upvote"], "downvote" : dump_doc["downvote"], "net_result" : dump_doc["net_result"] }})
            #     print "\n updated data successfully in mongo for company: " + dump_doc["company_name"].lower().strip() + "tab_name : ", dump_doc["tab_name"].lower().strip()
        except:
            print "\t\t Exception in updateFeedbackCollection: ", traceback.format_exc()

    def updateCompanyCollection(self, dump_doc):
        #mport pdb;pdb.set_trace()
        try:
            self.update_flag = False
            ict_update_flag = False
            data_list = self.company_db[self.mapping_dict[dump_doc["tab_name"].lower().strip()]].find({"company_id" : dump_doc["company_id"]})
            for data_dict in data_list:
                # print data_dict
                if "_id" in data_dict:
                    ref_id  = data_dict["_id"]
                    del data_dict["_id"]
                data_dict, ict_update_flag, dump_doc = self.SpecialCase(data_dict, dump_doc, ict_update_flag)
                # print "\n ict, research update_flag : ", ict_update_flag
                if not ict_update_flag:
                    # print "\n inside update flag other than ict and people : "
                    flatten_dict , dump_doc = self.flatten_dict(data_dict, dump_doc, "update_company_data", "#")
                # print "dump_doc : ",dump_doc
                # print "update_flag : ", self.update_flag

            # print "data : ", data
                if self.update_flag or ict_update_flag:
                    self.company_db[self.mapping_dict[dump_doc["tab_name"].lower().strip()]].update({"_id" : ref_id}, data_dict)
                    print "\n updated company collection successfully"
                    break
            # data is ready to dump in company collection
            #dump_doc is the next element of a list if exist else blank dict

        except Exception as e:
            print "\n Error in updateCompanyCollection : ", traceback.format_exc(), e
        return dump_doc

    def botFormatChanger(self, data_dict):
        try:
            mapping_dict = {
                "company_overview": "overview",
                "overview": "overview",
                "financial_overview": "finance",
                "finance": "finance",
                "strategy":"strategy",
                "ict":"ict",
                "people":"people",
                "recent_development":"recent_development",
                "geographical_presence":"geographic",
                "vendor":"vendor",
                "swot":"swot",
                "research" : "research"
            }
            dump_doc = {
                            "company_name" : "",
                            "tab_name" : "",
                            "id" : "",
                            "user_id":"",
                            "feedback_text" : "",
                            "upvote" : 0,
                            "downvote" : 0,
                            "net_result" : 0,
                            "source_name" : "",
                            "company_id" : "",
                            "sentiment" : 0,
                            "created_at" : time.time(),
                            "key_points": "",
                            "source": ""
                        }
            outer_keys = ["tab_name", "company_id", "feedback_text", "sentiment", "key_points", "source"]
            for key in data_dict:
                if key in outer_keys and key in dump_doc:
                    dump_doc[key] = data_dict[key]
                    if key == "tab_name":
                        dump_doc[key] = mapping_dict[data_dict[key]]
            dump_doc["user_id"] = data_dict["user_id"]
            flatten_dict, dump_doc = self.flatten_dict(data_dict["data"], dump_doc, "get_flatten_dict", "#")
            if dump_doc["company_id"]:
                dump_doc["company_name"] = base64.b64decode(dump_doc["company_id"]).split("_")[0]
            if data_dict["tab_name"] in ["recent_development"]:
                dump_doc["id"] = data_dict["id"]
        except Exception as e:
            print "\n Error in botFormatChanger : ", traceback.format_exc(), e
        return dump_doc

    def run(self, gearman_job, gearman_data):
        try:
            print "\n received call inside update_feedback_worker : "
            collection_name = ""
            flatten_dict = {}
            data_dict = json.loads(gearman_data.data)

            if "flag" not in data_dict:
                if "channel" in data_dict and data_dict["channel"] == "ui":
                    dump_doc = {
                                    "company_name" : "",
                                    "tab_name" : "",
                                    "id" : "",
                                    "feedback_text" : "",
                                    "upvote" : 0,
                                    "downvote" : 0,
                                    "net_result" : 0,
                                    "source_name" : "",
                                    "company_id" : "",
                                    "created_at" : time.time(),
                                    "user_id" : "",
                                    "sentiment" : 0,
                                    "key_points": "",
                                    "source": ""

                                }
                    data_to_send = {
                                    'query':"",
                                    'user': 'customer',
                                    "channel": "ui",
                                    "remote_ip": data_dict["remote_ip"],
                                    "_id" : data_dict["_id"],
                                    "uId" : data_dict["socket_id"],
                                    # "timestamp" : data_dict["timestamp"]
                                    "timestamp" : int(time.time()),
                                    "feedback_flag" : True
                                    }
                    check_keys = ["company_name", "feedback_text", "key_points", "source"]
                    flatten_dict, dump_doc = self.flatten_dict(data_dict["data"], dump_doc, "get_flatten_dict", "#")

                    dump_doc["net_result"] = int(dump_doc["upvote"]) - int(dump_doc["downvote"])
                    for key in data_dict["data"]:
                        if key in check_keys:
                            dump_doc[key] = data_dict["data"][key]
                            print("*******************************")
                            print("dump_doc: ", dump_doc)
                            print("***********************************")
                    dump_doc["user_id"] = data_dict["user_id"]
                    dump_doc["company_id"] = data_dict["_id"]
                    dump_doc.update({"redis_tab_name": dump_doc["tab_name"]})
                    if dump_doc["redis_tab_name"] =='research':
                        sub_tab = dump_doc.get('id','').split('_')[-1]
                        if sub_tab == "plantlocations" : sub_tab = 'locations'
                        if sub_tab == "financial" : sub_tab = 'financial_analysis'
                        if sub_tab in ["shareholdings","products"] : sub_tab = sub_tab[:len(sub_tab)-1]
                        dump_doc.update({"redis_tab_name": dump_doc["redis_tab_name"]+'_'+ sub_tab})
                    self.cache_db.deleteTabData(dump_doc["company_id"], dump_doc["redis_tab_name"])
                    del dump_doc["redis_tab_name"]
                    dump_doc = self.updateCompanyCollection(dump_doc)
                    self.gm_client.submit_job(str(self.config["feedback_reply"]), json.dumps(data_to_send), background = True)
                    print "\n call sent to feedback : ", data_to_send
                else:
                    dump_doc = self.botFormatChanger(data_dict)
                    print "\n dump doc for bot : ", json.dumps(dump_doc, indent = 4)
                    dump_doc.update({"redis_tab_name": dump_doc["tab_name"]})
                    if dump_doc["redis_tab_name"] =='research':
                        sub_tab = dump_doc.get('id','').split('_')[-1]
                        if sub_tab == "plantlocations" : sub_tab = 'locations'
                        if sub_tab == "financial" : sub_tab = 'financial_analysis'
                        if sub_tab in ["shareholdings","products"] : sub_tab = sub_tab[:len(sub_tab)-1]
                        dump_doc.update({"redis_tab_name": dump_doc["redis_tab_name"]+'_'+ sub_tab})
                    self.cache_db.deleteTabData(dump_doc["company_id"], dump_doc["tab_name"])
                    del dump_doc["redis_tab_name"]
                    dump_doc = self.updateCompanyCollection(dump_doc)
                self.updateFeedbackCollection(dump_doc)
                print "\n feedback dump: ", dump_doc

                # commented this call because we are receiving multiple calls from each tab's sender in bot
                # self.callWorker(dump_doc,data_dict)
            else:
                dump_doc = {
                                "company_name" : "",
                                "tab_name" : "",
                                "feedback_text" : "",
                                "company_id" : "",
                                "created_at" : time.time(),
                                "user_id" : "",
                                "sentiment" : -1,
                                "key_points": "",
                                "source": ""
                            }
                print "\n received data for tab feedback functionality : ", json.dumps(data_dict, indent = 4)
                if "tab_name" in data_dict and data_dict["tab_name"]:
                    data_dict["tab_name"] = data_dict["tab_name"].lower().strip()
                    data_dict["tab_name"] = "_".join(data_dict["tab_name"].split())

                for key in dump_doc:
                    if key in data_dict:
                        dump_doc[key] = data_dict[key]
                if "user_id" in data_dict:
                    dump_doc["user_id"] = int(data_dict["user_id"])

                print "\n data to dump for send feedback button : ", json.dumps(dump_doc, indent = 4)
                self.feedback_collection.insert_one(dump_doc)
                print "\n inserted data successfully in mongo for company : " + dump_doc["company_name"] + " for tab name : " + dump_doc["tab_name"].lower().strip()

        except Exception as e:
            print "\n Error in run : ", traceback.format_exc(), e
        return "1"

    def updateSharpointFdkColl(self, dump_doc):
        try:
            self.sharepoint_fdk_coll.insert_one(dump_doc)
            print "----------------------------------------------------------------------------"
            print "Inserted data successfully in mongo :: " + dump_doc["company_name"].lower().strip()
            print "----------------------------------------------------------------------------"
        except:
            print "Exception in updateSharpointFdkColl: ", traceback.format_exc()

    def updateSharepointScore(self,query_tokens_dict,feedback_dict,sentiment,company_name_tokens):
        sharepoint_dict = {}
        try:
            sharepoint_dict = self.sharepoint_fdk_score.find_one({"link": feedback_dict["link"]})
        except Exception:
            print "ERROR IN SHARE POINT SCORE RETEIVAL"
        if sharepoint_dict:
            for key_value in query_tokens_dict.items():
                if key_value[0] in sharepoint_dict["2_gram"]: sharepoint_dict["2_gram"][key_value[0]] += int(str(sentiment))
                elif key_value[1]:
                    alternative_approach_go_ahead = filter(lambda each_token : list(set(key_value[1]).intersection(set(each_token.split())).difference(set(company_name_tokens))), sharepoint_dict["2_gram"])
                    for each_token in alternative_approach_go_ahead: sharepoint_dict["2_gram"][each_token] += int(str(sentiment))
            self.sharepoint_fdk_score.update({"link": feedback_dict["link"]}, sharepoint_dict, upsert = True)
            print "DATABASE UPDATE"
        else:
            print "DATA NOT FOUND IN DATABASE"

    def genQueryUniGramTokens(self,tokens):
        tokens = tokens.decode("utf-8")
        tokens = re.sub(r"([\w].)([\~\!\@\#\$\%\^\&\*\(\)\-\+\[\]\{\}\/\"\'\:\;])([\s\w].)", "\\1 \\2 \\3", tokens)
        tokens = re.sub(r"\s+", " ", tokens)
        tokens = tokens.lower()
        return filter(lambda token: len(token) > 1 and token not in self.stop_words and token.isalpha() ,tokens.split(" "))

    def genTokens(self,sharepoint_feedback):
        comp_name_tokens = {"bi_gram":[],"uni_gram":[]}
        sel_query_token = {}
        query_tokens_dict = {}
        company_name_tokens = []
        try:
            query_tokens_dict["bi_gram"] = self.bi_grams_obj.create_list_str(sharepoint_feedback["query"])
            query_tokens_dict["uni_gram"] =  self.genQueryUniGramTokens(sharepoint_feedback["query"])
            if query_tokens_dict:
                # company_name = sharepoint_feedback.get("company_name","")
                company_id = sharepoint_feedback.get("company_id","")
                comp_name_from_id = base64.b64decode(company_id) if company_id else ""
                print "COMPANY NAME :::",comp_name_from_id
                if comp_name_from_id :
                    comp_name_tokens["bi_gram"] = self.bi_grams_obj.create_list_str(self.cln_obj.synonymsMatch(comp_name_from_id.split("_")[0]))
                    # comp_name_tokens["bi_gram"].extend(self.bi_grams_obj.create_list_str(company_name))
                    comp_name_tokens["uni_gram"] = self.genQueryUniGramTokens(self.cln_obj.synonymsMatch(comp_name_from_id.split("_")[0]))
                    company_name_tokens = list(set(np.concatenate(comp_name_tokens.values()))) if comp_name_tokens.values() else []
                    # comp_name_tokens["uni_gram"].extend(self.genQueryUniGramTokens(company_name))
                inter_step = dict(map(lambda key_val: (key_val[0] , filter(lambda word : word not in comp_name_tokens[key_val[0]],key_val[1])),query_tokens_dict.items()))
                sel_query_token = dict(map(lambda key : (key , filter(lambda value: value in key,inter_step["uni_gram"])),inter_step["bi_gram"]))
                already_sel = list(set(np.concatenate(sel_query_token.values()))) if sel_query_token.values() else []
                # sel_query_token.update(dict([ (val,[]) for val in inter_step["uni_gram"] if val and val not in already_sel]))
                sel_query_token.update(dict(filter(None,list(map(lambda val : (val,[val]) if val and val not in already_sel else "",inter_step["uni_gram"])))))
        except Exception:
            print "ERROR IN GENERATE TOKENS FROM COMPANY NAME",traceback.format_exc()
        return sel_query_token,company_name_tokens

    def sharepointFeedback(self, gearman_job , gearman_data):
        feedback_dict = {}
        sharepoint_feedback = json.loads(gearman_data.data)
        self.updateSharpointFdkColl(sharepoint_feedback)
        query_tokens_dict,company_name_tokens = self.genTokens(sharepoint_feedback)
        print "QUERY TOKENS ::",query_tokens_dict
        feedback_dict["link"] = sharepoint_feedback["hyper_link"]
        feedback_dict["id"] = sharepoint_feedback["id"]
        if query_tokens_dict:
            self.updateSharepointScore(query_tokens_dict,feedback_dict,sharepoint_feedback["sentiment"],company_name_tokens)
        else: print "NOTHING TO PROCEED"
        return json.dumps({})

    def callWorker(self, feedback_dict, data_object):
        try:
            socket_id = data_object.get("socket_id","")
            tab_name = feedback_dict.get("tab_name","")
            comp_data = []
            login_obj = {}
            query_details = {}
            timestamp = 0
            bot_redis_obj = redis.StrictRedis(host='localhost', port=6379, db=11)
            platform_redis_obj = redis.StrictRedis(host='localhost', port=6379, db=9)
            if socket_id and tab_name and tab_name in self.mapping_dict and int(data_object.get('sentiment',1)) == -1:
                if socket_id in bot_redis_obj.keys():
                    redis_data = json.loads(bot_redis_obj.get(socket_id))
                    comp_data = redis_data.get('company_dict',[])
                    query_details = redis_data.get('query_details',{})
                    timestamp = query_details.get('timestamp',0)
                if "LOGIN_REQ_OBJECTS" in platform_redis_obj.keys():
                    login_obj = json.loads(platform_redis_obj.get("LOGIN_REQ_OBJECTS"))
                req_obj_discover = pickle.loads(self.getPickleDumpsVal(login_obj.get("discover","")))
                req_obj_iv = pickle.loads(self.getPickleDumpsVal(login_obj.get("iv","")))
                req_obj_kable = pickle.loads(self.getPickleDumpsVal(login_obj.get("kable","")))
                req_obj_agent3 = pickle.loads(self.getPickleDumpsVal(login_obj.get("agent3","")))
                data_to_send = {
                    "company_data" : comp_data,
                    "req_obj_kable" : pickle.dumps(req_obj_kable), "req_obj_iv" : pickle.dumps(req_obj_iv),
                    "req_obj_discover" : pickle.dumps(req_obj_discover),
                    "req_obj_agent3" : pickle.dumps(req_obj_agent3),
                    "socket_id" : socket_id,
                    "channel":"SFB",
                    "classifier":tab_name,
                    "query":"downvote_feedback_call",
                    "timestamp": timestamp,
                    "ppt_flag": True,
                    "query_details": query_details
                }
                print "calling " + tab_name +" worker..."
                worker_name = str(self.bot_worker_name_config[tab_name])
                if tab_name in ["research_expansion","research_finance","research_locations","research_product","research_shareholding","research_technology"]:
                    worker_name = "tata_research_tab_reciever"
                self.gm_client.submit_job(worker_name, json.dumps(data_to_send), background = True)
        except Exception, e:
            print "Error in callWorker:\n", traceback.format_exc(), e

    def getPickleDumpsVal(self, value):
        if not value:
            value = pickle.dumps("")
        return value

if __name__ == '__main__':
    obj = UpdateFeedback()
    obj.gearman_worker.work()
