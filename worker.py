import gearman
import json
import requests
# from common.kable import kableCall
# from common.discover import discoverCall
# from common.iv import ivCall
import traceback
import redis
import re
from helper.filter import merger, mergeCaller, vascodafrog
from helper.multijob import Multitasker
from common.mongo_get_store import MongoGetStore
from common.get_proxy import GetProxyClass
import pickle
from getCompanyName import CompanyName
import os

class Runner(object):
    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.com_name = CompanyName()
        self.mongo_obj = MongoGetStore()
        self.proxy_dict = GetProxyClass().getProxy()
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.config["chat_worker"]),self.run)
        self.sites_to_search = ["kable", "iv", "discover"]
        # self.sites_to_search = ["iv"]
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=9)
        self.multitask_obj = Multitasker()
        self.ttl = 88000

    def logMaker(self, json_data):
        try:
            path = "query_log.json"
            if "query" in json_data and "uId" in json_data and json_data["query"] and json_data["uId"]:
                log_data = {"socket_id":json_data["uId"],"query":json_data["query"]}
                if os.path.exists(path):
                    with open(path,"r") as fr:
                        query_log = json.load(fr)
                        query_log.append(log_data)
                    with open(path, "w") as fw:
                        json.dump(query_log, fw, indent = 4)
                else:
                    with open(path, "w") as fw:
                        json.dump([log_data], fw, indent = 4)
        except Exception, e:
            print "Exception Occurred in Log", e
        print "Log dumped"

    def run(self, gearman_job, job):
        print "in chat_worker run"
        json_data =  json.loads(job.data)
        print json_data
        socket_ID = json_data["uId"]
        self.logMaker(json_data)
        returnResult = {"returnvalue":[],"sessionId":socket_ID, "select_req" : False}
        returnvalue = []
        try:
            if "_id" not in json_data:
                self.req_obj_iv  = []
                self.req_obj_kable = self.login_cable()
                ## IV BYPASS
                # self.req_obj_iv = self.login_iv()
                self.req_obj_iv = ""
                self.req_obj_discover = self.login_discover()
                if str(json_data["channel"]).lower() == "ui":
                    company_name = self.com_name.getName(json_data["query"])
                else:
                    company_name = json_data["query"]
                print "*"*10
                print "name identified is ", company_name
                print "*"*10
                if not company_name:
                    company_name = json_data["query"]
                results = self.mongo_obj.getCompanyList(company_name)
                if not results:
                    results = self.searchResults(company_name)
                    self.mongo_obj.storeCompanyList(company_name, results)
                results = [res for res in results if "city" in res]
                self.redis_obj.setex(socket_ID, self.ttl, json.dumps(results))
                print json.dumps(results, indent = 4)
                if results:
                    returnvalue  = map(lambda x:dict(company_name = str(x["company_name"]), _id = str(x["id"]), city = str(x["city"]), country = str(x["country"])  ), results)
                    if str(json_data["channel"]) == "Calendar":
                        returnResult["returnvalue"] = results
                    else:
                        returnResult["returnvalue"] = returnvalue
                req_obj_kable = pickle.dumps(self.req_obj_kable )
                req_obj_iv = pickle.dumps(self.req_obj_iv)
                req_obj_discover = pickle.dumps(self.req_obj_discover)
                returnResult["req_objects"] = dict(kable = req_obj_kable,
                                                   discover = req_obj_discover,
                                                   iv = req_obj_iv)
            else:
                self.loadrunner(json_data)
                returnResult["select_req"] = True
            print json.dumps(returnResult)

        except:
            print traceback.format_exc()
        return json.dumps(returnResult)
    
    def loadrunner(self, json_data):
        print "*****"*10
        print json_data
        print "*****===="*10
        redis_data = json.loads(self.redis_obj.get(json_data["uId"]))
        comp_data = filter(lambda x:x["id"] == int(json_data["_id"]),redis_data)
        req_obj_kable = pickle.dumps(self.req_obj_kable )
        req_obj_iv = pickle.dumps(self.req_obj_iv)
        req_obj_discover = pickle.dumps(self.req_obj_discover)
        data_to_send = {
                        "company_data" : comp_data,
                        "req_obj_kable" : req_obj_kable,
                        "req_obj_iv" : req_obj_iv,
                        "req_obj_discover" : req_obj_discover,
                        "socket_id" : json_data["uId"],
                        "channel":json_data["channel"],
                        "timestamp" : json_data["timestamp"]
                        }
        self.gm_client.submit_job(str(self.worker_names["overview_swot"]), json.dumps(data_to_send), background= True)
        self.gm_client.submit_job(str(self.worker_names["finance"]), json.dumps(data_to_send), background = True)
        self.gm_client.submit_job(str(self.worker_names["ict"]), json.dumps(data_to_send), background = True)
        self.gm_client.submit_job(str(self.worker_names["people"]), json.dumps(data_to_send), background = True)
        self.gm_client.submit_job(str(self.worker_names["strategy"]), json.dumps(data_to_send), background = True)
        self.gm_client.submit_job(str(self.worker_names["client_relation"]), json.dumps(data_to_send), background = True)
        print json.dumps(comp_data, indent = 4)
        
        
    
    def login_cable(self):
        # headers = {"Accept":"text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        #         "Connection":"keep-alive",
        #         "Content-Type":	"application/x-www-form-urlencoded",
        #         "User-Agent":"Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:53.0) Gecko/20100101 Firefox/53.0"
        #     }
        auth = {
            "pwd":"evs@1234",
            "rme":"true",
            "uid":"Smriti.singh@tatacommunications.com"
            }
        req_obj = requests.Session()
        # req_obj.get("https://intelligence.kable.co.uk/Account/GetBillingWithLogin/", params = auth, headers = headers)
        req_obj.get("https://intelligence.kable.co.uk/Account/GetBillingWithLogin/", params = auth, proxies = self.proxy_dict)
        return req_obj        
    
    def login_iv(self):
        
        login_data = dict(userId = "Pritesh.saparia@tatacommunications.com",password ="$Insightsdb17")
        req_obj = requests.Session()
        req_obj.post("https://my.insideview.com/iv/login.do", login_data, proxies = self.proxy_dict)
        return req_obj
    
    def login_discover(self):
        req_obj = requests.Session()
        auth = {
        "username":"neeraj.jain@tatacommunications.com",
        "password":"Insights@123",
        "_spring_security_remember_me":True,
        "submit":"Login"
        }
        req_obj.post("https://go.discoverydb.com/eui/api/authentication", params = auth, proxies = self.proxy_dict)
        return req_obj

    def searchResults(self, query):
        data_template = ["address","company_url","company_name", "ticker", "city","country","PageNumber","pid","stripped_url","stripped_country","stripped_name","result_page","search_term"]
        query = re.sub(r'[^A-Za-z0-9\&\@\.\\\* ]',"",query)
        req = dict(req_obj_kable = self.req_obj_kable,
                   req_obj_iv = self.req_obj_iv ,
                   req_obj_discover = self.req_obj_discover)
        stage_1_list =  self.multitask_obj.job_submitter(query, req)
        print "\t=-=-=-=stage1=-=-=-="
        print json.dumps(stage_1_list, indent=4), type(stage_1_list)
        kable_iv, input_list = merger( mergeCaller(stage_1_list))
        kable_iv = vascodafrog(kable_iv, input_list)
        for each in range(len(kable_iv)):
            kable_iv[each]["id"] = each
            for keys in data_template:
                if keys not in kable_iv[each]:
                    kable_iv[each][keys] = ""
        # print "\n\n\n"
        # kable_iv
        # print "\n\n\n"
        # print "\t=-=-=-=-=-=-="
        # temp_list = []
        # for value in stage_1_list:
        #     temp_list.extend(stage_1_list[value])
        # print "\t=-=-=-=stage1=-=-=-=", temp_list
        # stage_2_list = self.siteMerger(temp_list)
        # stage_2_list = sorted(stage_2_list, key=lambda x:len(x["site_link"]), reverse=True)
        # print "\t=-=-=-=stage1=-=-=-=", stage_2_list
        tmp_1 = filter(lambda each:each["stripped_name"].startswith(each["search_term"]),kable_iv)
        tmp_2 = filter(lambda each:not each["stripped_name"].startswith(each["search_term"]),kable_iv)
        tmp_3, tmp_4 = [],[]
        if tmp_2:
            tmp_3 = filter(lambda each:each["stripped_name"].startswith(each["search_term"].split()[0]),tmp_2)
            tmp_4 = filter(lambda each:not each["stripped_name"].startswith(each["search_term"].split()[0]),tmp_2)
        kable_iv = tmp_1 + tmp_3 + tmp_4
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