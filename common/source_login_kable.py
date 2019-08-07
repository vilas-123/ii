import json
import time
import pickle
import random
import requests

import redis
import traceback
from gearman import GearmanWorker,GearmanClient
from common.get_proxy import GetProxyClass

class KableSourceLogin(object):
    def __init__(self):
        self.ttl = 880000000
        self.login_verifier = [
            "https://technology.globaldata.com/ict-client-prospector/Summary?Id=microsoft_corporation",
            "https://technology.globaldata.com/ict-client-prospector/Summary?Id=tata-steel",
            "https://technology.globaldata.com/ict-client-prospector/Summary?Id=apple_inc",
            "https://technology.globaldata.com/ict-client-prospector/Summary?Id=samsung_electronics_co_ltd",
            "https://technology.globaldata.com/ict-client-prospector/Summary?Id=ping_an_insurance_group_company_of_china_ltd",
            "https://technology.globaldata.com/ict-client-prospector/Summary?Id=comcast_corporation"
        ]
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=9)
        with open("./web/config.json") as filename: self.config = json.load(filename)
        self.gm_worker = GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = GearmanClient([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker.register_task("login_request_kable",self.login_interface)
        self.proxy_dict = GetProxyClass().getProxy()
        self.current_milli_time = lambda: int(round(time.time() * 1000))
        self.threshold = 3
        self.headers = {
            "Connection": "keep-alive",
            "Upgrade-Insecure-Requests": "1",
            "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/73.0.3683.103 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8",
            "Accept-Encoding": "gzip, deflate, br",
            "Accept-Language": "en-GB,en-US;q=0.9,en;q=0.8"
        }
        self.form_data = {
            "EmailAddress": "sanjeev.nair2@tatacommunications.com",
            "Password": "LightKable@123",
            "RememberMe": "false"
        }
        self.params = {
            "ReturnUrl": "https://technology.globaldata.com/"
        }
        self.base = "https://login.globaldata.com/Login/Index/technology?ReturnUrl=https%3A%2F%2Ftechnology.globaldata.com%2F"
        self.home = "https://technology.globaldata.com/HomePage/Home"
        self.sleep_base = 1
        print "ACTIVE"
    
    def get_saved_session(self,source_name):
        login_obj = {"session":"","timestamp":0}
        if self.redis_obj.exists("LOGIN_REQ_OBJECTS"+"_"+str(source_name.upper())):
            login_obj = json.loads(self.redis_obj.get("LOGIN_REQ_OBJECTS"+"_"+str(source_name.upper())))
        return login_obj
    
    def get_login_status(self,source_name):
        login_status = {
            "attempts" : 0,
            "notified" : False,
            "timestamp": 0,
            "final_attempt_status" : True,
            "repeated_alert_count" : 0
        }
        if self.redis_obj.exists("LOGIN_STATUS_"+str(source_name.upper())):
            login_status = json.loads(self.redis_obj.get("LOGIN_STATUS_"+str(source_name.upper())))
        return login_status
    
    def save_session(self,diary):
        source_name = diary["source_name"]
        self.redis_obj.setex(
            "LOGIN_REQ_OBJECTS_"+source_name.upper(),
            self.ttl,
            json.dumps(
                {
                    "session" : diary["session_info"]["session"],
                    "timestamp" : self.current_milli_time()
                }
            )
        )
        
    def save_login_status(self,diary):
        login_status,source_name = diary["login_status"],diary["source_name"]
        self.redis_obj.setex(
            "LOGIN_STATUS_"+source_name.upper(),
            self.ttl,
            json.dumps(
                {
                    "attempts" : login_status["attempts"],
                    "notified" : login_status["notified"],
                    "timestamp": self.current_milli_time(),
                    "final_attempt_status" : login_status["final_attempt_status"] ,
                    "repeated_alert_count" : login_status["repeated_alert_count"]
                }
            )
        )
        
    def generate_alert(self,diary):
        try:
            print "IN ALERT"
            error = diary.get("error","LOGIN FAILED")
            source_name = diary["source_name"]
            external_error = bool("error" in diary)
            repeated_alert_exceed = bool(diary["login_status"]["repeated_alert_count"] > 0 and diary["login_status"]["repeated_alert_count"] % 2 == 0)
            if repeated_alert_exceed: diary["login_status"]["repeated_alert_count"] += 1
            if external_error or bool((not diary["login_status"]["notified"] or repeated_alert_exceed) and not diary["login_status"]["final_attempt_status"]):
                alert = {
                    "alert": "ALERT ::: >REPEATED {2} <:::: Please check login credentials and login flow for {0}.\nERROR : {1}.".format(source_name,error,str(bool(repeated_alert_exceed))),
                    "recipients" : ["vishwvir@lightinfosys.com","chinmaya@lightinfosys.com","shashank@lightinfosys.com"]
                }
                self.gm_client.submit_job("alert_about_issues", json.dumps(alert), background=True)
                if not external_error: diary["login_status"]["notified"] = True
                print "ALERT CALL SENT"
            else:
                diary["login_status"]["repeated_alert_count"] += 1
                print "ALERT ALREADY SENT"
        except Exception :
            print traceback.format_exc()
    
    def reset_values(self,diary,status_valid,session):
        if not status_valid:
            print "Re-Attempt"
            diary["login_status"]["attempts"] += 1
            diary["login_status"]["final_attempt_status"] = False
            diary["session_info"]["session"] = ""
            sleep = diary["login_status"]["attempts"] + self.sleep_base
            print "slept for :: {} seconds".format(sleep)
            time.sleep(sleep)
        else:
            print "Got Success"
            diary["session_info"]["session"] = pickle.dumps(session)
            diary["login_status"]["final_attempt_status"] = True
            diary["login_status"]["notified"] = False
        diary["session_info"]["timestamp"] = self.current_milli_time()
    
    def session_verifier(self,session,diary):
        session_active = False
        try:
            if session:
                select_link = str(random.choice(self.login_verifier))
                res = session.get(select_link, proxies = self.proxy_dict, timeout= diary["timeout"])
                res.json()
                session_active = True
        except Exception as e:
            print "ATTEMPT FAILED :: ",e
        return session_active

    def session_login(self,diary):
        diary["login_status"] = self.get_login_status(diary["source_name"])
        try:
            if diary["login_status"]["attempts"] >= self.threshold:
                print "ALEARY CROSSED ATTEMPTS LIMIT"
            else:
                diary["login_status"]["attempts"] = 0
                diary["login_status"]["repeated_alert_count"] = 0
            while diary["login_status"]["attempts"] < self.threshold:
                session = requests.Session()
                status_valid = False
                diary["timeout"] = diary["login_status"]["attempts"] * 30 + 60
                try:
                    session = requests.Session()
                    session.headers = dict(self.headers)
                    response = session.post(self.base,params = self.params,data = self.form_data,proxies = self.proxy_dict,timeout = diary["timeout"])
                    time.sleep(3)
                    response = session.get(self.home,proxies = self.proxy_dict,timeout = diary["timeout"])
                    time.sleep(3)
                except Exception:
                    print traceback.format_exc()
                status_valid = self.session_verifier(session,diary)
                self.reset_values(diary,status_valid,session)
                if status_valid : break
            else: self.generate_alert(diary)
        except Exception as e:
            diary["error"] = e
            self.generate_alert(diary)
            print e
        
    def login_interface(self,_,gd):
    # def login_interface(self):
        print "GET CALLED"
        diary = {}
        diary["source_name"] = "kable"
        diary["session_info"] = self.get_saved_session(diary["source_name"])
        if bool(self.current_milli_time() - int(diary["session_info"]["timestamp"]) >= 300000):
            print "In Login Flow"
            self.session_login(diary)
            self.save_login_status(diary)
            self.save_session(diary)
        else: print "Considered session active"
        print "DONE WITH THE JOB"
        return json.dumps(diary)
    
if __name__ == '__main__':
    # KableSourceLogin().login_interface()
    KableSourceLogin().gm_worker.work()