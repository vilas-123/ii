import json, os, time
import gearman
import traceback
from socketIO_client import SocketIO
from copy import deepcopy
from financial.fin import GeneratePattern
from financial.cleanDataOfKableInsideYahoo import cleanDataOfKableInsideYahoo
from common.mongo_get_store import MongoGetStore
from financial.financial_analyzer import FinancialAnalyser
from common.platform_redis import PlatfromCacheDb
from common.update_sourcelink import SourceLink
from tatabot.telegram_alarm.telegram_alarm import TelegramAlarm
import threading
from pymongo import MongoClient


socketIO = SocketIO('localhost', 9054, transports=['websocket'])

class SocketConnection(object):
    def connect(self):
        socketIO.emit('authenticate', {'token': 'bot'})

    def disconnect(self):
        socketIO.disconnect()


class PriorityCallandCheck(object):
    def __init__(self):
        self.i = 0
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        # company_json = {}
        self.generate_pattern_obj = GeneratePattern()
        self.clean_data_obj = cleanDataOfKableInsideYahoo()
        self.mongo_obj = MongoGetStore()
        self.finance_analyser_obj = FinancialAnalyser()
        if self.config["mongo_security_flag"]:
            mongodb_obj = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        else:
            mongodb_obj = MongoClient()
        self.heatmap_excel = mongodb_obj["tata_company_data"]["tata_heatmap_excel_collection"]
        self.cache_obj = PlatfromCacheDb()
        self.original_keys = { "kable": {}, "insideview" : {}, "yahoo" : {}, "pivotal": {}, "craft": {}}
        self.attribute_list = ["Net Income", "Income After Tax", "Total Revenue","Cost of Revenue",
                          "Income Before Tax", "Gross Profit","Operating Income"]
        self.path = './financial/all_company_info.json'
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["finance_sender"]), self.run )
        self.telegram_alarm = TelegramAlarm()

    def allCompanyJson(self):
        print "in allCompanyJson"
        all_company_json = []
        if os.path.exists(self.path):
            with open(self.path,'r') as file_obj:
                all_company_json = json.load(file_obj)
        # print "leaving allCompany "
        return all_company_json

    def telegramAlert(self,error):
        error_dict = {"worker_name" : str(self.worker_names["finance_sender"]), "error_desc" : str(error)}
        if self.config["production_server"] : self.telegram_alarm.telegramAlert(error_dict)

    def checkKeysEmpty(self, json_data):
        print "in checkKeysEmpty"
        returnvalue = False
        empty_list_yearly = []
        empty_list_quarterly = []
        filled_list_yearly = []
        filled_list_quarterly = []
        if json_data:
            if "yearly" in json_data and json_data["yearly"] :
                yearly = json_data['yearly']
                for key,value in yearly.items():
                    if not value:
                        empty_list_yearly.append(key)
                        returnvalue = True
                    else:
                        filled_list_yearly.append(key)
            if "quarterly" in json_data:
                # print "quarterly"
                quarterly = json_data['quarterly']
                for key,value in quarterly.items():
                    if not value:
                        empty_list_quarterly.append(key)
                        returnvalue = True
                    else:
                        filled_list_quarterly.append(key)
        return returnvalue, empty_list_yearly, empty_list_quarterly , filled_list_yearly, filled_list_quarterly

    def fillEmptyValues(self, empty_list_yearly, empty_list_quarterly, filled_list_yearly1, filled_list_quarterly1, company_financial_info, company_financial_info1):
        print "in fillEmptyValues"
        try:
            empty_list_yearly, company_financial_info = self.matchKey(empty_list_yearly, filled_list_yearly1, company_financial_info, company_financial_info1,type1 = 'yearly')
            empty_list_quarterly, company_financial_info = self.matchKey(empty_list_quarterly, filled_list_quarterly1, company_financial_info, company_financial_info1, type1 = 'quarterly')
        except Exception, e:
            print "Exception in fillEmptyValues >> ", e
        return empty_list_yearly, empty_list_quarterly, company_financial_info

    def matchKey(self, empty_list, filled_list, company_info_before, company_info_after,type1 = 'yearly'):
        print "in matchKey"
        try:
            if empty_list:
                for key in empty_list:
                    if key in filled_list:
                        if type1 in company_info_before and type1 in company_info_after:
                            # company_info_before[type1][key] = company_info_after[type1][key]
                            for innerKey in key:
                                 company_info_before[type1][key][innerKey] = self.clean_data_obj.geometryOnCurrency(company_info_after[type1][key][innerKey],company_info_after['currency'],company_info_after['format'],company_info_before['currency'],company_info_before['format'] )
                            empty_list = empty_list.remove(key)
        except Exception as e:
            print "Exception in matchKey >> ", e
        return empty_list, company_info_before

    def checkEmptyData(self, data_to_send):
        print "in checkEmptyData"
        filled_list = []
        flag_flush1 = False
        flag_flush2 = False

        if "yearly" in data_to_send and data_to_send["yearly"] :
            for key,value in data_to_send["yearly"].items():
                if value:
                    for k, v in value.items():
                        if v and v.strip() != "-":
                            filled_list.append(key)
                            # break
                        else:
                            del data_to_send["yearly"][key][k]
                            if not data_to_send["yearly"][key]:
                                del data_to_send["yearly"][key]
                else:
                    del data_to_send["yearly"][key]
            if not filled_list:
                data_to_send["yearly"] = {}
                flag_flush1 = True
        else:
            flag_flush1 = True
        if "quarterly" in data_to_send and data_to_send["quarterly"] :
            for key,value in data_to_send["quarterly"].items():
                if value:
                    for k, v in value.items():
                        if v and v.strip() != "-":
                            filled_list.append(key)
                            # break
                        else:
                            del data_to_send["quarterly"][key][k]
                            if not data_to_send["quarterly"][key]:
                                del data_to_send["quarterly"][key]
                else:
                    del data_to_send["quarterly"][key]
            if not filled_list:
                data_to_send["quarterly"] = {}
                flag_flush2 = True
        else:
            flag_flush2 = True
        # print "\n\nflags", flag_flush1 , flag_flush2
        if (flag_flush1 and flag_flush2):
            data_to_send = {}
        return data_to_send


    def run(self, gearman_job, gearman_data):
        print "in run"
        send_data_flag = True
        update_flag = False
        crawled_data = []
        mongo_data = []
        data_found = {}
        data_dict =  json.loads(gearman_data.data)
        final_crawler_call = data_dict.get("endmost", True)
        if final_crawler_call or ("redis_flag" in data_dict and data_dict["redis_flag"]):
            data_dict["finance_analyser_flag"] = True
            # print "call to research tab receiver from finance sender"
            # self.gm_client.submit_job(str(self.worker_names["research_tab_reciever"]), json.dumps(data_dict), background= True)
        if "redis_flag" in data_dict and data_dict["redis_flag"]:
            print "redis data received"
            company_name = ""
            if data_dict["redis_data"]["company_data"] :
                company_name = data_dict["redis_data"]["company_data"]["company_name"]
            redis_data = {"company_data": data_dict["redis_data"]["company_data"], "replica": data_dict["redis_data"]["replica"],
                          "company_id" : data_dict["redis_data"]["company_id"], "company_name": company_name}
            socketIO.emit('tata_finance', {'finance': redis_data , 'sId': data_dict["socket_id"] })
            print "Socket Emitted redis"
            data_found = data_dict["redis_data"]['company_data']
            data_for_ppt = {
                            "data" : data_dict["redis_data"]['company_data'],
                            "company_data": data_dict["worker_data"].get("company_data",[]),
                            "ppt_name" : data_dict["worker_data"]["timestamp"],
                            "tab_label" : "finance",
                            "channel" : data_dict["worker_data"]["channel"],
                            "socket_id" : data_dict["socket_id"],
                            "feedback_flag": False,
                            "update_flag": False
                        }

            self.update_excel_collection(data_for_ppt["data"], data_for_ppt["company_data"])
            self.gm_client.submit_job(str(self.worker_names["tata_ppt"]), json.dumps(data_for_ppt), background= True)
            return json.dumps(data_dict["redis_data"]["replica"])
        else:
            dataToSend_ppt = {}
            dataToSend = {}
            bot_data_dict = {"timestamp": data_dict["timestamp"],
                        "socket_id": data_dict["socket_id"],
                        "query": data_dict["query"],
                        "company_name": data_dict["company_data"][0]["company_name"] if data_dict["company_data"] else "",
                        "tab_name": "finance",
                        "replica_data": "",
                        "company_id": "",
                        "company_dict": data_dict["company_data"],
                        "channel" : data_dict["channel"],
                        "query_details": data_dict["query_details"] if data_dict["channel"] in ["SFB", "sfb_online"] else {},
                        "final_flag": data_dict.get("endmost", False)
                        }


            # data_dict = data_dict[data_dict["unique_id"]]
            time_stamp = data_dict['timestamp']
            ppt_found_flag = data_dict["ppt_found_flag"]
            feedback_flag = data_dict.get("feedback_flag", False)
            original_company_name = data_dict["original_company_name"]
            # mongo_company_name = data_dict["mongo_company_name"]
            mongo_company_name = original_company_name
            crawled_timestamp_dict = {}
            company_id = data_dict["company_id"]
            try:
                # company_dict = [
                # 				{
                # 					"city": "minato-ku",
                # 					"stripped_country": "JP",
                # 					"company_url": "oracle.com/jp",
                # 					"country": "japan",
                # 					"pid": "1624",
                # 					"site_link": {
                # 						"kable": "oracle_corporation_japan",
                # 						"iv": "https://my.insideview.com/iv/companyinfo.do?methodToCall=overview&id=814073&searchString=oracle&searchIndex=13&pageIndex=0"
                # 					},
                # 					"stripped_name": "oracle corporation",
                # 					"company_name": "oracle corporation japan",
                # 					"address": "2-5-8 kita-aoyama,minato-ku,tokyo,japan",
                # 					"result_page": 1,
                # 					"search_term": "oracle",
                # 					"ticker": "4716, 4716.tyo, 4716:tyo, tyo.4716, tyo:4716",
                # 					"id": 0
                # 				}
                # 			]
                mongo_data = data_dict["mongo_data"]
                data_found = mongo_data
                #if company data not present in mongo, we have to crawl
                if not mongo_data or data_dict["recrawling"]:
                    print "step 1"
                    source_data = data_dict["source_data"]
                    original_source_data = [self.original_keys[key] for key in source_data]
                    print "original_source_data\n", original_source_data,"\n\n"
                    # print "source_data : : \n", source_data,"\n\n"
                    pivotal_flag = False
                    pivotal_source_link = ''
                    pivotal_source_name = ''
                    pivotal_duns_id = ''
                    pivotal_country_pie_dict = {}
                    temp_send_data_flag = []
                    if "pivotal" in source_data and source_data["pivotal"]:
                        pivotal_source_link = source_data["pivotal"]["source_link"][0]
                        pivotal_source_name = source_data["pivotal"]["source_name"][0]
                        pivotal_duns_id = source_data["pivotal"]["duns_id"]
                        pivotal_country_pie_dict = source_data["pivotal"]["country_pie_dict"]
                        pivotal_flag = True
                    for key, value in source_data.items():
                        if key == "pivotal":
                            continue
                        if value:
                            if 'yearly' not in value:
                                value['yearly'] = {}
                            if 'quarterly' not in value:
                                value['quarterly'] = {}
                            if 'source_name' not in value:
                                value['source_name'] = []
                            if 'source_link' not in value:
                                value['source_link'] = []
                            if 'crawled_timestamp' not in value:
                                value['crawled_timestamp'] = ""
                            modified_key = "insights" + "@#@upvote:0@#@downvote:0@#@net_result:0@#@id:" + str(int(time.time())) + "_" + str(self.i + 1)
                            self.i = self.i + 1
                            value['insights'] = {modified_key:[]}
                            if pivotal_flag and "country_pie_dict" not in value:
                                value["country_pie_dict"] = pivotal_country_pie_dict
                            if value["source_name"]:
                                if pivotal_source_name not in value["source_name"] and pivotal_flag:
                                    value["source_name"].append(pivotal_source_name)
                                    value["source_link"].append(pivotal_source_link)
                                    value["duns"] = pivotal_duns_id
                                # data = self.getDataFromFile(value["source_name"],mongo_company_name)
                                # if data:
                                value['insights'][modified_key] = self.generate_pattern_obj.insight_process(company_id, mongo_company_name, value["source_name"][0])
                                # print "insights  : : ", value['insights'][modified_key]
                                # value['insights'][modified_key] = ["Hi","How are you"]


                            if mongo_data:
                                target_dic = {
                                     value["source_name"][0] : value
                                }
                                stored_data =   filter(lambda data_dic : "source_name" in data_dic and not (list(set(data_dic["source_name"]).difference(set(value["source_name"])))) , mongo_data)
                                if not(not value["yearly"] and not value["quarterly"]):
                                    target_dic, is_diff = self.finance_analyser_obj.financial_analyzer(stored_data, target_dic)
                                    value = target_dic[value["source_name"][0]]
                                    temp_send_data_flag.append(is_diff)
                                    if not any(temp_send_data_flag):
                                        send_data_flag = False
                                    else:
                                        send_data_flag = True
                                        update_flag = True
                                # print "source_data" , source_data
                                # print "target_dic", target_dic
                                # print "+-+-+"*50
                                # print value
                                # print "+-+-+"*50
                                # print is_diff
                                # print "+-+-+"*50
                            if value["source_name"]:
                                crawled_timestamp_dict[value["source_name"][0]] = value["crawled_timestamp"]
                            data_found = value
                            self.mongo_obj.storeCompanyData({
                                "collection_name" : self.config["finance_collection"],
                                "company_id" : company_id,
                                "company_name" : original_company_name,
                                "company_data" : value,
                                # "original_company_name" : original_company_name,
                                "source_name":value["source_name"],
                                "source_link":value["source_link"],
                                "crawled_timestamp":value["crawled_timestamp"]
                                })
                            #print "value without check empty : : \n", value,"\n\n"
                            value = self.checkEmptyData(value)
                            #print value
                            # print "\n\n.==.=.=.=.=."
                            if value:
                                crawled_data.append(value)

                    #At this point we have data either from mongo or from crawling
                final_data_clean_keys = []
                final_data_changed_keys = []
                if crawled_data:
                    print "if crawled data\n"
                    # print "if crawled data\n\n", crawled_data
                    for value in crawled_data:
                        value = self.generate_pattern_obj.startProcess(value)   #changed keys and text
                        # print "value  :  ", value
                        if value:
                            clean_key_value = self.cleanKeys(deepcopy(value))
                            final_data_changed_keys.append(value)
                            final_data_clean_keys.append(clean_key_value)
                    # print "final_data_changed_keys  : ", final_data_changed_keys
                    # print "final_data_clean_keys : ", final_data_clean_keys
                #we added text in the last section
                mergedData = {}
                merged_with_changed_keys_text = {}
                merged_data_clean_text = {}

                if mongo_data and not data_dict["recrawling"]:
                    print "if mongo data"
                    checked_data = []
                    # print "mongo data\n", mongo_data
                    for value in mongo_data:
                        value['company_data'] = self.checkEmptyData(value['company_data'])
                        if value and value['company_data']:
                            checked_data.append(value['company_data'])
                            crawled_timestamp_dict[value["company_data"]["source_name"][0]] = value["company_data"]["crawled_timestamp"]
                    # print "checked_data : : ", checked_data
                    mergedData, source, yearly_source_dict, quarterly_source_dict = self.mergeData(checked_data, mongo_company_name, company_id)
                    if mergedData:
                        mergedData['crawled_timestamp'] = time_stamp
                        # print "mergedData clean_keys: : ", mergedData
                        mergedData = self.generate_pattern_obj.startProcess(mergedData) #with text and changed keys
                        # print "mergedData\n",mergedData
                        merged_with_changed_keys_text = deepcopy(mergedData)
                        merged_data_clean_text = self.cleanKeys(mergedData)
                        data_found = mergedData
                        # print "merged data with text : : ", merged_data_clean_text
                        # print "merged_data_with_changed_keys",merged_with_changed_keys_text


                if not ppt_found_flag or send_data_flag:  # need to remove false...kept just for testing and (merged_data_clean_text or final_data_clean_keys)
                    if merged_data_clean_text:
                        dataToSend_ppt = deepcopy(merged_data_clean_text)
                    if final_data_clean_keys:
                        for value in final_data_clean_keys:
                            if value['yearly'] and value['quarterly']:
                                dataToSend_ppt = deepcopy(value)
                                break
                            elif value['yearly'] or value['quarterly']:
                                dataToSend_ppt = deepcopy(value)
                    # if send_data_flag:
                        # update_flag = send_data_flag
                        data_found = dataToSend_ppt
                    if dataToSend_ppt:
                        # if 'insights' in dataToSend_ppt:
                        #     del dataToSend_ppt['insights']
                        data_for_ppt = {
                                        "data" : dataToSend_ppt,
                                        "company_data": data_dict.get("company_data",[]),
                                        "ppt_name" : data_dict["timestamp"],
                                        "tab_label" : "finance",
                                        "channel" : data_dict["channel"],
                                        "socket_id" : data_dict["socket_id"],
                                        "feedback_flag":feedback_flag,
                                        "update_flag": update_flag
                                        # "req_obj_kable" : data_dict["req_obj_kable"],
                                        # "req_obj_iv" : data_dict["req_obj_iv"],
                                        # "req_obj_discover" : data_dict["req_obj_discover"]
                                        }
                    else:
                        data_for_ppt = {
                                        "data" : {},
                                        "company_data": data_dict.get("company_data",[]),
                                        "ppt_name" : data_dict["timestamp"],
                                        "tab_label" : "finance",
                                        "channel" : data_dict["channel"],
                                        "socket_id" : data_dict["socket_id"],
                                        "feedback_flag":feedback_flag,
                                        "update_flag": update_flag
                                        # "req_obj_kable" : data_dict["req_obj_kable"],
                                        # "req_obj_iv" : data_dict["req_obj_iv"],
                                        # "req_obj_discover" : data_dict["req_obj_discover"]
                                        }
                    # print "dataToSend  ::  ", dataToSend_ppt
                    if (not "ppt_flag" in data_dict or send_data_flag) and final_crawler_call:
                        self.gm_client.submit_job(str(self.worker_names["tata_ppt"]), json.dumps(data_for_ppt), background= True)
                        print "socket emiited 1"

                if merged_with_changed_keys_text and send_data_flag:
                    print "if merged_with_changed_keys_text data"
                    #print "mergedData : : ", mergedData
                    dataToSend = {"company_data":{},"company_name":"","source_name":"","crawled_timestamp":"","replica":{}}
                    dataToSend["replica"] = self.generateReplica(merged_with_changed_keys_text, source, yearly_source_dict, quarterly_source_dict,original_company_name, company_id)
                    # print "\n\n\n"
                    #print merged_with_changed_keys_text
                    dataToSend["company_data"] = self.cleanKeys(merged_with_changed_keys_text)
                    dataToSend["company_name"] = original_company_name
                    dataToSend["company_id"] = company_id
                    dataToSend["source_name"] = ", ".join(merged_with_changed_keys_text["source_name"])
                    dataToSend["crawled_timestamp"] = merged_with_changed_keys_text["crawled_timestamp"]
                    #print "replica :: ", replica
                    if data_dict["channel"] in ["SFB","sfb_online"]:
                        # return json.dumps(dataToSend_ppt)
                        if "ppt_flag" in data_dict:
                            bot_data_dict["data"] = dataToSend_ppt
                            bot_data_dict["replica_data"] = dataToSend["replica"]
                            bot_data_dict["company_id"] = company_id
                            socketIO.emit('platform_tab_data_bot', bot_data_dict)
                            print "Socket Emitted 2"
                    else:
                        # print "replica :: mongo\n",json.dumps(dataToSend, indent=2)
                        if dataToSend.get('company_data',{}):
                            # print json.dumps(dataToSend['company_data'])
                            source_link_list = dataToSend['company_data'].get('source_link',[])
                            if source_link_list : dataToSend['company_data']['source_link'] = [SourceLink(link) for link in source_link_list]

                        socketIO.emit('tata_finance', {'finance': dataToSend , 'sId': data_dict["socket_id"] })
                        print "Socket Emitted 3"

                elif final_data_changed_keys and send_data_flag:
                    print "if crawled data"
                    for dt in final_data_changed_keys:
                        if dt['yearly'] and dt['quarterly']:
                            data = dt
                            break
                        elif dt['yearly'] or dt['quarterly']:
                            data = dt
                    if data:
                        print "if data"
                        dataToSend = {"company_data":{},"company_name":"","source_name":"","crawled_timestamp":"","replica":{}}
                        source = {}
                        source_name = ''
                        source_link = ''
                        # print data['source_name']
                        # print data['source_link']
                        if 'source_name' in data and data['source_name'] and len(data['source_name']) >= 1:
                            source_name = data['source_name'][0]
                        if 'source_link' in data and data['source_link'] and len(data['source_link']) >= 1:
                            source_link = data['source_link'][0]
                        if source_name:
                            source = { source_name : source_link }
                        yearly_source_dict = self.createSourceDict(data, 'yearly')
                        # print "yearly_source_dict  :: ", yearly_source_dict
                        quarterly_source_dict = yearly_source_dict
                        #print merged_with_changed_keys_text
                        dataToSend["replica"] = self.generateReplica(data, source, yearly_source_dict, quarterly_source_dict,original_company_name, company_id)
                        dataToSend["company_data"] = self.cleanKeys(data)
                        dataToSend["company_name"] = original_company_name
                        dataToSend["company_id"] = company_id
                        dataToSend["company_data"]["company_id"] = company_id
                        dataToSend["source_name"] = ", ".join(data["source_name"])
                        dataToSend["crawled_timestamp"] = data["crawled_timestamp"]
                        if data_dict["channel"] in ["SFB","sfb_online"]:
                            # return json.dumps(dataToSend_ppt)
                            if "ppt_flag" in data_dict:
                                bot_data_dict["data"] = dataToSend_ppt

                                bot_data_dict["replica_data"] = dataToSend["replica"]
                                bot_data_dict["company_id"] = company_id
                                socketIO.emit('platform_tab_data_bot', bot_data_dict)
                                print "Socket Emitted 4"
                        else:
                            # print "replica :: crawled\n",json.dumps(dataToSend, indent=2)

                            if dataToSend.get('company_data',{}):
                                # print json.dumps(dataToSend['company_data'])
                                source_link_list = dataToSend['company_data'].get('source_link',[])
                                if source_link_list : dataToSend['company_data']['source_link'] = [SourceLink(link) for link in source_link_list]

                            socketIO.emit('tata_finance', {'finance': dataToSend , 'sId': data_dict["socket_id"] })
                            print "Socket Emitted 5"
                elif not data_dict["recrawling"]:
                    print "if nothing"
                    if data_dict["channel"] in ["SFB","sfb_online"]:
                        # return json.dumps(dataToSend_ppt)
                        if "ppt_flag" in data_dict:
                            bot_data_dict["data"] = ""
                            bot_data_dict["replica_data"] = ""
                            bot_data_dict["company_id"] = company_id
                            socketIO.emit('platform_tab_data_bot', bot_data_dict)
                            print "Socket Emitted :: "
                    else:
                        # print "replica :: ",json.dumps(dataToSend, indent=2)
                        socketIO.emit('tata_finance', {'finance': {} , 'sId': data_dict["socket_id"] })
                        print "Socket Emitted 7"
                    print "no data found!!"
                if final_crawler_call:
                    self.update_excel_collection(data_found, data_dict.get("company_data",[]))

            except Exception as e:
                print "Exception in financial worker run : ", e
                print traceback.format_exc()
                self.telegramAlert(e)
                socketIO.emit('tata_finance', {'finance': {} , 'sId': data_dict["socket_id"] })
                print "Socket Emitted"

            # To save in redis
            replica_json = {}
            old_overview_json = {}
            if "replica" in dataToSend and dataToSend["replica"]:
                replica_json = dataToSend["replica"]
            if "company_data" in dataToSend and dataToSend["company_data"]:
                old_overview_json = dataToSend["company_data"]
            self.cache_obj.storeTabData("finance", company_id, old_overview_json, replica_json, crawled_timestamp_dict)
            return json.dumps({})

    def getDataFromFile(self,source_name, mongo_company_name):
        data = {}
        for filename in os.listdir("./financial/"):
            if len(source_name) == 1 and source_name[0] in filename:
                company_info = json.load( open( filename , 'r' ) )
                for info in company_info :
                    if "company_name" in info and info["company_name"] and info["company_name"] == mongo_company_name:
                        data = info
                        break
            elif len(source_name) == 2 and source_name[1] in filename:
                company_info = json.load( open( filename , 'r' ) )
                for info in company_info :
                    if "company_name" in info and info["company_name"] and info["company_name"] == mongo_company_name:
                        data = info
                        break
        return data


    def changeKeys(self, dictionary):
        print "in change Keys"
        new_dict = {}
        if dictionary:
            timestamp = str(time.time()).split(".")[0]
            for key, value in dictionary.items():
                key = key + "@#@upvote:0@#@downvote:0@#@net_result:0@#@id:" + timestamp + "_" + str(self.i)
                new_dict[key] = value
                self.i = self.i + 1
        return new_dict

    def createSourceDict(self, data_dict, attr):
        print "in createSourceDict"
        data = {}
        try:
            key_list = data_dict[attr].keys()
            key_list_clean = map(lambda x:x.split("@#@")[0], key_list)
            length_keys = len(key_list)
            if 'source_name' in data_dict and data_dict['source_name'] and len(data_dict['source_name']) >= 1:
                source_list = [data_dict["source_name"][0] for i in range(length_keys)]
                data = dict(zip(key_list_clean,source_list))
        except Exception as e:
            print "Exception in createSourceDict :: ", e
            print traceback.format_exc()
        return data

    def mergeData(self, dataToSend, mongo_company_name, company_id):
        print "in mergeData"
        final_dict = {}
        source = {}
        yearly_source_dict = {}
        quarterly_source_dict = {}
        try:
            for i in range(1,len(dataToSend)):
                if len(dataToSend) == 1:
                    val1 = dataToSend[0]
                    if 'source_name' in val1 and val1['source_name'] and len(val1['source_name']) >= 1:
                        source = {val1['source_name'][0]:val1['source_link'][0]}
                    yearly_source_dict = self.createSourceDict(val1,'yearly')
                    quarterly_source_dict = yearly_source_dict
                    final_dict = val1
                    final_dict['company_name'] = mongo_company_name
                    final_dict['company_id'] = company_id

                elif len(dataToSend) > 1:
                    val1 = dataToSend[0]
                    val2 = dataToSend[i]
                    if 'source_name' in val1 and val1['source_name'] and len(val1['source_name']) >= 1 and 'source_name' in val2 and val2['source_name'] and len(val2['source_name']) >= 1:
                        source = {val1['source_name'][0]:val1['source_link'][0],val2['source_name'][0]:val2['source_link'][0]}
                        val1_yearly_source_name = self.createSourceDict(val1,'yearly')
                        val2_yearly_source_name = self.createSourceDict(val2,'yearly')
                        final_dict['yearly'], yearly_source_dict = self.chooseGreater(val1['yearly'],val2['yearly'],val1_yearly_source_name,val2_yearly_source_name)
                        val1_quarterly_source_name = val1_yearly_source_name
                        val2_quarterly_source_name = val2_yearly_source_name
                        final_dict['quarterly'], quarterly_source_dict = self.chooseGreater(val1['quarterly'],val2['quarterly'],val1_quarterly_source_name,val2_quarterly_source_name)
                        final_dict["insights"] = self.chooseInsights(val1['insights'], val2['insights'])
                        final_dict['format'] = val1['format']
                        final_dict['currency'] = val1['currency']
                        final_dict['country_pie_dict'] = val1['country_pie_dict'] if ('country_pie_dict' in val1) and val1['country_pie_dict'] else []
                        final_dict['company_name'] = mongo_company_name
                        final_dict['company_id'] = company_id
                        final_dict['source_name'] = list(set(yearly_source_dict.values() + quarterly_source_dict.values()))
                        final_dict['source_link'] = [source[name] for name in list(set(yearly_source_dict.values() + quarterly_source_dict.values()))]
                        final_dict['crawled_timestamp'] = val1['crawled_timestamp']

            # if len(dataToSend) > 1:
            #
            #     val1 = dataToSend[0]
            #     val2 = dataToSend[1]
            #     if 'source_name' in val1 and val1['source_name'] and len(val1['source_name']) >= 1 and 'source_name' in val2 and val2['source_name'] and len(val2['source_name']) >= 1:
            #         source = {val1['source_name'][0]:val1['source_link'][0],val2['source_name'][0]:val2['source_link'][0]}
            #         val1_yearly_source_name = self.createSourceDict(val1,'yearly')
            #         val2_yearly_source_name = self.createSourceDict(val2,'yearly')
            #         final_dict['yearly'], yearly_source_dict = self.chooseGreater(val1['yearly'],val2['yearly'],val1_yearly_source_name,val2_yearly_source_name)
            #         val1_quarterly_source_name = val1_yearly_source_name
            #         val2_quarterly_source_name = val2_yearly_source_name
            #         final_dict['quarterly'], quarterly_source_dict = self.chooseGreater(val1['quarterly'],val2['quarterly'],val1_quarterly_source_name,val2_quarterly_source_name)
            #         final_dict["insights"] = self.chooseInsights(val1['insights'], val2['insights'])
            #         if len(dataToSend) == 3:
            #             val3 = dataToSend[-1]
            #             if 'source_name' in val1 and val1['source_name'] and len(val1['source_name']) >= 1:
            #                 source[val3['source_name'][0]] = val3['source_link'][0]
            #             val3_yearly_source_name = self.createSourceDict(val3,'yearly')
            #             final_dict['yearly'], yearly_source_dict = self.chooseGreater(final_dict['yearly'],val3['yearly'],yearly_source_dict, val3_yearly_source_name)
            #             val3_quarterly_source_name = val3_yearly_source_name
            #             final_dict['quarterly'], quarterly_source_dict = self.chooseGreater(final_dict['quarterly'],val3['quarterly'],quarterly_source_dict, val3_quarterly_source_name)
            #             final_dict["insights"] = self.chooseInsights(final_dict,val3)
            #         final_dict['format'] = val1['format']
            #         final_dict['currency'] = val1['currency']
            #         final_dict['country_pie_dict'] = val1['country_pie_dict'] if ('country_pie_dict' in val1) and val1['country_pie_dict'] else []
            #         final_dict['company_name'] = mongo_company_name
            #         final_dict['company_id'] = company_id
            #         final_dict['source_name'] = list(set(yearly_source_dict.values() + quarterly_source_dict.values()))
            #         final_dict['source_link'] = [source[name] for name in list(set(yearly_source_dict.values() + quarterly_source_dict.values()))]
            #         final_dict['crawled_timestamp'] = val1['crawled_timestamp']
            # elif len(dataToSend) == 1:
            #     val1 = dataToSend[0]
            #     if 'source_name' in val1 and val1['source_name'] and len(val1['source_name']) >= 1:
            #         source = {val1['source_name'][0]:val1['source_link'][0]}
            #     yearly_source_dict = self.createSourceDict(val1,'yearly')
            #     quarterly_source_dict = yearly_source_dict
            #     final_dict = val1
            #     final_dict['company_name'] = mongo_company_name
            #     final_dict['company_id'] = company_id
        except Exception as e:
            print "Exception in mergedata : : ", e
            print traceback.format_exc()
            self.telegramAlert(e)
        return final_dict, source, yearly_source_dict, quarterly_source_dict

    def chooseGreater(self, val1, val2, val1_source, val2_source):
        print "in chooseGreater"
        val = {}
        val_source_dict = {}
        try:
            val1_keys = val1.keys()
            val2_keys = val2.keys()
            for k1 in val1_keys:
                for k2 in val2_keys:
                    if k2.startswith(k1.split("@#@")[0]):
                        if int((k1.split("@#@")[3]).split(":")[-1]) >= int((k2.split("@#@")[3]).split(":")[-1]):
                            val[k1] = val1[k1]
                            val_source_dict[k1.split("@#@")[0]] = val1_source[k1.split("@#@")[0]]
                        else:
                            val[k2] = val2[k2]
                            val_source_dict[k2.split("@#@")[0]] = val2_source[k2.split("@#@")[0]]
        except Exception as e:
            print "Exception in chooseGreater  : : ", e
            print traceback.format_exc()
        return val, val_source_dict

    def chooseInsights(self, val1, val2):
        val = {}
        try:
            for k1 in val1:
                for k2 in val2:
                    if k1.startswith(k2.split("@#@")[0]):
                        if int((k1.split("@#@")[3]).split(":")[-1]) >= int((k2.split("@#@")[3]).split(":")[-1]):
                            val[k1] = val1[k1]
                        else:
                            val[k2] = val2[k2]
        except Exception as e:
            print "Exception in chooseInsights :  : ", e
            print traceback.format_exc()
        return val


    def cleanKeys(self, replica):
        yearly = {}
        quarterly = {}
        insights = {}
        if 'yearly' in replica and replica['yearly']:
            for key, value in replica['yearly'].items():
                yearly[key.split("@#@")[0]] = value
        if 'quarterly' in replica and replica['quarterly']:
            for key, value in replica['quarterly'].items():
                quarterly[key.split("@#@")[0]] = value
        if 'insights' in replica and replica['insights']:
            for key, value in replica['insights'].items():
                if key.startswith("insights"):
                    insights[key.split("@#@")[0]] = value
        replica['yearly'] = yearly
        replica['quarterly'] = quarterly
        replica['insights'] = insights
        return replica

    def generateReplica(self, data, source, yearly_source_dict, quarterly_source_dict,original_company_name, company_id):
        replica = {'company_data' : {}}
        yearly = {}
        quarterly = {}
        insights = {}
        if 'yearly' in data and data['yearly']:
            yearly = self.specificReplica(data['yearly'], source, yearly_source_dict)
        if 'quarterly' in data and data['quarterly']:
            quarterly = self.specificReplica(data['quarterly'], source, quarterly_source_dict)
        if 'insights' in data and data['insights']:
            for key, value in data['insights'].items():
                if key.startswith("insights"):
                    insights = self.insightReplica(data, key)
        replica['company_data']['insights'] = insights
        replica['company_data']['yearly'] = yearly
        replica['company_data']['quarterly'] = quarterly
        replica['company_data']['format'] = data['format']
        replica['company_data']['currency'] = data['currency']
        replica['company_data']['source_link'] = data['source_link']
        replica['company_data']['company_name'] = original_company_name
        replica['company_data']['company_id'] = company_id
        replica['company_data']['source_name'] = data['source_name']
        replica['company_data']['crawled_timestamp'] = data['crawled_timestamp']
        return replica

    def specificReplica(self, data, source, source_dict):
        new_dict = {}
        print "in specificReplica"
        # print "data\n",data,"source\n",source,"source_dict\n",source_dict
        for key, value in data.iteritems():
            for k in self.attribute_list:
                if key.startswith(k):
                    key_dict = {val.split(":")[0]:val.split(":")[-1] for val in key.split("@#@")[1:]}
                    # print "key_dict : : ",key_dict
                    if k in source_dict and source_dict[k] and source_dict[k] in source and source[source_dict[k]]:
                        key_dict['source_name'] = source_dict[k]
                        key_dict['source_link'] = source[source_dict[k]]
                    key_dict['tab_name'] = 'finance'
                    for key in ['upvote','downvote','net_result']:
                        key_dict[key] = int(key_dict[key])
                    new_dict[k] = key_dict
        return new_dict

    def insightReplica(self, data, key):
        new_dict = {"insights":{}}
        try:
            key_dict = {val.split(":")[0]:val.split(":")[-1] for val in key.split("@#@")[1:]}
            key_dict['source_name'] = ", ".join(data['source_name'])
            key_dict['source_link'] = ", ".join(data['source_link'])
            key_dict['tab_name'] = 'finance'
            for key in ['upvote','downvote','net_result']:
                key_dict[key] = int(key_dict[key])
            new_dict["insights"] = key_dict
        except Exception as e:
            print "exception in insightsreplica ", e
        return new_dict

    def update_excel_collection(self, data_found, company_data):
        try:
            site_link = company_data[0].get('site_link',{})
            sfdc = site_link.get('sfdc',{})
            customer_names = sfdc.get('customer_names','')
            revenue_dict = {}
            print "INSIDE EXCEL UPDATE====>>>>"
            if isinstance(data_found, list):
                data_found = data_found[0]
            if 'Total Revenue' in data_found.get('yearly', {}):
                revenue_dict = dict([(year,float(d[year])) for d in data_found['yearly']['Total Revenue'] for year in d if year.isdigit()])
                if data_found['format'] == "BILLION":
                    revenue_dict = {year:revenue*1000 for year,revenue in revenue_dict.items()}
                if data_found['format'] == "THOUSANDS":
                    revenue_dict = {year:revenue/1000 for year,revenue in revenue_dict.items()}
            print revenue_dict
            if customer_names and revenue_dict:
                val = self.heatmap_excel.update({"customer_names" : customer_names},{"$set":{"company_revenue":revenue_dict}}, upsert=False, multi=False)
                print val,">"*25
        except Exception as e:
            print "Error in update_excel_collection:\n", traceback.format_exc(),e

if __name__=='__main__':
    print "waiting for request:\n"
    try:
        # SocketConnection().connect()
        obj = PriorityCallandCheck()
        obj.gm_worker.work()
    except Exception as e:
        print e
        pass
        # SocketConnection().disconnect()

	##########
	# 	obj = PriorityCallandCheck()
# 	company_json = {
#             "ticker" : "TCS" ,
#             "company_name" : "Tata Consultancy Services Limited",
#             "url" : "https://my.insideview.com/iv/companyinfo.do?methodToCall=overview&id=813152&searchString=apple&searchIndex=0&pageIndex=0",
# 			"source": "yahoo"
#         }
# 	obj.getFinancialdata(company_json)
