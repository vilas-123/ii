import json, os, time
from financial.financial_overview import FinancialDetails
import gearman
import traceback
from socketIO_client import SocketIO
from copy import deepcopy
from financial.fin import GeneratePattern
from financial.cleanDataOfKableInsideYahoo import cleanDataOfKableInsideYahoo
from common.mongo_get_store import MongoGetStore
from common.get_proxy import GetProxyClass
import threading

socketIO = SocketIO('localhost', 8054, transports=['websocket'])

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
        self.proxy_dict = GetProxyClass().getProxy()
        self.generate_pattern_obj = GeneratePattern()
        self.clean_data_obj = cleanDataOfKableInsideYahoo()
        self.mongo_obj = MongoGetStore()
        self.attribute_list = ["Net Income", "Income After Tax", "Total Revenue","Cost of Revenue",
                          "Income Before Tax", "Gross Profit","Operating Income"]
        self.path = './financial/all_company_info.json'
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["finance"]), self.run )
    
    def allCompanyJson(self):
        print "in allCompanyJson"
        all_company_json = []
        if os.path.exists(self.path):
            with open(self.path,'r') as file_obj:
                all_company_json = json.load(file_obj)
        # print "leaving allCompany "
        return all_company_json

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
                print "quarterly"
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
                        if v and v != "-":
                            filled_list.append(key)
                            break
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
                        if v and v != "-":
                            filled_list.append(key)
                            break
                else:
                    del data_to_send["quarterly"][key]
            if not filled_list:
                data_to_send["quarterly"] = {}
                flag_flush2 = True
        else:
            flag_flush2 = True
            
        if (flag_flush1 and flag_flush2):
            data_to_send = {}
        return data_to_send
    
    def parallelCrawling(self, company_dict, req_obj_iv_pkl, req_obj_kable_pkl):
        print "in parallelCrawling"
        company_json = {}
        company_json['ticker'] = ""
        company_json['company_name'] = ""
        company_json['pid'] = ""
        if "ticker" in company_dict[0] and company_dict[0]["ticker"]:
            company_json['ticker'] = company_dict[0]["ticker"].split(",")
        if "company_name" in company_dict[0] and company_dict[0]["company_name"]:
            company_json["company_name"] = company_dict[0]["company_name"]
        if "pid" in company_dict[0] and company_dict[0]["pid"]:
            company_json["pid"] = company_dict[0]["pid"]
        if "iv" in company_dict[0]["site_link"] and company_dict[0]["site_link"]["iv"]:
            company_json['inside_view_url'] = company_dict[0]["site_link"]["iv"]
        else:
            company_json['inside_view_url'] = ""
        if "kable" in company_dict[0]["site_link"] and company_dict[0]["site_link"]["kable"]:
            company_json['kable_url'] = company_dict[0]["site_link"]["kable"]
        else:
            company_json['kable_url'] = ""
            
        self.finance_details_obj = FinancialDetails(req_obj_iv_pkl , req_obj_kable_pkl, self.proxy_dict)
        # self.method_invoker = {'insideView':self.finance_details_obj.getInsideViewFinancialDetails,
        #                    'kable':self.finance_details_obj.getKableFinancialDetails,
        #                    'yahoo': self.finance_details_obj.getYahooFinancials}
        
        t1 = threading.Thread(target=self.finance_details_obj.getKableFinancialDetails, args=(company_json,))
        # t2 = threading.Thread(target=self.finance_details_obj.getInsideViewFinancialDetails, args=(company_json,))
        t3 = threading.Thread(target=self.finance_details_obj.getYahooFinancials, args=(company_json,))
        t1.daemon = True
        # t2.daemon = True
        t3.daemon = True
        t1.start()
        # t2.start()
        t3.start()
        t1.join()
        print "thread 1 joined"
        # t2.join()
        t3.join()
        print "thread 2 joined"
    
    def run(self, gearman_job, gearman_data):
        print "in run"
        crawled_data = []
        mongo_data = []
        data_dict =  json.loads(gearman_data.data)
        req_obj_iv_pkl = data_dict["req_obj_iv"]
        req_obj_kable_pkl = data_dict["req_obj_kable"]
        company_dict = data_dict["company_data"]
        ppt_found_flag = data_dict.get("ppt_found", False)
        mongo_company_name = ""
        try:
            if len(company_dict) >= 0:
                    if "stripped_name" in company_dict[0]: mongo_company_name = company_dict[0]["stripped_name"]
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
            mongo_data = self.mongo_obj.getMultipleCompanyData({ "collection_name" : self.config["finance_collection"], "company_name" : mongo_company_name})
            #if company data not present in mongo, we have to crawl
            if not mongo_data:
                self.parallelCrawling(company_dict, req_obj_iv_pkl, req_obj_kable_pkl)
                source_data = self.finance_details_obj.thread_dict_finance
                print "self.finance_details_obj.original_keys", self.finance_details_obj.original_keys
                original_source_data = [self.finance_details_obj.original_keys[key] for key in source_data]
                print "original_source_data", original_source_data
                print "source_data : : \n", source_data
                for key, value in source_data.items():
                    if value:
                        if 'yearly' not in value:
                            value['yearly'] = {}
                        if 'quarterly' not in value:
                            value['quarterly'] = {}    
                        self.mongo_obj.storeCompanyData1({ "collection_name" : self.config["finance_collection"], "company_name" : mongo_company_name, "company_data" : value})
                        value = self.checkEmptyData(value)
                        print value
                        print "\n\n.==.=.=.=.=."
                        crawled_data.append(value)
                        
                #At this point we have data either from mongo or from crawling     
            if crawled_data:
                print "if crawled data"
                final_data = []
                final_data_with_text = []
                for value in original_source_data:
                    if value:
                        value = self.generate_pattern_obj.startProcess(value)
                        final_data.append(value)  # with text field added
                    for value in final_data:
                        value['yearly'] = self.changeKeys(value['yearly'])
                        value['quarterly'] = self.changeKeys(value['quarterly'])
                        final_data_with_text.append(value)
                print "final_data_with_text : ", final_data_with_text
                        
            #we added text in the last section        
            mergedData = {}
            if mongo_data:
                print "if mongo data"
                checked_data = []
                for value in mongo_data:
                    value = self.checkEmptyData(value)
                    if value:
                        checked_data.append(value)
                print "checked_data : : ", checked_data
                mergedData, source, yearly_source_dict, quarterly_source_dict = self.mergeData(checked_data)
                
            if not ppt_found_flag and (mergedData or final_data) and False:  # need to remove false...kept just for testing
                if mergedData:
                    dataToSend = mergedData
                if final_data:
                    for value in final_data:
                        if value['yearly'] and value['quarterly']:
                            dataToSend = value
                            break
                        elif value['yearly'] or value['quarterly']:
                            dataToSend = value
                if dataToSend:
                    data_for_ppt = {
                                    "data" : dataToSend,
                                    "ppt_name" : data_dict["timestamp"],
                                    "tab_label" : "finance",
                                    "channel" : data_dict["channel"],
                                    "socket_id" : data_dict["socket_id"],
                                    "req_obj_kable" : data_dict["req_obj_kable"],
                                    "req_obj_iv" : data_dict["req_obj_iv"],
                                    "req_obj_discover" : data_dict["req_obj_discover"]
                                    }
                    self.gm_client.submit_job(str(self.worker_names["tata_ppt"]), json.dumps(data_for_ppt), background= True)
            
            if mergedData:
                print "if merged data"
                print "mergedData : : ", mergedData
                merged_data_with_changed_keys = deepcopy(mergedData)
                mergedData = self.cleanKeys(mergedData)
                print "mergedData clean_keys: : ", mergedData
                mergedData = self.generate_pattern_obj.startProcess(mergedData)
                print "merged data with text : : ", mergedData
                merged_with_changed_keys_text = {}
                for key, value in mergedData.items():
                    if key in ['yearly', 'quarterly']:
                        merged_with_changed_keys_text[key] = self.changeKeys(value)
                    else:
                        merged_with_changed_keys_text[key] = value
                print "merged_with_changed_keys_text : : ", merged_with_changed_keys_text
                merged_with_changed_keys_text["replica"] = {}
                merged_with_changed_keys_text["replica"] = self.generateReplica(merged_with_changed_keys_text, source, yearly_source_dict, quarterly_source_dict)
                print "\n\n\n"
                print merged_with_changed_keys_text
                replica = self.cleanKeys(merged_with_changed_keys_text)
                print "replica :: ", replica
                if data_dict["channel"] in ["SFB"]:
                        return json.dumps(replica)
                else:
                    socketIO.emit('tata_finance', {'finance': replica , 'sId': data_dict["socket_id"] })
                    print "Socket Emitted"
            elif final_data_with_text:
                print "if crawled data"
                for dt in final_data_with_text:
                    if dt['yearly'] and dt['quarterly']:
                        data = dt
                        break
                    elif dt['yearly'] or dt['quarterly']:
                        data = dt
                if data:
                    print "if data"
                    data["replica"] = {}
                    source = {data['source_name']:data['source_link']}
                    yearly_source_dict = self.createSourceDict(data, 'yearly')
                    print "yearly_source_dict : : ", yearly_source_dict
                    quarterly_source_dict = yearly_source_dict
                    data["replica"] = self.generateReplica(data, source, yearly_source_dict, quarterly_source_dict)
                    replica = self.cleanKeys(data)
                    if data_dict["channel"] in ["SFB"]:
                            return json.dumps(replica)
                    else:
                        socketIO.emit('tata_finance', {'finance': replica , 'sId': data_dict["socket_id"] })
                        print "Socket Emitted"
            else:
                print "if nothing"
                replica = mergedData
                return json.dumps(replica)
                print "no data found!!"
        except Exception as e:
            print "Exception in financial worker run : ", e
            print traceback.format_exc()
        return json.dumps(replica)

    def changeKeys(self, dictionary):
        print "in change Keys"
        new_dict = {}
        timestamp = str(time.time()).split(".")[0]
        for key, value in dictionary.items():
            key = key + "@#@upvote:0@#@downvote:0@#@net_result:0@#@id:" + timestamp + "_" + str(self.i)
            new_dict[key] = value
            self.i = self.i + 1
        return new_dict
    
    def createSourceDict(self, data_dict, attr):
        print "in createSourceDict"
        return dict(zip(map(lambda x:x.split("@#@")[0], data_dict[attr].keys()),[data_dict["source_name"] for i in range(len(data_dict[attr].keys()))]))
    
    def mergeData(self, dataToSend):
        print "in mergeData"
        final_dict = {}
        if len(dataToSend) > 1:
            val1 = dataToSend[0]
            val2 = dataToSend[1]
            source = {val1['source_name']:val1['source_link'],val2['source_name']:val2['source_link']}
            val1_yearly_source_name = self.createSourceDict(val1,'yearly')
            val2_yearly_source_name = self.createSourceDict(val2,'yearly')
            final_dict['yearly'], yearly_source_dict = self.chooseGreater(val1['yearly'],val2['yearly'],val1_yearly_source_name,val2_yearly_source_name)
            val1_quarterly_source_name = val1_yearly_source_name
            val2_quarterly_source_name = val2_yearly_source_name
            final_dict['quarterly'], quarterly_source_dict = self.chooseGreater(val1['quarterly'],val2['quarterly'],val1_quarterly_source_name,val2_quarterly_source_name)
            if len(dataToSend) == 3:
                source[val3['source_name']] = val3['source_link']
                val3 = dataToSend[-1]
                val3_yearly_source_name = self.createSourceDict(val3,'yearly')
                final_dict['yearly'], yearly_source_dict = self.chooseGreater(final_dict['yearly'],val3['yearly'],yearly_source_dict, val3_yearly_source_name)
                val3_quarterly_source_name = val3_yearly_source_name
                final_dict['quarterly'], quarterly_source_dict = self.chooseGreater(final_dict['quarterly'],val3['quarterly'],quarterly_source_dict, val3_quarterly_source_name)
            final_dict['format'] = val1['format']
            final_dict['currency'] = val1['currency']
            final_dict['company_name'] = val1['company_name']
            final_dict['source_name'] = ", ".join(list(set(yearly_source_dict.values() + quarterly_source_dict.values())))
            final_dict['source_link'] = ", ".join([source[name] for name in list(set(yearly_source_dict.values() + quarterly_source_dict.values()))])
            final_dict['crawled_timestamp'] = val1['crawled_timestamp']
        else:
            val1 = dataToSend[0]
            source = {val1['source_name']:val1['source_link']}
            yearly_source_dict = self.createSourceDict(val1,'yearly')
            quarterly_source_dict = yearly_source_dict
            final_dict = val1
        return final_dict, source, yearly_source_dict, quarterly_source_dict
            
    def chooseGreater(self, val1, val2, val1_source, val2_source):
        print "in chooseGreater"
        val = {}
        val_source_dict = {}
        try:
            val1_keys = val1.keys()
            val2_keys = val2.keys()
            for k1 in val1_keys:
                print "k1 : : ", k1
                for k2 in val2_keys:
                    print "k2 : : ", k2
                    if k2.startswith(k1.split("@#@")[0]):
                        if float((k1.split("@#@")[3]).split(":")[-1]) >= float((k2.split("@#@")[3]).split(":")[-1]):
                            val[k1] = val1[k1]
                            val_source_dict[k1.split("@#@")[0]] = val1_source[k1.split("@#@")[0]]
                        else:
                            val[k2] = val2[k2]
                            val_source_dict[k2.split("@#@")[0]] = val2_source[k2.split("@#@")[0]]
        except Exception as e:
            print "Exception in chooseGreater  : : ", e
            print traceback.format_exc()
        return val, val_source_dict
    
    def cleanKeys(self, replica):
        yearly = {}
        quarterly = {}
        for key, value in replica['yearly'].items():
            yearly[key.split("@#@")[0]] = value
        for key, value in replica['quarterly'].items():
            quarterly[key.split("@#@")[0]] = value
        replica['yearly'] = yearly
        replica['quarterly'] = quarterly
        return replica
    
    def generateReplica(self, data, source, yearly_source_dict, quarterly_source_dict):
        replica = {'company_data' : {}}
        yearly = {}
        quarterly = {}
        for key, value in data['yearly'].iteritems():
            for k in self.attribute_list:
                if key.startswith(k):
                    key_dict = {val.split(":")[0]:val.split(":")[-1] for val in key.split("@#@")[1:]}
                    key_dict['source_name'] = yearly_source_dict[k]
                    key_dict['source_link'] = source[yearly_source_dict[k]]
                    key_dict['tab_name'] = 'finance'
                    yearly[k] = key_dict
        for key, value in data['quarterly'].iteritems():
            for k in self.attribute_list:
                if key.startswith(k):
                    key_dict = {val.split(":")[0]:val.split(":")[-1] for val in key.split("@#@")[1:]}
                    key_dict['source_name'] = quarterly_source_dict[k]
                    key_dict['source_link'] = source[quarterly_source_dict[k]]
                    key_dict['tab_name'] = 'finance'
                    quarterly[k] = key_dict
        replica['company_data']['yearly'] = yearly
        replica['company_data']['quarterly'] = quarterly
        replica['company_data']['format'] = data['format']
        replica['company_data']['currency'] = data['currency']
        replica['company_data']['source_link'] = data['source_link']
        replica['company_data']['company_name'] = data['company_name']
        replica['company_data']['source_name'] = data['source_name']
        replica['company_data']['crawled_timestamp'] = data['crawled_timestamp']
        return replica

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
		