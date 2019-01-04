# import gearman
# import subprocess
# import os,re
# import redis
# import json
# import time
# import traceback
# import urllib, datetime
# from socketIO_client import SocketIO
# from pymongo import MongoClient
# 
# 
# class PPtAccumulator(object):
#     def __init__(self):
#         #self.dir_list=['overview','finance','swot','strategy','ict', "key_people", "recent_development","vendor","client_relation","research_product","research_shareholding","research_finance","research_location","research_financial_analysis","heatmap","sharepoint","geographic",'All']#"research_technology","research_expansion",
#         #self.tab_names = ['overview','finance','swot','strategy','ict', "key_people", "recent_development","vendor","client_relation","heatmap","sharepoint","geographic"]
#         self.dir_list=['overview','finance','swot','strategy','ict',"recent_development","sharepoint","geographic",'All']#"research_technology","research_expansion",
#         self.tab_names = ['overview','finance','swot','strategy','ict',"recent_development","sharepoint","geographic"]
# 
#         with open("./web/config.json") as filename : self.config = json.load(filename)
#         with open("./common/worker_name.config") as worker_names : self.worker_names = json.load(worker_names)
#         self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
#         self.gm_worker.register_task("tata_ppt_accumulator",self.main)
#         self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
#         self.max_calls = 8 #*****Important - change to 8 to generate ppt for all tabs
# 
#     def getRedisSocketInfo(self,company_id):
#         redis_socket_info = self.gm_client.submit_job("tata_ppt_redis", json.dumps({"worker_function" : "getKeyRedisData", "company_id" : company_id+'_ppt_calls'}))
#         redis_socket_info = json.loads(redis_socket_info.result).get('result',{})
#         if not redis_socket_info: redis_socket_info = {}
#         return redis_socket_info
# 
#     def updateRedisSocketInfo(self,company_id,redis_dict):
#         redis_socket_info = self.getRedisSocketInfo(company_id)
#         for socket_id,socket_data in redis_dict.items():
#             if socket_id not in redis_socket_info:
#                 redis_socket_info[socket_id] = socket_data
#         self.gm_client.submit_job("tata_ppt_redis", json.dumps({"worker_function" : "setRedisData", "company_id" : company_id +'_ppt_calls', "data_to_save" : redis_socket_info}))
# 
#     def getRedisData(self,company_id):
#         redis_data = {}
#         try:
#             redis_data = self.gm_client.submit_job("tata_ppt_redis", json.dumps({"worker_function" : "getKeyRedisData", "company_id" : company_id}))
#             redis_data = json.loads(redis_data.result).get('result',{})
#         except Exception:
#             redis_data = {}
#             print traceback.format_exc()
#         return redis_data
# 
#     def updateRedisData(self,company_id,data):
#         self.gm_client.submit_job("tata_ppt_redis", json.dumps({"worker_function" : "setRedisData", "company_id" : company_id, "data_to_save" : data}))
#         redis_data = self.getRedisData(company_id)
#         return redis_data
# 
#     def getParameters(self,company_dict):
#         if company_dict:
#             company_dict = company_dict[0]
#             company_id = company_dict.get("id",'')
#             company_name = company_dict.get("company_name",'')
#             modified_company_id = company_dict.get("mod_company_id",'')
#             if company_name:
#                 linked_company_name = company_name
#                 city = str(company_dict.get('city',""))
#                 country = str(company_dict.get('country',""))
#                 if city: linked_company_name += ','+city.capitalize()
#                 if country: linked_company_name += ','+country.capitalize()
#                 data_link = "http://"+str(self.config["serverip"])+":"+str(self.config["serverport"])+"/?"+ urllib.urlencode((('company',linked_company_name),('id',str(company_id))))
#         else: company_id,company_name,modified_company_id,data_link= '','','',''
#         return company_id,company_name,modified_company_id,data_link
# 
#     def SaveUpdateRedis(self,company_id,redis_data,data,func_to_call):
#         if not redis_data:
#             redis_data = self.updateRedisData(company_id, {func_to_call:data})
#         else:
#             redis_data[func_to_call] = data
#             redis_data = self.updateRedisData(company_id, redis_data)
#            # print ("Remaining: ", list(set(self.tab_names)-set(redis_data.keys())))
# 
#         return redis_data
# 
# 
#     def main(self,gearman_job,job):
#         json_data  = json.loads(job.data)
#         socket_id = json_data.get("socket_id","")
#         grouped_socket_id = json_data.get("grouped_socket_id",{socket_id:json_data})
#         mongo_ppt_exist_flag = json_data.get('mongo_ppt_exist_flag',False)
#         exists_in_folder =  json_data.get('exists_in_folder',False)
#         generated_timestamp = json_data.get("generated_timestamp",'')
#         tabs_present_in_ppt = json_data.get('tabs_present_in_ppt',[])
#         try:
#             company_dict = json_data.get("company_data",{})
#             socket_id = json_data.get("socket_id","")
#             company_id,company_name,modified_company_id,data_link = self.getParameters(company_dict)
#             ppt_name  = json_data.get("ppt_name","")
#             func_to_call = str(json_data.get("tab_label","UI"))
#             ppt_url = json_data.get("link","")
#             channel = json_data.get("channel","ui")
#             print ("call for ", func_to_call, company_name)
#             #import pdb; pdb.set_trace()
#             redis_data = self.getRedisData(company_id)
#             notified_data = self.getRedisData(company_id+"notified_to")
#             print json.dumps({
#                 "company_id": company_id,
#                 "company_name":company_name,
#                 "timestamp":json_data.keys()
#             })
#             if func_to_call in ["UI"]:
#                 redis_data = self.getRedisData(company_id)
#                 json_data['ppt_data'] = redis_data
#                 json_data['company_id'] = company_id
#                 json_data['company_name'] = company_name
#                 json_data['modified_company_id'] = modified_company_id
#                 self.gm_client.submit_job("tata_ppt_full_generator",json.dumps(json_data),background = True)
#                 print( ":::-----CALL SENT TO GENRATE PPT FOR ------::::",company_id,company_name)
# 
#             # if generate_ppt_flag and func_to_call in ["UI"]:
#             #     redis_data = self.getRedisData(company_id)
#             #     json_data['ppt_data'] = redis_data
#             #     json_data['company_id'] = company_id
#             #     json_data['company_name'] = company_name
#             #     json_data['modified_company_id'] = modified_company_id
#             #     # generation_progress = self.gm_client.submit_job("tata_ppt_redis", json.dumps({"worker_function" : "getGenerateStatus", "company_id" : company_id}))
#             #     # generation_progress = json.loads(generation_progress.result).get('result',False)
#             #     #
#             #     # if not generation_progress:
#             #     self.gm_client.submit_job("tata_ppt_redis", json.dumps({"worker_function" : "setGenerateStatus", "company_id" : company_id}))
#             #     # self.gm_client.submit_job("tata_ppt_full_generator",json.dumps(json_data),background = True)
#             #     print( ":::-----CALL SENT TO GENRATE PPT FOR ------::::",company_id,company_name)
#             #     # else:
#             #         # self.updateRedisSocketInfo(company_id,{socket_id:json_data})
#             #         # print(":::-----GENERATION IN PROGRESS FOR------:::",company_name)
#             elif func_to_call in self.tab_names or func_to_call in ["receiver"]:
#                 data = {
#                         "company_name":company_name,
#                         "data" :  json_data.get("data",{}),
#                         "data_link" : data_link,
#                         "feedback_flag" : json_data.get("feedback_flag", False),
#                         "update_flag" : json_data.get("update_flag", False)
#                         }
# 
#                 redis_data = self.SaveUpdateRedis(company_id,redis_data,data,func_to_call)
#                 # if len(redis_data.keys()) == self.max_calls:
#                 if len(set(redis_data.keys()).intersection(set(self.tab_names))) == self.max_calls:
#                     if not notified_data:
#                         notified_data['notified_to'] = {}
#                         notified_data = self.updateRedisData(company_id+"notified_to",notified_data)
#                     if socket_id not in notified_data['notified_to']:
#                         notified_data['notified_to'][socket_id] = func_to_call
#                         self.updateRedisData(company_id+"notified_to",notified_data)
#                         if func_to_call in ['swot','strategy']:
#                             for each in grouped_socket_id:
#                                 grouped_sockets = {each['socket_id']:each}
#                             grouped_socket_id = grouped_sockets
#                         for socket_id,socket_data in grouped_socket_id.items():
#                             socket_data["socket_id"] = socket_id
#                             socket_data["button_enable"] = True
#                             socket_data["link"] = ppt_url if ppt_url else ''
#                             socket_data['ppt_name'] = ppt_name
#                             socket_data["timestamp"] = generated_timestamp
#                             socket_data['tabs_present_in_ppt'] = tabs_present_in_ppt
#                             self.gm_client.submit_job("tata_ppt_sender", json.dumps(socket_data), background = True)
#                             print (":::-----CALL TO SENDER------::::")
#                     else:
#                         self.SaveUpdateRedis(company_id,redis_data,data,func_to_call)
#                         print"------Updated Redis-------"
#             else:
#                 print "SKIPPED FOR :",func_to_call
#         except Exception as e:
#             print traceback.format_exc(),e
#         return json.dumps({})
# 
#

