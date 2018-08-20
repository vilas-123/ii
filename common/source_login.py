import re
import json
import time
import redis
import pickle
import random
import requests
import traceback

from gearman import GearmanWorker
from gearman import GearmanClient
from bs4 import BeautifulSoup

from common.get_proxy import GetProxyClass

class Helper(object):
    def __init__(self):
        super(Helper,self).__init__()
        self.ttl = 880000000
        with open("./web/config.json") as filename: self.config = json.load(filename)
        self.gm_worker = GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = GearmanClient([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker.register_task(str(self.config["login_request"]),self.request_accepter)
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=9)
        self.proxy_dict = GetProxyClass().getProxy()
        self.current_milli_time = lambda: int(round(time.time() * 1000))

    def getRedisSession(self,source_name):
        login_obj = {}
        if self.redis_obj.exists("LOGIN_REQ_OBJECTS"+"_"+str(source_name.upper())):
            login_obj = json.loads(self.redis_obj.get("LOGIN_REQ_OBJECTS"+"_"+str(source_name.upper())))
        return login_obj

    def setRedisSession(self,req_obj,source_name):
        self.redis_obj.setex(
            "LOGIN_REQ_OBJECTS_"+source_name.upper(),
            self.ttl,
            json.dumps(
                {
                    "session":pickle.dumps(req_obj),
                    "timestamp":self.current_milli_time()
                }
            )
        )

    def loginStatus(self,source_name,status_valid,attemp,session):
        if not status_valid and attemp >-1:
            self.alert(source_name,"LOGIN FAILED")
            self.get_set_attemps(source_name,"SET",-1)
        if not status_valid:
            session = ""
        self.setRedisSession(session,source_name)
        return session

    def get_set_attemps(self,source_name,job_type,count):
        if job_type == "SET":
            self.redis_obj.setex("LOGIN_REQ_COUNT_"+str(source_name.upper()), self.ttl, count)
        elif self.redis_obj.exists("LOGIN_REQ_COUNT_"+str(source_name.upper())):
            count = json.loads(self.redis_obj.get("LOGIN_REQ_COUNT_"+str(source_name.upper())))
        return count

    def reqObjVerifier(self,req_obj,source_name):
        status_valid = False
        try:
            if req_obj:
                res = req_obj.get(self.req_obj_map[source_name], proxies = self.proxy_dict, timeout=7)
                res.json()
                status_valid = True
                print "verified for :",source_name
        except Exception:
            print "failed for :",source_name
        return status_valid

    def getSession(self, source_name):
        print "in getSession for ",source_name
        session = pickle.dumps("")
        try:
            login_obj = self.getRedisSession(source_name)
            if (not login_obj) or (login_obj and self.current_milli_time() - int(login_obj["timestamp"]) >= 1770000):
                session = pickle.loads(login_obj["session"]) if login_obj else ""
                status_valid = self.reqObjVerifier(session,source_name)
                if not status_valid: session = self.login_map[source_name]()
                session = pickle.dumps(session)
            else:
                session = login_obj["session"]
                print "retreived from redis"
        except Exception :
            print traceback.format_exc()
        print "Done for ",source_name
        return session

    def loginAllSources(self):
        try:
            data = {
                "iv": pickle.dumps(""),
                "kable": pickle.dumps(""),
                "discover": pickle.dumps(""),
                "agent3": pickle.dumps("")
            }
            data["kable"] = self.getSession("kable")
            time.sleep(1)
            data["agent3"] = self.getSession("agent3")
            #time.sleep(1)
            #data["discover"] = self.getSession("discover")
            # time.sleep(1)
            # data["iv"] = self.getSession("iv")
            self.redis_obj.setex("LOGIN_REQ_OBJECTS", self.ttl, json.dumps(data))
        except Exception:
            print traceback.format_exc()

    def alert(self,source_name,error):
        alert = {
            "alert":"ALERT ::: IP ::" + self.config["user_ip"] +"@"+ self.config["user_name"] +"::::: Please check login credentials and login flow for {0}.\nERROR : {1}.".format(source_name,error),
            "recipients" : ["vishwvir@lightinfosys.com","chinmaya@lightinfosys.com","shashank@lightinfosys.com"]
        }
        self.gm_client.submit_job("alert_about_issues", json.dumps(alert), background=True)

class SourceLogins(Helper):
    def __init__(self):
        super(SourceLogins,self).__init__()
        self.login_map = {
            "kable": self.login_Kable,
            "agent3" : self.agent3Login,
            "discover": self.login_discover
        }
        self.req_obj_map = {
            "kable": "https://technology.globaldata.com/ict-client-prospector/Summary?Id=oracle_corporation",
            "agent3" : "https://tata.agent3.net/api/regions?limit=10",
            "discover": "https://go.discoverydb.com/eui/api/rest/companies/5424"
        }
        self.loginAllSources()

    def login_Kable(self):
        session = requests.Session()
        status_valid = False
        try:
            params = {
                "pwd":"tata@123",
                "rme":False,
                "uid":"Raunaq.bathija@tatacommunications.com"
            }
            url = "https://technology.globaldata.com/Account/GetBillingWithLogin/"
            attemps = int(self.get_set_attemps("kable","GET",1))
            source_name = "kable"
            timeout = 30
            if attemps>-1:
                session.post(url, params = params, proxies = self.proxy_dict,timeout=60)
                status_valid = self.reqObjVerifier(session,source_name)
        except Exception:
            print traceback.format_exc()
        session = self.loginStatus(source_name,status_valid,attemps,session)
        return session

    def agent3Login(self):
        session = requests.Session()
        status_valid = False
        attemps = int(self.get_set_attemps("agent3","GET",1))
        source_name = "agent3"
        try:
            if attemps >-1 :
                headers = {
                        "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.36",
                        "Connection": "close"
                }
                session.headers.update(headers)
                time.sleep(1)
                req = session.get("https://tata.agent3.net/auth/login?next=/", proxies = self.proxy_dict, timeout=60)
                soup = BeautifulSoup(req.text, 'html.parser')
                returnUrl = soup.find('input', {'id': 'ReturnUrl'}).attrs['value']
                xsrf = soup.find('input', {'name': '__RequestVerificationToken'}).attrs['value']
                payload = {
                        'ReturnUrl': returnUrl,
                        '__RequestVerificationToken': xsrf,
                        'Email': "tanvi.anand@tatacommunications.com",
                        'Password': "Coldplay2017",
                }
                time.sleep(1)
                req = session.post("https://tata.login.agent3.net/ids/account/login?returnUrl={}".format(returnUrl),proxies = self.proxy_dict, data=payload, timeout=60)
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
                req = session.post('https://tata.agent3.net/auth/callback', data=payload,proxies = self.proxy_dict, timeout=60)
                status_valid = self.reqObjVerifier(session,source_name)
        except Exception as e:
            print "ERROR in Agent 3 Login : ", traceback.format_exc()
        session = self.loginStatus(source_name,status_valid,attemps,session)
        return session

    def login_discover(self):
        session = requests.Session()
        status_valid = False
        source_name = "discover"
        attemps = int(self.get_set_attemps(source_name,"GET",1))
        dennisNerdy_cookie = {"chrome":"18dc47414f8bc1332ddff39b4ca9ce07","firefox":"4ea71f26522bb7eedfe1e200a19f37fa"}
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
            "password":"Intent@2018",
            "_spring_security_remember_me":False,
            "submit":"Login"
            }
        try:
            if attemps>-1:
                session.post("https://go.discoverydb.com/eui/api/authentication", headers=headers, params = auth, proxies = self.proxy_dict,timeout=60)
                status_valid = self.reqObjVerifier(session,source_name)
        except Exception as e:
            print "Error in login_discover:\n", traceback.format_exc(), e
        session = self.loginStatus(source_name,status_valid,attemps,session)
        return session

    def login_iv(self):
        session = requests.Session()
        try:
            params = {
                "userId" : "Pritesh.saparia@tatacommunications.com",
                "password" : "$Insightsdb17"
            }
            url = "https://my.insideview.com/iv/login.do"
            attemps = int(self.get_set_attemps("iv","GET",1))
            source_name = "iv"
            if attemps>-1:
                session.get(url, login_data, proxies = self.proxy_dict,timeout=60)
                status_valid = self.reqObjVerifier(session,source_name)
        except Exception:
            print traceback.format_exc()
        session = self.loginStatus(source_name,status_valid,attemps,session)
        return session

    def request_accepter(self, gjob, gdata):
    # def request_accepter(self, source_name):
        try:
            source_session = {}
            source_name = json.loads(gdata.data)
            print "login verifier called"
            if source_name: source_session = {"session":self.getSession(source_name),"timestamp":int(round(time.time() * 1000))}
            else: self.loginAllSources()
        except Exception:
            print traceback.format_exc()
        return json.dumps(source_session)

if __name__ == '__main__':
    SourceLogins().gm_worker.work()
