import requests
import json
import re
import gearman
from copy import deepcopy
from common.mongo_get_store import MongoGetStore
import pickle
import time
from time import sleep
from common.get_proxy import GetProxyClass
from tatabot.telegram_alarm.telegram_alarm import TelegramAlarm
import traceback

class OverviewSWOTCaller():
    
    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
       
        self.mongo_obj = MongoGetStore()
        self.proxy_dict = GetProxyClass().getProxy()
        self.overview_json_format = json.load(open("./overview/overview.json", "r"))
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["source_caller"]), self.sourceCaller )
        self.telegram_alarm = TelegramAlarm()
        
    def telegramAlert(self,error):
        error_dict = {"worker_name" : str(self.worker_names["source_caller"]), "error_desc" : str(error)}
        if self.config["production_server"] : self.telegram_alarm.telegramAlert(error_dict)
    
    def sourceCaller(self, gjob, gdata):
        summary_dict = {}
        data_dict =  json.loads(gdata.data)
        req_obj_kable = pickle.loads(data_dict["req_obj_kable"])
        summary_link = ""
        kable_source = ""
        company_dict = data_dict["company_data"]
        company_id = data_dict["company_data"][0]["id"]
        srcs_col_dict = {"sources":["tata_overview_collection" , "tata_swot_collection" ,  "tata_geographic_collection" ,"tata_recent_development_collection"],"company_id" : company_id}
        
        crawl_status = self.mongo_obj.getAvailabilityStatus(srcs_col_dict)
        print company_id,  crawl_status, data_dict["company_data"] and not crawl_status
        if data_dict["company_data"] and not crawl_status:
            try:
                print "scrapped kable"
                node_name = company_dict[0]["site_link"].get("kable", "")
                if node_name:
                    summary_link = "https://technology.globaldata.com/ict-client-prospector/Summary?Id="+ str(node_name)
                    kable_source = "https://technology.globaldata.com/ict-client-prospector/#/prospectorDetails?q="+str(company_dict[0]["company_name"])+"&n="+str(company_dict[0]["pid"])
                
                    try:
                        resp = req_obj_kable.get(summary_link, proxies = self.proxy_dict, timeout=15)
                        if resp:
                            summary_dict = resp.json()
        
                    except Exception as e:
                        print "Exception in kable extraction : : ", e
                        self.telegramAlert(e)
                                    
            except Exception as e:
                print "Kable Key Error : : ", e
                self.telegramAlert(e)

        
        data_dict["summary_link"] = summary_link
        data_dict["kable_source"] = kable_source
        data_dict["kable_json"] = summary_dict
        
        if "classifier" not in data_dict:
            
            self.gm_client.submit_job(str(self.worker_names["overview"]), json.dumps(data_dict), background= True)
            self.gm_client.submit_job(str(self.worker_names["swot"]), json.dumps(data_dict), background= True)
            self.gm_client.submit_job(str(self.worker_names["recent_development"]), json.dumps(data_dict), background= True)
            self.gm_client.submit_job(str(self.worker_names["geographic"]), json.dumps(data_dict), background= True)
        else:
            worker_name = str(self.worker_names[data_dict["classifier"]])
            self.gm_client.submit_job(worker_name, json.dumps(data_dict), background= True)

        return json.dumps({})
