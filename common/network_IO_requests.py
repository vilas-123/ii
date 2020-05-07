import os
import re
import json
import time
import redis
import pickle
import random
import requests
import traceback
from bs4 import BeautifulSoup
from gearman import GearmanClient, PRIORITY_HIGH
from common.get_proxy import GetProxyClass
from tatabot.telegram_alarm.telegram_alarm import TelegramAlarm


class Helper(object):
    def __init__(self):
        super(Helper,self).__init__()
        with open("./web/config.json") as filename: self.config = json.load(filename)
        self.gm_client = GearmanClient([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.proxy_dict = GetProxyClass().getProxy()
        self.redis_obj_sessions = redis.StrictRedis(host='localhost', port=6379, db=9)
        self.current_milli_time = lambda: int(round(time.time() * 1000))
        self.telegram_alarm = TelegramAlarm()

    def telegramAlert(self,error,worker_name):
        error_dict = {"worker_name" : worker_name, "error_desc" : str(error)}
        if self.config["production_server"] : self.telegram_alarm.telegramAlert(error_dict)

    def sourceSessionObject(self,source_name):
        source_session = ""
        login_obj = {}
        if self.redis_obj_sessions.exists("LOGIN_REQ_OBJECTS"+"_"+str(source_name.upper())):
            login_obj = json.loads(self.redis_obj_sessions.get("LOGIN_REQ_OBJECTS"+"_"+str(source_name.upper())))
        session_timeout = 1770000
        if source_name and source_name in ["kable"]:
            session_timeout = 270000
        if (not login_obj) or (login_obj and self.current_milli_time() - int(login_obj["timestamp"]) >= session_timeout):
            try:
                login_job = self.gm_client.submit_job(str(self.config["login_request"]), json.dumps(source_name),priority=PRIORITY_HIGH)
                login_obj = json.loads(login_job.result)
            except Exception:
                self.gm_client.submit_job(str(self.config["login_request"]), json.dumps(source_name),background = True)
        if login_obj and login_obj["session"]:
            source_session = pickle.loads(login_obj["session"])
        del login_obj
        return source_session

    def requestHandler(self,source_name, url, timeout=10, headers={}, type_json=False, session_obj_needed=False):
        source_req_obj = self.sourceSessionObject(source_name) if session_obj_needed else requests
        hostname = url.split("//")[-1].split("/")[0].split('?')[0].split(':')[0]
        request_status = 400
        if source_req_obj:
            if url.startswith("http:") or url.startswith("https:"):
                try:
                    if headers:
                        response = source_req_obj.get(url,proxies=self.proxy_dict,headers = headers,timeout= timeout)
                    else:
                        response = source_req_obj.get(url,proxies=self.proxy_dict,timeout= timeout)
                    request_status = response.status_code
                except Exception:
                    response = {} if type_json else ""
            else:
                t1_link,t2_link  = "http://"+url,"https://"+url
                try:
                    if headers:
                        response = source_req_obj.get(t1_link,proxies=self.proxy_dict,headers = headers, timeout= timeout)
                    else:
                        response = source_req_obj.get(t1_link,proxies=self.proxy_dict,timeout= timeout)
                    request_status = response.status_code
                except requests.exceptions.InvalidURL:
                    hostname,request_status,response = self.requestHandler(source_name,t2_link,timeout,headers,type_json,session_obj_needed)
                except requests.exceptions.Timeout:
                    hostname,request_status,response = self.requestHandler(source_name,t2_link,timeout,headers,type_json,session_obj_needed)
                except Exception:
                    response = {} if type_json else ""
            try:
                if type_json:
                    response = response.json()
                else:
                    response = response.content
            except Exception:
                response = {} if type_json else ""
        else: response = {} if type_json else ""
        return hostname,request_status, response


    def requestHandlerGET(self,source_name, url, timeout=10, headers={}, params = {},type_json=False, session_obj_needed=False,extra_params = {}):
        source_req_obj = self.sourceSessionObject(source_name) if session_obj_needed else requests
        hostname = url.split("//")[-1].split("/")[0].split('?')[0].split(':')[0]
        request_status = 400
        if source_req_obj:
            if url.startswith("http:") or url.startswith("https:"):
                try:
                    if headers and params:
                        response = source_req_obj.get(url,proxies=self.proxy_dict,headers = headers,params = params, timeout= timeout)
                    elif headers:
                        response = source_req_obj.get(url,proxies=self.proxy_dict,headers = headers,timeout= timeout)
                    elif params :
                        response = source_req_obj.get(url,proxies=self.proxy_dict,params = params, timeout= timeout)
                    else:
                        response = source_req_obj.get(url,proxies=self.proxy_dict,timeout= timeout)
                    request_status = response.status_code
                except Exception:
                    response = {} if type_json else ""
            else:
                t1_link,t2_link  = "http://"+url,"https://"+url
                try:
                    if headers and params:
                        response = source_req_obj.get(t1_link,proxies=self.proxy_dict,headers = headers, params = params,timeout= timeout)
                    elif headers:
                        response = source_req_obj.get(t1_link,proxies=self.proxy_dict,headers = headers, timeout= timeout)
                    elif params:
                        response = source_req_obj.get(t1_link,proxies=self.proxy_dict,params = params, timeout= timeout)
                    else:
                        response = source_req_obj.get(t1_link,proxies=self.proxy_dict,timeout= timeout)
                    request_status = response.status_code
                except requests.exceptions.InvalidURL:
                    hostname,request_status,response = self.requestHandlerGET(source_name,t2_link,timeout,headers,params,type_json,session_obj_needed,extra_params)
                except requests.exceptions.Timeout:
                    hostname,request_status,response = self.requestHandlerGET(source_name,t2_link,timeout,headers,params,type_json,session_obj_needed,extra_params)
                except Exception:
                    response = {} if type_json else ""
            try:
                if type_json:
                    response = response.json()
                else:
                    response = response.content
            except Exception:
                response = {} if type_json else ""
        else: response = {} if type_json else ""
        return hostname,request_status, response

    def requestHandlerPost(self,source_name,url,timeout=10,headers={},params={},type_json=False,session_obj_needed=False):
       source_req_obj = self.sourceSessionObject(source_name) if session_obj_needed else requests
       hostname = url.split("//")[-1].split("/")[0].split('?')[0].split(':')[0]
       request_status = 400
       if url.startswith("http:") or url.startswith("https:"):
           try:
               if headers and params:
                   response = source_req_obj.post(url,proxies=self.proxy_dict,headers = headers,params = params,timeout= timeout)
               elif params:
                   response = source_req_obj.post(url,params = params,proxies=self.proxy_dict,timeout= timeout)
               elif headers:
                   response = source_req_obj.post(url,proxies=self.proxy_dict,headers = headers,timeout= timeout)
               else:
                   response = source_req_obj.post(url,timeout= timeout)
               request_status = response.status_code
           except Exception:
               response = {} if type_json else ""
       else:
           t1_link,t2_link  = "http://"+url,"https://"+url
           try:
               if headers and params:
                   response = source_req_obj.post(url,proxies=self.proxy_dict,headers = headers,params = params,timeout= timeout)
               elif params:
                   response = source_req_obj.post(url,proxies=self.proxy_dict,params = params,timeout= timeout)
               elif headers:
                   response = source_req_obj.post(t1_link,proxies=self.proxy_dict,headers = headers, timeout= timeout)
               else:
                   response = source_req_obj.post(t1_link,proxies=self.proxy_dict,timeout= timeout)
               request_status = response.status_code
           except requests.exceptions.InvalidURL:
               hostname,request_status,response = self.requestHandlerPost(source_name,t2_link,timeout,headers,params,type_json,session_obj_needed)
           except requests.exceptions.Timeout:
               hostname,request_status,response = self.requestHandlerPost(source_name,t2_link,timeout,headers,params,type_json,session_obj_needed)
           except Exception:
               response = {} if type_json else ""
       try:
           if response:
               if type_json:
                   response = response.json()
               else:
                   response = response.content
       except Exception:
           response = {} if type_json else ""
       return hostname,request_status, response
