import gearman
import json
import requests
from common.kable import kableCall
class Runner(object):
    def __init__(self):
        with open("common/config.json") as filename:
            self.config = json.load(filename)
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.config["chat_worker"]),self.run)
        self.req_obj_cable = self.login_cable()
        self.req_obj_iv = self.login_iv()
        self.req_obj_discover = self.login_discover()
        self.sites_to_search = ["kable","discover","iv"]

    def run(self, gearman_job, job):
        print "in chat_worker run"
        print job.data
    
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
        req_obj.get("https://intelligence.kable.co.uk/Account/GetBillingWithLogin/", params = auth)
        return req_obj        
    
    def login_iv(self):
        login_data = dict(userId = "Pritesh.saparia@tatacommunications.com",password ="$Allthebest2017")
        req_obj = requests.Session()
        req_obj.post("https://my.insideview.com/iv/login.do", login_data)
        return req_obj
    
    def login_discover(self):
        req_obj = requests.Session()
        auth = {
        "username":"neeraj.jain@tatacommunications.com",
        "password":"Tata@123",
        "_spring_security_remember_me":True,
        "submit":"Login"
        }
        req_obj.post("https://go.discoverydb.com/eui/api/authentication", params = auth)
        return req_obj

    def searchResults(self, query):
        stage_1_list = dict( zip( self.sites_to_search, map(lambda x:self.searchCaller(globals()["self.req_obj_"+x],query,x), self.sites_to_search)))
        stage_2_list = self.siteMerger(stage_1_list)    
        return stage_2_list

    def searchCaller(req_obj, query, sitename):
        if sitename == "kable":
            list_dictionary = kableCall(req_obj, query)
        elif sitename == "discover":
            list_dictionary = discoverCall(req_obj, query)
        elif sitename == "iv":
            list_dictionary = ivCall(req_obj, query)
        return list_dictionary

    def siteMerger(self, stage_1_list):
        for dict_index in range(len(stage_1_list)):
            valz = filter(lambda x:dictCompare(x,iter),stage_1_list[dict_index:])
            if "id" not in stage_1_list[dict_index]:
                stage_1_list[dict_index]["id"] = dict_index
            if valz and "id" in valz and valz["id"] < stage_1_list[dict_index]["id"]:
                stage_1_list[dict_index]["id"] = valz["id"]
        return stage_1_list

    def dictCompare(self, dict1 , dict2):
        returnvalue = false
        for keys in dict1:
            if dict1[keys] == dict2[keys] and dict1[keys]:
                if not counter:
                    counter = true
                else:
                    returnvalue = true
                    break
        return returnvalue
                
    
if __name__ == '__main__':
    run_obj = Runner()
    run_obj.gm_worker.work()