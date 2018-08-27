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
            json_data =  json.loads(gdata.data)
            socket_ID = json_data["uId"]
            channel = json_data.get("channel","")
            # user_id = json_data.get("user_id",1)
            print "====="*4
            print json_data.get("query","COMPANY SELECTED")
            # import pdb; pdb.set_trace()
            # ####TESTING#########
            # with open("changed_query_mapping.json","r") as fr:
            #     query_mapping = json.load(fr)
            # json_data["query"] = query_mapping.get(json_data["query"],json_data["query"])
            # testing_flag = False
            ####end#############
            print "====="*4
            company_suggestions = json_data.get("company_suggestions",False)
            returnResult = {"returnvalue":[],"sessionId":socket_ID, "select_req" : False}
            returnvalue = []
            company_name_list = json_data.get("company_name",[])
            results = json_data["results"]
            returnResult = json_data["returnResult"]
            self.req_obj_kable = pickle.loads(json_data["req_objects"]["req_obj_kable"])
            self.req_obj_iv = pickle.loads(json_data["req_objects"]["req_obj_iv"])
            self.req_obj_discover = pickle.loads(json_data["req_objects"]["req_obj_discover"])
            self.req_obj_agent3 = pickle.loads(json_data["req_objects"]["req_obj_agent3"])
            print "SUGGESTION: ", company_suggestions
            if "_id" not in json_data:
                if not company_suggestions:
                    if not results:
                        for company_name in company_name_list:
                            current_result = self.searchResults(company_name, json_data)
                            # current_result = [res for res in current_result if "city" in res and res.get("search_term","").lower().strip() == company_name.lower().strip()]
                            for comp_data in current_result:
                                generate_id_string = comp_data["company_name"] + "_" + comp_data["city"] + "_" + comp_data["country"]
                                company_id = base64.b64encode(generate_id_string)
                                comp_data["id"] = company_id
                            current_result = self.mongo_obj.getDistinctResults(current_result, company_name)
                            if not current_result:
                                print "No search result found from structures sources. Generating default company dict..."
                                try:
                                    # original_query = json_data["query"]
                                    current_result = self.generateDefaultCompDict(current_result, company_name)
                                    print "default company dict\n", current_result
                                except Exception as err1:
                                    print "Exception in defaultcomapny maker", err1
                            current_result = self.mongo_obj.getSortedResults(current_result)
                            self.mongo_obj.storeCompanyList(company_name, current_result, json_data)
                            results.extend(current_result)
                    results.extend(json_data['intermediate_results'])
                    if len(company_name_list)>1:
                        results = {comp_dict['id']:comp_dict for comp_dict in results}.values()
                        results = self.mongo_obj.getSortedResults(results)
                    self.redis_obj.setex(socket_ID, self.ttl, json.dumps(results))
                    data = {}
                    if results and channel not in ["SFB","sfb_online"]: #disable channel condition for testing
                        data = {"company_dict":[], "company_name":"", "searched_company":[], "query_details":{"user_id":json_data.get("user_id",0)}}
                        data["searched_company"] = results
                        # data = self.default_company_obj.setDefaultCompany(company_name_list, company_name_list, data)
                        data = self.default_company_obj.setDefaultCompany([json_data['query']], company_name_list, data)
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
                            default_company["resolved_company_name"] = "#@#".join(company_name_list)

                    elif not results and channel not in ["SFB","sfb_online"]:
                        coverage_data= {'query':json_data.get('query',''),'channel' : 'ui'}
                        if json_data['uId'] == 'TESTING_COMP_SEARCH_FLOW' :
                            coverage_data['channel'] ='coverage'
                            coverage_data['source_file_name'] = json_data.get("source_file_name","")
                        self.gm_client.submit_job('tata_coverage_mongo_operations', json.dumps(coverage_data), background= True)
                    self.identifyFailed(json_data, data)
                # if not testing_flag:
                #     self.testing(json_data, {}, [])
                req_obj_kable = pickle.dumps(self.req_obj_kable )
                req_obj_iv = pickle.dumps(self.req_obj_iv)
                req_obj_discover = pickle.dumps(self.req_obj_discover)
                req_obj_agent3 = pickle.dumps(self.req_obj_agent3)

                returnResult["req_objects"] = dict(kable = req_obj_kable,
                                                   discover = req_obj_discover,
                                                   iv = req_obj_iv,
                                                   agent3 = req_obj_agent3)

            else:
                resolved_company_name = json_data.get("resolved_company_name","")
                resolved_comname_list = resolved_company_name.split("#@#")
                redis_data = json.loads(self.redis_obj.get(json_data["uId"]))
                comp_data = filter(lambda x:x["id"] == json_data["_id"],redis_data)
                if comp_data:
                    comp_data[0]["resolved_company_name"] = resolved_company_name
                    self.sendSelectedCompany(comp_data[0],socket_ID)

                    if resolved_company_name and channel not in ["SFB","sfb_online"]:
                        self.default_company_obj.saveCompanySuggestions(resolved_comname_list, comp_data[0], json_data.get("user_id",0))
                returnResult["returnvalue"] = returnvalue
                self.loadrunner(json_data)
                returnResult["select_req"] = True
        except Exception as e:
            print e, traceback.format_exc()


        if "processor_data" in json_data:
            json_data["searched_results"] = results
            self.gm_client.submit_job(str(self.worker_name_bot["chatworker_bot_processor"]), json.dumps(json_data), background = True)
        if results and channel == "outlook_notification" :
            json_data["company_details"] = self.getCompData (json_data)
            print json_data["company_details"], "\n", "*"*50
            json_data.update({"search_flag":False,"update_flag":True})
            self.gm_client.submit_job(str(self.worker_names["outlook_company_information_worker"]), json.dumps(json_data), background = True)
        else:
            if not json_data.get("comp_select_from_list",False): #not to show empty result msg in case of selecting company from list of options
                socketIO.emit("platform_return_data", returnResult)
        return json.dumps({})

    def mergeOtherSources(self, kable_iv, all_source_data, merged_sources, user_company_name):
        rest_keys = list(set(all_source_data.keys())-set(merged_sources))
        other_list = []
        if not kable_iv and rest_keys:
            res_num_dict = {key:len(val) for key, val in all_source_data.items() if key in rest_keys}
            most_data_key = sorted(res_num_dict, key=len)[0]
            kable_iv = all_source_data[most_data_key]
            [ i.update({ "site_link": {most_data_key : i["site_link"]}}) for i in kable_iv ]
            rest_keys.remove(most_data_key)
        for each in rest_keys:
            for dct in all_source_data[each]:
                update_flag = False
                stripped_name = self.cln_obj.synonymsMatch(dct["stripped_name"].lower(), True)
                company_name = dct["company_name"]
                site_link = dct["site_link"]
                ticker_name = dct["ticker"]
                for searched_dct in kable_iv:
                    stripped_similarity = similarity_ratio(stripped_name.lower(), searched_dct["stripped_name"].lower())
                    company_name_similarity = similarity_ratio(company_name.lower(), searched_dct["company_name"].lower())
                    if ((stripped_similarity > 90) or (company_name_similarity > 85)):
                        update_flag = True
                        if site_link: searched_dct["site_link"].update({each:site_link})
                        # if not searched_dct.get("ticker",""):
                        #     searched_dct["ticker"] = ticker_name
                        if ticker_name:
                            pervious_tickers_list = [i.lower().strip() for i in searched_dct.get("ticker","").split(",")]
                            current_ticker_list = [i.lower().strip() for i in ticker_name.split(",")]
                            pervious_tickers_list.extend(current_ticker_list)
                            searched_dct["ticker"] = ", ".join(list(set(pervious_tickers_list)))
                if not update_flag and similarity_ratio(user_company_name.lower(), company_name) > 30:
                    site_link = deepcopy(dct["site_link"])
                    dct["site_link"] = {each: site_link} if site_link else {}
                    # other_list.append(dct)
                    kable_iv.append(dct)
        # kable_iv.extend(other_list)
        # with open("search_res.json","w") as fw: json.dump(kable_iv,fw, indent=4)
        return kable_iv

    def getCompData(self, json_data):
        redis_data = json.loads(self.redis_obj.get(json_data["uId"]))
        comp_data = filter(lambda x:x["id"] == json_data["_id"],redis_data)
        if comp_data:
            return comp_data
        else:
            return []

    def searchResults(self, query, json_data):
        original_query = json_data["query"]
        query = re.sub(r'[^A-Za-z0-9\&\@\.\\\* ]',"",query)

        print "in searchResults"
        data_template = ["address","company_url","company_name", "ticker", "city","country","PageNumber","pid","stripped_url","stripped_country","stripped_name","result_page","search_term"]
        # data_pivot = json_data["search_resources"].get("pivotal", {})
        # stage_1_list = {
        #         "kable": json_data["search_resources"].get("kable", {}),
        #         "iv":  json_data["search_resources"].get("iv", {}),
        #         "discover": json_data["search_resources"].get("discover", {})
        # }

        # kable_iv, input_list = merger( mergeCaller(stage_1_list))
        # kable_iv = vascodafrog(kable_iv, input_list, type_value = "discover")
        # kable_iv = vascodafrog(kable_iv, data_pivot, type_value = "pivotal")
        a = time.time()
        kable_iv = self.search_results_merger.mergeAllSources(json_data["search_resources"])
        print "time ====>", time.time()-a

        # for each_index in range(len(kable_iv)):
        #     if "search_term" not in kable_iv[each_index]:
        #         kable_iv[each_index]["search_term"] = query
        #     if "stripped_name" not in kable_iv[each_index]:
        #         kable_iv[each_index]["stripped_name"] = kable_iv[each_index]["company_name"]

        # kable_iv = self.mergeOtherSources(kable_iv, json_data["search_resources"], ["kable", "iv", "discover", "pivotal"], query)

        # tmp_1 = filter(lambda each: bool(re.search(r'(?:^'+each["search_term"]+')', each["stripped_name"], re.MULTILINE)) , kable_iv)
        # tmp_2 = filter(lambda each:not bool(re.search(r'(?:^'+each["search_term"]+')', each["stripped_name"], re.MULTILINE)), kable_iv)
        # tmp_3, tmp_4 = [],[]
        # if tmp_2:
        #     tmp_3 = filter(lambda each: bool(re.search(r'\b' + each["search_term"].split()[0] + r'\b', each["stripped_name"])), tmp_2)
        #     tmp_4 = filter(lambda each:not bool(re.search(r'\b' + each["search_term"].split()[0] + r'\b', each["stripped_name"])) ,tmp_2)
        # kable_iv = tmp_1 + tmp_3 + tmp_4
        # valz = self.inSpecialCase(original_query)
        #
        # if valz:
        #     threshold = 80
        #     if not filter(lambda x:similarity_ratio(x["company_name"],valz) > threshold, kable_iv):
        #         print "low_threshold_special_case"
        #         iv_value = filter(lambda x:similarity_ratio(x["company_name"],valz) > threshold, stage_1_list["iv"])
        #         disco_value = filter(lambda x:similarity_ratio(x["company_name"],valz) > threshold, stage_1_list["discover"])
        #         site_link_list = self.getsitelinklist(kable_iv)
        #         if iv_value:
        #             print "adding iv_value", iv_value
        #             for each_dict in iv_value:
        #                 if each_dict["site_link"] not in site_link_list:
        #                     each_dict["site_link"] = dict(iv = each_dict["site_link"])
        #                     for each_dict_disco in disco_value:
        #                         if similarity_ratio(each_dict_disco["stripped_name"],each_dict["stripped_name"]) > threshold+0.1 :
        #                              each_dict["site_link"]["discover"] = each_dict_disco["sitelink"]
        #                     if "search_term" not in each_dict:
        #                         each_dict["search_term"] = query
        #                     kable_iv.append(each_dict)
        #         elif disco_value:
        #             print "adding disco_value", disco_value
        #             for each_dict in disco_value:
        #                 if each_dict["site_link"] not in site_link_list:
        #                     each_dict["site_link"] = dict(discover = each_dict["site_link"])
        #                     if "search_term" not in each_dict:
        #                         each_dict["search_term"] = query
        #                     kable_iv.append(each_dict)
        #         else:
        #             print "added additional value of empty"
        #             if valz in self.check_company_uk:
        #                 country = "united kingdom"
        #                 stripped_country = "UK"
        #             else:
        #                 country = "united states of america"
        #                 stripped_country = "US"
        #             valz = self.cln_obj.synonymsMatch(valz.lower(), True)
        #             tmp_dict_company = {
        #                 "city": "",
        #                 "stripped_country": stripped_country,
        #                 "company_url": "",
        #                 "country": country,
        #                 "stripped_name": valz,
        #                 "stripped_url": "",
        #                 "company_name": valz,
        #                 "address": "",
        #                 "ticker": "",
        #                 "duns":"",
        #                 "search_term":query,
        #                 "site_link": dict(kable = "", iv = "", discover = "",pivotal="")
        #             }
        #             kable_iv.append(tmp_dict_company)
        # this code is used to assign id to each company for verification in next iteration.

        for each in range(len(kable_iv)):
            kable_iv[each]["id"] = each
            for keys in data_template:
                if keys not in kable_iv[each]:
                    kable_iv[each][keys] = ""
            if not kable_iv[each]["ticker"]:
                kable_iv[each]["ticker"] = self.tickerFinder(kable_iv[each]["stripped_name"])
        print "leaving searchResults"
        return kable_iv

    def searchCompany(self, company_name):
        search_data = []
        url = 'https://client-beta.pivotal.iq/api/company?companyName='+ company_name + '&pageSize=100'
        try:
            response = requests.request("GET", url, headers=self.headers)
            search_data = json.loads(response.content)
        except Exception as e:
            print "Exception in Pivotal Request :: ",e
            try:
                time.sleep(2)
                response = requests.request("GET", url, headers=self.headers)
                search_data = json.loads(response.content)
            except Exception:
                print "Re-attempt in Pivotal Request :: "
        return search_data

    def generateDefaultCompDict(self, kable_iv, company_name):
        try:
            stripped_name = ""
            ticker = ""
            company_name = company_name.lower().strip()
            stripped_name = self.cln_obj.synonymsMatch(str(company_name), True)
            if stripped_name:
                ticker = self.tickerFinder(stripped_name)
            generate_id_string = company_name + "_" + "" + "_" + ""
            company_id = base64.b64encode(generate_id_string)
            company_dict = deepcopy(self.empty_comp_dict)
            company_dict["id"] = company_id
            company_dict["company_name"] = company_name
            company_dict["stripped_name"] = stripped_name
            company_dict["ticker"] = ticker
            company_dict["search_term"] = company_name
            kable_iv.append(company_dict)
        except Exception as e:
            print "Exception in generateDefaultCompDict", e, traceback.format_exc()
        return kable_iv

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

    def siteMerger(self, stage_1_list):
        for dict_index in range(len(stage_1_list)):
            valz = filter(lambda x:self.dictCompare(x,stage_1_list[dict_index]),stage_1_list[dict_index:])
            if "id" not in stage_1_list[dict_index]:
                stage_1_list[dict_index]["id"] = dict_index
            if isinstance(stage_1_list[dict_index]["site_link"],str):
                    stage_1_list[dict_index]["site_link"] = [stage_1_list[dict_index]["site_link"]]
            if valz and "id" in valz and valz["id"] < stage_1_list[dict_index]["id"]:
                stage_1_list[dict_index]["id"] = valz["id"]
                if isinstance(stage_1_list[dict_index]["site_link"],str):
                    stage_1_list[dict_index]["site_link"] = [stage_1_list[dict_index]["site_link"]]
                stage_1_list[dict_index]["site_link"].append(valz["site_link"])
        return stage_1_list

    def dictCompare(self, dict1 , dict2):
        cond1 = len(set(dict1.items()) & set(dict2.items())) >= 2
        cond2 = dict1["company_url"] == dict2["company_url"] and dict1["company_url"]
        cond3 = dict1["ticker"] == dict2["ticker"] and dict1["ticker"]
        return  cond1 or cond2 or cond3


    def mould_Search_Data(self, search_data):
        try:
            if "address" in search_data:
                if "country" in search_data["address"]:
                    search_data["country"] =  self.getCountryName(search_data["address"]["country"])
                    search_data["stripped_country"] = search_data["address"]["country"]
                if "town" in search_data["address"]:
                    search_data["city"] = search_data["address"]["town"]
            if "name" in search_data:
                search_data["company_name"] = search_data["name"].lower()
            #Deleeting Key::::::::::::::
            if "roles" in search_data: del search_data["roles"]
            if "active" in search_data: del search_data["active"]
            if "score" in search_data: del search_data["score"]

        except Exception as e:
            print "Exception in mould_Search_Data",e
        return search_data


    def getsitelinklist(self, vlz):
        sitelink = []
        for each in vlz:
            if isinstance(each["site_link"], dict):
                sitelink.extend(each.values())
            else:
                sitelink.append(each.values())
        return sitelink

    def getCountryName(self,country_code):
        alpha_num,company_details,country_name = len(str(country_code)),"",""
        try:
            if alpha_num == 2 :country_details = pycountry.countries.get(alpha_2 =country_code)
            elif alpha_num == 3 :country_details = pycountry.countries.get(alpha_3 =country_code)
        except Exception as e:
            print "Country Not Found ::",e
        if country_details : country_name = country_details.name
        return country_name.lower()

    def inSpecialCase(self, query):
        # print query
        print "inSpecialCase",
        company_list = filter(lambda x:x.lower() in query.lower(), self.check_company_uk)
        if not company_list:
            alpha_list = map(lambda x:x[0],query.split())
            # print alpha_list
            if alpha_list :
                alpha_list = filter(lambda x:x in self.check_company_dict, alpha_list)
                # print alpha_list
            if alpha_list :
                company_list = sum(map(lambda x:self.check_company_dict[x], alpha_list), [])
                # print company_list
                company_list = filter(lambda x:x.lower() in query.lower(), company_list)
                # print company_list
        if company_list:
            company_list = company_list[0]
        else:
            company_list = ""
        # print company_list
        print "leaving inSpecialCase"
        return company_list

    def sendSelectedCompany(self, comp_data, socket_ID):
        selected_comp = { k:v for k,v in comp_data.items() if k in ["city","country","id","company_name","resolved_company_name"] }
        selected_comp["socket_id"] = socket_ID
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
                self.call_top_companies(json_data,data_to_send)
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
