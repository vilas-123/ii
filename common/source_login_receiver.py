import json
import time
import pickle
import random
import requests

import redis
import traceback
from gearman import GearmanWorker
from gearman import GearmanClient
from common.get_proxy import GetProxyClass

class Receiver(object):
    def __init__(self):
        self.ttl = 880000000
        self.req_obj_map = {
            "kable": ["https://technology.globaldata.com/ict-client-prospector/Summary?Id=oracle_corporation"],
            "agent3" : ["https://tata.agent3.net/api/regions?limit=10"],
            "discover": ["https://go.discoverydb.com/eui/api/rest/companies/5424"]
        }
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=9)
        with open("./web/config.json") as filename: self.config = json.load(filename)
        self.gm_worker = GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = GearmanClient([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker.register_task(str(self.config["login_request"]),self.request_accepter)
        self.proxy_dict = GetProxyClass().getProxy()
        self.current_milli_time = lambda: int(round(time.time() * 1000))
        self.active_sources = ["kable","agent3"]
        if self.config["production_server"]:
            self.active_sources.append("discover")
        self.auth_sources = ["kable","agent3","discover","iv"]
        self.generate_sessions()

    def get_saved_session(self,source_name):
        login_obj = {"session":"","timestamp":0}
        if self.redis_obj.exists("LOGIN_REQ_OBJECTS"+"_"+str(source_name.upper())):
            login_obj = json.loads(self.redis_obj.get("LOGIN_REQ_OBJECTS"+"_"+str(source_name.upper())))
        return login_obj

    def save_sessions(self,data):
        try:
            self.redis_obj.setex("LOGIN_REQ_OBJECTS", self.ttl, json.dumps(data))
        except Exception:
            print traceback.format_exc()

    def session_verifier(self,session_info,source_name):
        session_active = False
        try:
            if session_info["session"]:
                res = pickle.loads(session_info["session"]).get(str(random.choice(self.req_obj_map[source_name])), proxies = self.proxy_dict, timeout=60)
                res.json()
                session_active = True
                print "Verified for :",source_name
        except Exception:
            print "Failed for :",source_name
        return session_active

    def session_login(self,source_name):
        session_info = {"session" : "","timestamp" : self.current_milli_time()}
        try:
            if source_name in self.active_sources:
                get_session_job_result = json.loads(self.gm_client.submit_job("login_request_"+str(source_name), json.dumps({}) , background= False).result) #currently blank but you can add fields
                session_info = get_session_job_result["session_info"]
            else: print "Inactive source:",source_name
        except Exception:
            print traceback.format_exc()
        return session_info

    def get_session(self,source_name):
        session_info = self.get_saved_session(source_name)
        try:
            session_timeout = 1770000 
            if source_name in ["kable"]:
                session_timeout = 270000
            if bool(self.current_milli_time() - int(session_info["timestamp"]) >= session_timeout):
                session_active = self.session_verifier(session_info,source_name)
                if not session_active:
                    print "Session Expired" if session_info["timestamp"] else "First Time" ,":::",source_name
                    session_info = self.session_login(source_name)
                else: print "Found Active Session",":::",source_name
            else: print "Retreived From Redis",":::",source_name
        except Exception:
            print traceback.format_exc()
        return session_info

    def generate_sessions(self):
        print "In generate_sessions"
        data = {
                "iv": pickle.dumps(""),
                "kable": pickle.dumps(""),
                "discover": pickle.dumps(""),
                "agent3": pickle.dumps("")
        }
        try:
            for each_source in self.auth_sources:
                data[each_source] = self.get_session(each_source)["session"]
                time.sleep(1)
        except Exception:
            print traceback.format_exc()
        self.save_sessions(data)
        print "Done With The Generate_Sessions JOB"

    def request_accepter(self, gjob, gdata):
    # def request_accepter(self, source_name):
        print "login verifier called"
        try:
            source_session = {"session":"","timestamp":self.current_milli_time()}
            source_name = json.loads(gdata.data)
            if not source_name:
                self.generate_sessions()
            else:
                print "VIP CALL :",source_name
                source_session = self.get_session(source_name)
        except Exception:
            print traceback.format_exc()
        print "DONE WITH THE JOB"
        return json.dumps(source_session)

if __name__ == '__main__':
    # Receiver().request_accepter("")
    Receiver().gm_worker.work()
