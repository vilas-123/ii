import gearman
import json
import requests
import time
# from common.kable import kableCall
# from common.discover import discoverCall
# from common.iv import ivCall
import traceback
import redis
import pycountry
import re
from helper.filter import merger, mergeCaller, vascodafrog, specialMerger
from helper.multijob import Multitasker
from common.mongo_get_store import MongoGetStore
from common.get_proxy import GetProxyClass
import pickle
# from common.pivotal import Pivotal
# from getCompanyName import CompanyName
from tatabot.worker.set_default_company import SetDefaultCompany
from tatabot.extractor.company_identifier import CompanyIdentifier
import os
from fuzzywuzzy.fuzz import ratio as similarity_ratio
from helper.cleaner import Cleaner
from pymongo import MongoClient
from socketIO_client import SocketIO
import base64
from tatabot.extractor.company_identifier import CompanyIdentifier
from socketIO_client import SocketIO
socketIO = SocketIO('localhost', 8054, transports=['websocket'])

class Runner(object):
    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.comp_extractor_obj = CompanyIdentifier()
        # self.com_name = CompanyName()
        self.mongo_obj = MongoGetStore()
        self.headers = {
           'authorization': "Basic Y2xpZW50dGF0YTE6VGF0YUNvbW1zKiE=",
           'cache-control': "no-cache"
           }
        self.proxy_dict = GetProxyClass().getProxy()
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.config["chat_worker"]),self.run)
        self.gm_worker.register_task(str(self.config["feedback_reply"]),self.feedbackCall)
        self.gm_worker.register_task(str(self.config["refresh_call"]),self.refreshCall)
        self.sites_to_search = ["kable", "iv", "discover"]
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=9)
        self.req_obj_discover = ""
        self.req_obj_iv = ""
        self.req_obj_kable = ""
        self.req_obj_agent3 = ""
        self.cln_obj = Cleaner()
        # self.sites_to_search = ["iv"]
        self.multitask_obj = Multitasker()
        self.default_company_obj = SetDefaultCompany()
        self.checkLoginObj()
        self.ttl = 88000
        with open("helper/companies_dict.json") as check_company_file:
            self.check_company_dict = json.load(check_company_file)
        with open("helper/companylist.json") as check_company_file2:
            self.check_company_uk = json.load(check_company_file2)

    # def logMaker(self, json_data):
    #     try:
    #         path = "query_log.json"
    #         if "query" in json_data and "uId" in json_data and json_data["query"] and json_data["uId"]:
    #             log_data = {"socket_id":json_data["uId"], "query":json_data["query"], "ip":json_data["remote_ip"]}
    #             if os.path.exists(path):
    #                 with open(path,"r") as fr:
    #                     query_log = json.load(fr)
    #                     query_log.append(log_data)
    #                 with open(path, "w") as fw:
    #                     json.dump(query_log, fw, indent = 4)
    #             else:
    #                 with open(path, "w") as fw:
    #                     json.dump([log_data], fw, indent = 4)
    #     except Exception, e:
    #         print "Exception Occurred in Log", e
    #     print "Log dumped"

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

    def writeChatLog(self, json_data):
        try:
            today = time.strftime("%d%m%Y")
            if not os.path.exists("logs/" + today):
                os.makedirs("logs/" + today)
            # filename =
            remote_ip = ""
            print json_data.keys()
            if "remote_ip" in json_data:
                remote_ip = json_data["remote_ip"]
            if os.path.exists("logs/"+ today +"/querylog.txt"):
                fs = open("logs/"+ today+"/querylog.txt", "a")
            else:
                fs = open("logs/"+ today+ "/querylog.txt", "w+")
            if "query" in json_data and "uId" in json_data and json_data["query"] and json_data["uId"]:
                log_data = {"socket_id":json_data["uId"], "query":json_data["query"], "ip":remote_ip}
                stringtowrite = json.dumps(log_data)
                fs.write(stringtowrite.encode("utf-8")+"\n")
                fs.write("\n")
                fs.close()
        except Exception as e:
            print "Exception occurred", e
            print traceback.format_exc()

    # def reqObjVerifier(self, req_obj, req_type ):
    #     req_obj_map = {
    #         "discover": "https://go.discoverydb.com/eui/api/rest/companies/5424",
    #         "kable": "https://technology.globaldata.com/ict-client-prospector/Summary?Id=facebook_inc"
    #     }
    #     login_map = {
    #         "discover": self.login_discover,
    #         "kable": self.login_cable
    #     }
    #     try:
    #         res = req_obj.get(req_obj_map[req_type], proxies = self.proxy_dict, timeout = 3)
    #         res.json()
    #     except:
    #         print "\nSession Expired for " , req_type
    #         print "Re-logging...."
    #         req_obj = login_map[req_type]()
    #     return req_obj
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

    def run(self, gearman_job, job):

        print "in chat_worker run"
        json_data =  json.loads(job.data)
        socket_ID = json_data["uId"]
        company_suggestions = json_data.get("company_suggestions",False)
        self.writeChatLog(json_data)
        returnResult = {"returnvalue":[],"sessionId":socket_ID, "select_req" : False}
        returnvalue = []
        company_name = ""
        results = []
        
        try:
            if "_id" not in json_data:
                if not company_suggestions:
                    self.checkLoginObj()
                    if str(json_data["channel"]).lower() == "ui":
                        company_name = self.comp_extractor_obj.getCompany(json_data["query"], "ui")
                    elif json_data["channel"] == "SFB":
                        company_name = json_data["query"]
    
                    # if not company_name:
                    #     company_name = json_data["query"]
                    if company_name:
                        results = self.mongo_obj.getCompanyList(company_name)
    
                        if not results:
                            print "no results mongo"
                            results = self.searchResults(company_name, json_data["query"])
                            results = [res for res in results if "city" in res]
                            for comp_data in results:
                                generate_id_string = comp_data["company_name"] + "_" + comp_data["city"] + "_" + comp_data["country"]
                                company_id = base64.b64encode(generate_id_string)
                                comp_data["id"] = company_id
                            self.mongo_obj.storeCompanyList(company_name, results)
    
                    self.redis_obj.setex(socket_ID, self.ttl, json.dumps(results))
                    
                    if results:
                        data = {"company_dict":[], "company_name":"", "searched_company":[]}
                        data["searched_company"] = results
                        data = self.default_company_obj.setDefaultCompany(company_name, [company_name], data)
                        if data["company_dict"]:
                            default_company = data["company_dict"][0]
                            json_data["_id"] = default_company["id"]
                            self.loadrunner(json_data)
                            returnResult["select_req"] = True
                            returnResult["returnvalue"] = returnvalue
                            default_company["resolved_company_name"] = company_name

                            self.sendSelectedCompany(default_company,socket_ID)

                elif company_suggestions:
                    company_options = []
                    if "url_id" in json_data:
                        company_options = json.loads(self.redis_obj.get(json_data["url_id"])) if json_data["url_id"] in self.redis_obj.keys() else []
                    else:
                        company_options = json.loads(self.redis_obj.get(json_data["uId"])) if json_data["uId"] in self.redis_obj.keys() else []
                    if company_options:
                        resolved_company_name = json_data.get("resolved_company_name","")
                        returnvalue  = map(lambda x:dict(company_name = str(x["company_name"]), _id = str(x["id"]), city = str(x["city"]), country = str(x["country"]), resolved_company_name = resolved_company_name  ), company_options)
                        remaining_companies = filter(lambda each_dict: each_dict["_id"] != json_data['company_id'],returnvalue)
                        if str(json_data["channel"]) == "Calendar":
                            returnResult["returnvalue"] = company_options
                        else:
                            returnResult["returnvalue"] = remaining_companies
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
                redis_data = json.loads(self.redis_obj.get(json_data["uId"]))
                comp_data = filter(lambda x:x["id"] == json_data["_id"],redis_data)
                if comp_data:
                    comp_data[0]["resolved_company_name"] = resolved_company_name
                    self.sendSelectedCompany(comp_data[0],socket_ID)
                    if resolved_company_name:
                        self.default_company_obj.saveCompanySuggestions([resolved_company_name],comp_data[0]["company_name"],update = True)
                returnResult["returnvalue"] = returnvalue
                self.loadrunner(json_data)
                returnResult["select_req"] = True
            print json.dumps(returnResult)
        except Exception:
            print traceback.format_exc()
        return json.dumps(returnResult)

    def sendSelectedCompany(self, comp_data, socket_ID):
        selected_comp = { k:v for k,v in comp_data.items() if k in ["city","country","id","company_name","resolved_company_name"] }
        selected_comp["socket_id"] = socket_ID
        socketIO.emit("set_default_company", selected_comp)


    def pptNameCreator(self,pptName):
        pptName = re.sub(r'[^A-Za-z0-9 ]',r'_',pptName)
        # pptName = re.sub(r'\s',r'',pptName)
        return pptName

    def pptExistenceVerifier(self, comp_name_gen):
        with open("ppt_files.json") as ppt_files:
            ppt_files_json = json.load(ppt_files)
            if comp_name_gen in ppt_files_json :
                return True, ppt_files_json[comp_name_gen]
            else:
                return False, ""

    def checkPptInFolder(self, comp_data):
        found_ppt = False
        ppt_name = ""
        company_id = comp_data[0]["id"]
        mongo_obj = MongoClient()
        db = mongo_obj[str(self.config["mongo_data_dump_db"])]["ppt_company_list"]
        mongo_doc = db.find_one({"company_id":company_id})
        mongo_obj.close()
        if mongo_doc:
            ppt_path = "web/docs/All/"+company_id
            if not os.path.exists(ppt_path) : os.makedirs(ppt_path)
            if str(mongo_doc["ppt_name"])+".pptx" in os.listdir(ppt_path+"/"):
                found_ppt = True
                ppt_name = mongo_doc["ppt_name"]
            else:
                _ = db.delete_one({"company_id":company_id})
            if not os.listdir(ppt_path+"/"):
                os.rmdir(ppt_path)
        return found_ppt, ppt_name

    def sendPptToUI(self, ppt_name, socketid, company_id):
        ppt_path = "/docs/All/" + company_id + "/"
        socketIO = SocketIO('localhost', 8054, transports=['websocket'])
        socketIO.emit("tata_ppt",dict(path = ppt_path + str(ppt_name) + ".pptx", sId = socketid))
        socketIO.disconnect()
        del socketIO

    def loadrunner(self, json_data):
        print "*****"*10
        print json_data
        print "*****===="*10
        if "url_id" in json_data:
            redis_data = json.loads(self.redis_obj.get(json_data["url_id"]))
        else:
            redis_data = json.loads(self.redis_obj.get(json_data["uId"]))
        comp_data = filter(lambda x:x["id"] == json_data["_id"],redis_data)
        req_obj_kable = pickle.dumps(self.req_obj_kable )
        req_obj_iv = pickle.dumps(self.req_obj_iv)
        req_obj_discover = pickle.dumps(self.req_obj_discover)
        req_obj_agent3 = pickle.dumps(self.req_obj_agent3)
        found_flag, ppt_name = self.checkPptInFolder(comp_data)
        print "ppt found in folder", found_flag, ppt_name
        # if comp_data:
        #     generate_id_string = comp_data[0]["company_name"] + "_" + comp_data[0]["city"] + "_" + comp_data[0]["country"]
        #     company_id = base64.b64encode(generate_id_string)
        #     comp_data[0]["id"] = company_id
        data_to_send = {
                        "company_data" : comp_data,
                        "req_obj_kable" : req_obj_kable,
                        "req_obj_iv" : req_obj_iv,
                        "req_obj_discover" : req_obj_discover,
                        "req_obj_agent3": req_obj_agent3,
                        "socket_id" : json_data["uId"],
                        "channel":json_data["channel"],
                        "timestamp" : str(json_data["timestamp"]),
                        "ppt_found" : False,
                        "feedback_flag" : json_data.get("feedback_flag", False),
                        "query" : ""
                        }
        comp_name_gen = self.pptNameCreator(comp_data[0]["company_name"])
        # mongo_obj = MongoClient()
        # db = mongo_obj[str(self.config["mongo_data_dump_db"])]["ppt_company_list"]
        # if not db.find_one(dict(company_name = comp_name_gen)):
        #     db.insert_one(dict(company_name = comp_name_gen, original_company_name = comp_data[0]["company_name"], ppt_name = str(json_data["timestamp"]).replace(".","")))
        # mongo_obj.close()
        channel = json_data.get("channel","")
        if channel != "SFB":
            self.gm_client.submit_job(str(self.worker_names["source_caller"]), json.dumps(data_to_send), background= True)
            self.gm_client.submit_job(str(self.worker_names["finance"]), json.dumps(data_to_send), background = True)
            self.gm_client.submit_job(str(self.worker_names["ict"]), json.dumps(data_to_send), background = True)
            self.gm_client.submit_job(str(self.worker_names["people"]), json.dumps(data_to_send), background = True)
            self.gm_client.submit_job(str(self.worker_names["strategy"]), json.dumps(data_to_send), background = True)
            self.gm_client.submit_job(str(self.worker_names["client_relation"]), json.dumps(data_to_send), background = True)
            self.gm_client.submit_job(str(self.worker_names["vendor"]), json.dumps(data_to_send), background = True)
        # if found_flag:
        #     self.sendPptToUI(ppt_name, json_data["uId"], comp_data[0]["id"])
        print json.dumps(comp_data, indent = 4)



    # def login_cable(self):
    #     # headers = {"Accept":"text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    #     #         "Connection":"keep-alive",
    #     #         "Content-Type":	"application/x-www-form-urlencoded",
    #     #         "User-Agent":"Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:53.0) Gecko/20100101 Firefox/53.0"
    #     #     }
    #     auth = {
    #         "pwd":"evs@1234",
    #         "rme":"true",
    #         "uid":"Smriti.singh@tatacommunications.com"
    #         }
    #     req_obj = requests.Session()
    #     # req_obj.get("https://intelligence.kable.co.uk/Account/GetBillingWithLogin/", params = auth, headers = headers)
    #     req_obj.get("https://intelligence.kable.co.uk/Account/GetBillingWithLogin/", params = auth, proxies = self.proxy_dict)
    #     print "Logged in kable"
    #     return req_obj
    #
    # def login_iv(self):
    #
    #     login_data = dict(userId = "Pritesh.saparia@tatacommunications.com",password ="$Insightsdb17")
    #     req_obj = requests.Session()
    #     req_obj.post("https://my.insideview.com/iv/login.do", login_data, proxies = self.proxy_dict)
    #     return req_obj
    #
    # def login_discover(self):
    #     req_obj = requests.Session()
    #     auth = {
    #     "username":"neeraj.jain@tatacommunications.com",
    #     "password":"Insights@123",
    #     "_spring_security_remember_me":True,
    #     "submit":"Login"
    #     }
    #     req_obj.post("https://go.discoverydb.com/eui/api/authentication", params = auth, proxies = self.proxy_dict)
    #     print "Logged in discover"
    #     return req_obj

    def inSpecialCase(self, query):
        print query
        print "inSpecialCase",
        company_list = filter(lambda x:x.lower() in query.lower(), self.check_company_uk)
        if not company_list:
            alpha_list = map(lambda x:x[0],query.split())
            print alpha_list
            if alpha_list :
                alpha_list = filter(lambda x:x in self.check_company_dict, alpha_list)
                print alpha_list
            if alpha_list :
                company_list = sum(map(lambda x:self.check_company_dict[x], alpha_list), [])
                print company_list
                company_list = filter(lambda x:x.lower() in query.lower(), company_list)
                print company_list
        if company_list:
            company_list = company_list[0]
        else:
            company_list = ""
        print company_list
        print "leaving inSpecialCase"
        return company_list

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

    def arbiter(self, company_name):
        search_data = []
        req_obj = {
            "duns_id" : "",
            "collection_name" : "companySearchData",
            "company_name" : company_name,
            "result_type" : []
        }
        print "Searching in Assist DataBase"

        search_data =  self.mongo_obj.getAssist(req_obj)
        if search_data:
            print "Got data in Assist DataBase"
        else:
            print "pummeling from the source"
            # search_data = self.searchCompany(company_name)
            search_data = []
        if search_data:
            search_data = map(lambda search_dict: self.mould_Search_Data(search_dict) , search_data)
        return search_data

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
    
    def setDefaultCompanyDict(self, kable_iv, query, company_name):
        
        try:
            stripped_name = ""
            ticker = ""
            try:
                stripped_name = self.cln_obj.synonymsMatch(str(company_name), True)
            except Exception as f:
                print "Error in stripped name generation", f
                
            try:
                if stripped_name:
                    ticker = self.tickerFinder(stripped_name)
            except Exception as f:
                print "Error in ticker generation", f
                
            company_dict = {
                            "id": "",
                            "city": "",
                            "stripped_country": "",
                            "company_url": "",
                            "country": "",
                            "stripped_name": stripped_name,
                            "stripped_url": "",
                            "company_name": company_name,
                            "address": "",
                            "ticker": ticker,
                            "duns":"",
                            "search_term": query,
                            "site_link": dict(kable = "", iv = "", discover = "", pivotal="")
                }
            kable_iv.append(company_dict)
        except Exception as e:
            print "Exception in setDefaultCompanyDict", e, traceback.format_exc()

        return kable_iv
            

    def searchResults(self, query, original_query):
        
        print "in searchResults"
        data_template = ["address","company_url","company_name", "ticker", "city","country","PageNumber","pid","stripped_url","stripped_country","stripped_name","result_page","search_term"]
        query = re.sub(r'[^A-Za-z0-9\&\@\.\\\* ]',"",query)
        req = dict(req_obj_kable = self.req_obj_kable,
                   req_obj_iv = self.req_obj_iv ,
                   req_obj_discover = self.req_obj_discover)
        stage_1_list =  self.multitask_obj.job_submitter(query, req)
        # print "\t=-=-=-=stage1=-=-=-="
        # print json.dumps(stage_1_list, indent=4), type(stage_1_list)
        # data_pivot = self.searchCompany(query)
        data_pivot = self.arbiter(query)
        kable_iv, input_list = merger( mergeCaller(stage_1_list))
        kable_iv = vascodafrog(kable_iv, input_list, type_value = "discover")
        kable_iv = vascodafrog(kable_iv, data_pivot, type_value = "pivotal")
        for each_index in range(len(kable_iv)):
            if "search_term" not in kable_iv[each_index]:
                kable_iv[each_index]["search_term"] = query
            if "stripped_name" not in kable_iv[each_index]:
                if "company_name" in kable_iv[each_index]:
                    kable_iv[each_index]["stripped_name"] = kable_iv[each_index]["company_name"]
                elif "name" in kable_iv[each_index]:
                    kable_iv[each_index]["stripped_name"] = kable_iv[each_index]["name"]
                    kable_iv[each_index]["company_name"] = kable_iv[each_index]["name"]
        tmp_1 = filter(lambda each: bool(re.search(r'(?:^'+each["search_term"]+')', each["stripped_name"], re.MULTILINE)) , kable_iv)
        tmp_2 = filter(lambda each:not bool(re.search(r'(?:^'+each["search_term"]+')', each["stripped_name"], re.MULTILINE)), kable_iv)
        tmp_3, tmp_4 = [],[]
        if tmp_2:
            tmp_3 = filter(lambda each: bool(re.search(r'\b' + each["search_term"].split()[0] + r'\b', each["stripped_name"])), tmp_2)
            tmp_4 = filter(lambda each:not bool(re.search(r'\b' + each["search_term"].split()[0] + r'\b', each["stripped_name"])) ,tmp_2)
        kable_iv = tmp_1 + tmp_3 + tmp_4
        valz = self.inSpecialCase(original_query)
        
        if valz:
            threshold = 80
            if not filter(lambda x:similarity_ratio(x["company_name"],valz) > threshold, kable_iv):
                print "low_threshold_special_case"
                iv_value = filter(lambda x:similarity_ratio(x["company_name"],valz) > threshold, stage_1_list["iv"])
                disco_value = filter(lambda x:similarity_ratio(x["company_name"],valz) > threshold, stage_1_list["discover"])
                site_link_list = self.getsitelinklist(kable_iv)
                if iv_value:
                    print "adding iv_value", iv_value
                    for each_dict in iv_value:
                        if each_dict["site_link"] not in site_link_list:
                            each_dict["site_link"] = dict(iv = each_dict["site_link"])
                            for each_dict_disco in disco_value:
                                if similarity_ratio(each_dict_disco["stripped_name"],each_dict["stripped_name"]) > threshold+0.1 :
                                     each_dict["site_link"]["discover"] = each_dict_disco["sitelink"]
                            if "search_term" not in each_dict:
                                each_dict["search_term"] = query
                            kable_iv.append(each_dict)
                elif disco_value:
                    print "adding disco_value", disco_value
                    for each_dict in disco_value:
                        if each_dict["site_link"] not in site_link_list:
                            each_dict["site_link"] = dict(discover = each_dict["site_link"])
                            if "search_term" not in each_dict:
                                each_dict["search_term"] = query
                            kable_iv.append(each_dict)
                else:
                    print "added additional value of empty"
                    if valz in self.check_company_uk:
                        country = "united kingdom"
                        stripped_country = "UK"
                    else:
                        country = "united states of america"
                        stripped_country = "US"
                    valz = self.cln_obj.synonymsMatch(valz.lower(), True)
                    tmp_dict_company = {
                        "city": "",
                        "stripped_country": stripped_country,
                        "company_url": "",
                        "country": country,
                        "stripped_name": valz,
                        "stripped_url": "",
                        "company_name": valz,
                        "address": "",
                        "ticker": "",
                        "duns":"",
                        "search_term":query,
                        "site_link": dict(kable = "", iv = "", discover = "",pivotal="")
                    }
                    kable_iv.append(tmp_dict_company)
        # this code is used to assign id to each company for verification in next iteration.
        
        for each in range(len(kable_iv)):
            kable_iv[each]["id"] = each
            for keys in data_template:
                if keys not in kable_iv[each]:
                    kable_iv[each][keys] = ""
            if not kable_iv[each]["ticker"]:
                kable_iv[each]["ticker"] = self.tickerFinder(kable_iv[each]["stripped_name"])
        print "leaving searchResults"
        
        if not kable_iv:
            print "No search result found from structures sources. Generating default company dict..."
            kable_iv  = self.setDefaultCompanyDict(kable_iv, original_query, query)
            print "default company dict\n", kable_iv
        return kable_iv

    # def searchCaller(self, query, sitename):
    #     if sitename == "kable":
    #         list_dictionary = kableCall(self.req_obj_kable, query)
    #         print "\tdone kable"
    #     elif sitename == "discover":
    #         list_dictionary = discoverCall(self.req_obj_discover, query)
    #         print "\tdone discover"
    #     elif sitename == "iv":
    #         list_dictionary = ivCall(self.req_obj_iv, query)
    #         print "\tdone iv"
    #     return list_dictionary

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
            print "highest possible match in ticker json", highest_val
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

if __name__ == '__main__':
    run_obj = Runner()
    run_obj.gm_worker.work()
