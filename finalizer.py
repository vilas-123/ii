import gearman
import json
import requests
import time
import traceback
import redis
import pycountry
import re
from helper.multijob import Multitasker
from common.mongo_get_store import MongoGetStore
from tatabot.worker.set_default_company import SetDefaultCompany
from common.get_proxy import GetProxyClass
import pickle
import os
from fuzzywuzzy.fuzz import ratio as similarity_ratio
from helper.cleaner import Cleaner
from pymongo import MongoClient
from copy import deepcopy
import base64
from helper.search_results_merger import SearchResultMerger
from socketIO_client import SocketIO
socketIO = SocketIO('localhost', 9054, transports=['websocket'])

class Finalizer(object):

    def __init__(self, ):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        with open("tatabot/worker_name.config","r") as config_file:
            self.worker_name_bot = json.load(config_file)
        with open("./common/empty_comp_dict.json") as f:
            self.empty_comp_dict = json.load(f)

        self.proxy_dict = GetProxyClass().getProxy()
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["finalizer"]), self.main)
        self.gm_worker.register_task(str(self.config["feedback_reply"]),self.feedbackCall)
        self.gm_worker.register_task(str(self.config["refresh_call"]),self.refreshCall)
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=9)
        self.req_obj_discover = ""
        self.req_obj_iv = ""
        self.req_obj_kable = ""
        self.req_obj_agent3 = ""
        self.cln_obj = Cleaner()
        self.multitask_obj = Multitasker()
        self.default_company_obj = SetDefaultCompany()
        self.search_results_merger = SearchResultMerger()
        self.ttl = 88000
        self.mongo_obj = MongoGetStore()
        with open("helper/companies_dict.json") as check_company_file:
            self.check_company_dict = json.load(check_company_file)
        with open("helper/companylist.json") as check_company_file2:
            self.check_company_uk = json.load(check_company_file2)
        self.checkLoginObj()
        self.display_company_options = True

        ###############testing################
        # self.mongo_client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        # self.mongo_db = self.mongo_client["tata_company_data"]
        # self.testing_collection = self.mongo_db["new_algo_in_flow_January_NEW_DB_2"]
        # self.ref_dict = {
        # "missed":0,
        # "correct":0,
        # "wrong":0,
        # "bad-catch":0
        # }


    def feedbackCall(self, gjob, gdata):
        try :
            json_data = json.loads(gdata.data)
            print "data in feedback call",json_data
            self.loadrunner(json_data)
        except Exception:
            print "\n Error in feedbackCall : ", traceback.format_exc()

        return json.dumps({})

    def refreshCall(self, gjob, gdata):
        try :
            print "\n inside refresh call",
            json_data = json.loads(gdata.data)
            print "\n data in refresh call : ",json_data
            self.loadrunner(json_data)
        except Exception:
            print "\n Error in refreshCall : ", traceback.format_exc()
        return json.dumps({})


    def main(self, gjob, gdata):
        try:
            self.checkLoginObj()
            json_data =  json.loads(gdata.data)
            socket_ID = json_data["uId"]
            channel = json_data.get("channel","")
            print "====="*4
            print "Query: ", json_data.get("query","COMPANY SELECTED")
            # ####TESTING#########
            # with open("changed_query_mapping.json","r") as fr:
            #     query_mapping = json.load(fr)
            # json_data["query"] = query_mapping.get(json_data["query"],json_data["query"])
            # testing_flag = False
            ####end#############
            print "====="*4
            company_suggestions = json_data.get("company_suggestions",False)
            returnResult = {"returnvalue":[],"sessionId":socket_ID, "select_req": False}
            returnvalue = []
            companies_list = json_data.get("companies_list",[])
            company_name_list = list(set(map(lambda x:x["search_name"], companies_list)))
            results = json_data["results"]
            returnResult = json_data["returnResult"]
            print "SUGGESTION: ", company_suggestions
            if "_id" not in json_data:
                if not company_suggestions:
                    if not results:
                        reference_results = [] # need to remove this completely
                        for company_dict in companies_list:
                            company_search_results = self.searchResults(company_dict, json_data)
                            company_search_results = self.mongo_obj.getSortedResults(company_search_results)
                            matched_search_dict = self.get_matched_dict(company_dict, company_search_results)
                            self.mongo_obj.save_company_dict(matched_search_dict)
                            if matched_search_dict["id"] not in map(lambda x:x["id"], results):
                                results.append(matched_search_dict)
                            if self.display_company_options:
                                other_results = [i for i in company_search_results if i["id"] != matched_search_dict["id"]]
                                other_results = self.mongo_obj.getDistinctResults(other_results, company_dict["search_name"])
                                reference_results.extend(other_results)
                            self.mongo_obj.storeCompanyList(company_dict["search_name"], company_search_results, json_data)
                        if self.display_company_options:
                            reference_results = {i["id"]:i for i in reference_results}.values()
                            for i in reference_results:
                                if i["id"] not in map(lambda x:x["id"], results):
                                    results.append(i)

                    results.extend(json_data['intermediate_results'])
                    self.redis_obj.setex(socket_ID, self.ttl, json.dumps(results))
                    data = {}
                    if results and channel not in ["SFB","sfb_online"]: #disable channel condition for testing
                        data = {"company_dict":[], "company_name":"", "searched_company":[], "query_details":{"user_id":json_data.get("user_id",0)}}
                        data["searched_company"] = results
                        # data = self.default_company_obj.setDefaultCompany([json_data['query']], company_name_list, data)
                        data["company_dict"].append(results[0])
                        if data["company_dict"] and company_name_list:
                            ########testing part#############
                            # testing_flag = True
                            # self.testing(json_data, data, company_name_list)
                            ############ end ################
                            default_company = data["company_dict"][0]
                            json_data["_id"] = default_company["id"]
                            self.loadrunner(json_data)
                            returnResult["select_req"] = True
                            returnResult["returnvalue"] = returnvalue

                    elif not results and channel not in ["SFB","sfb_online"]:
                        coverage_data= {'query':json_data.get('query',''),'channel' : 'ui'}
                        if json_data['uId'] == 'TESTING_COMP_SEARCH_FLOW' :
                            coverage_data['channel'] ='coverage'
                            coverage_data['source_file_name'] = json_data.get("source_file_name","")
                        self.gm_client.submit_job('tata_coverage_mongo_operations', json.dumps(coverage_data), background= True)
                    self.identifyFailed(json_data, data)
                # if not testing_flag:
                #     self.testing(json_data, {}, [])

            else:
                redis_data = json.loads(self.redis_obj.get(json_data["uId"]))
                comp_data = filter(lambda x:x["id"] == json_data["_id"],redis_data)
                if comp_data:
                    self.sendSelectedCompany(comp_data[0],socket_ID)
                    company_name_list = list(set(map(lambda x:x["search_term"], comp_data)))
                    if company_name_list and channel not in ["SFB","sfb_online"]:
                        self.default_company_obj.saveCompanySuggestions(company_name_list, comp_data[0], json_data.get("user_id",0))
                returnResult["returnvalue"] = returnvalue
                self.loadrunner(json_data)
                returnResult["select_req"] = True
        except Exception as e:
            print e, traceback.format_exc()

        if "processor_data" in json_data:
            json_data["searched_results"] = results
            self.gm_client.submit_job(str(self.worker_name_bot["chatworker_bot_processor"]), json.dumps(json_data), background = True)
        if results and channel == "outlook_notification":
            json_data["company_details"] = self.getCompData(json_data)
            print json_data["company_details"], "\n", "*"*50
            json_data.update({"search_flag":False,"update_flag":True})
            self.gm_client.submit_job(str(self.worker_names["outlook_company_information_worker"]), json.dumps(json_data), background = True)
        else:
            if not json_data.get("comp_select_from_list",False): #not to show empty result msg in case of selecting company from list of options
                socketIO.emit("platform_return_data", returnResult)

        return json.dumps({})

    def getCompData(self, json_data):
        redis_data = json.loads(self.redis_obj.get(json_data["uId"]))
        comp_data = filter(lambda x:x["id"] == json_data["_id"],redis_data)
        if comp_data:
            return comp_data
        else:
            return []

    def searchResults(self, sfdc_dict, json_data):
        search_name = sfdc_dict["search_name"]
        print "in searchResults"
        a = time.time()

        search_name_results = {source: results.get(search_name,[]) for source, results in json_data["search_resources"].items()}
        merged_results = self.search_results_merger.mergeAllSources(search_name_results)
        print "time ====>", time.time()-a

        for company_dict in merged_results:
            for keys, default_value in self.empty_comp_dict.items():
                if keys not in company_dict:
                    company_dict[keys] = default_value
            if not company_dict["ticker"]:
                company_dict["ticker"] = self.tickerFinder(company_dict["stripped_name"])
            if "id" not in company_dict:
                company_dict["id"] = base64.b64encode(company_dict["company_name"].strip().lower() + "_" + company_dict["city"].strip().lower() + "_" + company_dict["country"].strip().lower())
            if company_dict["site_link"].get("sfdc",{}):
                del company_dict["site_link"]["sfdc"]
        print "leaving searchResults"
        return merged_results

    def get_matched_dict(self, sfdc_dict, search_results):
        final_dict = {}
        SFAccounts_Name = sfdc_dict['SFAccounts_Name']
        company_name = sfdc_dict['company_name'].strip().lower()
        search_term = sfdc_dict['search_name'].strip().lower()
        country_present_name = self.cln_obj.synonymsMatch(company_name, True, country_flag=False)
        stripped_name = sfdc_dict['stripped_name'].strip().lower()
        priority_dict = {
            "company_name": [],
            "SFAccounts_Name": [],
            "country_present_stripped":[],
            "headquarter": [],
            "stripped_name": []
            }
        priority_order = ["company_name","SFAccounts_Name","country_present_stripped","headquarter","stripped_name"]
        kable_ict_all = self.mongo_obj.client["tata_crawlers_data"]["kable_ict"]
        for search_dict in search_results:
            search_company_name = self.cln_obj.synonymsMatch(search_dict["company_name"])
            if company_name == search_company_name:
                priority_dict["company_name"].append(search_dict)
            if SFAccounts_Name.strip().lower() == search_dict["company_name"].strip().lower():
                priority_dict["SFAccounts_Name"].append(search_dict)
            if country_present_name == self.cln_obj.synonymsMatch(search_company_name, True, country_flag=False):
                priority_dict["country_present_stripped"].append(search_dict)
            if search_dict["site_link"].get("kable",""):
                mongo_data = kable_ict_all.find_one({"kable_id":search_dict["site_link"]["kable"]})
                if mongo_data and mongo_data.get("ict_data",{}) and ("P_Subsidary" in mongo_data["ict_data"].keys() or "P_ParentCompany" not in mongo_data["ict_data"].keys()):
                    priority_dict["headquarter"].append(search_dict)
            if (stripped_name == search_dict["stripped_name"].strip().lower() if stripped_name else ""):
                priority_dict["stripped_name"].append(search_dict)

        if country_present_name == stripped_name: priority_order.remove("country_present_stripped")
        if company_name == stripped_name: priority_order.remove("company_name")
        if SFAccounts_Name.strip().lower() == stripped_name: priority_order.remove("SFAccounts_Name")
        for key in priority_order:
            if priority_dict[key]:
                print "\t\tMatched via ", key
                final_dict = deepcopy(priority_dict[key][0])
                break

        # priority_values = {i["id"]:i for i in sum(priority_dict.values(),[])}.values()
        # priority_values = self.mongo_obj.getSortedResults(priority_values, need_score=True) if priority_values else {}
        # if priority_values:
        #     final_dict = priority_values[0]
        #     max_score = max(map(lambda x:x.get('sorting_score',0), priority_values))
        #     max_score_kable_docs = filter(lambda x:x.get('sorting_score',0) == max_score and x["site_link"].get("kable",""), priority_values)
        #     if max_score and len(max_score_kable_docs) > 1:
        #         print "Same score more than 1 dict.. analysing..."
        #         max_revenue_info = {kable_dict["site_link"]["kable"]: float(kable_ict_all.find_one({"kable_id":kable_dict["site_link"]["kable"]}).get("ict_data",{}).get("P_RevenuUSDMillion",0)) if kable_ict_all.find_one({"kable_id":kable_dict["site_link"]["kable"]}) else 0 for kable_dict in max_score_kable_docs}
        #         best_kable_id = sorted(max_revenue_info,key=max_revenue_info.get, reverse=True)[0]
        #         final_dict = deepcopy(filter(lambda x:x["site_link"]["kable"] == best_kable_id, max_score_kable_docs)[0])
        #     final_dict.pop("sorting_score",0)

        if not final_dict:
            print "========> Generating default dict..."
            final_dict = deepcopy(self.empty_comp_dict)
            final_dict["ticker"] = self.tickerFinder(stripped_name if stripped_name else company_name)
            final_dict["company_name"] = SFAccounts_Name
            final_dict["stripped_name"] = stripped_name if stripped_name else company_name
            final_dict["search_term"] = search_term

        final_dict["SFAccounts_Name"] = SFAccounts_Name
        final_dict["SFAccounts_Id"] = sfdc_dict["SFAccounts_Id"]
        if final_dict["site_link"].get("sfdc",{}): del final_dict["site_link"]["sfdc"]
        if "id" not in final_dict:
            final_dict["id"] = base64.b64encode(final_dict["company_name"].strip().lower() + "_" + final_dict["city"].strip().lower() + "_" + final_dict["country"].strip().lower())
        return final_dict

    def tickerFinder(self, valz):
        ticker = ""
        try:
            with open("helper/ticker/"+valz.strip()[0].upper()+".json") as comp_name_file:
                comp_name_list = json.load(comp_name_file)
        except Exception as file_not_found:
            print file_not_found
        else:
            func1 = similarity_ratio
            valz = self.cln_obj.synonymsMatch(valz.lower(), True)
            filtered_match_list = map(lambda x: (func1(x.lower(),valz), x), comp_name_list.keys())
            highest_val = max(filtered_match_list,key = lambda x:x[0])
            # print "highest possible match in ticker json", highest_val
            if highest_val[0] > 85:
                try:
                    ticker = ",".join(comp_name_list[highest_val[1]][0])
                except Exception:
                    ticker = ""
        return ticker

    def sendSelectedCompany(self, comp_data, socket_ID):
        selected_comp = {k:v for k,v in comp_data.items() if k in ["city","country","id","company_name"]}
        selected_comp["socket_id"] = socket_ID
        if comp_data.get("SFAccounts_Name",""):
            selected_comp["SFAccounts_Name"] = comp_data["SFAccounts_Name"]
        socketIO.emit("set_default_company", selected_comp)

    def loadrunner(self, json_data):
        print "*****"*10
        # print json_data
        print "*****===="*10
        if json_data.get("url_id") in self.redis_obj.keys():
            redis_data = json.loads(self.redis_obj.get(json_data["url_id"]))
            comp_data = filter(lambda x:x["id"] == json_data["_id"],redis_data)
        elif json_data.get("uId") in self.redis_obj.keys():
            redis_data = json.loads(self.redis_obj.get(json_data["uId"]))
            comp_data = filter(lambda x:x["id"] == json_data["_id"],redis_data)
        elif json_data.get("_id"):
            comp_data = [self.mongo_obj.getCompanyDict(json_data["_id"])]

        self.sendSelectedCompany(comp_data[0],json_data["uId"])
        print json.dumps(comp_data, indent = 4)
        req_obj_kable = pickle.dumps(self.req_obj_kable )
        req_obj_iv = pickle.dumps(self.req_obj_iv)
        req_obj_discover = pickle.dumps(self.req_obj_discover)
        req_obj_agent3 = pickle.dumps(self.req_obj_agent3)
        # if comp_data:
        #     generate_id_string = comp_data[0]["company_name"] + "_" + comp_data[0]["city"] + "_" + comp_data[0]["country"]
        #     company_id = base64.b64encode(generate_id_string)
        #     comp_data[0]["id"] = company_id

        # if json_data.get("feedback_flag", False): found_flag, ppt_name, ppt_link = False,'',''
        # else : found_flag, ppt_name, ppt_link = self.checkPptInFolder(comp_data)
        found_flag = False
        data_to_send = {
                        "user_id":json_data.get("user_id",1),
                        "company_data" : comp_data,
                        "req_obj_kable" : req_obj_kable,
                        "req_obj_iv" : req_obj_iv,
                        "req_obj_discover" : req_obj_discover,
                        "req_obj_agent3": req_obj_agent3,
                        "socket_id" : json_data["uId"],
                        "channel":json_data["channel"],
                        "timestamp" : str(json_data["timestamp"]),
                        "ppt_found" : found_flag,
                        "feedback_flag" : json_data.get("feedback_flag", False),
                        "query" : json_data.get("query","")
                        }
        if json_data['uId'] == 'TESTING_COMP_SEARCH_FLOW':
            data_to_send['company_coverage'] = True
            data_to_send['source_file_name'] = json_data.get("source_file_name","")
        comp_name_gen = self.pptNameCreator(comp_data[0]["company_name"])
        # mongo_obj = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        # db = mongo_obj[str(self.config["mongo_data_dump_db"])]["ppt_company_list"]
        # if not db.find_one(dict(company_name = comp_name_gen)):
        #     db.insert_one(dict(company_name = comp_name_gen, original_company_name = comp_data[0]["company_name"], ppt_name = str(json_data["timestamp"]).replace(".","")))
        # mongo_obj.close()
        channel = json_data.get("channel","")
        if channel not in ["SFB","sfb_online"]:#channel != "SFB" :
            # self.gm_client.submit_job(str(self.worker_names["source_caller"]), json.dumps(data_to_send), background= True)
            self.gm_client.submit_job(str(self.worker_names["overview"]), json.dumps(data_to_send), background = True)
            self.gm_client.submit_job(str(self.worker_names["swot"]), json.dumps(data_to_send), background = True)
            self.gm_client.submit_job(str(self.worker_names["recent_development"]), json.dumps(data_to_send), background = True)
            self.gm_client.submit_job(str(self.worker_names["geographic"]), json.dumps(data_to_send), background = True)
            self.gm_client.submit_job(str(self.worker_names["finance"]), json.dumps(data_to_send), background = True)
            self.gm_client.submit_job(str(self.worker_names["ict"]), json.dumps(data_to_send), background = True)
            self.gm_client.submit_job(str(self.worker_names["people"]), json.dumps(data_to_send), background = True)
            self.gm_client.submit_job(str(self.worker_names["strategy"]), json.dumps(data_to_send), background = True)
            self.gm_client.submit_job(str(self.worker_names["client_relation"]), json.dumps(data_to_send), background = True)
            self.gm_client.submit_job(str(self.worker_names["vendor"]), json.dumps(data_to_send), background = True)
            self.gm_client.submit_job(str(self.worker_names["research_tab_reciever"]), json.dumps(data_to_send), background = True)
            self.gm_client.submit_job("lsi_wmd_worker_sharepoint", json.dumps(data_to_send), background = True);
            self.gm_client.submit_job(str(self.worker_names["heatmap"]), json.dumps(data_to_send), background=True)
            print "<<====== Background call to all tab workers...!! ======>>"
            if json_data['uId'] == 'TESTING_COMP_SEARCH_FLOW':
                # self.call_top_companies(json_data,data_to_send)
                pass
        # if found_flag and ppt_link:
        #     socketIO.emit("tata_ppt",dict(path = "http://" + self.config["serverip"] + ":7054" + ppt_link, sId = data_to_send["socket_id"]))
        #     print "ppt :: ", ppt_link

    def call_top_companies(self, json_data, data_to_send):
        try:
	    print "Geting Top 5 companies"
            top_five_companies = []
            if json_data.get("uId") in self.redis_obj.keys():
                redis_data = json.loads(self.redis_obj.get(json_data["uId"]))
                top_five_companies = filter(lambda x:x["id"] != json_data["_id"],redis_data)[:5]
            for company_dict in top_five_companies:
                print "\tCalling.. ", company_dict["company_name"]
                data_to_send["company_data"] = [company_dict]
                self.gm_client.submit_job(str(self.worker_names["overview"]), json.dumps(data_to_send), background = True)
                self.gm_client.submit_job(str(self.worker_names["swot"]), json.dumps(data_to_send), background = True)
                self.gm_client.submit_job(str(self.worker_names["recent_development"]), json.dumps(data_to_send), background = True)
                self.gm_client.submit_job(str(self.worker_names["geographic"]), json.dumps(data_to_send), background = True)
                self.gm_client.submit_job(str(self.worker_names["finance"]), json.dumps(data_to_send), background = True)
                self.gm_client.submit_job(str(self.worker_names["ict"]), json.dumps(data_to_send), background = True)
                self.gm_client.submit_job(str(self.worker_names["people"]), json.dumps(data_to_send), background = True)
                self.gm_client.submit_job(str(self.worker_names["strategy"]), json.dumps(data_to_send), background = True)
                self.gm_client.submit_job(str(self.worker_names["client_relation"]), json.dumps(data_to_send), background = True)
                self.gm_client.submit_job(str(self.worker_names["vendor"]), json.dumps(data_to_send), background = True)
                self.gm_client.submit_job(str(self.worker_names["research_tab_reciever"]), json.dumps(data_to_send), background = True)
                self.gm_client.submit_job("lsi_wmd_worker_sharepoint", json.dumps(data_to_send), background = True);
                self.gm_client.submit_job(str(self.worker_names["heatmap"]), json.dumps(data_to_send), background=True)
        except Exception as e:
            print "Error in call_top_companies:\n", traceback.format_exc(),e

    def pptNameCreator(self,pptName):
        pptName = re.sub(r'[^A-Za-z0-9 ]',r'_',pptName)
        # pptName = re.sub(r'\s',r'',pptName)
        return pptName

    def checkPptInFolder(self, comp_data):
        found_ppt = False
        ppt_name = ""
        ppt_link=''
        company_id = comp_data[0]["id"]
        # mongo_obj = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        if self.config["mongo_security_flag"]:
            mongo_obj = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        else:
            mongo_obj = MongoClient()
        db = mongo_obj[str(self.config["mongo_data_dump_db"])]["ppt_company_list"]
        mongo_doc = db.find_one({"company_id":company_id})
        mongo_obj.close()
        if mongo_doc:
            ppt_path = "web/docs/All/"+company_id
            if not os.path.exists(ppt_path) : os.makedirs(ppt_path)
            if str(mongo_doc["ppt_name"])+".pptx" in os.listdir(ppt_path+"/") and time.time() - mongo_doc["timestamp"] < 86400:
                found_ppt = True
                ppt_name = mongo_doc["ppt_name"]
                ppt_link = '/docs/All/'+company_id +"/"+ str(mongo_doc["ppt_name"])+".pptx"
            else:
                _ = db.delete_one({"company_id":company_id})
            if not os.listdir(ppt_path+"/"):
                os.rmdir(ppt_path)
        return found_ppt, ppt_name, ppt_link

    def identifyFailed(self, json_data, data):
        try:
            if json_data["channel"].strip().lower() == "ui" and json_data['uId'] != 'TESTING_COMP_SEARCH_FLOW':
                company_dict = data.get("company_dict",[])
                sql_data = {
                    "qid": json_data["qid"],
                    "company":"",
                    "city":"",
                    "country":"",
                    "flag": True
                    }
                if company_dict:
                    sql_data["company"] = company_dict[0]["company_name"]
                    sql_data["country"] = company_dict[0]["country"]
                    sql_data["city"] = company_dict[0]["city"]
                    sql_data["flag"] = False
                socketIO.emit("update_query_bot", sql_data)
                print "===> Failed Query: ", sql_data["flag"]
        except Exception as e:
            print "Error in identifyFailed:\n", traceback.format_exc(),e

    def getPickleDumpsVal(self, value):
        if not value:
            value = pickle.dumps("")
        return value

    def checkLoginObj(self):
        login_obj = {}
        if "LOGIN_REQ_OBJECTS" in self.redis_obj.keys():
            login_obj = json.loads(self.redis_obj.get("LOGIN_REQ_OBJECTS"))

            self.req_obj_discover = pickle.loads(self.getPickleDumpsVal(login_obj.get("discover","")))
            self.req_obj_iv = pickle.loads(self.getPickleDumpsVal(login_obj.get("iv","")))
            self.req_obj_kable = pickle.loads(self.getPickleDumpsVal(login_obj.get("kable","")))
            self.req_obj_agent3 = pickle.loads(self.getPickleDumpsVal(login_obj.get("agent3","")))

        self.gm_client.submit_job(str(self.config["login_request"]), json.dumps({}), background= True)

    # def testing(self,json_data, data, company_name_list):
    #     with open("Accenture/query_list_with_company.json") as fr:
    #         query_dict = json.load(fr)
    #     with open("Accenture/queries_31Oct.json") as fr1:
    #         query_dict_31Oct = json.load(fr1)
    #     query_dict.update(query_dict_31Oct)
    #     selected_comp =  [i["company_name"] for i in data.get("company_dict","")]
    #     pattern = r'\b'+r"\b|\b".join(company_name_list)+r'\b'
    #     print pattern
    #     result_value = ""
    #     matched_comp_list =  [res["company_name"] for res in data.get("searched_company",[]) if re.search(pattern,res["company_name"])]
    #     query_comp = query_dict[json_data["query"]]
    #     org_query_comp = deepcopy(query_comp)
    #     if matched_comp_list and query_comp:
    #         for company in matched_comp_list:
    #             # if query_comp:
    #             query_comp = [i.split()[0].strip().lower() for i in query_comp if i.split()]
    #             # if re.findall(r'\b' + '|'.join(query_comp) + r'\b',company):
    #             company = company.lower().strip()
    #             if company.startswith(tuple(query_comp)):
    #                 result_value = "correct"
    #                 break
    #         if not result_value:
    #             result_value = "wrong"
    #             # else:
    #             #     result_value = "bad-catch"
    #     elif matched_comp_list and not query_comp:
    #         result_value = "bad-catch"
    #     elif query_comp and not matched_comp_list:
    #         result_value = "missed"
    #     else:
    #         result_value = "correct"
    #     if not company_name_list:
    #         if query_comp:
    #             result_value = "missed"
    #         else:
    #             result_value = "correct"
    #     matched_data_without_filter = [i["company_name"] for i in data.get("searched_company",[]) ]
    #     print json.dumps(matched_comp_list,indent=4)
    #     result_dict = {
    #         "query": json_data['query'],
    #         "company": org_query_comp,
    #         "matched_data": matched_comp_list,
    #         "matched_data_without_filter": matched_data_without_filter,
    #         "same_matched_list": len(matched_data_without_filter) == len(matched_comp_list),
    #         "diff_matched_list": list(set(matched_data_without_filter) - set(matched_comp_list)),
    #         "selected_comp": selected_comp,
    #         "result_value": result_value
    #         }
    #     result_dict, removed_options = self.checkCityComp(json_data, result_dict)
    #     print "===>", result_dict.get("asked_question",False), removed_options
    #     # print json.dumps(result_dict, indent=4)
    #     self.testing_collection.insert(result_dict)
    #     if self.testing_collection.find().count() == 1:
    #         import pdb; pdb.set_trace()
    #     self.ref_dict[result_dict["result_value"]] += 1
    #     print json.dumps(self.ref_dict, indent=4)
    #
    #     # with open("query_result.json","r") as fr:
    #     #     query_res_log = json.load(fr)
    #     # query_res_log.append(result_dict)
    #     # with open("query_result.json","w") as fw:
    #     #     json.dump(query_res_log, fw, indent=4)
    #     print "---------"*15
    #
    # def checkCityComp(self, json_data, response):
    #     with open("tatabot/helper/big_population_cities.json") as fr:
    #         big_cities = json.load(fr)
    #     mongo_obj = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
    #     db = mongo_obj["tata_company_data"]
    #     city_comp_collection = db["tata_comp_city_resolution"]
    #     removed_options = []
    #     common_city_comp = list(set(json_data['company_name']).intersection(big_cities))
    #     print "common_city_comp ==>", common_city_comp
    #     if common_city_comp and len(common_city_comp) == 1:
    #         common_entity = common_city_comp[0].strip().lower()
    #         matched_document = city_comp_collection.find_one({"name":common_entity})
    #         if not matched_document:
    #             response["asked_question"] = True
    #         elif matched_document["city"]:
    #             removed_options = [i for i in json_data["searched_results"] if i["search_term"].strip().lower() != common_entity]
    #     return response, removed_options

if __name__ == '__main__':
    obj = Finalizer()
    print "finalizer listening..."
    obj.gm_worker.work()
