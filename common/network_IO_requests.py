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
from gearman import PRIORITY_HIGH

from common.get_proxy import GetProxyClass
from tatabot.telegram_alarm.telegram_alarm import TelegramAlarm


class Helper(object):
    def __init__(self):
        super(Helper,self).__init__()
        with open("./web/config.json") as filename: self.config = json.load(filename)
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
        if (not login_obj) or (login_obj and self.current_milli_time() - int(login_obj["timestamp"]) >= 870000):
            try:
                login_job = self.gm_client.submit_job(str(self.config["login_request"]), json.dumps(source_name),priority=PRIORITY_HIGH)
                login_obj = json.loads(login_job.result)
            except Exception:
                self.gm_client.submit_job(str(self.config["login_request"]), json.dumps(source_name),background = True)
        if login_obj and login_obj["session"]:
            source_session = pickle.loads(login_obj["session"])
        del login_obj
        return source_session

    # def requestHandler(self,source_name,url,timeout=10,headers={},type_json=False,session_obj_needed=False):
    #     source_req_obj = self.sourceSessionObject(source_name) if session_obj_needed else requests
    #     hostname = url.split("//")[-1].split("/")[0].split('?')[0].split(':')[0]
    #     request_status = 400
    #     if url.startswith("http:") or url.startswith("https:"):
    #         try:
    #             if headers:
    #                 response = source_req_obj.get(url,proxies=self.proxy_dict,headers = headers,timeout= timeout)
    #             else:
    #                 response = source_req_obj.get(url,proxies=self.proxy_dict,timeout= timeout)
    #             request_status = response.status_code
    #         except Exception:
    #             response = {} if type_json else ""
    #     else:
    #         t1_link,t2_link  = "http://"+url,"https://"+url
    #         try:
    #             if headers:
    #                 response = source_req_obj.get(t1_link,proxies=self.proxy_dict,headers = headers, timeout= timeout)
    #             else:
    #                 response = source_req_obj.get(t1_link,proxies=self.proxy_dict,timeout= timeout)
    #             request_status = response.status_code
    #         except requests.exceptions.InvalidURL:
    #             hostname,request_status,response = self.requestHandler(source_name,t2_link,timeout,headers,type_json,session_obj_needed)
    #         except requests.exceptions.Timeout:
    #             hostname,request_status,response = self.requestHandler(source_name,t2_link,timeout,headers,type_json,session_obj_needed)   
    #         except Exception:
    #             response = response = {} if type_json else ""
    #     try:
    #         if response:
    #             if type_json:
    #                 response = response.json()
    #             else:
    #                 response = response.text
    #     except Exception:
    #         response = {} if type_json else ""
    #     return hostname,response
    
    def requestHandler(self,source_name,url,timeout=10,headers={},type_json=False,session_obj_needed=False):
        source_req_obj = self.sourceSessionObject(source_name) if session_obj_needed else requests
        hostname = url.split("//")[-1].split("/")[0].split('?')[0].split(':')[0]
        request_status = 400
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
                response = response = {} if type_json else ""
        try:
            if response:
                if type_json:
                    response = response.json()
                else:
                    response = response.content
        except Exception:
            response = {} if type_json else ""
        return hostname,request_status, response

