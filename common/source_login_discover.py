import json
import time
import pickle
import random
import requests

import redis
import traceback
from gearman import GearmanWorker,GearmanClient
from common.get_proxy import GetProxyClass

class DiscoverSourceLogin(object):
    def __init__(self):
        self.ttl = 880000000
        self.login_verifier = [
           "https://go.discoverydb.com/eui/api/rest/companies/5424"
        ]
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=9)
        with open("./web/config.json") as filename: self.config = json.load(filename)
        self.gm_worker = GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = GearmanClient([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker.register_task("login_request_discover",self.login_interface)
        self.proxy_dict = GetProxyClass().getProxy()
        self.current_milli_time = lambda: int(round(time.time() * 1000))
        self.threshold = 3
        self.base_url = "https://go.discoverydb.com/eui/api/authentication"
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
            print "ATTEMPT FAILED :: ",traceback.format_exc(),e
        return session_active

    def get_auth_headers(self):
        # old_dennisNerdy_chrome = "0c0efa0b315700ef2c162834bb912416" #expired - checked on 20nov2018
        dennisNerdy_cookie = {"chrome":"0afbd8c2f55f1eaf23f087e3fe0f23cc","firefox":"4ea71f26522bb7eedfe1e200a19f37fa"}
        headers = {
            "accept-encoding":"gzip, deflate, br",
            "accept-language":"en-GB,en-US;q=0.9,en;q=0.8",
            "content-type":"application/x-www-form-urlencoded; charset=UTF-8",
            "origin":"https://go.discoverydb.com",
            "referer":"https://go.discoverydb.com/eui/",
            "cookie":"_dennisNedry={}".format(dennisNerdy_cookie["chrome"]),
            "user-agent":"Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/63.0.3239.108 Safari/537.36"
            }
        auth = {
            "username":"neeraj.jain@tatacommunications.com",
            "password":"Password@123",
            "_spring_security_remember_me":False,
            "submit":"Login"
            }
        return auth, headers

    def session_login(self,diary):
        browser_name = "ASMI_2.0"
        diary["login_status"] = self.get_login_status(diary["source_name"])
        try:
            if diary["login_status"]["attempts"] >= self.threshold:
                print "ALREADY CROSSED ATTEMPTS LIMIT"
            else:
                diary["login_status"]["attempts"] = 0
                diary["login_status"]["repeated_alert_count"] = 0
            auth, headers = self.get_auth_headers()
            cookie_string = headers["cookie"]
            while diary["login_status"]["attempts"] < self.threshold:
                session = requests.Session()
                status_valid = False
                diary["timeout"] = diary["login_status"]["attempts"] * 30 + 60
                try:
                    resp = session.post(self.base_url, headers=headers, params = auth, proxies = self.proxy_dict,timeout=60)
                    if "cookie" in headers: del headers["cookie"]
                    headers["x-xsrf-token"] = dict(session.cookies)["XSRF-TOKEN"]
                    session.headers.update(headers)
                    if resp.status_code == 200: #and resp.json().get("browserRegistered", False):
                        browser_resp = session.get("https://go.discoverydb.com/eui/api/rest/registeredbrowsers", proxies = self.proxy_dict)
                        if browser_resp.status_code == 200:
                            reg_browser = sorted(browser_resp.json(), key=lambda x:x["lastLogin"], reverse=True)
                            renamed_browser = filter(lambda x:x['browserName'] == browser_name,reg_browser)
                            if not renamed_browser:
                                cookie_string = cookie_string + "; " + "; ".join([str(x)+"="+str(y) for x,y in dict(session.cookies).items()])
                                headers["cookie"] = cookie_string
                                headers["content-type"] = "application/json;charset=UTF-8"
                                reg_browser[0]["browserName"] = browser_name
                                requests.post("https://go.discoverydb.com/eui/api/rest/registeredbrowsers", cookies=dict(session.cookies), headers=headers, data=json.dumps(reg_browser[0]), proxies = self.proxy_dict)
                                print "\tNew browser registered..!! ==>", reg_browser[0]
                                alert = {
                                    "alert":"ALERT ::: New browser has been registered for Discover.<br>Details : {0}.".format(json.dumps(reg_browser[0])),
                                    "recipients": ["vishwvir@lightinfosys.com","chinmaya@lightinfosys.com","shashank@lightinfosys.com"]
                                    }
                                self.gm_client.submit_job("alert_about_issues", json.dumps(alert), background=True)
                            else:
                                print "\tBrowser already registered..! ==>", renamed_browser[0]
                            print "\tTotal Browsers: ", len(reg_browser)
                except Exception:
                    print "Error in session_login:\n", traceback.format_exc()
                status_valid = self.session_verifier(session,diary)
                self.reset_values(diary,status_valid,session)
                if status_valid : break
            else: self.generate_alert(diary)
        except Exception as e:
            diary["error"] = e
            self.generate_alert(diary)
            print e

    def login_interface(self,_,gd):
        print "GET CALLED"
        diary = {}
        diary["source_name"] = "discover"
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
    # DiscoverSourceLogin().login_interface("","")
    DiscoverSourceLogin().gm_worker.work()
