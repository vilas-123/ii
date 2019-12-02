import re
import json
import traceback
import gearman
import pymongo
import time
from unidecode import unidecode
from socketIO_client import SocketIO
from ict.ict_analyzer import IctAnalyzer
from common.update_sourcelink import SourceLink
from common.mongo_get_store import MongoGetStore
from common.platform_redis import PlatfromCacheDb
from common.crawl_status_provider import cleanData
from opportunity.ict_insights import generateICTinsights
from common.kable import KableLogin

socketIO = SocketIO('localhost', 9054, transports=['websocket'])
class IctSender(object):
    def __init__(self):
        self.threshold = -5
        self.mongo_obj = MongoGetStore()
        self.cache_obj = PlatfromCacheDb()
        self.data_analyzer_obj = IctAnalyzer()
        self.kable_obj = KableLogin()
        with open("./web/config.json") as filename: self.config = json.load(filename)
        self.mongo_raw_coll = pymongo.MongoClient()
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task("ict_sender", self.main)
        print "LOADED ICT Sender Worker....."


    def storeInMongo(self,source,diary,data_info_kable,data_info_pivotal):
            self.mongo_obj.storeCompanyData({
                    "collection_name" : "tata_ict_collection",
                    "company_id" : diary["company_data"][0]["id"],
                    "company_name" : diary["company_data"][0]["company_name"],
                    "company_data" : dict(filter(lambda (k,v): k not in ["source_name","source_link","crawled_timestamp"],diary['data'][source].items())),
                    "source_name": source,
                    "crawled_timestamp":diary["timestamp"],
                    "relevancy_checked":diary["relevancy_checked"],
                    "data_info":data_info_kable if source=="kable" else data_info_pivotal
                    })

    def getCrawledTimestamp(self, ict_dict, crawled_timestamp_dict):
        for source, source_val in ict_dict.items():
            if "_crawled_timestamp" in source:
                temp_source = source.split("_crawled_timestamp")[0]
                crawled_timestamp_dict[temp_source] = source_val
        return crawled_timestamp_dict


    def createSubReplica(self, key_name, source_name):
        try:
            sub_replica = {"upvote" : 0, "downvote" : 0, "id" : "", "net_result" : 0}
            broken_key_list = key_name.split("@#@")
            sub_replica["upvote"] = int(broken_key_list[1].split("upvote:")[1])
            sub_replica["downvote"] = int(broken_key_list[2].split("downvote:")[1])
            sub_replica["net_result"] = int(broken_key_list[3].split("net_result:")[1])
            sub_replica["id"] = broken_key_list[4].split("id:")[1]
            sub_replica["source_name"] = source_name
            sub_replica["tab_name"] = "ict"
        except Exception as e:
            print "\n Error in createSubReplica : ", traceback.format_exc()
        return sub_replica


    def updateTime(self,source,diary):
        self.mongo_obj.updateTimestamp({
                    "collection_name" : "tata_ict_collection",
                    "company_id" : diary["company_data"][0]["id"],
                    "company_name" : diary["company_data"][0]["company_name"],
                    "source_name": source,
                    "crawled_timestamp":diary["timestamp"]
                    })

    def sender_format(self,instant,record):
        source = record["source_name"]
        instant["data"][source] = record["company_data"]

    def storeBlankInMongo(self,diary,dict_blank):
        for source_name,miss_value in dict_blank.items():
            if diary['data'][source_name]:
                        self.mongo_obj.storeFinanceData({
                        "tab_name" : "ict",
                        "company_id" : diary["company_data"][0]["id"],
                        "company_name" : diary["company_data"][0]["company_name"],
                        "missing_fields" : miss_value,
                        "source_name":source_name,
                        "crawled_timestamp":diary["timestamp"]
                        },"tata_crawler_failed_status")

    def cleanData(self, input_dict, source_name):
        try:
            replica_dict = {}
            data_Visualize_dict = {}
            for key in input_dict:
                replica_dict[key.split("@#@")[0]] = self.createSubReplica(key, source_name)
                data_Visualize_dict = input_dict[re.search(r"ict@#@upvote:[0-9]+@#@downvote:[0-9]+@#@net_result:[0-9\-]+@#@id:[0-9\.]+_" + source_name, key).group()]
        except Exception as e:
            print "\n Error in cleanData", traceback.format_exc()
        return  data_Visualize_dict, replica_dict

    def sortData(self, di):
        source_name, data_dict = "",{}
        try:
            result = []
            if "kable" in di and "pivotal" in di and di["kable"] and di["pivotal"]:
                if di["kable"].values() and di["pivotal"].values() and di["kable"].keys()[0].split("net_result:")[1].split("@#@")[0] != di["pivotal"].keys()[0].split("net_result:")[1].split("@#@")[0] and all(di["pivotal"].values()[0].values()) and any(di["kable"].values()[0].values()):
                    result = sorted(di.items(), key = lambda x : int(x[1].keys()[0].split("net_result:")[1].split("@#@")[0] if isinstance(x[1],dict)  else -int(str(x[1]))), reverse = True)
                    source_name, data_dict = result[0][0], result[0][1]
                elif di["kable"].values() and di["pivotal"].values() and di["kable"].keys()[0].split("net_result:")[1].split("@#@")[0] != di["pivotal"].keys()[0].split("net_result:")[1].split("@#@")[0] and any(di["pivotal"].values()[0].values()) and any(di["kable"].values()[0].values()):
                    result = sorted(di.items(), key = lambda x : int(x[1].keys()[0].split("net_result:")[1].split("@#@")[0] if isinstance(x[1],dict)  else -int(str(x[1]))), reverse = True)
                    source_name, data_dict = result[0][0], result[0][1]
                    if source_name in ["pivotal"]:
                        pivotal_key = filter(lambda key : "@#@" in key ,di["pivotal"].keys())
                        if pivotal_key:
                            pivotal_key = pivotal_key[0]
                            empty_keys = filter(lambda key : key in data_dict[pivotal_key] and not data_dict[pivotal_key][key],['byFunction','bySegment', 'byChannel'])
            if not result:
                if "kable" in di and di["kable"] and di["kable"].values() and any(di["kable"].values()[0].values()):
                    source_name, data_dict = "kable", di["kable"]
                elif "pivotal" in di and di["pivotal"] and di["pivotal"].values() and any(di["pivotal"].values()[0].values()):
                    pivotal_key = filter(lambda key : "@#@" in key ,di["pivotal"].keys())
                    if pivotal_key:
                        pivotal_dict = di["pivotal"][pivotal_key[0]]
                        pivotal_selected_keys = filter(lambda key:pivotal_dict[key] or key in ["source_link"],pivotal_dict.keys())
                        di["pivotal"][pivotal_key[0]] = dict(list(map(lambda selected_key : (selected_key,pivotal_dict[selected_key]),pivotal_selected_keys)))
                        source_name, data_dict = "pivotal", di["pivotal"]

            if source_name and data_dict:
                if source_name=="kable":
                    if self.threshold >  int(di["kable"].keys()[0].split("net_result:")[1].split("@#@")[0]):
                        data_dict = {}
                else:
                    if self.threshold >  int(di["pivotal"].keys()[0].split("net_result:")[1].split("@#@")[0]):
                        data_dict = {}

        except Exception as e:
            print "\n Error in sort Data : ", traceback.format_exc()
        return source_name, data_dict

    def onSourceChanges(self,data_dict,source_name):
        print "INSIDE onSourceChanges"
        try:
            data_key = filter(lambda key : "ict@#@upvote:" in key , data_dict.keys())
            diff_proc = ["country_segment_list"]
            ignore_it = ["source_link","country_segment_list","byFunction"]
            if data_key:
                data_key = data_key[0]
                for key in data_dict[data_key]:
                    if key not in ignore_it:
                        data_dict[data_key][key] = self.changeFormat(data_dict[data_key][key])
                    elif key in diff_proc:
                        for index,each_dict in enumerate(data_dict[data_key][key]):
                            if "company_data" in each_dict:
                                for each_key in each_dict["company_data"]:
                                    data_dict[data_key][key][index]["company_data"][each_key] = self.changeFormat(each_dict["company_data"][each_key]) if each_key not in ignore_it else each_dict["company_data"][each_key]
        except Exception:
            print "EXCEPTION IN ON SELECTED SOURCES CHANGES REQUIRED",traceback.format_exc()
        return data_dict

    def desidedict(self,td):
        sel_dict = td
        try:
            if "y" in td:
                value = td["y"]
                if td["y"] and not (isinstance(td["y"],str) or isinstance(td["y"],unicode)):
                    value =  float(td["y"])/1000000
                    if (str(value).startswith("0.000") or "e" in str(value).lower()) and td["y"]: value = float(td["y"])/1000
                sel_dict = {"y": value ,"name": td["name"]}
            elif "value" in td:
                value = td["value"]
                if td["value"] and not (isinstance(td["value"],str) or isinstance(td["value"],unicode)):
                    value = float(td["value"])/1000000
                    if (str(value).startswith("0.000") or "e" in str(value).lower() ) and td["value"]: value = float(td["value"])/1000
                sel_dict =  {"value": value ,"name": td["name"]}
        except Exception:
            print "EXCEPTION IN DESIDE DICT", traceback.format_exc()
        return sel_dict

    def changeFormat(self,key_data):
        try:
            ignore_it = ["source_link","country_segment_list","byFunction"]
            if isinstance(key_data,dict):
                sel_keys = filter(lambda key : key not in ignore_it , key_data)
                if sel_keys:
                    for each_key in sel_keys:
                        if "value" in key_data[each_key] and key_data[each_key]["value"]:
                            value = key_data[each_key]["value"]
                            if not (isinstance(value,str) or isinstance(value,unicode)):
                                value =  float(value)/1000000
                                if (str(value).startswith("0.000") or "e" in str(value).lower()): value = float(key_data[each_key]["value"])/1000
                            key_data[each_key]["value"] = value
                        if "subSegment" in key_data[each_key] and key_data[each_key]["subSegment"]: key_data[each_key]["subSegment"] = self.changeFormat(key_data[each_key]["subSegment"])
            if isinstance(key_data,list):
                key_data =  map(lambda td: self.desidedict(td) if "name" in td and (td["name"] in ["Total ICT Expenditure"] or "value" in td) else td , key_data)
        except Exception:
            print "EXCEPTION IN CHANGE FORMAT",traceback.format_exc()
        return key_data

    def checkSourceOfData(self,records):
        sources_present = []
        for record in records:
            if record["company_data"]:
                if record["company_data"].keys():
                    key = record["company_data"].keys()[0]
                    if isinstance(record["company_data"][key],dict) and record["company_data"][key]:
                        sources_present.append(record["source_name"])

        return sources_present


    def valueFormat(self,data_Visualize_dict):
        try:
            for keys in ["byFunction","byChannel"]:
                data_ = {}
                data_ = data_Visualize_dict.get(keys,[])
                for each in data_:
                    if each['name'] in ["Total ICT Expenditure"]:
                        total_value = each['value'] if each.get('value','') else each.get('y')
                        each.update({'y':total_value})
                        each.update({'value':''})
                    else:
                        value  = str(each['value']).replace(',','')
                        each.update({'value':value})
                data_Visualize_dict[keys] =  data_
        except Exception as e:
            print("Error in valueFormat:",traceback.format_exc(e))
        return data_Visualize_dict

    def get_source_data_info(self, SFAccounts_Name, kable_id, pid):
        data_info_kable, data_info_pivotal = {}, {}
        # data_info_kable['source'] = 'GlobalData_Website' if not kable_excel_data else 'GlobalData_Backend'
        data_info_kable['source'] = 'GlobalData'
        data_info_pivotal['source'] = "Pivotal"
        try:
            kable_raw_data = self.kable_obj.get_summary_data(kable_id, pid)
            if kable_raw_data and kable_raw_data.get("Title",""):
                city = kable_raw_data.get("City",[])
                city = (str(city[0]) if isinstance(city,list) else str(city)) if city else ""
                data_info_kable["city"] = city.title()
                data_info_kable["company_title"] = str(unidecode(kable_raw_data.get("Title",''))).title()
                data_info_kable["country"] = str(unidecode(kable_raw_data.get("Country",''))).title()
            else:
                jsonFormat_raw = self.mongo_obj.crawler_raw_db["kable_ict"].find_one({"kable_id":kable_id})
                jsonFormat_raw = jsonFormat_raw.get("ict_data",{})
                if jsonFormat_raw and jsonFormat_raw.get("CompanyName", ""):
                    data_info_kable["company_title"] = str(unidecode(jsonFormat_raw.get("CompanyName", ""))).title()
                    data_info_kable["country"] = str(unidecode(jsonFormat_raw.get("Country", ""))).title() if jsonFormat_raw.get("Country", "") else ""
                    data_info_kable["city"] = str(unidecode(jsonFormat_raw.get("City", ""))).title() if jsonFormat_raw.get("City", "") else ""

            spend_data = self.mongo_obj.getSpendViewDocument(SFAccounts_Name)
            if spend_data:
                data_info_pivotal["company_title"] = str(unidecode(spend_data.get("gu_company_name",""))).title()
                data_info_pivotal["city"] = str(unidecode(spend_data.get("gu_city_name",''))).title()
                data_info_pivotal["country"] = str(unidecode(spend_data.get("gu_country_name",''))).title()
        except Exception as e:
            print "Error in get_source_data_info:\n", traceback.format_exc(), e
        return data_info_kable, data_info_pivotal

    def kable_mongo_interface(self, json_data, data_status, data_request_id):
        data_to_save = {
            "operation" : "ICTKableCompanyDataOps",
            "kable_id" : json_data["kable_data"]["kable_id"],
            "pid" : json_data["kable_data"]["pid"],
            "company_id" : str(json_data["company_data"][0]["id"]),
            "kable_company_name" : json_data["kable_data"]["kable_company_name"],
            "company_name" : json_data["company_data"][0]["company_name"],
            "tab" : "ict",
            "data_status": data_status,
            "timestamp" : int(time.time()*1000),
            "tab_information" : {},
            "data_request_id" :data_request_id
            }
        status = self.gm_client.submit_job('mongo_writer',json.dumps(data_to_save),background= True)
        if status:
            print "DATA Saved Successfully"
        else:
            print "Failed to save DATA"

    def main(self, job, gearman_job):
        print "Call received"
        try:
            json_data = json.loads(gearman_job.data)
            timestamp = json_data["timestamp"]
            unique_id = json_data["unique_id"]
            json_data[unique_id] = {}
            socket_id = json_data.get("socket_id")
            grouped_socket_id = json_data.get('grouped_socket_id',{socket_id:json_data})
            json_data = cleanData(json_data, unique_id)
            kable_excel_data = json_data.get("kable_excel_data",False)
            ppt_found_flag = json_data.get("ppt_found", False)
            crawled_timestamp_dict = {}
            feedback_flag = json_data.get("feedback_flag", False)
            comp_id = ""
            duns_id = json_data["company_data"][0].get("duns","")
            kable_id = json_data["company_data"][0].get("site_link",{}).get("kable","")
            original_company_name = ""
            data_Visualize_dict = {}
            replica_dict = {}
            Title,City,Country='','',''
            data_info = {}
            data_changed = []
            update_flag = False
            ppt_found_flag = json_data.get("ppt_found", False)
            endmost = json_data.get("endmost",False)
            receiver_to_sender  = json_data.get("receiver_to_sender",False)
            skip_receiver_to_sender = json_data.get("skip_receiver_to_sender",False)
            sources_name = json_data["sources"]
            if json_data["company_data"]:
                if "company_name" in json_data["company_data"][0]: original_company_name = json_data["company_data"][0]["company_name"]
                if "id" in json_data["company_data"][0]: comp_id = str(json_data["company_data"][0]["id"])
                SFAccounts_Name = json_data["company_data"][0].get('SFAccounts_Name','')
                pid = json_data["company_data"][0].get('pid','')
                print "company_name : " ,original_company_name
                print "company_id : " ,comp_id
            try:
                sources_present = []
                no_data = []
                sources_update = []
                if not json_data["redis_data"]:
                    if json_data['data']:
                        for source in sources_name:
                            if not json_data['data'][source]:
                                no_data.append(source)
                    if "data_from_mongo" in json_data and json_data["data_from_mongo"]:
                        records = self.mongo_obj.getCompanyData({"collection_name": self.config["ict_collection"],  "company_id": comp_id })
                        if records:
                            json_data['stored_data'] = records
                            sources_present = self.checkSourceOfData(records)

                    if sources_present and no_data:
                        sources_update.extend(list(set(sources_present).intersection(set(no_data))))

                    if not ("receiver_to_sender" in json_data and json_data["receiver_to_sender"]):
                        json_data["data"],data_changed,no_compr, dict_blank = self.data_analyzer_obj.analyzer(json_data["stored_data"], json_data["data"])
                        crawled_timestamp_dict = self.getCrawledTimestamp(json_data["data"], crawled_timestamp_dict)
                    else:
                        map(lambda d: self.sender_format(json_data,d) ,json_data["stored_data"])

                    if "kable" in json_data["data"] and "pivotal" in json_data["data"]:
                        source_name, source_data = self.sortData(json_data["data"])
                        if source_name and source_data:
                            source_data =  self.onSourceChanges(source_data,source_name) if source_data and source_name in ["pivotal"] and not json_data.get("data_from_mongo",False) else source_data
                            data_Visualize_dict, replica_dict  = self.cleanData(source_data, source_name)

                    elif "kable" in json_data["data"] or "pivotal" in json_data["data"]:
                        source_name, source_data = ("kable",json_data["data"]["kable"]) if "kable" in json_data["data"] else ("pivotal" ,json_data["data"]["pivotal"])
                        if source_name and source_data:
                            source_data =  self.onSourceChanges(source_data,source_name) if source_data and source_name in ["pivotal"] and not json_data.get("data_from_mongo",False) else source_data
                            data_Visualize_dict, replica_dict  = self.cleanData(source_data, source_name)


                    data_info_kable, data_info_pivotal = self.get_source_data_info(SFAccounts_Name, kable_id, pid)
                    data_info = data_info_kable if source_name =="kable" else data_info_pivotal
                    if "endmost" in json_data and json_data["endmost"]:
                        if sources_update:
                            map(lambda d: self.updateTime(d,json_data),sources_update)
                        sources_toSave = []
                        sources_toSave.extend(list(set(sources_name).difference(set(sources_update))))
                        if sources_toSave and not dict_blank:
                            map(lambda d: self.storeInMongo(d,json_data,data_info_kable,data_info_pivotal),sources_toSave)
                        else:
                             map(lambda d: self.updateTime(d,json_data),sources_toSave)
                        if not no_compr and data_changed[0]:
                            if dict_blank:
                                self.storeBlankInMongo(json_data,dict_blank)
                    if 'bySegment' in  data_Visualize_dict : data_Visualize_dict['bySegment'] = {key:value for key,value in data_Visualize_dict['bySegment'].items() if value.get('subSegment',[])}
                    if not skip_receiver_to_sender:
                        self.cache_obj.storeTabData("ict", comp_id, data_Visualize_dict, replica_dict, crawled_timestamp_dict,[],data_info)
                else:
                    data_Visualize_dict = json_data["redis_data"]["company_data"]
                    replica_dict = json_data["redis_data"]["replica"]
                    comp_id = json_data["redis_data"]["company_id"]
                    data_info = json_data["redis_data"]["data_info"]
            except Exception as e:
                print "Exception in ict sender",traceback.format_exc()
            data_Visualize_dict =  self.valueFormat(data_Visualize_dict)
            source_link_list = data_Visualize_dict.get('source_link',[])
            if source_link_list : data_Visualize_dict['source_link'] = [SourceLink(link) for link in source_link_list]

            if not self.config["source_link"]:
                print "Removing source link"
                data_Visualize_dict['source_link'] = []
            if any(data_changed):
                update_flag = True
            if data_Visualize_dict.get('source_link',[]) : data_Visualize_dict['source_link'] = [SourceLink(link) for link in data_Visualize_dict['source_link']]
            if (endmost or receiver_to_sender) and not skip_receiver_to_sender:
                if not ppt_found_flag and not "ppt_flag" in json_data:
                    data_for_ppt = {
                            "data" : data_Visualize_dict,
                            "company_data": json_data.get("company_data",[]),
                            "ppt_name" : json_data["timestamp"],
                            "tab_label" : "ict",
                            "channel" : json_data["channel"],
                            "socket_id" : json_data["socket_id"],
                            "feedback_flag": feedback_flag,
                            "update_flag": update_flag,
                            "grouped_socket_id":grouped_socket_id
                    }
                    print "::::::::::CALL TO PPT WORKER:::::::::::"
                    self.gm_client.submit_job("tata_ppt", json.dumps(data_for_ppt), background= True)

            if (endmost or receiver_to_sender):
                for each_socket_id,socket_data in grouped_socket_id.items():
                    channel = socket_data.get('channel','')
                    if channel in ["ui"]:
                        try:
                            key_to_pick = ''
                            dict_value = {}
                            dict_value = data_Visualize_dict['byFunction']
                            key_to_pick = 'y'
                            if not dict_value:
                                dict_value = data_Visualize_dict['byChannel']
                                key_to_pick = 'value'
                            if dict_value:
                                dict_value = filter(lambda d: d['name']=='Total ICT Expenditure', dict_value)
                                dict_value =  dict_value[0].get(key_to_pick,"")
                        except Exception:
                            dict_value=''
                        ui_data = {
                                   "channel":channel,
                                   "company_id": comp_id,
                                   "company_data" : data_Visualize_dict,
                                   "company_name" : original_company_name,
                                   "crawled_timestamp" : socket_data["timestamp"],
                                   "source_name" : "kable","replica" : {"company_data" : replica_dict},
                                   "widget_data":{"total_ict_expenditure":dict_value},
                                   "data_info":data_info
                                   }
                        if socket_data.get("redirect_page_name", "") == "opportunity_page":
                            kable_id = json_data["company_data"][0].get("site_link",{}).get("kable","")
                            jsonFormat = self.mongo_obj.getKableRawData(kable_id)
                            LOB = json_data.get("redirect_page_data",{}).get("updated_lob","")
                            insights_data = {}
                            if jsonFormat:
                                jsonFormat = jsonFormat["ict_data"]
                                insight_present,insight_future,future_dict = generateICTinsights(LOB,jsonFormat)
                            else:
                                insight_future,future_dict = '',{}
                                if dict_value:
                                    insight_present =  "Total ICT expenditure of the company for this year is $"+ str(dict_value)+" Million."
                                else: insight_present = ''
                            insights_data["statement"] = insight_present
                            insights_data["statement_predictive"] = insight_future
                            insights_data["data"] = future_dict

                            data_for_opportunity = {
                                                    "timestamp": json_data["timestamp"],
                                                    "uId":each_socket_id,
                                                    "opportunity_data":{"ict_data":insights_data}
                                                    }
                            self.gm_client.submit_job("opportunity_page_accumulator", json.dumps(data_for_opportunity), background=True)
                            print "\tCall to opportunity_page_accumulator"
                        else:
                            if json_data.get("redirect_page_name","") == "propensity_page":
                                print "\tCall sent to get data requests | Propensity Page"
                                ui_data["account_id"] = socket_data["company_data"][0].get("SFAccounts_Id","") if socket_data.get("company_data",[]) else ""
                                ui_data = json.loads(self.gm_client.submit_job('mongo_reader', json.dumps({
                                    "operation":"getPropensityDataRequests",
                                    "account_id": json_data["company_data"][0]["SFAccounts_Id"],
                                    "email_id": json_data["email_id"],
                                    "user_type": json_data["user_type"],
                                    "widget_key": "total_ict_expenditure",
                                    "data_dict": ui_data,
                                    }),background=False).result)
                            socketIO.emit('tata_ict', {'ict_data': ui_data, "sId": each_socket_id})
                            if json_data["company_data"][0].get("SFAccounts_Id",""):
                                self.mongo_obj.source_db["account_enrichment"].update_many({"SFAccounts_Id":json_data["company_data"][0]["SFAccounts_Id"]},{"$set":{"ict_data":ui_data["company_data"]}})
                            print "::::::::::::::Response to Platform:::::::::::::::"
                            if (endmost or receiver_to_sender) and not skip_receiver_to_sender:
                                heatmap_dict = {
                                "timestamp": socket_data["timestamp"],
                                "socket_id": socket_data["socket_id"],
                                "query": socket_data["query"],
                                "data": data_Visualize_dict,
                                "company_id": comp_id,
                                "unique_id":unique_id,
                                "tab_name": "ict",
                                "crawler_name": "ict",
                                "company_data": json_data["company_data"],
                                "channel" :channel,
                                "query_details": socket_data.get("query_details",{}),
                                'source_file_name': json_data.get("source_file_name","")
                                 }
                                self.gm_client.submit_job('tata_heatmap_accumulator',json.dumps(heatmap_dict), background=True)
                                print ":::::::::::::::::Call to Heatmap::::::::::::::::::"

                if (endmost or receiver_to_sender) and not skip_receiver_to_sender and comp_id and json_data["channel"] in ["ui","excel_interface"]:
                    data_status = True if filter(None,(data_Visualize_dict.values())) else False
                    coverage_data= {
                        'query':json_data.get('query',''),
                        'company_id': comp_id,
                        'company_name' : original_company_name,
                        'tab':'ict',
                        'data_status': data_status,
                        'channel' : json_data["channel"],
                        'source_file_name': json_data.get("source_file_name","") ,
                        'sfdc_id': json_data['company_data'][0].get('SFAccounts_Id', ''),
                        'sfdc_name':json_data['company_data'][0].get('SFAccounts_Name', ''),
                        'user_id': json_data.get('user_id', ''),
                        'email_id': json_data.get('email_id', ''),
                        'coverage_unique_id':json_data.get('coverage_unique_id', ''),
                        }

                    # if json_data.get('company_coverage',False) :
                    #     coverage_data['channel'] ='coverage'
                    #     coverage_data['source_file_name'] = json_data.get("source_file_name","")
                    if json_data.get("kable_ict_call",False):
                        print "Call to Mongo Writer for kable ict data operations ....."
                        data_request_id = json_data["data_request_id"]
                        self.kable_mongo_interface(json_data, data_status, data_request_id)
                    else:
                        print json.dumps(coverage_data,indent=4)
                        print "coverage call sent ......"
                        self.gm_client.submit_job('tata_coverage_mongo_operations',json.dumps(coverage_data),background= True)

        except Exception as e:
            print "\n Error in ICT sender main  : ", traceback.format_exc()

        return json.dumps({})



if __name__ == "__main__":
    IctSender().gm_worker.work()