#     def getOverviewSWOT(self, gjob, gdata):
# 
#         try:
# 
#             self.thread_dict = {}
#             self.summary_dict = {}
#             data_dict =  json.loads(gdata.data)
#             req_obj_iv =  data_dict["req_obj_iv"]
#             req_obj_kable = data_dict["req_obj_kable"]
#             company_dict = data_dict["company_data"]
#             channel = data_dict["channel"]
#             timestamp = data_dict["timestamp"]
#             ppt_found_flag = data_dict.get("ppt_found", False)
#             req_obj_dict = {
#                         "req_obj_kable" : data_dict["req_obj_kable"],
#                         "req_obj_iv" : data_dict["req_obj_iv"],
#                         "req_obj_discover" : data_dict["req_obj_discover"],
#                         "timestamp" : data_dict["timestamp"],
#                         "channel" : data_dict["channel"],
#                         "ppt_found" : ppt_found_flag
# 
#                 }
#             socket_id = data_dict["socket_id"]
#             company = ""
#             mongo_compnay_name = ""
#             comp_url = ""
#             node_name = ""
#             summary_link = ""
#             orginal_com_name = ""
#             ticker_list = [ ]
#             country_code = ""
#             over_db = False
#             kable_source = ""
#             empty_data = True
#             company_id = ""
# 
#             if len(company_dict) >= 0:
#                 if "company_name" in company_dict[0]: orginal_com_name = company_dict[0]["company_name"]
#                 if "search_term" in company_dict[0]: company = company_dict[0]["search_term"]
#                 if "stripped_name" in company_dict[0]: mongo_compnay_name = company_dict[0]["stripped_name"]
#                 if "stripped_url" in company_dict[0]: comp_url = company_dict[0]["stripped_url"]
#                 if "stripped_country" in company_dict[0] : country_code = company_dict[0]["stripped_country"]
#                 if "ticker" in company_dict[0] : ticker_list.extend(company_dict[0]["ticker"].split(","))
#                 if "company_id" in company_dict[0] : company_id = company_dict[0]["company_id"]
# 
#             self.storeCompanyRedis(deepcopy(data_dict["timestamp"]), orginal_com_name)
#             for cdict in company_dict:
#                 if "site_link" in cdict and "kable" in cdict["site_link"]:  node_name = cdict["site_link"]["kable"]
# 
#             if node_name:
#                 summary_link = "https://technology.globaldata.com/ict-client-prospector/Summary?Id="+ str(node_name)
#                 kable_source = "https://technology.globaldata.com/ict-client-prospector/#/prospectorDetails?q=" + str(orginal_com_name) + "&n=" + str(company_dict[0]["pid"])
# 
#             mongo_result = self.getDataFromMongo(mongo_compnay_name, self.config["overview_collection"], company_id)
# 
#             if not mongo_result:
#                 print "\n\t\tThreads called for extraction overview data from sources."
#                 t1 = threading.Thread(target=self.kableThread, args=(timestamp, kable_source, req_obj_kable, summary_link, socket_id, company_dict, mongo_result, channel, req_obj_dict, ))
#                 t2 = threading.Thread(target=self.ivThread, args=(pickle.dumps(req_obj_iv), company_dict,))
#                 t3 = threading.Thread(target=self.wikiThread, args=(orginal_com_name, company, comp_url, {},))
#                 t4 = threading.Thread(target=self.bloombergThread, args=(country_code, mongo_compnay_name, ticker_list,))
#                 t1.daemon, t2.daemon, t3.daemon, t4.daemon = True, True, True, True
#                 t1.start();  t2.start(); t3.start(); t4.start()
#                 t1.join(); t2.join(); t3.join(); t4.join()
# 
#                 self.thread_dict["kable"] = self.thread_dict.get("kable", deepcopy(self.overview_json_format))
#                 self.thread_dict["iv"] = self.thread_dict.get("iv", deepcopy(self.overview_json_format))
#                 self.thread_dict["wiki"] = self.thread_dict.get("wiki", deepcopy(self.overview_json_format))
#                 self.thread_dict["bloomberg"] = self.thread_dict.get("bloomberg", deepcopy(self.overview_json_format))
# 
#                 old_overview_json, final_merged, total_data, replica_json = self.dataConversionOverview(self.thread_dict, mongo_compnay_name, timestamp)
# 
#             else:
#                 old_overview_json, final_merged, total_data, replica_json = self.mergeOverview(mongo_result)
#                 over_db = True
#                 self.kableThread(timestamp, kable_source, req_obj_kable, summary_link, socket_id, company_dict, mongo_result, channel, req_obj_dict)
# 
# 
#             overviewToPpt = deepcopy(old_overview_json)
#             if not ("overview" in final_merged and (final_merged["overview"] and any(value  for value in final_merged["overview"].values()))):
#                 overviewToPpt = {}
# 
#             if not ppt_found_flag:
#                 data_for_ppt = {
#                             "data" : overviewToPpt,
#                             "ppt_name" : data_dict["timestamp"],
#                             "tab_label" : "overview",
#                             "channel" : data_dict["channel"],
#                             "socket_id" : data_dict["socket_id"],
#                             "req_obj_kable" : data_dict["req_obj_kable"],
#                             "req_obj_iv" : data_dict["req_obj_iv"],
#                             "req_obj_discover" : data_dict["req_obj_discover"]
#                             }
#                 self.gm_client.submit_job(str(self.worker_names["tata_ppt"]), json.dumps(data_for_ppt), background= True)
# 
# 
#             if not over_db:
#                 for data_key, data_val in total_data.items():
#                     if "overview" in data_val and (data_val["overview"] and any(value for value in data_val["overview"].values())):
#                         self.mongo_obj.storeCompanyData({ "crawled_timestamp": timestamp, "collection_name" : self.config["overview_collection"],
#                                                          "company_name" : mongo_compnay_name,
#                                                          "company_data" : data_val, "source_name" : data_key})
# 
#             if "overview" in old_overview_json and (old_overview_json["overview"] and any(value for value in old_overview_json["overview"].values())):
#                 if data_dict["channel"] in ["SFB"] and "classifier" in data_dict and data_dict["classifier"] in ["overview"]:
#                     return json.dumps(old_overview_json)
#                 elif data_dict["channel"] not in ["SFB"]:
#                     socketIO.emit('tata_overview', {"company_data" : old_overview_json,
#                                                     "replica" : {"company_data": replica_json, "company_name" : mongo_compnay_name } ,
#                                                     "company_name": mongo_compnay_name,
#                                                     "crawled_timestamp" : timestamp,
#                                                     "source_name" : "kable",
#                                                     "sId" : socket_id})
#                     # call to mongo store
#             elif data_dict["channel"] not in ["SFB"]:
#                 socketIO.emit('tata_overview', {"company_data" : {}, "sId" : socket_id})
# 
#             if data_dict["channel"] in ["SFB"] and "classifier" in data_dict and data_dict["classifier"] in ["overview"]:
#                 return json.dumps(old_overview_json)
# 
#             swot_json = self.sendSWOT(timestamp, kable_source, summary_link, socket_id, mongo_compnay_name, data_dict, req_obj_dict, ppt_found_flag, company_id)
#             if data_dict["channel"] in ["SFB"] and "classifier" in data_dict and data_dict["classifier"] in ["swot"]:
#                 return json.dumps(swot_json)
# 
#         except:
#             print traceback.format_exc()
#         return json.dumps({})
# 
#     def dataConversionOverview(self, data, mongo_company_name, timestamp):
#         total_data = {}
#         total_data["kable"] = data["kable"]
#         total_data["iv"] = data["iv"]
#         total_data["wiki"] = data["wiki"]
#         total_data["bloomberg"] = data["bloomberg"]
# 
#         i = 0
#         for data_key, old_data in total_data.items():
#             if "overview" in total_data[data_key]:
#                 for k, v in total_data[data_key]["overview"].items():
#                     i+=1
#                     del total_data[data_key]["overview"][k]
#                     k = k+"@#@upvote:0@#@downvote:0@#@net_result:0@#@id:"+str(timestamp)+"_"+str(i)
#                     total_data[data_key]["overview"][k] = v
# 
# 
#         old_overview_json, overview_json, total_data, replica_json = self.mergeOverview(total_data)
#         return old_overview_json, overview_json, total_data, replica_json
# 
# 
#     def mergeOverview(self, total_data):
#         #
#         overview_json = deepcopy(self.overview_json_format)
#         old_overview_json = deepcopy(self.overview_json_format)
#         replica_json = deepcopy(self.overview_json_format)
# 
# 
#         for k, v in self.overview_json_format["overview"].items():
#             sort_dict = {}
#             for data_key, data in total_data.items():
#                 sort_dict[data_key] = {}
# 
#                 if "overview" in data:
#                     for inner_k, inner_v in data["overview"].items():
# 
#                         if k == re.sub(r"@#@upvote.*$", "", inner_k):
#                             sort_dict[data_key][inner_k] = inner_v
#                             break
# 
#             print "before", sort_dict
#             best_score_key, source_name, id_val, down_vote, upvote, net_result = self.sortOverview(sort_dict)
# 
#             source_link = ""
#             print "\nbest_score_key: ", best_score_key, "source_name", source_name
#             if best_score_key:
#                 del overview_json["overview"][k]
#                 overview_json["overview"][best_score_key] = sort_dict[source_name][best_score_key]
#                 old_overview_json["overview"][k] = sort_dict[source_name][best_score_key]
#                 source_link = "".join(total_data[source_name]["source_link"])
# 
#             #
#             replica_json["overview"][k] = {  "id" : id_val,
#                                             "downvote": down_vote,
#                                             "net_result" : net_result,
#                                             "upvote": upvote,
#                                             "tab_name": "overview",
#                                             "source_name": source_name,
#                                             "source_link": source_link
#                                         }
# 
#         for data_key, data in total_data.items():
#             if "source_link" in data:
#                 overview_json["source_link"].extend(data["source_link"])
#                 old_overview_json["source_link"].extend(data["source_link"])
#                 replica_json["source_link"].extend(data["source_link"])
# 
#         return old_overview_json, overview_json, total_data, replica_json
# 
#     def sortOverview(self, sort_dict):
# 
#         print "hiii"
#         #
#         all_keys = []
#         source_name = ""
#         for key_name in sort_dict :
#             all_keys.extend(sort_dict[key_name].keys())
# 
#         tmp_dct = {}
#         return_key = ""
#         for k in all_keys:
#             try:
#                 net_result = k.split("@#@")[3].split(":")[-1]
#                 if net_result not in tmp_dct :
#                     tmp_dct[net_result] = [k]
#                 else:
#                     tmp_dct[net_result].append(k)
#             except:
#                 continue
#         if tmp_dct:
#             highest_score = max(tmp_dct.keys(), key=int)
#             if int(highest_score) > self.threshold:
#                 return_key = tmp_dct[highest_score][0]
#                 for key_name, key_val in sort_dict.items():
#                     if return_key in key_val:
#                         source_name = key_name
#                         break
#         id_val = ""
#         down_vote = ""
#         net_result = ""
#         upvote = ""
# 
#         if return_key:
#             id_val, down_vote, net_result, upvote = self.getParameter(return_key)
# 
#         return return_key, source_name, id_val, down_vote, upvote, net_result
# 
# 
#     def saveInMongo(self, data, mongo_company_name):
#         if "overview" in data and (data["overview"] and any(value  for value in data["overview"].values())):
#             self.mongo_obj.storeCompanyData({ "collection_name" : self.config["overview_collection"], "company_name" : mongo_company_name, "company_data" : data})
# 
# 
#     def bloombergMerger(self, final_merged ):
#         if "bloomberg" in self.thread_dict and self.thread_dict["bloomberg"]:
#             blmbrg_data = self.thread_dict["bloomberg"]
#             if "overview" not in final_merged:
#                 final_merged["overview"] = {}
#             for b_k, b_v in blmbrg_data.items():
#                 if b_k in final_merged["overview"] and not final_merged["overview"][b_k] and b_v:
#                     final_merged["overview"][b_k] = b_v
#         return final_merged
# 
#     def getSummerizedSwot(self, swot_json):
# 
#         try:
#             if "swot" in swot_json and swot_json["swot"]:
#                 for swot_k, swot_val_list in swot_json["swot"].items():
#                     if swot_val_list:
#                         new_val_list = []
#                         for val_dict in swot_val_list:
#                             if "Description" in val_dict and val_dict["Description"]:
#                                 new_val_dict = deepcopy(val_dict)
#                                 ratio = 0.5
# 
#                                 if len(val_dict["Description"].split(".")) > 2:
#                                     ratio = 0.2
# 
#                                 new_val_dict["Description"] = self.summarize_obj.run(val_dict["Description"], ratio)
# 
#                                 new_val_list.append(new_val_dict)
#                         swot_json["swot"][swot_k+"_summarized"]  = new_val_list
#         except:
#             print "Exception in getSummerizedSwot", traceback.format_exc()
#         # return json.dumps(swot_json, indent = 4)
#         return swot_json
# 
#     def swotConversion(self, swot_json, timestamp):
#         swot_replica = deepcopy(swot_json)
#         i = 0
#         if "swot" in swot_json:
#             for k, v in swot_json["swot"].items():
#                 i+=1
#                 del swot_json["swot"][k]
#                 k = k+"@#@upvote:0@#@downvote:0@#@net_result:0@#@id:"+str(timestamp)+"_"+str(i)
#                 swot_json["swot"][k] = v
# 
#         if "summary" in swot_json:
#             i+=1
#             summary_value = swot_json["summary"]
#             del swot_json["summary"]
#             k = "summary"+"@#@upvote:0@#@downvote:0@#@net_result:0@#@id:"+str(timestamp)+"_"+str(i)
#             swot_json[k] = summary_value
#         return swot_json
# 
#     def mergeSwot(self, new_swot):
#         replica_swot = deepcopy(new_swot)
#         old_swot = deepcopy(new_swot)
# 
#         # @#@upvote:0@#@downvote:0@#@net_result:0@#@id:
#         for key, val in replica_swot["swot"].items():
#             id_val, down_vote, net_result, upvote = self.getParameter(key)
#             del replica_swot["swot"][key]
#             del old_swot["swot"][key]
#             key = re.sub(r"@#@upvote.*$", "", key)
#             replica_swot["swot"][key] = {  "id" : id_val,
#                                             "downvote": down_vote,
#                                             "net_result" : net_result,
#                                             "upvote": upvote,
#                                             "source_name": "kable",
#                                             "tab_name": "swot",
#                                             "source_link": "".join(replica_swot["source_link"])}
#             old_swot["swot"][key] = val
# 
#         return replica_swot, new_swot, old_swot
# 
#     def getParameter(self, return_key):
# 
#         id_val = ""
#         down_vote = ""
#         net_result = ""
#         upvote = ""
#         try:
#             splitted_val = return_key.split("@#@")
#             id_val = splitted_val[4].split(":")[-1]
#             down_vote = int(splitted_val[2].split(":")[-1])
#             net_result = int(splitted_val[3].split(":")[-1])
#             upvote = int(splitted_val[1].split(":")[-1])
#         except:
#             pass
#         return id_val, down_vote, net_result, upvote
# 
# 
# 
#     def sendSWOT(self, timestamp, kable_source, summary_link, socket_id, mongo_compnay_name, data_dict, req_obj_dict, ppt_found_flag, company_id):
#         swot_json = {}
#         swot_db = False
#         mongo_result = self.getDataFromMongoSwot(mongo_compnay_name, self.config["swot_collection"], company_id)
#         if not mongo_result:
#             print "\n\t\t Function called for extractiion swot data from sources."
#             swot_json = self.swot_obj.scrapSWOTKable(self.summary_dict, summary_link, kable_source)
#             swot_json = self.getSummerizedSwot(deepcopy(swot_json))
#             old_swot = deepcopy(swot_json)
#             new_swot = self.swotConversion(swot_json, timestamp)
#             replica_swot, final_swot, old_swot = self.mergeSwot(new_swot)
#         else:
#             swot_db = True
#             new_swot = mongo_result
#             replica_swot, final_swot, old_swot = self.mergeSwot(new_swot)
# 
#         if all(len(value)==0 for value in old_swot["swot"].values()):
#            old_swot = {}
# 
#         if not ppt_found_flag:
#             data_for_ppt = {
#                     "data" : old_swot,
#                     "ppt_name" : data_dict["timestamp"],
#                     "tab_label" : "swot",
#                     "channel" : req_obj_dict["channel"],
#                     "socket_id" : socket_id,
#                     "req_obj_kable" : req_obj_dict["req_obj_kable"],
#                     "req_obj_iv" : req_obj_dict["req_obj_iv"],
#                     "req_obj_discover" : req_obj_dict["req_obj_discover"]
#                     }
#             self.gm_client.submit_job(str(self.worker_names["tata_ppt"]), json.dumps(data_for_ppt), background= True)
# 
#         if old_swot and not all(len(value)==0 for value in old_swot["swot"].values()):
#             if data_dict["channel"] not in ["SFB"]:
#                 socketIO.emit('tata_swot', {'swot_data': {"company_data" : old_swot},
#                             "replica" : {"company_data": replica_swot, "company_name" : mongo_compnay_name },
#                             "company_name": mongo_compnay_name,
#                             "crawled_timestamp" : timestamp,
#                             "source_name" : "kable",
#                             "sId" : socket_id})
#             if not swot_db:
#                 self.mongo_obj.storeCompanyData({ "crawled_timestamp": timestamp, "collection_name" : self.config["swot_collection"],
#                                                  "company_name" : mongo_compnay_name, "company_data" : final_swot,
#                                                  "company_id" : company_id,
#                                                  "source_name" : "kable"})
#         elif data_dict["channel"] not in ["SFB"]:
#             socketIO.emit('tata_swot', {"company_data" : {}, "sId" : socket_id})
# 
#         return old_swot
# 
# 
#     def getDataFromMongo(self, company_name, collection, company_id):
# 
#         data_from_mongo = {}
# 
#         req_obj = { "collection_name" : str(collection), "company_name" : str(company_name), "company_id" : company_id }
#         records = self.mongo_obj.getCompanyData(req_obj)
#         for record in records:
#             source_name = record.get("source_name", "kable")
#             data_from_mongo[source_name] = record["company_data"]
# 
#         return data_from_mongo
# 
#     def getDataFromMongoSwot(self, company_name, collection, company_id):
# 
#         data_from_mongo = {}
# 
#         req_obj = { "collection_name" : str(collection), "company_name" : str(company_name), "company_id" : company_id }
#         records = self.mongo_obj.getCompanyData(req_obj)
#         for record in records:
#             source_name = record.get("source_name", "kable")
#             data_from_mongo = record["company_data"]
# 
#         return data_from_mongo
# 
# 
#     # def kableThread(self, timestamp, kable_source, req_obj_kable, summary_link, socket_id, company_dict, mongo_result, channel, req_obj_dict):
#     #     summary_response = {}
#     # 
#     #     req_obj_kable = pickle.loads(req_obj_kable)
#     # 
#     #     if summary_link:
#     #         try:
#     #             resp = req_obj_kable.get(summary_link, proxies = self.proxy_dict, timeout=15)
#     #             if resp:
#     #                 summary_response = resp.json()
#     #         except Exception as e:
#     #             print "Exception in kableThread : : ", e
#     #         self.summary_dict = summary_response
#     # 
#     #     data_to_send = { "kable_source" : kable_source, "summary_response" : summary_response,
#     #                     "summary_link" : summary_link, "socket_id" : socket_id, "company_dict" : company_dict,
#     #                     "channel": channel, "req_obj_dict" : req_obj_dict, "timestamp" : timestamp}
#     #     self.gm_client.submit_job(str(self.worker_names["recent_development"]), json.dumps(data_to_send), background= True)
#     #     self.gm_client.submit_job(str(self.worker_names["geographic"]), json.dumps(data_to_send), background= True)
#     # 
#     #     if not mongo_result:
#     #         self.thread_dict["kable"] = self.overview_obj.scrapOverviewKable(kable_source, summary_response, summary_link)
#     #         if "description" in self.thread_dict["kable"]["overview"] and self.thread_dict["kable"]["overview"]["description"]:
#     #             self.thread_dict["kable"]["overview"]["description"] = self.thread_dict["kable"]["overview"]["description"].replace('"', '&quot;')
#     #             self.thread_dict["kable"]["overview"]["summarized_description"] = self.summarize_obj.run(self.thread_dict["kable"]["overview"]["description"])
# 
# 
#     # def ivThread(self, req_obj_iv, company_dict):
#     #     # print "\ninside ivThread"
#     # 
#     #     self.thread_dict["iv"] = self.overview_obj.getOverview(pickle.loads(req_obj_iv), company_dict)
#     #     if "description" in self.thread_dict["iv"]["overview"] and self.thread_dict["iv"]["overview"]["description"]:
#     #         self.thread_dict["iv"]["overview"]["description"] = self.thread_dict["iv"]["overview"]["description"].replace('"', '&quot;')
#     #         self.thread_dict["iv"]["overview"]["summarized_description"] = self.summarize_obj.run(self.thread_dict["iv"]["overview"]["description"])
# 
#     # def wikiThread(self, original_comp_name, company, comp_url, over_json):
#     #     # print "\ninside wikiThread"
#     #     self.thread_dict["wiki"], over_json, self.thread_dict["wiki_link"] = self.wiki_object.update_main_json(original_comp_name, company, comp_url, over_json, self.wiki_object.wikiLogin())
#     #     overview_json = json.load(open("./overview/overview.json", "r"))
#     #     self.thread_dict["wiki"] = self.wiki_object.wikiMerger(self.thread_dict["wiki"], overview_json, comp_url, original_comp_name, self.thread_dict["wiki_link"])
#     #     if "description" in self.thread_dict["wiki"]["overview"] and self.thread_dict["wiki"]["overview"]["description"]:
#     #         self.thread_dict["wiki"]["overview"]["description"] = self.thread_dict["wiki"]["overview"]["description"].replace('"', '&quot;')
#     #         self.thread_dict["wiki"]["overview"]["summarized_description"] = self.summarize_obj.run(self.thread_dict["wiki"]["overview"]["description"])
# 
#     # def bloombergThread(self, country_code, mongo_compnay_name, ticker_list ):
#     #     if "us" in country_code.lower():
#     #         try:
#     #             data_sent = dict(company_name = mongo_compnay_name, ticker_list = ticker_list, country_code = "US", type = "company_overview")
#     #             blmbrg_data = json.loads(self.gm_client.submit_job("bloomberg_request", json.dumps(data_sent)).result)
#     # 
#     #             if blmbrg_data:
#     #                 self.thread_dict["bloomberg"] = blmbrg_data
#     #                 overview_json = json.load(open("./overview/overview.json", "r"))
#     #                 self.thread_dict["bloomberg"] = self.bloombergMerger(overview_json)
#     #                 if "description" in self.thread_dict["bloomberg"]["overview"] and self.thread_dict["bloomberg"]["overview"]["description"]:
#     #                     self.thread_dict["bloomberg"]["overview"]["description"] = self.thread_dict["bloomberg"]["overview"]["description"].replace('"', '&quot;')
#     #                     self.thread_dict["bloomberg"]["overview"]["summarized_description"] = self.summarize_obj.run(self.thread_dict["bloomberg"]["overview"]["description"])
#     #         except:
#     #             print "Error in bloomberg!"
# 
# 
# 
#     def storeCompanyRedis(self, timestamp, company_name):
#         rkey = str(timestamp) + "_company_name"
#         self.redis_obj.setex(rkey, self.ttl_company_name, json.dumps({"company_name":company_name}))
#         
#         
if __name__ == '__main__':
#     print "waiting for request:\n"
#     # OverviewSWOTCaller().getDataFromMongo("oracle")
    OverviewSWOTCaller().gm_worker.work()
