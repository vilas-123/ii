import gearman
import redis
import json
from common.get_proxy import GetProxyClass
import requests
import pickle
import time
import re, os
import pickle, traceback, random
from bs4 import BeautifulSoup
from common.get_proxy import GetProxyClass
from tatabot.telegram_alarm.telegram_alarm import TelegramAlarm

class SourceLogins():

    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.config["login_request"]),self.request_accepter)
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=9)
        self.proxy_dict = GetProxyClass().getProxy()
        self.initializeLogins()
        self.telegram_alarm = TelegramAlarm()
        
        self.ttl = 880000000
        self.saveLogin()

    def telegramAlert(self,error):
        error_dict = {"worker_name" : str(self.config["login_request"]), "error_desc" : str(error)}
        if self.config["production_server"] : self.telegram_alarm.telegramAlert(error_dict)

    def initializeLogins(self):
        if not os.path.exists("common/session_files"):
            os.mkdir("common/session_files")

        if os.path.exists("common/session_files/agent3session.pickle"):
            with open('common/session_files/agent3session.pickle') as f:
                self.redis_obj_agent3 = pickle.load(f)
                # print "got agent3 session from directory..."
        else:
            self.redis_obj_agent3 = self.agent3Login()

        if os.path.exists("common/session_files/discoversession.pickle"):
            with open('common/session_files/discoversession.pickle') as f:
                self.req_obj_discover = pickle.load(f)
        else:
            self.req_obj_discover = self.login_discover()

        if os.path.exists("common/session_files/ivsession.pickle"):
            with open('common/session_files/ivsession.pickle') as f:
                self.req_obj_iv = pickle.load(f)
        else:
            self.req_obj_iv = ""

        if os.path.exists("common/session_files/kablesession.pickle"):
            with open('common/session_files/kablesession.pickle') as f:
                self.req_obj_kable = pickle.load(f)
        else:
            self.req_obj_kable = self.login_cable()

    def login_cable(self):

        headers =  {
                    "Accept":"text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                    # "Connection":"keep-alive",
                    "Content-Type":	"application/x-www-form-urlencoded",
                    "User-Agent":"Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:53.0) Gecko/20100101 Firefox/53.0"
                    }
        auth = {
            "pwd":"tata@123",
            "rme":"true",
            "uid":"Raunaq.bathija@tatacommunications.com"
            }
        req_obj = requests.Session()
        try:
            # req_obj.get("https://intelligence.kable.co.uk/Account/GetBillingWithLogin/", params = auth, headers = headers)
            req_obj.get("https://technology.globaldata.com/Account/GetBillingWithLogin/", params = auth, proxies = self.proxy_dict)
            print "Logged in kable"
        except Exception as e:
            print "Error in Kable Login:\n", traceback.format_exc()
            self.telegramAlert(e)
        return req_obj

    def login_iv(self):
        login_data = dict(userId = "Pritesh.saparia@tatacommunications.com",password ="$Insightsdb17")
        req_obj = requests.Session()
        try:
            req_obj.post("https://my.insideview.com/iv/login.do", login_data, proxies = self.proxy_dict)
        except Exception as e:
            print "Error in InsideView Login:\n", traceback.format_exc()
            self.telegramAlert(e)
        return req_obj

    def login_discover(self):
        req_obj = requests.Session()
        auth = {
        "username":"neeraj.jain@tatacommunications.com",
        "password":"Discover@2",
        "_spring_security_remember_me":True,
        "submit":"Login"
        }
        if not os.path.exists("common/session_files/discover_failed_counter.json"):
            failed_counter = 0
            with open("common/session_files/discover_failed_counter.json", "w") as f:
                json.dump({"counter" : 0},f)
        else:
            with open("common/session_files/discover_failed_counter.json") as f:
                failed_counter = json.load(f)
                failed_counter = failed_counter["counter"]
        try:
            if failed_counter < 3 and False: #hardcoding to stop hitting discover change later
                print "hitting url"
                res = req_obj.post("https://go.discoverydb.com/eui/api/authentication", params = auth, proxies = self.proxy_dict)
                if res.status_code != 200:
                    failed_counter += 1
                    with open("common/session_files/discover_failed_counter.json", "w") as f:
                        json.dump({"counter" : failed_counter},f)
                else:
                    print "Logged in discover"
            else:
                print "WARNING : Failed attempts limit exceeded for Discover. Please reset password."
                error = "WARNING : Failed attempts limit exceeded for Discover. Please reset password."
                #self.telegramAlert(error)
        except Exception as e:
            self.telegramAlert(e)
            print "Error in Discover Login:\n", traceback.format_exc()
        return req_obj

    def reqObjVerifier(self, req_obj, req_type ):
        print "in reqObjVerifier for ",req_type
        req_obj_map = {
            "discover": "https://go.discoverydb.com/eui/api/rest/companies/5424",
            "kable": "https://technology.globaldata.com/ict-client-prospector/Summary?Id=facebook_inc",
            "agent3" : "https://tata.agent3.net/api/regions?limit=10"
        }
        login_map = {
            "discover": self.login_discover,
            "kable": self.login_cable,
            "agent3": self.agent3Login
        }
        try:
            res = req_obj.get(req_obj_map[req_type], proxies = self.proxy_dict, timeout=3)
            res.json()
            print "response code : ",res.status_code
        except Exception as e:
            print "\nSession Expired for " + req_type
            print "Re-logging...."
            self.telegramAlert(e)
            req_obj = login_map[req_type]()
        return req_obj
    
    def saveLogin(self,source_name=""):
        data = {
                "iv": pickle.dumps(self.req_obj_iv),
                "kable": pickle.dumps(self.req_obj_kable),
                "discover": pickle.dumps(self.req_obj_discover),
                "agent3": pickle.dumps(self.redis_obj_agent3)
            }
        self.redis_obj.setex("LOGIN_REQ_OBJECTS", self.ttl, json.dumps(data))
        source_session ={}
        if source_name and source_name in data:
            print "source_name_found : ",source_name,  type(source_name)
            source_session = {"session":data[source_name],"timestamp":int(round(time.time() * 1000))}
        
        for each in data:
            self.redis_obj.setex("LOGIN_REQ_OBJECTS_"+each.upper(), self.ttl, json.dumps({"session":data[each],"timestamp":int(round(time.time() * 1000))}))
        
        with open('common/session_files/agent3session.pickle', 'w') as f:
            pickle.dump(self.redis_obj_agent3, f)
        with open('common/session_files/discoversession.pickle', 'w') as f:
            pickle.dump(self.req_obj_discover, f)
        with open('common/session_files/ivsession.pickle', 'w') as f:
            pickle.dump(self.req_obj_iv, f)
        with open('common/session_files/kablesession.pickle', 'w') as f:
            pickle.dump(self.redis_obj_agent3, f)
        return source_session

    def request_accepter(self, gjob, gdata):
        try:
            print "login verifier called"
            source_session = {}
            source_name = json.loads(gdata.data)
            self.req_obj_kable = self.reqObjVerifier(self.req_obj_kable, "kable")
            self.req_obj_iv = ""
            self.req_obj_discover = self.reqObjVerifier(self.req_obj_discover, "discover")
            #self.redis_obj_agent3 = self.agent3Login()
            self.redis_obj_agent3 = self.reqObjVerifier(self.redis_obj_agent3, "agent3")
            source_session = self.saveLogin(source_name)
        except Exception as e:
            print "Exception in login"
            self.telegramAlert(e)
        return json.dumps(source_session)

    def agent3Login(self):
        session = requests.Session()
        try:
            headers = {
                    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.36",
                    "Connection": "close"
            }
            session.headers.update(headers)
            req = session.get("https://tata.agent3.net/auth/login?next=/", timeout=10)
            soup = BeautifulSoup(req.text, 'html.parser')
            returnUrl = soup.find('input', {'id': 'ReturnUrl'}).attrs['value']
            xsrf = soup.find('input', {'name': '__RequestVerificationToken'}).attrs['value']
            payload = {
                    'ReturnUrl': returnUrl,
                    '__RequestVerificationToken': xsrf,
                    'Email': "tanvi.anand@tatacommunications.com",
                    'Password': "Coldplay2017",
            }
            req = session.post("https://tata.login.agent3.net/ids/account/login?returnUrl={}".format(returnUrl), data=payload, timeout=10)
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
            req = session.post('https://tata.agent3.net/auth/callback', data=payload, timeout=10)
            # username = "tanvi.anand@tatacommunications.com"
            # passwd = "Coldplay2017"
            # print "in Agent 3 login"
            # url_1 = "https://tata.agent3.net/"
            # user_agents_list = [
            #     "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/66.0.3359.139 Safari/537.36",
            #     # "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.36",
            #     # "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/41.0.2227.0 Safari/537.36"
            # 
            #     ]
            # self.user_agent = random.choice(user_agents_list)
            # self.headers = {
            #     'Connection':'close',
            #     "User-Agent": self.user_agent
            #     }
            # #--------- getting tokens 1 start --------------
            # # print "Agent 3 : hitting First URL, getting tokens"
            # res = session.get(url_1, headers=self.headers, proxies = self.proxy_dict)
            # html = res.content
            # soup = BeautifulSoup(html,'lxml')
            # raw_data = soup.find(id="modelJson").text
            # data = json.loads(raw_data.strip().replace("&quot;",'"'))
            # xsrf = data["antiForgery"]["value"]
            # requestid = data["requestId"]
            # signin_token = data["custom"]["signin"]
            # #--------- getting tokens 1 end --------------
            # 
            # # print json.dumps(data, indent = 4)
            # #
            # payload = {
            #     "idsrv.xsrf" : xsrf,
            #     "username" : username,
            #     "password" : passwd
            # }
            # 
            # #--------- getting tokens 2 start --------------
            # # print "Agent 3 : hitting 2nd URL, getting tokens"
            # url_2 = "https://tata.login.agent3.net/ids/login?signin=" + signin_token
            # res = session.post(url_2, headers=self.headers, data = payload, proxies = self.proxy_dict)
            # html = res.content
            # soup = BeautifulSoup(html,'lxml')
            # nonce_token = re.search(r"nonce=(\d+)", res.url)
            # nonce_token = nonce_token.group(1)
            # id_token = soup.find("input",{"name":"id_token"}).attrs["value"]
            # access_token = soup.find("input",{"name":"access_token"}).attrs["value"]
            # token_type = soup.find("input",{"name":"token_type"}).attrs["value"]
            # expires_in = soup.find("input",{"name":"expires_in"}).attrs["value"]
            # print "expires_in",expires_in
            # scope = soup.find("input",{"name":"scope"}).attrs["value"]
            # state = soup.find("input",{"name":"state"}).attrs["value"]
            # session_state = soup.find("input",{"name":"session_state"}).attrs["value"]
            # #--------- getting tokens 2 end --------------
            # 
            # # print "Agent 3 : hitting 3rd URL"
            # url_3 = "https://tata.login.agent3.net/ids/connect/authorize?state=" + state + "&nonce=" +  nonce_token + "&client_id=agent3-webapp&redirect_uri=https%3A%2F%2Ftata.agent3.net%2Fauth%2Fcallback&response_type=id_token%20token&scope=openid%20openid%20profile%20email%20agent3&response_mode=form_post"
            # res = session.get(url_3, headers=self.headers, proxies = self.proxy_dict)
            # 
            # # print "Agent 3 : hitting 4th URL"
            # url_4 = "https://tata.login.agent3.net/ids/assets/app.FormPostResponse.js"
            # res = session.get(url_4, headers=self.headers, proxies = self.proxy_dict)
            # 
            # # print "Agent 3 : hitting 5th URL"
            # url_5 = "https://tata.agent3.net/auth/callback"
            # 
            # payload = {
            #     "id_token" : id_token,
            #     "access_token" : access_token,
            #     "token_type" : token_type,
            #     "expires_in" : expires_in,
            #     "scope" : scope,
            #     "state" : state,
            #     "session_state" : session_state
            # }
            # res = session.post(url_5, headers=self.headers, data = payload, proxies = self.proxy_dict)
            # 
            # 
            # # test_url = "https://tata.agent3.net/api/accounts/all"
            # # res = session.get(test_url, headers=self.headers, proxies = self.proxy_dict)
            # # data = res.json()

            if req.status_code == 200:
                print "\nAgent 3 Login successful ...!!!\n", "api access code : ", req.status_code
            else:
                print "\nAgent 3 Login NOT successful ...!!!\n", "api access code : ", req.status_code

        except Exception as e:
            print "ERROR in Agent 3 Login : ", traceback.format_exc()
            self.telegramAlert(e)
        return session

if __name__ == '__main__':
    try:
        SourceLogins().gm_worker.work()
    except Exception as e:
        print "------Exception During Run--------"
        SourceLogins().gm_worker.work()
