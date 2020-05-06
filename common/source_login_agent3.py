import json
import time
import pickle
import random
import requests

import redis
import traceback
from bs4 import BeautifulSoup
from gearman import GearmanWorker,GearmanClient
from common.get_proxy import GetProxyClass

class Agent3SourceLogin(object):
    def __init__(self):
        self.ttl = 880000000
        self.login_verifier = [
            #"https://tata.agent3.net/api/regions?limit=10"
            "https://apps.agent3.net/pulse/api/regions?limit=10000",
            "https://apps.agent3.net/pulse/api/intent/weeks?limit=1000"
        ]
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=9)
        with open("./web/config.json") as filename: self.config = json.load(filename)
        self.gm_worker = GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = GearmanClient([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker.register_task("login_request_agent3",self.login_interface)
        self.proxy_dict = GetProxyClass().getProxy()
        self.current_milli_time = lambda: int(round(time.time() * 1000))
        self.threshold = 3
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
        except Exception:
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
                print "TIMEOUT : ",diary["timeout"]
                try:
                    #headers = {
                    #        "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.36",
                    #        "Connection": "close"
                    #}
                    headers = {
                        'Host': 'apps.agent3.net',
                        'User-Agent': 'Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:75.0) Gecko/20100101 Firefox/75.0',
                        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                        'Accept-Language': 'en-US,en;q=0.5',
                        'Accept-Encoding': 'gzip, deflate, br',
                        'DNT': '1',
                        'Connection': 'keep-alive',
                        'Upgrade-Insecure-Requests': '1'}
                    #session.headers.update(headers)
                    time.sleep(1)
                    #req = session.get("https://tata.agent3.net/auth/login?next=/", proxies = self.proxy_dict, timeout=diary["timeout"])
                    req = session.get("https://apps.agent3.net/pulse/auth/login?next=/", proxies = self.proxy_dict, timeout=diary["timeout"])
                    soup = BeautifulSoup(req.text, 'html.parser')
                    returnUrl = soup.find('input', {'id': 'ReturnUrl'}).attrs['value']
                    xsrf = soup.find('input', {'name': '__RequestVerificationToken'}).attrs['value']
                    payload = {
                            'ReturnUrl': returnUrl,
                            '__RequestVerificationToken': xsrf,
                            'Email': "Raunaq.bathija@tatacommunications.com",
                            'Password': "password123$"
                    }
                    time.sleep(1)
                    req = session.post("https://login.agent3.net/Account/Login?returnUrl={}".format(returnUrl),proxies = self.proxy_dict, data=payload, timeout=diary["timeout"])
                    soup = BeautifulSoup(req.text, 'html.parser')
                    payload = {
                            'id_token': soup.find('input', {'name': 'id_token'}).attrs['value'],
                            'access_token': soup.find('input', {'name': 'access_token'}).attrs['value'],
                            'token_type': soup.find('input', {'name': 'token_type'}).attrs['value'],
                            'expires_in': soup.find('input', {'name': 'expires_in'}).attrs['value'],
                            'scope': soup.find('input', {'name': 'scope'}).attrs['value'],
                            'state': soup.find('input', {'name': 'state'}).attrs['value'],
                            'session_state': soup.find('input', {'name': 'session_state'}).attrs['value']
                    }
                    time.sleep(1)
                    #req = session.post('https://tata.agent3.net/auth/callback', data=payload,proxies = self.proxy_dict, timeout=diary["timeout"])
                    req = session.post('https://apps.agent3.net/pulse/auth/callback', data=payload,proxies = self.proxy_dict, timeout=diary["timeout"])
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
    #def login_interface(self):
        print "GET CALLED"
        diary = {}
        diary["source_name"] = "agent3"
        diary["session_info"] = self.get_saved_session(diary["source_name"])
        if bool(self.current_milli_time() - int(diary["session_info"]["timestamp"]) >= 300000):
            print "In Flow"
            self.session_login(diary)
            self.save_login_status(diary)
            self.save_session(diary)
        else: print "Considered session active"
        print "DONE WITH THE JOB"
        return json.dumps(diary)
    
if __name__ == '__main__':
    #Agent3SourceLogin().login_interface()
    Agent3SourceLogin().gm_worker.work()
    
