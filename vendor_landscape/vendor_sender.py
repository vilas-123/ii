import json
import sys
import pickle
import re
import  gearman
import redis
import time
from copy import deepcopy
from bs4 import BeautifulSoup as bs
from common.mongo_get_store import MongoGetStore
from common.get_proxy import GetProxyClass
from common.crawl_status_provider import cleanData
import traceback
from socketIO_client import SocketIO
from common.data_analyzer import DataAnalyzer
from common.platform_redis import PlatfromCacheDb
from common.update_sourcelink import SourceLink
from tatabot.telegram_alarm.telegram_alarm import TelegramAlarm
socketIO = SocketIO('localhost', 9054, transports=['websocket'])

class OverviewSender(object):

    def __init__(self ):
        self.proxy_dict = GetProxyClass().getProxy()
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.threshold = -5
        self.cache_obj = PlatfromCacheDb()
        self.data_analyzer_obj = DataAnalyzer()
        self.mongo_obj = MongoGetStore()
        self.proxy_dict = GetProxyClass().getProxy()
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=12)
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["vendor_sender"]), self.vendorSender)
        self.telegram_alarm = TelegramAlarm()

    def telegramAlert(self,error):
        error_dict = {"worker_name" : str(self.worker_names["vendor_sender"]), "error_desc" : str(error)}
        if self.config["production_server"] : self.telegram_alarm.telegramAlert(error_dict)

    def getParameter(self, return_key):
        id_val = ""
        down_vote = ""
        net_result = ""
        upvote = ""
        try:
            splitted_val = return_key.split("@#@")
            id_val = splitted_val[4].split(":")[-1]
            down_vote = int(splitted_val[2].split(":")[-1])
            net_result = int(splitted_val[3].split(":")[-1])
            upvote = int(splitted_val[1].split(":")[-1])
        except Exception:
            print "ERROR in getParameter : ",traceback.format_exc()

        return id_val, down_vote, net_result, upvote

    def vendorSender(self, gjob, gdata):
        i = 0
        duns_id = ""
        data_dict = json.loads(gdata.data)

        unique_id = data_dict["unique_id"]
        timestamp = data_dict["timestamp"]
        vendor_dict_data = data_dict[unique_id]
        fresh_data_keys = deepcopy(data_dict[unique_id]["fresh_data_keys"])
        data_dict = cleanData(data_dict, unique_id)
        ppt_found_flag = data_dict.get("ppt_found", False)
        company_dict = data_dict["company_data"]
        socket_id = data_dict["socket_id"]
        company_name, company_id = "", ""
        crawled_timestamp_dict = {}
        final_data_dict = {}
        replica = {}
        # print "company_dict", json.dumps(company_dict)
        if company_dict:
            company_name = company_dict[0]["company_name"]
            company_id = company_dict[0]["id"]
            duns_id = company_dict[0].get("duns", "")
        try:
            if duns_id and not data_dict["platform_redis_data"]:
                print "not redis"
                try:
                    crawled_timestamp_dict, vendor_dict_received = self.getCrawledTimestamp(vendor_dict_data, crawled_timestamp_dict)
                    if fresh_data_keys:
                        print "fresh"
                        temp = vendor_dict_received["pivotal"]
                        final_data_dict = {"duns_id": str(duns_id), "company_data" : [], "source_link": [temp["source_link"]]}
                        final_list = []
                        final_list_ui = []
                        company_count = 0
                        for key, value in temp["company_data"].iteritems():
                            temp_dict = {}
                            temp_dict_ui = {}
                            temp_dict["category"] = key
                            temp_dict["vendorList"] = []
                            temp_dict_ui["category"] = key
                            temp_dict_ui["vendorList"] = []
                            vendor_count = 0
                            for vendor, products in value.iteritems():
                                vendor_dict = {}
                                vendor_dict_ui = {}
                                vendor_dict["vendor_name"] = vendor
                                vendor_dict_ui["vendor_name"] = vendor
                                products_2 = []

                                for prod in range(len(products)):
                                    timestamp =  str(time.time()).split(".")[0]
                                    replica_key = str(company_count) + "vendorList__" + str(vendor_count) + "product_list__" + str(prod)
                                    product_name = products[prod] + "@#@upvote:0@#@downvote:0@#@net_result:0@#@id:"+str(timestamp)+"_"+str(i)
                                    products_2.append(product_name)
                                    replica[replica_key] = {
                                        "source_name":"pivotal",
                                        "upvote":0,
                                        "net_result":0,
                                        "tab_name":"vendor",
                                        "downvote":0,
                                        "id": str(time.time()).split(".")[0] + "_" + str(i),
                                        "source_link":"https://client-beta.pivotal.iq/api/company/install-view/" + str(duns_id)
                                        }
                                    i += 1
                                vendor_dict["product_list"] = products_2
                                vendor_dict_ui["product_list"] = products
                                temp_dict["vendorList"].append(vendor_dict)
                                temp_dict_ui["vendorList"].append(vendor_dict_ui)
                                vendor_count += 1
                            final_list.append(temp_dict)
                            final_list_ui.append(temp_dict_ui)
                            company_count += 1
                        final_data_dict["company_data"] = final_list
                        crawled_timestamp_dict["pivotal"] = timestamp
                        self.mongo_obj.storeCompanyData({ "crawled_timestamp": timestamp, "collection_name": self.config["vendor_collection"],
                                                         "company_name": company_name, "company_id": company_id,
                                                         "company_data": final_data_dict, "source_name" : "pivotal", "duns_id" : duns_id })
                        final_data_dict["company_data"] = final_list_ui
                    else:
                        print "not fresh"
                        final_data_dict = vendor_dict_data["pivotal"]
                        temp = []
                        if "company_data" in final_data_dict:
                            temp = final_data_dict["company_data"]
