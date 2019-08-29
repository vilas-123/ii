import json
import time
import gearman
import traceback
import pandas as pd
from copy import deepcopy
from collections import OrderedDict
from marketing_dependence.script.marketing_dependence_database import MARKETING_DEPENDENCY_DATABASE
from marketing_dependence.script.marketing_dependence_data_processing import MARKETING_DEPENDENCY_DATA_PROCESSING

from socketIO_client import SocketIO
socketIO = SocketIO('localhost', 9054, transports=['websocket'])

class MARKETING_DEPENDENCY_RECEIVER(MARKETING_DEPENDENCY_DATABASE,MARKETING_DEPENDENCY_DATA_PROCESSING):
    def __init__(self):
        super(MARKETING_DEPENDENCY_RECEIVER,self).__init__()
        self.gm_worker = gearman.GearmanWorker(["localhost:4730"])
        self.gm_worker.register_task("marketing_dependency_call", self.mainInterface)
        self.starting_data = "2017-04-01T00:00:00.000+0000"
        self.timestamp =  str(int(time.time()*1000))
        self.marketing_dependency_collection = "marketing_dependence_test"
        self.marketing_dependency_data_collection = "marketing_dependence_data"
        self.readFiles()
        self.request_type = {
            "get_marketing_dependence_data" : self.getMarketingDependenceData,
            "marketing_dependency_data_to_play" : self.getMarketingDependenceDataPlay
        }
        self.operation_mapping = {
            "set_top_accounts_data" : self.setTopAccountsData,
            "arrange_marketing_dependence_data" : self.arrangeMarketingDependenceData,
            "arrange_marketing_dependence_data_play" : self.arrangeMarketingDependenceDataPlay
        }
        
        print ("MARKETING_DEPENDENCY_RECEIVER LOADED")
    
    def fmtEmits(self,instant, response, job_type):
        data_to_send = {
            "socket_id" : instant["socket_id"]
        }
        if job_type == "get_marketing_dependence_data":
            data_to_send["request_type"] = "get_marketing_dependence_data"
            data_to_send["dependency_data"] = response
        if job_type == "marketing_dependency_data_to_play":
            data_to_send["request_type"] = "marketing_dependency_data_to_play"
            data_to_send["dependency_data"] = response
        self.uiEmits(instant,data_to_send,"marketing_dependency_call")


    def uiEmits(self,instant,data_to_send,socket_name):
        socketIO.emit(socket_name, data_to_send)
        # print json.dumps(data_to_send,indent =4)
        print "USER DATA EMITTED"
    
    def setTopAccountsData(self,p_id,instant,m_d__chucks,mp_data_list,additional_data):
        try:
            for record in m_d__chucks:
                if additional_data["operation"] == "marketing_dependence":
                    if instant.get("filters",{}).get("Region",[]) or instant.get("filters",{}).get("Product",[]):
                        record['marketing_dependence_calculation'] = self.calculateMarketingDependenceData(record,instant)
                    mp_data_list.append(self.getTopAccountData(record))
                elif additional_data["operation"] == "marketing_dependence_play":
                    temp_record = {
                        "play_qtr_range" : record["play_qtr_range"],
                        "play_qtr_series" : record["play_qtr_series"],
                        "index" : record["index"],
                        "axis_values" : record["axis_values"],
                        "coordinate_values" : record["coordinate_values"],
                        "marketing_dependence" : []
                    }
                    for each_record in record["marketing_dependence"]:
                        temp_record["marketing_dependence"].append(self.getTopAccountData({
                            "group_level_account_name" : each_record["group_level_account_name"],
                            "accounts" : each_record["accounts"],
                            "projection_sfdc_data" : each_record["projection_sfdc_data"],
                            "projection_products"  : each_record["projection_products"],
                            "marketing_touch_data" : each_record["marketing_touch_data"],
                            "marketing_dependence_calculation" : each_record["marketing_dependence_calculation"]
                        }))
                    mp_data_list.append(temp_record)
        except Exception:
            print traceback.format_exc()

    def arrangeMarketingDependenceData(self,p_id,instant,m_d__chucks,mp_data_list,additional_data):
        client = self.getMongoConnection()
        for account_data in m_d__chucks:
            account_data["all_regions"] = []
            account_data["sfdc_products_data"] = []
            account_data["projection_sfdc_data"] = []
            account_data["marketing_touch_data"] = []
            self.preoperation_on_sfdc_products(account_data,client,instant)
            self.get_sfdc_projection_mapping(account_data,client,instant)
            self.get_marketing_campaign_mapping(account_data,client)
            marketing_dependence = {
                "group_level_account_name" : account_data["group_level_account_name"],
                "accounts" : account_data["accounts"],
                "projection_sfdc_data" : account_data["projection_sfdc_data"],
                "projection_products"  : account_data["projection_products"],
                "marketing_touch_data" : account_data["marketing_touch_data"],
                "marketing_dependence_calculation" : self.calculateMarketingDependenceData(account_data,instant)
            }
            mp_data_list.append(marketing_dependence)
        self.disconnectMongoConnection(client)

    def arrangeMarketingDependenceDataPlay(self,p_id,instant,m_d__chucks,mp_data_list,additional_data):
        client = self.getMongoConnection()
        for account_data in m_d__chucks:
            if bool(not instant.get("filters",{}).get("Account Name",[]))  or bool(instant.get("filters",{}).get("Account Name",[]) and account_data["group_level_account_name"] in instant["filters"]["Account Name"]):
                account_data["all_regions"] = []
                account_data["sfdc_products_data"] = []
                account_data["projection_sfdc_data"] = []
                account_data["marketing_dependence_play"] = []
                for index , qtr_series in enumerate(additional_data["qtr_series_combination"]):
                    account_data_ = deepcopy(account_data)
                    account_data_["sf_deals_products"] = dict([(k,v) for k,v in account_data["sf_deals_products"].items() if k in qtr_series])
                    self.preoperation_on_sfdc_products(account_data_,client,instant)
                    self.get_sfdc_projection_mapping(account_data_,client,instant)
                    play_qtr_range = "--".join([qtr_series[0] , qtr_series[-1]])
                    account_data_["projection_sfdc_data"] = self.apply_filter_on_projection_sfdc_data(instant,account_data_["projection_sfdc_data"])
                    marketing_dependence_play = {
                        "play_qtr_range" : play_qtr_range,
                        "play_qtr_series" : qtr_series,
                        "index" : index +1,
                        "marketing_dependence" : {
                                "marketing_dependence_calculation" : self.calculateMarketingDependenceData(account_data_,instant),
                                "group_level_account_name" : account_data["group_level_account_name"],
                                "projection_sfdc_data" : account_data_["projection_sfdc_data"]
                        }
                    }
                    mp_data_list.append(marketing_dependence_play)
        self.disconnectMongoConnection(client)
    
    def getMarketingDependenceDataPlay(self,instant):
        md_data = {}
        client = self.getMongoConnection()
        user_mongo_data,data_valid = self.check_user_specific_marketing_data(instant,client,self.get_marketing_data_timestamp(client))
        qtr_series = [d[2] for d in self.getQTRDateRange(date_filter = self.getDataRange({"Date":user_mongo_data["quarter_filer"]}), add_current_date = False)]
        qtr_series_combination = self.get_qtr_series_combination(qtr_series)
        raw_data = self.getExtractedRawData(client, qtr_series)
        top_accounts_data = self.mongoQuery(instant,instant.get("filters",{}),{},md_data,client)[0]
        top_accounts_data["marketing_dependence_play"] = self.managePlayData(self.multiprocessing_interface(instant,raw_data,"arrange_marketing_dependence_data_play", additional_data= {"qtr_series_combination" : qtr_series_combination}))
        self.mergePlayData(top_accounts_data)
        md_data["top_accounts_play"] = self.multiprocessing_interface(instant,top_accounts_data["marketing_dependence_play"],"set_top_accounts_data",additional_data= {"operation" :"marketing_dependence_play"})
        self.additional_filters(instant,md_data,client,"marketing_dependence_play")
        md_data["top_accounts_play"] = sorted(md_data["top_accounts_play"],key = lambda x: x['index'])
        print json.dumps(md_data)
        self.fmtEmits(instant,md_data,"marketing_dependency_data_to_play")
        self.disconnectMongoConnection(client)
        
    def getMarketingDependenceData(self,instant):
        md_data = {}
        md_data["filters"] = OrderedDict()
        client = self.getMongoConnection()
        user_mongo_data,data_valid = self.check_user_specific_marketing_data(instant,client,self.get_marketing_data_timestamp(client))
        if instant.get("Date",[]) or not data_valid:
            instant["Date"] = self.getDataRange({"Date":user_mongo_data["quarter_filer"]}) if not instant.get("Date",[]) and user_mongo_data else self.getDataRange(instant)
            qtr_series = [d[2] for d in self.getQTRDateRange(date_filter = instant["Date"], add_current_date = False)]
            qtr_series_combination = self.get_qtr_series_combination(qtr_series)
            print "qtr_series_combination : ",qtr_series_combination
            raw_data = self.getExtractedRawData(client, qtr_series)
            marketing_dependence = self.multiprocessing_interface(instant,raw_data,"arrange_marketing_dependence_data")
            self.storeMarketingDependence(instant,{
                "date_filter" : instant["Date"],
                "date_range" : raw_data[0]["date_range"],
                "quarter_filer" : [qtr_series[0],qtr_series[-1]],
                "quarter_range" : raw_data[0]["quarter"],
                "marketing_dependence":marketing_dependence},client,operation = "Set_marketing_dependence")
        top_accounts_data = self.mongoQuery(instant,instant.get("filters",{}),{},md_data,client)[0]
        md_data["top_accounts"] = self.multiprocessing_interface(instant,top_accounts_data["marketing_dependence"],"set_top_accounts_data",additional_data= {"operation" :"marketing_dependence"})
        self.set_filter(instant,md_data,client)
        self.additional_filters(instant, md_data, client,"marketing_dependence")
        self.set_margin(instant,md_data,client)
        md_data["top_accounts"] = sorted(md_data["top_accounts"],key = lambda x: x['x']+x['y'],reverse=True)
        if instant.get("generate_sheet",False): self.generate_marketing_dependency_sheet(instant,md_data)
        # print json.dumps(md_data)
        self.fmtEmits(instant,md_data,"get_marketing_dependence_data")
        self.disconnectMongoConnection(client)
    
    def mainInterface(self,_,gd):
        print "CALL RECIVED"
        instant = json.loads(gd.data)
        print json.dumps(instant,indent =4)
        #print ("REQUEST TYPE :",instant['request_type'])
        self.request_type[instant['request_type']](instant)
        print "DONE WITH THE JOB"
        return ""

if __name__ == "__main__":
    MARKETING_DEPENDENCY_RECEIVER().gm_worker.work()
    MARKETING_DEPENDENCY_RECEIVER().getMarketingDependenceData({
        'username': 'SANJEEV NAIR',
        'socket_id': 'bV2BSw2Kbxds3PDfAAAC',
        'userId': 397,
        'request_type':'marketing_dependency_data_to_play',
        'filters': {"Region":["India"]},
        # 'filters': {"Account Name" : ["HUL"],"Region":["India"], "Product":["MOVE"]},
        # 'filters': {"Account Name" : ["HUL"],"Region":["India"], "Product":["MOVE"]},
        "Date" : ["QTR4-2017","QTR4-2017"],
        'email': 'Sanjeev.Nair2@contractor.tatacommunications.com'
    })