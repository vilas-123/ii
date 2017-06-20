import json, os
from financial.financial_overview import FinancialDetails
import gearman
import traceback
from socketIO_client import SocketIO
from copy import deepcopy
from financial.fin import GeneratePattern
from financial.cleanDataOfKableInsideYahoo import cleanDataOfKableInsideYahoo
from common.mongo_get_store import MongoGetStore
from common.get_proxy import GetProxyClass

socketIO = SocketIO('localhost', 8054, transports=['websocket'])

class SocketConnection(object):
    def connect(self):
        socketIO.emit('authenticate', {'token': 'bot'})

    def disconnect(self):
        socketIO.disconnect()
        

class PriorityCallandCheck(object):
    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        # company_json = {}
        self.proxy_dict = GetProxyClass().getProxy()
        self.generate_pattern_obj = GeneratePattern()
        self.clean_data_obj = cleanDataOfKableInsideYahoo()
        self.mongo_obj = MongoGetStore()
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

    def getFinancialdata(self, company_json):
        print "in getFinancialdata"
        # print ">>>>>> ", company_json
        flag = False
        priority = ['insideView','kable','yahoo']
        company_financial_info = {}
        all_company_json = self.allCompanyJson()
        if all_company_json:
            for company_info in all_company_json:
                if company_info['company_name'] == company_json['company_name']:
                    company_financial_info = company_info
                    flag = True
                    break   
            if not flag:
                source = 'insideView'
                if not company_json["inside_view_url"]:
                    source = 'kable'
                company_financial_info = self.method_invoker[source](company_json)
                company_financial_info = self.priorityCaller(company_financial_info, source, all_company_json, deepcopy(priority), company_json)
        else:
            source = 'insideView'
            if not company_json["inside_view_url"]:
                source = 'kable' 
            company_financial_info = self.method_invoker[source](company_json)
            company_financial_info = self.priorityCaller(company_financial_info, source, all_company_json, deepcopy(priority), company_json)
        return company_financial_info

    def priorityCaller(self, company_financial_info, source, all_company_json, priority, company_json):
        print "in priorityCaller"
        flag, empty_list_yearly, empty_list_quarterly , filled_list_yearly, filled_list_quarterly = self.checkKeysEmpty(company_financial_info)
        if (not company_financial_info) or flag :
            priority.remove(source)
            for value in priority:
                if (value == "insideView" and not company_json["inside_view_url"]) or (value == "kable" and not company_json["kable_url"]):
                    continue
                company_financial_info1 = self.method_invoker[value](company_json)
                flag1, empty_list_yearly1, empty_list_quarterly1 , filled_list_yearly1, filled_list_quarterly1 = self.checkKeysEmpty(company_financial_info1)
                if company_financial_info1 and not flag1 and (empty_list_yearly1 or empty_list_quarterly1):
                    company_financial_info = company_financial_info1
                    break
                else:
                    empty_list_yearly,empty_list_quarterly,company_financial_info = self.fillEmptyValues(empty_list_yearly, empty_list_quarterly, filled_list_yearly1, filled_list_quarterly1, company_financial_info, company_financial_info1)
        if company_financial_info:
            print  "appending >>>"
            all_company_json.append(company_financial_info)
            with open(self.path,'w') as file_obj:
                json.dump(all_company_json, file_obj, indent = 4)
        return company_financial_info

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
    
    def run(self, gearman_job, gearman_data):
        print "in run"
        data_to_send = {}
        data_dict =  json.loads(gearman_data.data)
        req_obj_iv_pkl = data_dict["req_obj_iv"]
        req_obj_kable_pkl = data_dict["req_obj_kable"]
        company_dict = data_dict["company_data"]
        ppt_found_flag = data_dict.get("ppt_found", False)

        mongo_company_name = ""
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
    
        data_to_send = self.mongo_obj.getCompanyData({ "collection_name" : self.config["finance_collection"], "company_name" : mongo_company_name})
        if not data_to_send:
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
            self.method_invoker = {'insideView':self.finance_details_obj.getInsideViewFinancialDetails,
                               'kable':self.finance_details_obj.getKableFinancialDetails,
                               'yahoo': self.finance_details_obj.getYahooFinancials}
            
            data_to_send = self.getFinancialdata(company_json)
            if data_to_send:
                self.mongo_obj.storeCompanyData({ "collection_name" : self.config["finance_collection"], "company_name" : mongo_company_name, "company_data" : data_to_send})
            
        filled_list = []
        flag_flush1 = False
        flag_flush2 = False
        
        if "yearly" in data_to_send and data_to_send["yearly"] :
            for key,value in data_to_send["yearly"].items():
                if value:
                   filled_list.append(key)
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
                   filled_list.append(key)
                else:
                    del data_to_send["quarterly"][key]
            if not filled_list:
                data_to_send["quarterly"] = {}
                flag_flush2 = True
        else:
            flag_flush2 = True
            
        if (flag_flush1 and flag_flush2):
            data_to_send = {}
                
        if data_to_send:
            data_to_send = self.generate_pattern_obj.startProcess(data_to_send)
        if not ppt_found_flag:
            data_for_ppt = {
                            "data" : data_to_send,
                            "ppt_name" : data_dict["timestamp"],
                            "tab_label" : "finance",
                            "channel" : data_dict["channel"],
                            "socket_id" : data_dict["socket_id"],
                            "req_obj_kable" : data_dict["req_obj_kable"],
                            "req_obj_iv" : data_dict["req_obj_iv"],
                            "req_obj_discover" : data_dict["req_obj_discover"]
                            }
            self.gm_client.submit_job(str(self.worker_names["tata_ppt"]), json.dumps(data_for_ppt), background= True)
        
        if data_to_send:
            # data_to_send = self.generate_pattern_obj.startProcess(data_to_send)
            if data_dict["channel"] in ["SFB"]:
                    return json.dumps(data_to_send)
            else:
                socketIO.emit('tata_finance', {'finance': data_to_send , 'sId': data_dict["socket_id"] })
                print "Socket Emitted"
        else:
            return json.dumps(data_to_send)
            print "no data found!!"
        return json.dumps(data_to_send)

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
		