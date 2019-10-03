import json
import gearman
import time
import traceback
import os
import unidecode
import pandas as pd
from tqdm import tqdm
from datetime import datetime
from pprint import pprint
# from helper.cleaner import Cleaner
from pymongo import MongoClient
from worker import Runner
from numpy import array_split
from asmi_data_request.script.asmi_data_request_io import IO_Operation
# from tatabot.extractor.company_identifier import CompanyIdentifier

class MapAccount(IO_Operation):
    def __init__(self):
        super(MapAccount, self).__init__()
        # self.cln_obj = Cleaner()
        self.worker_obj = Runner()
        self.gm_client = gearman.GearmanClient(["localhost:4730"])
        self.gm_worker = gearman.GearmanWorker(["localhost:4730"])
        self.gm_worker.register_task("asmi_data_request_set_recipient", self.main)
        self.gearman_admin_client =  gearman.GearmanAdminClient(["localhost:4730"])
        self.client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        self.sfdc_db = self.client["tata_sfdc_data"]
        print("MapAccount LOADED")

    def generateCompanyData(self, query, query_variation,companies_list):
        if not companies_list:
            data_to_send = {"email_id":"asmiv1@test.com","query": unicode(query)}
            companies_list = sum(self.worker_obj.comp_extractor_obj.getCompany(data_to_send).values(),[])
        companies_list = self.worker_obj.add_ordered_search_names(companies_list)
        if companies_list:
            for c_dict in companies_list:
                if "search_term" not in c_dict : c_dict["search_term"] = query_variation
                if "company_name" not in c_dict : c_dict["company_name"] = query
        return companies_list

    def mapAccounts(self,account_id,diary,query,query_variation):
        try:
            RESOLVED = False
            company_data = []
            sfdc_company_data = []
            if account_id:
                mongo_data = self.readData({"operation":"getAsmiRequestData","request_type" : "sfdc_presence_asmi_mapping","user_id": diary["user_id"],"account_id" :account_id,"collection_name":"tata_company_search_sfdc"})
                if mongo_data:
                    company_data = mongo_data["company_search_sfdc_data"]
                    sfdc_company_data = mongo_data["tata_sfdc_companies_data"]
                if sfdc_company_data and company_data :
                    diary["ASMIAccounts"].extend(self.generateCompanyData(query, query_variation,sfdc_company_data))
                    RESOLVED = True
                elif sfdc_company_data:
                    diary["SFAccounts"].extend(self.generateCompanyData(query, query_variation,sfdc_company_data))
                    RESOLVED = True
            if not RESOLVED: diary["Non_SFAccounts"].append({"account_id" : account_id,"account_name":query,"stripped_name":query_variation,"search_term":query_variation})
        except Exception as e:
            print traceback.format_exc(e)

    def campaign_bulider_check(self, diary):
        mongo_data = []
        campaign_builder_flag = False
        all_account_ids = [acc["SFAccounts_Id"] for acc in diary["SFAccounts"] + diary["ASMIAccounts"]]
        account_id_chunks = list(map(lambda i: i.tolist(),array_split(all_account_ids,20)))
        for i, id_chunks in enumerate(account_id_chunks):
            mongo_data = self.sfdc_db["campaign_intelligence_center"].find_one({"sfdc_id":{"$in":id_chunks}},{"_id":0})
            if mongo_data:
                campaign_builder_flag = True
                break

        return campaign_builder_flag

    def mapping_interface(self,instant,diary):
        try:
            print ("LINKING TO ACCOUNTs")
            for index, accounts in enumerate(tqdm(diary["converted_data"])):
                try:
                    account_id = accounts["account_id"]
                    query = accounts["account_name"].strip().lower()
                    if isinstance(query,unicode): query = unidecode.unidecode(query)
                    query_variation = self.worker_obj.comp_extractor_obj.cleaner_obj.synonymsMatch(query, True)
                    if account_id:
                        self.mapAccounts(account_id,diary,query,query_variation)
                    elif accounts["account_name"]:
                        print "ACCOUNT ID NOT PRESENT"
                        sfdc_company_data = self.generateCompanyData(query, query_variation,[])
                        if sfdc_company_data:
                            map(lambda d: self.mapAccounts(d.get('SFAccounts_Id',''),diary,query,query_variation) ,sfdc_company_data)
                        else:
                            diary["Non_SFAccounts"].append({
                                "account_id" : "",
                                "account_name":query,
                                "stripped_name":query_variation,
                                "search_term":query_variation
                            })
                    else: print "ACCOUNT ID and NAME NOT PRESENT"
                except Exception:
                    print traceback.format_exc()
            ######### Campaign Builder Flow ############
            build_campaign = self.campaign_bulider_check(diary)
            self.storeData(instant,diary,{
                "operation" : "setAsmiRequestData",
                "collection_name" : "asmi_user_request_collection",
                "request_type" : "update_data",
                "user_id" : diary["user_id"],
                "unique_id" : diary["unique_id"],
                "update_data" : {
                    "task_status" : "InProgress",
                    "SFAccounts": diary["SFAccounts"],
                    "ASMIAccounts" : diary["ASMIAccounts"],
                    "Non_SFAccounts": diary["Non_SFAccounts"],
                    "recipient_email" : instant["recipient_email"],
                    "sheets_in_report" : instant["sheets_in_report"],
                    "client_coverage_v2" : {"completed" : False, "timestamp" : int(time.time()*1000),"build_campaign":build_campaign}
                }
            })
            self.gm_client.submit_job('asmi_data_request',json.dumps({
                "username": diary["username"],
                "user_id": diary["user_id"],
                "user_specific": True,
                "socket_id": instant["socket_id"],
                "request_type": "status",
                "timestamp": str(int(time.time()*1000)),
                "email": diary["email"],
                "backend_job" : True,
                "client_name" : "set_recipient"
            }),background = True)
            print ("STATUS CALL SENT ON ASMI_DATA_REQUEST")
        except Exception:
            print traceback.format_exc()

    def main(self,gjob,gdata):
        print("CALL RECEIVED...")
        try:
            data = json.loads(gdata.data)
            instant = data['instant']
            diary = data['diary']
            #import pdb; pdb.set_trace()
            mongo_data = self.readData({"operation":"getAsmiRequestData","user_id": instant["user_id"],"unique_id" :instant["unique_id"],"request_type" : "get_data","collection_name":"asmi_user_request_collection"})
            diary["ASMIAccounts"] = []
            diary["SFAccounts"] = []
            diary["Non_SFAccounts"] = []
            diary["converted_data"] = mongo_data["converted_data"]
            if instant.get("issue",False):
                diary["SFAccounts"] = filter( lambda d : d["SFAccounts_Id"] not in mongo_data["ICPFitment_exist"], mongo_data["SFAccounts"])
                diary["ASMIAccounts"] = filter( lambda d : d["SFAccounts_Id"] not in mongo_data["ICPFitment_exist"], mongo_data["ASMIAccounts"])
            else:
                self.mapping_interface(instant,diary)
        except Exception:
            print traceback.format_exc()
        print ("DONE WITH THE JOB")
        return ""

if __name__ == '__main__':
    MapAccount().gm_worker.work()