#     # try:
#         # SocketConnection().connect()
#     # print OverviewSWOTCaller().getSummerizedSwot({"sources": ["https://intelligence.kable.co.uk"], "swot": {"strengths": [{"Description": "Genpact\u2019s wide service offerings enable it to enhance its scalability to cater to the distinctive requirements of its clientele. The company offers a range of enterprise general and administrative, industry-specific and technology services that concentrate on the transactional, managerial, reporting and planning needs of its clients. The company provides business process management services to a variety of industries including automotive, banking and financial services, chemicals and specialty products, CPG and retail, healthcare-payer, healthcare-provider, hi-tech and electronics, insurance, manufacturing, oil and gas and energy, pharmaceuticals, and transportation and logistics industry. With broad industry domain expertise, the company provides most suitable solutions for the specific process requirements of its clients. The service portfolio of the company includes finance and accounting, procurement and supply chain, collections and customer service, human resource services, content services, IT infrastructure services, enterprise application services, analytics and research, risk management services, reengineering, insurance operational solutions, banking operational solutions, investment management, healthcare operational solutions, pharmaceutical operational solutions, retail and CPG operational solutions and automotive operational solutions. Such a broad service offerings drives the company\u2019s top-line performance.", "Sequence": "2", "Type": "Strengths", "Id": "267803", "Title": "Wide Range of Services"}, {"Description": "Genpact\u2019s strong client base has built its brand equity and helped the company in establishing itself as a leading provider of business process management and services, ensuring its future business prospects. The company succeeded in providing the clients\u2019 needs and requirements effectively. GE has been the company\u2019s loyal client since inception and accounted for 18.7% of its total revenue in FY2015. Currently, the company provides services to most of the GE\u2019s business units such as GE capital, aviation, energy management, oil and gas, renewables, healthcare, power and water, transportation, digital and corporate. The company offers services to over 700 clients spread across different industries and geographies. The company generated approximately US$2 billion revenue from global clients in 2015, which accounted for 81.3% of the its total revenue. Genpact offers services to nearly one fifth of the Global Fortune 500 companies which include Citigroup, GE, AstraZeneca, Nissan, Walgreens, Heineken, Honeywell, Merck, Wells Fargo, Boeing and GlaxoSmithKline. In FY2015, top 10 clients accounted for 36.9% of the company\u2019s total revenue. Therefore, strong client base helps the company in attracting larger business, while improving its top-line performance.", "Sequence": "2", "Type": "Strengths", "Id": "280359", "Title": "Strong Client Base"}, {"Description": "Genpact recorded a strong operating performance in FY2015, during which it recorded revenue of US$2.5 billion, with an annual growth of 8%, at a CAGR of 11.4% during FY2011-2015. The increase was primarily a result of growth in business process outsourcing services and depreciation of foreign currencies against the US dollar. The company\u2019s operating margin was 13.2% in FY2015, which was marginally higher than its operating margin of 13% in FY2014. Its return on equity (ROE) was 18.4% during the review period, significantly higher than its ROE of 14.9% in the previous year. A strong operating performance helps enhance investor confidence and improve the company\u2019s growth prospects.", "Sequence": "3", "Type": "Strengths", "Id": "280361", "Title": "Strong Operating Performance"}], "threats": [{"Description": "Genpact operates in a highly competitive, fragmented and dynamic market. It faces competition from firms that offer products and services similar to those being offered by the company. In addition, the company also competes with its clients\u2019 in-house capabilities to perform competitive functions. Genpact competes on factors such as customer relationships, service quality, price, breadth and depth of process and technology expertise, global delivery capabilities, knowledge of industries served and marketing and sales capabilities. Few of the competitors of the company are large companies with greater financial and other resources than Genpact. The company\u2019s key competitors include Wipro Limited, Tata Consultancy Services Limited, Infosys Limited, Accenture Plc, Bayer Business Services GmbH, and ExlService Holdings, Inc. Rising competition could make it difficult for the company to attract and retain customers and the market share of the company could be severely affected. Intense competition could have negative impact on the company\u2019s operations as any failure to compete effectively in areas such as pricing, services and quality could negatively impact the revenue and overall performance of the company.", "Sequence": "2", "Type": "Threats", "Id": "20656", "Title": "Intense Competition"}, {"Description": "Unfavorable changes in foreign currency exchange rates are likely to increase the expenses for the company. Genpact has operations in 25 countries and recorded 87.6% of its total sales from international customers during FY2015. The non-US$ currencies\u2019 such as INR, AUD, CNY and JPY appreciation over US$ or vice versa could incur additional costs to the company, as well as increase capital expenditures in US$ terms. This may impact the company's competitive position against its close competitors such as Wipro Limited and Infosys Limited, in turn affecting its profitability.", "Sequence": "2", "Type": "Threats", "Id": "22376", "Title": "Foreign Currency Fluctuations"}, {"Description": "The technology market is subject to rapid changes, and, to compete effectively, the company must continually introduce new products that achieve market acceptance. The IT enabled communication equipment industry is characterized by fast technological changes, evolving industry standards, changing market conditions and frequent new product and service introductions and enhancements. The introduction of products using new technologies or the adoption of new industry standards can make the existing products or products under development obsolete or unmarketable. In order to remain competitive and in order to increase its sales, the company needs to adapt to the rapidly changing business environment.", "Sequence": "6", "Type": "Threats", "Id": "12816", "Title": "Rapidly Changing Technology"}], "opportunities": [{"Description": "Strategic acquisitions will expand the market reach of the company, which in turn will drive its top-line performance. In September 2015, the company signed an agreement to acquire Endeavour Software Technologies Private Limited, a mobile digital solutions provider in Austin, Texas and Bangalore, India. This acquisition will expand the company\u2019s operations in the US and India. This will also add mobile consulting, architecture and design, implementation, and testing services to the company\u2019s service portfolio. Earlier, in August 2015, the company acquired the U.K. OpenWealth platform from Citibank, N.A. for a value of US$3.4 million. This acquisition will set up the company\u2019s presence in wealth platform market. Such acquisitions will strengthen the company\u2019s portfolio of information technology consulting services and are likely to enhance Genpact\u2019s business across the US and the UK. ", "Sequence": "1", "Type": "Opportunities", "Id": "267808", "Title": "Strategic Acquisitions "}, {"Description": "Strong business partnerships can help companies to benefit from synergies. Genpact has collaborated with several companies to support its development. In April 2016, the company collaborated with BPI Technologies Corporation to offer gross-to-net sales (GTN) automation services across forecasting, price impact modeling, data validation, accrual management, and reconciliation functions to biotech, pharmaceutical and medical device companies. In February 2016, the company announced that it would partner with NASCO to offer digital solutions to the US healthcare market. In December 2015, the company partnered with Arria NLG to change the way of how financial services companies, banks, and other enterprises leverage automation and execute complex business reporting processes. These partnerships can support the sharing of best practices, reduce expenses and ensure that contract deadlines are met.", "Sequence": "1", "Type": "Opportunities", "Id": "280360", "Title": "Business Expansion Initiatives"}], "weaknesses": [{"Description": "The declining cash position could be a major cause of concern to the company. As of December 2015, the company had cash and short term investments of US$452.7 million compared to US$463.5 million in the previous year, representing an annual decline of 2.3%. Furthermore, the cash and short term investments declined by 19.4% from FY2013 to FY2014. This resulted in the company recording negative cash flow from financing and investing activities of US$319.4 million in FY2015. Therefore, declining cash position illustrates the company\u2019s failure to secure capital requirements.\n", "Sequence": "3", "Type": "Weaknesses", "Id": "267806", "Title": "Declining Cash Position"}]}, "summary": "Genpact is a provider of business processes management services. Strong operating performance, wide range of services and strong client base are its key strengths, even as declining cash position remains an area of concern. Going forward, foreign currency fluctuations, rapidly changing technology and intense competition may affect the company\u2019s business and profitability. However, strategic acquisitions and business expansion initiatives may present new growth opportunities for the company."})
#     OverviewSWOTCaller().gm_worker.work()
#     # except:
#         # pass
#         # SocketConnection().disconnect()
