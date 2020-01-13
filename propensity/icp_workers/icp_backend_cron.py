import json
import traceback
import time
import datetime
import numpy as np
from gearman import GearmanClient,GearmanWorker,GearmanAdminClient
from tqdm import tqdm
import multiprocessing
from pymongo import MongoClient
from propensity.icp_workers.icp_sender import ICP_Predict
from opportunity.blended_intent import IntentData
from gearman.errors import ConnectionError, ExceededConnectionAttempts, ServerUnavailable,InvalidClientState,InvalidAdminClientState

MARKETING_VIEW_PAGE = True

class ICP_BACKEND():
    def __init__(self):
        self.gm_client = GearmanClient(["localhost:4730"])
        self.gearman_admin_client = GearmanAdminClient(["localhost:4730"])
        self.collection_name = "icp_fitment_data_assemble"
        self.client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db&maxPoolSize=500")
        self.sfdc_db = self.client["tata_sfdc_data"]
        self.icp_fitment_no_sfdc_id_account  =self.sfdc_db["icp_fitment_no_sfdc_id_account"]
        self.ref_collection = self.sfdc_db[self.collection_name]
        self.icp_fitment_backend_inprogress = self.sfdc_db["icp_fitment_backend_inprogress"]
        self.blended_intent = IntentData()
        self.icp_sender_obj = ICP_Predict()
        print ("LOADED ICP_BACKEND")

    def getICPData(self,parameter_dict,maroonScore_collection,sfleads_collection,source_collection,SFAccounts_collection,SFDeals_collection,icp_asmi_collection):
        try:
            response = {
                "sfdeals_data" : [],
                "account_id" : "",
                "maroon_data": {},
                "leads":[]
            }
            maroon_data = []
            sfleals_data = []

            if parameter_dict.get("icp_sender_call",False):
                #...................icp sender call
                resp_SFAccounts = SFAccounts_collection.find_one(
                {"Account_ID__c":parameter_dict["account_id"]},
                {"Id":1,"_id":0,"Name":1}
                )
                if resp_SFAccounts and resp_SFAccounts["Id"]:
                    response["account_id"] = parameter_dict["account_id"]
                    parameter_dict["sfdc_id"] = resp_SFAccounts["Id"]
                    response["sfdc_id"] = resp_SFAccounts["Id"]
                    parameter_dict["sfdc_name"] = resp_SFAccounts["Name"]
                    response["sfdeals_data"] = list(SFDeals_collection.distinct(
                        "Products_Services__r.records.Product_Type__c",
                        {"AccountId" : resp_SFAccounts["Id"]}
                    ))
            else:
                #...................receiver call
                response["icp_data"] =  {}             #--------VERY IMPORTANT
                resp_SFAccounts = SFAccounts_collection.find_one(
                    {"Id":parameter_dict["sfdc_id"]},
                    {"Account_ID__c":1,"_id":0}
                )
                if resp_SFAccounts and resp_SFAccounts["Account_ID__c"]:
                    response["account_id"] = resp_SFAccounts["Account_ID__c"]
                    #"---------------icp_data & sfdeals_products"
                    response["icp_data"] = source_collection.find_one({
                        "account_id" : resp_SFAccounts["Account_ID__c"]
                    },{"_id":0})
                    response["sfdeals_data"] = list(SFDeals_collection.distinct(
                        "Products_Services__r.records.Product_Type__c",
                        {"AccountId" : parameter_dict["sfdc_id"]}
                    ))

            if parameter_dict.get("sfdc_id"):
                maroon_data = list(maroonScore_collection.aggregate([
                    {"$match":{"SFDC Id":parameter_dict["sfdc_id"]}},
                    {"$project":{
                        "_id":0,
                        "product_list":
                            {"$map":
                                {"input": "$products",
                                "as": "products_info",
                                "in": {
                                    "product_name": {"$ifNull":["$$products_info.ProductName",""]},
                                    "activity": {"$arrayElemAt":["$$products_info.activity",0]}
                                    }
                    }}}}]))

                sfleals_data = sfleads_collection.find({
                    "$or":[{"Company": parameter_dict["sfdc_name"]},{"Account__c": parameter_dict["sfdc_id"]}],
                    "Solution_Interested_In__c":{"$ne": None},
                    "Id":{"$ne": None},
                    "LastModifiedDate":{"$ne": None}},
                    {"_id":0})
            elif parameter_dict.get("sfdc_name"):
                sfleals_data = sfleads_collection.find({
                    "Company": parameter_dict["sfdc_name"],
                    "Solution_Interested_In__c":{"$ne": None},
                    "Id":{"$ne": None},
                    "LastModifiedDate":{"$ne": None}},
                    {"_id":0})
            current_date = datetime.datetime.utcnow()
            sfleals_data = list(filter(lambda x: (current_date - datetime.datetime.strptime(x["LastModifiedDate"][:-5],"%Y-%m-%dT%H:%M:%S.%f").replace(tzinfo=None)).days <=365, sfleals_data))
            if sfleals_data:
                response["leads"] = sfleals_data
            if maroon_data and maroon_data[0].get("product_list",[]):
                response["maroon_data"] = list(filter(lambda x:x.get("activity",[]),maroon_data[0]["product_list"]))

            if parameter_dict.get("icp_asmi_data",False):
                result = {}
                account_id = parameter_dict["account_id"]
                result = icp_asmi_collection.find_one({"account_id":account_id},{"_id":0,"asmi_data":1})
                if result:
                    for tab_name, tab_value in result["asmi_data"].items():
                        response[tab_name] = tab_value

        except Exception:
            print (traceback.format_exc())

        return response

    def getAsmiSfdcData(self,instant,maroonScore_collection,sfleads_collection,source_collection,SFAccounts_collection,SFDeals_collection, icp_asmi_collection):
        try:
            mongo_data_sfdc = self.getICPData({
                "operation":"getICPData",
                "account_name": instant["icp_prediction"]['icp_data']["account_name"],
                "account_id" : instant["icp_prediction"]['icp_data']["account_id"],
                "collection_name" : self.collection_name,
                "icp_sender_call" : True,
                "icp_backend_job" : True,
                "icp_asmi_data"   : True
                },maroonScore_collection,sfleads_collection,source_collection,SFAccounts_collection,SFDeals_collection,icp_asmi_collection)
            if mongo_data_sfdc: instant["icp_prediction"].update(mongo_data_sfdc)
        except Exception:
            print (traceback.format_exc())

    def storeInMongo(self,instant,ref_collection):
        try:
            instant["inserted_from"] = "icp_backend"
            ref_collection.update({'account_id': instant["icp_prediction"]["icp_data"]["account_id"]},instant,True)
        except Exception:
            print (traceback.format_exc())

    def preProcessing(self,mongo_data):
        fmt_data = []
        for m_d in mongo_data:
            instant = {
                "sfdc_name" :  m_d["account_name"],
                "account_id" : m_d["account_id"],
                # "sfdc_id" : m_d["account_id"],
                "icp_prediction" : {
                    "icp_data" : m_d,
                    'blended_intent' : {},
                    'vendor_data': {}
                },
                "ASMI_FLOW_CALL": False,
                "MARKETING_VIEW_PAGE" : MARKETING_VIEW_PAGE,
                "icp_backend_job" : True,
                "coverage_task" : False
            }
            fmt_data.append(instant)
        return fmt_data

    def removeCollection(self):
        try:
            data_to_mongo = {
                "operation" : "specificActivities",
                "task" : "drop_collection",
                "collection_name" : self.collection_name,
                "database_name" : "tata_sfdc_data"
            }
            stored_data = json.loads(self.gm_client.submit_job('mongo_writer', json.dumps(data_to_mongo),background = False).result)
            if not stored_data:
                print ("FAILED TO SAVE IN MONGO")
        except Exception:
            print (traceback.format_exc())

    def renameCollection(self):
        try:
            data_to_mongo = {
                "operation" : "specificActivities",
                "task" : "rename_collection",
                "collection_name" : self.collection_name,
                "new_collection_name" : self.collection_name + str(datetime.datetime.strftime(datetime.datetime.today(),"_%d:%m:%y_%H:%M")),
                "database_name" : "tata_sfdc_data"
            }
            stored_data = json.loads(self.gm_client.submit_job('mongo_writer', json.dumps(data_to_mongo),background = False).result)
            if not stored_data:
                print ("FAILED TO SAVE IN MONGO")
        except Exception:
            print (traceback.format_exc())

    def count_match(self,actual_count):
        return bool(self.ref_collection.count() == actual_count)

    def gen_chucks(self,data,size):
        return list(map(lambda i: i.tolist(),np.array_split(data,size)))

    def dynamicSleep(self,blended_intent_call=True):
        try:
            pending_jobs = self.get_pending_jobs(blended_intent_call)
            while pending_jobs:
                sleep_time = int(pending_jobs*1)
                for i in tqdm(range(sleep_time),ncols=80,desc="\tSleeping"):time.sleep(1)
                pending_jobs = self.get_pending_jobs(blended_intent_call)
        except Exception:
            print ("dynamicSleep :",traceback.format_exc())

    def get_pending_jobs(self,blended_intent):
        count = 0
        while_condition = True
        while_loop = 0
        if blended_intent:
            consider_jobs = ["get_blended_intent"]
            job_threshold = 6
        else:
            consider_jobs = ["icp_prediction_sender"]
            job_threshold = 2
        while while_condition:
            try:
                status_response = filter(lambda x: x['task'] in consider_jobs and x['queued'], list(self.gearman_admin_client.get_status()))
                count = sum(map(lambda x:x['queued'],status_response)) if status_response else 0
                while_condition = False
            except Exception:
                while_loop += 1
                print (" :::::::::: GEARMAN_ADMIN_CLIENT GET_STATUS:::::::::: ")
            if while_loop > 5 and while_condition:
                while_condition,count = False,0
                print (" :::::::::: IGNORED ::::::  GEARMAN_ADMIN_CLIENT GET_STATUS:::::::::: ")
        if count <= job_threshold: count = 0
        # else:
        #     print status_response
        return count

    def assembleData(self,proc_num,_instant):
        _instant = self.preProcessing(_instant)
        client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db&maxPoolSize=500")
        sfdc_db = client["tata_sfdc_data"]
        maroonScore_collection = sfdc_db["maroonScore"]
        sfleads_collection =  sfdc_db["SFLeads"]
        source_collection = sfdc_db["icp_5000_accounts"]
        SFAccounts_collection = sfdc_db["SFAccounts"]
        SFDeals_collection = sfdc_db["SFDeals"]
        ref_collection =  sfdc_db[self.collection_name]
        icp_asmi_collection = sfdc_db["icp_asmi_data"]
        for index,instant in enumerate(_instant):
            self.getAsmiSfdcData(instant,maroonScore_collection,sfleads_collection,source_collection,SFAccounts_collection,SFDeals_collection, icp_asmi_collection)
            instant["sfdc_id"] = instant["icp_prediction"].get("sfdc_id","")
            if instant["MARKETING_VIEW_PAGE"] and instant["icp_prediction"].get("sfdc_id"):
                self.gearman_job_handler(instant)
            else:
                self.storeInMongo(instant,ref_collection)
            if int(index)%30 and index != 0: time.sleep(5)

    def icpFitment(self, proc_num, assemble_data):
        for index,instant in enumerate(assemble_data):
            if instant["icp_prediction"].get("sfdc_id"):
                instant["sfdc_id"] = instant["icp_prediction"]["sfdc_id"]    #MOST IMPORTANT
                # self.gearman_job_handler(instant,False)
                self.icp_sender_obj.interface(instant)
            else:
                self.storeInMongo(instant,self.icp_fitment_no_sfdc_id_account)
            if int(index)%30 and index != 0: time.sleep(5)

    def multiprocessing_interface(self,mongo_data,RAW = True):
        # mongo_data_chucks = self.gen_chucks(mongo_data,multiprocessing.cpu_count()* process_count)
        mongo_data_chucks = self.gen_chucks(mongo_data,multiprocessing.cpu_count()*12 if RAW else 3)
        proc_time = int(time.time())
        procs = []
        i = 1
        for m_d__chucks in tqdm(mongo_data_chucks,total=len(mongo_data_chucks)):
            if RAW:
                proc = multiprocessing.Process(target=self.assembleData, args=(i,m_d__chucks))
            else :
                proc = multiprocessing.Process(target=self.icpFitment, args=(i,m_d__chucks))
            procs.append(proc)
            proc.start()
            time.sleep(0.2)
            i += 1

        print("*"*100)
        print("JOINNING STARTS")
        print("*"*100)

        for proc in tqdm(procs,total=len(procs)):
            proc.join()

        # if RAW: self.assembleData(i,mongo_data)
        # else: self.icpFitment(i,mongo_data)

        print(i ,"NUM OF PROC TOOK :",int(time.time()) - proc_time," seconds")

    def while_handler(self,while_loop, while_condition,exception_name_):
        time.sleep(2)
        if while_loop[exception_name_] > 5: while_condition = False
        while_loop[exception_name_] += 1
        return while_loop, while_condition

    def gearman_job_handler(self,instant,RAW = True):
        acc = {
            "account_name": instant["icp_prediction"]['icp_data']["account_name"],
            "account_id" : instant["icp_prediction"]['icp_data']["account_id"]
        }
        while_condition = True
        while_loop = {
            "ExceededConnectionAttempts" : 0,
            "InvalidClientState" : 0,
            "InvalidAdminClientState" : 0
        }
        while while_condition:
            try:
                if RAW:
                    self.dynamicSleep()
                    self.gm_client.submit_job("get_blended_intent", json.dumps({
                        "sfdc_id": instant["icp_prediction"]["sfdc_id"],  #sfdc_id comes after getICPData operation
                        "account_name": instant["icp_prediction"]["icp_data"]["account_name"],
                        "account_id": instant["icp_prediction"]["icp_data"]["account_id"],
                        "instant" : instant,
                        "collection_name" :self.collection_name,
                        "icp_sender_call" : True,
                        "icp_backend_job" : True
                    }),background=True)
                else:
                    self.dynamicSleep(False)
                    self.gm_client.submit_job("icp_prediction_sender", json.dumps(instant), background= True)
                while_condition = False
            except ExceededConnectionAttempts:
                while_loop, while_condition = self.while_handler(while_loop, while_condition,"ExceededConnectionAttempts")
                if not  while_condition : print ("ExceededConnectionAttempts :: ", json.dumps(acc,indent=4))
            except InvalidClientState:
                while_loop, while_condition = self.while_handler(while_loop, while_condition,"InvalidClientState")
                if not  while_condition : print ("InvalidClientState :: ", json.dumps(acc,indent=4))
            except InvalidAdminClientState:
                while_loop, while_condition = self.while_handler(while_loop, while_condition,"InvalidAdminClientState")
                if not  while_condition : print ("InvalidAdminClientState :: ", json.dumps(acc,indent=4))
            except Exception:
                while_condition = False
                print ("assembleData Exception :: ",traceback.format_exc() ,json.dumps(acc,indent =4))

    def interface(self):
        '''
        Collections :
            1. icp_9000_accounts
            2. icp_fitment_data_assemble
        Sheet_name :
            1. SP-Telco,
            2. MES,
            3. SP-Non Telco,
            4. Enterprise
        '''
        if True:
            self.ref_collection.drop()
            self.icp_fitment_backend_inprogress.drop()

        if True:
            mongo_data = json.loads(self.gm_client.submit_job('mongo_reader', json.dumps({
                "operation":"getICPALLData",
                "collection_name" : "icp_5000_accounts",
                "sheet_name" : ""
                }),background = False).result)
            completed_account_ids = json.loads(self.gm_client.submit_job('mongo_reader', json.dumps({
                "operation":"getICPALLData",
                "collection_name" : self.collection_name,
                "method" : "distinct",
                "path" : "account_id",
                "sheet_name" : ""
                }),background = False).result)
            actual_count = len(mongo_data)
            mongo_data = filter(lambda d: d["account_id"] not in completed_account_ids, mongo_data)
            # mongo_data,actual_count = mongo_data[2000:2300] , 300
        else:
            mongo_data = [{"ict_spending__mn": "", "no_of_countries": "154", "americas_region_presence_no_of_offices": "0", "account_id": "0012000000GqmKq", "no_of_offices_in_australia": "0", "global_250": "No", "hq_region": "Americas", "no_of_offices_in_france": "0", "no_of_offices_in_india": "8", "total_no_of_offices": "674", "no_of_offices_in_japan": "0", "sheet_name": "Enterprise", "hq_country": "USA", "no_of_offices_in_rest_of_apac": "0", "am_region": "Americas", "no_of_offices_in_nordics": "0", "no_of_offices_in_rest_of_europe": "0", "remarks": "34 Cases due to Delivery done in Global_India Research have told us to capture India Locations only", "no_of_offices_in_hongkong": "0", "local_region": "Americas", "account_name": "Deloitte", "account_rtm": "Direct", "salesgroup": "Deloitte LLP", "local_country": "USA", "segment": "Enterprise", "employees": "244400", "no_of_offices_in_mecaa_region": "0", "turnover_mn": "36800", "et500_yes_no": "No", "filename": "Global_India Research_Merged_DeliveryFile_120218", "no_of_offices_in_singapore": "0", "no_of_offices_in_uk": "0", "europe_region_presence_no_of_offices": "0", "apac_region_presence_no_of_offices": "0", "no_of_offices_in_south_america": "0", "no_of_offices_in_north_america": "0", "industry": "Financial", "no_of_offices_in_germany": "0"}]
            actual_count = len(mongo_data)
        print ("GOT RAW DATA : ", len(mongo_data))
        if mongo_data: self.multiprocessing_interface(mongo_data)
        print("*"*100)
        print("ICP CALCULATIONS")
        print("*"*100)
        while True:
            if self.count_match(actual_count):
                print ("MATCHED")
                icp_raw = list(self.ref_collection.find({},{"_id":0}))
                self.multiprocessing_interface(icp_raw,False)
                break
            else: print "----------------"
            time.sleep(10)
        return ""

if __name__ == '__main__':
    # COMMON_MEMORY = multiprocessing.Manager().list()
    ICP_BACKEND().interface()