import redis
import json
import traceback
import urllib
from gearman import GearmanClient , GearmanWorker


class PPtAccumulator(object):
    def __init__(self):
        #self.dir_list=['overview','finance','swot','strategy','ict', "key_people", "recent_development","vendor","client_relation","research_product","research_shareholding","research_finance","research_location","research_financial_analysis","heatmap","sharepoint","geographic",'All']#"research_technology","research_expansion",
        #self.tab_names = ['overview','finance','swot','strategy','ict', "key_people", "recent_development","vendor","client_relation","heatmap","sharepoint","geographic"]
        self.dir_list=['overview','finance','swot','strategy','ict',"recent_development","sharepoint","geographic",'All']#"research_technology","research_expansion",
        self.tab_names = ['overview','finance','swot','strategy','ict',"recent_development","sharepoint","geographic"]
        with open("./web/config.json") as filename : self.config = json.load(filename)
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=1)
        self.gm_client = GearmanClient(["localhost:4730"])
        self.gm_worker = GearmanWorker(["localhost:4730"])
        self.gm_worker.register_task("tata_ppt_accumulator",self.main)
        self.crawl_link = "_ppt_crawler"
        self.call_link = "_ppt_calls"
        self.ttl = 86400
        print "ready to receive..."
    
    def getStoredData(self, key_in_redis):
        if self.redis_obj.exists(key_in_redis+ self.crawl_link):
            redis_data = json.loads(self.redis_obj.get(key_in_redis+self.crawl_link))
        else:
            redis_data = {
            "ppt": {},
            "crawler_call" : [],
            "notified_to_with" : {}
        }
        return redis_data
    
    def getStoredCall(self, key_in_redis, instant):
        redis_data = {}
        if self.redis_obj.exists(key_in_redis+self.call_link):
            redis_data = json.loads(self.redis_obj.get(key_in_redis+self.call_link))
        if instant['tab_label'] == "finalizer" :
            unique_id = str(instant["socket_id"]) +"_"+ str(instant["timestamp"])
            redis_data[unique_id] = instant
        return redis_data
    
    def getParameters(self,company_dict):
        company_id,company_name,modified_company_id,data_link= '','','',''
        try:
            if company_dict:
                company_id = company_dict.get("id",'')
                company_name = company_dict.get("company_name",'')
                modified_company_id = company_dict.get("mod_company_id",'')
                if company_name:
                    linked_company_name = company_name
                    city = str(company_dict.get('city',""))
                    country = str(company_dict.get('country',""))
                    if city: linked_company_name += ','+city.capitalize()
                    if country: linked_company_name += ','+country.capitalize()
                    data_link = "http://"+str(self.config["serverip"])+":"+str(self.config["serverport"])+"/?"+ urllib.urlencode((('company',linked_company_name),('id',str(company_id))))
        except Exception:
            print traceback.format_exc()
        return company_id,company_name,modified_company_id,data_link
    
    def update_queued_instant(self,queued_instant):
        # queued_instant["socket_id"] = socket_id
        queued_instant["button_enable"] = True
        # queued_instant["link"] = ppt_url if ppt_url else ''
        # queued_instant['ppt_name'] = ppt_name
        queued_instant["timestamp"] = queued_instant["generated_timestamp"]
        # queued_instant['tabs_present_in_ppt'] = tabs_present_in_ppt

    def main(self,_,gd):
        instant = json.loads(gd.data)
        source_name = instant["tab_label"]
        company_id,company_name,modified_company_id,data_link = self.getParameters(instant['company_data'][0])
        redis_data = self.getStoredData(company_id)
        print company_name,"received from :", source_name
        if source_name in self.tab_names:
            data = {
                "company_name":company_name,
                "data" :  instant.get("data",{}),
                "data_link" : data_link,
                "feedback_flag" : instant.get("feedback_flag", False),   #why ?
                "update_flag" : instant.get("update_flag", False)  #why ?
            }
            redis_data["ppt"].update({source_name : data})
            redis_data["crawler_call"].append(source_name)
            
        if source_name in ["UI"]:
            instant['ppt_data'] = redis_data["ppt"]
            instant['company_id'] = company_id
            instant['company_name'] = company_name
            instant['modified_company_id'] = instant['company_data'][0]['mod_company_id']
            self.gm_client.submit_job("tata_ppt_full_generator",json.dumps(instant),background = True)
            print( ":::-----CALL SENT TO GENRATE PPT FOR ------::::",company_id,company_name)
        
        else:
            response_to = self.getStoredCall(company_id, instant)
            rule_primary = bool(redis_data["crawler_call"])
            if rule_primary:
                re_response_to = {}
                unique_id_send = []
                endmost = False
                for unique_id,queued_instant in response_to.items():
                    if unique_id not in redis_data["notified_to_with"]: redis_data["notified_to_with"][unique_id] = []
                    rule_ping = bool(set(redis_data["crawler_call"]).difference(set(redis_data["notified_to_with"].get(unique_id,[]))))
                    rule_all = bool(len(list(set(self.tab_names)-set(redis_data['crawler_call']))) == 0)
                    if rule_ping: redis_data["notified_to_with"][unique_id] = redis_data["crawler_call"]
                    if rule_ping and rule_all:
                        print "READY TO SEND ON :",unique_id
                        unique_id_send.append(unique_id)
                        self.update_queued_instant(queued_instant)
                        self.gm_client.submit_job("tata_ppt_sender", json.dumps(queued_instant), background = True)
                        print "------------Call to Sender------------"
                    elif not rule_ping and rule_all:
                        print "ALREADY SENT ON :",unique_id
                        unique_id_send.append(unique_id)
                if re_response_to:
                    self.pptSender(re_response_to)
                for each in unique_id_send:
                    if each in response_to: del response_to[each]
            if not response_to:
                self.redis_obj.delete(company_id+self.call_link)
            else:
                self.redis_obj.setex(company_id+self.call_link, self.ttl, json.dumps(response_to))
        self.redis_obj.setex(company_id+ self.crawl_link, self.ttl, json.dumps(redis_data))
        print "DONE WITH JOB"
        return ""
                    

    
if __name__ == '__main__':
    PPtAccumulator().gm_worker.work()