#                         0vendorList__0product_list__0
                        for dict_index,duns_dict in enumerate(temp):
                            for vender_index,vendor in enumerate(duns_dict["vendorList"]):
                                old_product_list = []
                                for product_index,product in enumerate(vendor["product_list"]):
                                    id_val, down_vote, net_result, upvote = self.getParameter(product)
                                    old_product_list.append(product.split("@#@")[0])
                                    replica_key = str(dict_index)+"vendorList"+"__"+str(vender_index)+"product_list"+"__"+str(product_index)
                                    replica[replica_key] = {
                                        "source_name":"pivotal",
                                        "upvote":upvote,
                                        "net_result":net_result,
                                        "tab_name":"vendor",
                                        "downvote":down_vote,
                                        "id": id_val,
                                        "source_link":"https://client-beta.pivotal.iq/api/company/install-view/" + str(duns_id)
                                        }

                                vendor["product_list"] = old_product_list
                except Exception as er1:
                    print "Exception in pivotal merging", traceback.format_exc()

            elif data_dict["platform_redis_data"]:
                final_data_dict = data_dict["platform_redis_data"]["company_data"]
                replica = data_dict["platform_redis_data"]["replica"]
                company_id = data_dict["platform_redis_data"]["company_id"]
            self.cache_obj.storeTabData("vendor", company_id, final_data_dict, replica, crawled_timestamp_dict)
        except Exception as e:
            print "Exception in pivotal sender", traceback.format_exc()
            self.telegramAlert(e)

        # print json.dumps(final_data_dict)
        source_link_list = final_data_dict.get('source_link',[])
        if source_link_list : final_data_dict['source_link'] = [SourceLink(link) for link in source_link_list]
        
        if not self.config["source_link"]:
            print "Removing source link"
            final_data_dict['source_link'] = []

        if "bypass_crawler" in data_dict and data_dict["bypass_crawler"]:
            data_changed = [ True ]

        bot_data_dict = {"timestamp": data_dict["timestamp"],
                    "socket_id": data_dict["socket_id"],
                    "query": data_dict["query"],
                    "company_name": company_name,
                    "data": final_data_dict,
                    "replica_data": replica,
                    "company_id": company_id,
                    "tab_name": "vendor",
                    "company_dict": company_dict,
                    "channel" : data_dict["channel"]}

        if not ppt_found_flag and not "ppt_flag" in data_dict:
            data_for_ppt = {
                        "data" : final_data_dict,
                        "company_data": data_dict.get("company_data",[]),
                        "ppt_name" : data_dict["timestamp"],
                        "tab_label" : "vendor",
                        "channel" : data_dict["channel"],
                        "socket_id" : data_dict["socket_id"],
                        "feedback_flag" : data_dict.get("feedback_flag", False),
                        "update_flag" : False,
                        "query_details": data_dict.get("query_details",{})
                        # "req_obj_kable" : data_dict["req_obj_kable"],
                        # "req_obj_iv" : data_dict["req_obj_iv"],
                        # "req_obj_discover" : data_dict["req_obj_discover"]
                        }
            # if ("ppt_flag" in data_dict and not data_dict["ppt_flag"])  or not ppt_found_flag
            self.gm_client.submit_job(str(self.worker_names["tata_ppt"]), json.dumps(data_for_ppt), background= True)

        if data_dict["channel"] in ["SFB","sfb_online"] :

            if "ppt_flag" in data_dict: #and not data_dict["ppt_flag"]:
                socketIO.emit('platform_tab_data_bot', bot_data_dict)
            # print "ppt_found_flag : ", ppt_found_flag, data_dict["ppt_flag"]
            # if ("ppt_flag" in data_dict and not data_dict["ppt_flag"])  or not ppt_found_flag:
            #     self.gm_client.submit_job(str(self.worker_names["tata_ppt"]), json.dumps(final_data_dict), background= True)
        elif data_dict["channel"] not in ["SFB","sfb_online"]:
            socketIO.emit('tata_vendor_data_to_node', {"company_data" : final_data_dict,
                                        "replica" : {"company_data": replica, "company_name" : company_name } ,
                                        "company_name": company_name,
                                        "crawled_timestamp" : timestamp,
                                        "source_name" : "pivotal",
                                        "sId" : socket_id,
                                        "company_id":company_id})
            print "ppt_found_flag : ", ppt_found_flag
            # print  data_dict["ppt_flag"]

            print "socket emitted"
        else:
            print "in empty"
            data_for_ppt = {
                            "data" : {},
                            "company_data": [],
                            "ppt_name" : "",
                            "tab_label" : "vendor",
                            "channel" : "",
                            "socket_id" : ""
                            # "req_obj_kable" : data_dict["req_obj_kable"],
                            # "req_obj_iv" : data_dict["req_obj_iv"],
                            # "req_obj_discover" : data_dict["req_obj_discover"]
                            }
            socketIO.emit('tata_vendor_data_to_node', {"company_data" : {},
                                            "replica" : {"company_data": {}, "company_name" : "" } ,
                                            "company_name": "",
                                            "crawled_timestamp" : "",
                                            "source_name" : "pivotal",
                                            "sId" : "",
                                            "company_id":company_id})
                # print  data_dict["ppt_flag"]
            self.gm_client.submit_job(str(self.worker_names["tata_ppt"]), json.dumps(data_for_ppt), background= True)
            print "socket emitted"
        
        data_status = False
        if final_data_dict.get('company_data',[]):data_status = True
        if company_id and  data_dict["channel"] =='ui' :
            # coverage_channel = 'ui'
            # if data_dict.get('company_coverage',False) : coverage_channel='coverage'
            # if data_dict.get('query','') : self.gm_client.submit_job('tata_coverage_mongo_operations', json.dumps({'query':data_dict.get('query',''),'company_id': company_id,"company_name": company_name,'tab':'vendor','data_status': data_status,'channel' : coverage_channel}), background= True)
                
            coverage_data = {'query':data_dict.get('query',''),'company_id': company_id,"company_name": company_name,'tab':'vendor','data_status': data_status,'channel' : 'ui'}
            if data_dict.get('company_coverage',False) :
                coverage_data['channel'] ='coverage'
                coverage_data['source_file_name'] = data_dict.get("source_file_name","")
            self.gm_client.submit_job('tata_coverage_mongo_operations',json.dumps(coverage_data),background= True)
        
        return json.dumps({})

    def getCrawledTimestamp(self, vendor_dict, crawled_timestamp_dict):
        for source, source_val in vendor_dict.items():
            if "_crawled_timestamp" in source:
                temp_source = source.split("_crawled_timestamp")[0]
                crawled_timestamp_dict[temp_source] = source_val

        for k, v in vendor_dict.items():
            if "_crawled_timestamp" in k:
                del vendor_dict[k]


        return crawled_timestamp_dict, vendor_dict
if __name__ == '__main__':
    OverviewSender().gm_worker.work()
