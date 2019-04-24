from pymongo import MongoClient,DESCENDING
import traceback
import json
import urllib
from datetime import datetime
from python3_gearman import GearmanClient,GearmanWorker

class MongoReader(object):

    def __init__(self):
        self.gm_client = GearmanClient(["localhost:4730"])
        self.gm_worker = GearmanWorker(["localhost:4730"])
        self.gm_worker.register_task("mongo_reader", self.interface)
        self.read_config()
        if self.config["mongo_security_flag"]:
            self.client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        else:
            self.client = MongoClient()
        self.source_db = self.client["tata_company_data"]
        self.sfdc_db = self.client["tata_sfdc_data"]

        # uri = "mongodb://asmi:" + urllib.quote("6@62MmkgS") + "@115.110.89.124:27003/?authSource=admin"
        # production_client = MongoClient(uri)
        # production_sfdc_database = production_client.predictive
        # self.maroonScore_collection = production_sfdc_database["maroonScore"]
        self.maroonScore_collection = self.sfdc_db["maroonScore"]
        self.sfleads_collection = self.sfdc_db["SFLeads"]

        self.operation_function_mapper = {
          "getCompanyData":self.getCompanyData,
          "readRecentBlacklist":self.readRecentBlacklist,
          "getRDCrawledTimestamp":self.getRDCrawledTimestamp,
          "getSSCrawledTimestamp": self.getSSCrawledTimestamp,
          "getICPData": self.getICPData,
          "getICPALLData": self.getICPALLData,
          "getPptFromMongo": self.getPptFromMongo,
          "getPropensityDataRequests": self.add_propensity_data_requests,
          "getAsmiIcpData":self.getAsmiIcpData,
          "getCrawledTimestamp" : self.getCrawledTimestamp,
          "getCountryCityRegion":self.getCountryCityRegion,
          "getICPALLDataCount" : self.getICPALLDataCount,
          "getSFDealsProductsData": self.getSFDealsProductsData
        }
        print ("LOADED")

    def getCountryCityRegion(self,req_obj):
          records={}
          search_key = req_obj.get("search_key","")
          country_code = req_obj.get("country_code","")
          if search_key and country_code : search_key=search_key+'.'+country_code
          if search_key:
              try:
                  source_collection = self.source_db["country_city_region"]
                  records = source_collection.find_one({"id":"1"},{"_id":0,search_key:1})
              except:
                  self.log_traceback(e)
          return records

    def getAsmiIcpData(self, req_obj):
        result = {}
        account_id = req_obj["account_id"]
        collection_name = req_obj["collection_name"]
        try:
            source_collection = self.sfdc_db[str(collection_name)]
            result = source_collection.find_one({"account_id": account_id},{"_id":0})
            if not result: result = {}
        except Exception as e:
            self.log_traceback(e)
        return result

    def log_traceback(self,ex,ex_traceback = None):
        alert = {
            "alert": " :: MONGO READER ERROR :: ",
            "recipients" : ["vishwvir@lightinfosys.com"]
        }
        if ex_traceback is None:
            ex_traceback = ex.__traceback__
        alert["alert"] = alert["alert"] + "".join(traceback.format_exception(ex.__class__, ex, ex_traceback))
        self.gm_client.submit_job("alert_about_issues", json.dumps(alert), background= True)

    def read_config(self):
        config = {}
        print ("READING CONFIG")
        try:
            config = json.loads(self.gm_client.submit_job("config_reader",json.dumps({"config_name":"web_config"}) ).result)
        except Exception as e:
            print("Error in read_config function", traceback.format_exc())
        self.config = {
            "mongo_security_flag" : config.get("mongo_security_flag",True),
        }

    def getCompanyData(self, req_obj):
        result = []
        company_id = req_obj["company_id"]
        collection_name = req_obj["collection_name"]
        try:
            source_collection = self.source_db[str(collection_name)]
            records = source_collection.find({"company_id": company_id})
            for record  in records:
                del record["_id"]
                result.append(record)
        except Exception as e:
            self.log_traceback(e)
        return result

    # def getMappedCompanyData(self,req_obj):
    #     collection_name = req_obj["collection_name"]
    #     SFAccounts_Id = req_obj.get('SFAccounts_Id','')
    #     company_id = req_obj.get("company_id",'')
    #     try:
    #         source_collection = self.source_db[str(collection_name)]
    #         if company_id:
    #             result = list(source_collection.find({"company_id": company_id},{"_id":0}))
    #         elif SFAccounts_Id:
    #             result = list(source_collection.find({"SFAccounts_Id": SFAccounts_Id},{"_id":0}))
    #     except Exception as e:
    #         self.log_traceback(e)
    #     return result




    def getRDCrawledTimestamp(self, parameter_dict):
        record = {}
        try:
            records = list(self.source_db["recent_development_collection"].aggregate([
                {
                    "$match" : {
                        '$and':[
                            {
                                "company_id":parameter_dict["company_id"]
                            },
                            # {
                            #     "company_data":{"$exists":True,"$ne":{}}
                            # },
                            # {
                            #     '$or' : [
                            #         {"company_data.intent_data.intent_data_graph":{"$exists":True,"$ne":{}}},
                            #         {"company_data.intent_data.intent_data":{"$exists":True,"$ne":[]}},
                            #         {"company_data.data":{"$exists":True,"$ne":[]}}
                            #     ]
                            # },
                        ]
                      }
                },
                { "$project": {
                    "crawled_timestamp_dict": 1,
                    "_id":0,
                    "relevancy_checked" : 1
                    }
                }
            ]))
            if records:
                record = records[0]
        except Exception as e:
            self.log_traceback(e)
        return record

    def getSSCrawledTimestamp(self, parameter_dict):
        record = {}
        try:
            records = list(self.source_db[parameter_dict["collection_name"]].aggregate([
                {
                    "$match" : {
                        '$and':[
                            {
                                "company_id":parameter_dict["company_id"]
                            },
                            # {
                            #     "company_data":{"$exists":True,"$ne":{}}
                            # },
                            # {
                            #     '$or' : [
                            #         {"company_data.strategy":{"$exists":True,"$ne":[]}},
                            #         {"company_data.swot":{"$exists":True,"$ne":[]}},
                            #     ]
                            # },
                        ]
                      }
                },
                { "$project": {
                    "crawled_timestamp_dict": 1,
                    "_id":0,
                    "relevancy_checked" : 1
                    }
                }
            ]))
            if records:
                record = records[0]
        except Exception as e:
            self.log_traceback(e)
        return record

    def getCrawledTimestamp(self, parameter_dict):
        records = []
        try:
            records = list(self.source_db[parameter_dict["collection_name"]].aggregate([
                {
                    "$match" : {
                        '$and':[
                            {
                                "company_id":parameter_dict["company_id"]
                            }
                        ]
                      }
                },
                { "$project": {
                    "crawled_timestamp": 1,
                    "_id":0,
                    "source_name":1,
                    "relevancy_checked" : 1
                    }
                }
            ]))
        except Exception as e:
            self.log_traceback(e)
        return records

    def readRecentBlacklist(self, parameter_dict):
        source_collection = self.source_db["tata_recent_development_blacklist"]
        resp =[]
        try:
            resp = list(source_collection.aggregate(
                [
                  { "$match" : { "company_id" : parameter_dict["company_id"]}} ,
                  { "$project": { "permitted_urls": { "$setDifference": [parameter_dict["permitted_urls"],"$blacklisted_urls"] }, "_id": 0 } }
                ]
             ))
            resp = resp[0]["permitted_urls"] if resp else parameter_dict.get("permitted_urls")
        except Exception as e:
            self.log_traceback(e)
        return resp

    def getICPData(self,parameter_dict):
        try:
            if parameter_dict.get("saved_data_check",False):
                #"---------------calculated_icp"
                response = {
                    "calculated_icp" : {},
                }
                ICP_collection = self.sfdc_db["icp_fitment"]
                calculated_icp = ICP_collection.find_one({
                    "sfdc_id" : parameter_dict["sfdc_id"]
                })
                if calculated_icp:
                    if "_id" in calculated_icp: del calculated_icp["_id"]
                    response["calculated_icp"] = calculated_icp
            else:
                response = {
                    "sfdeals_data" : [],
                    "account_id" : "",
                    "maroon_data": {},
                    "leads":[]
                }
                source_collection = self.sfdc_db["icp_5000_accounts"]
                SFAccounts_collection = self.sfdc_db["SFAccounts"]
                SFDeals_collection = self.sfdc_db["SFDeals"]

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
                        })
                        response["sfdeals_data"] = list(SFDeals_collection.distinct(
                            "Products_Services__r.records.Product_Type__c",
                            {"AccountId" : parameter_dict["sfdc_id"]}
                        ))
                        if response["icp_data"] and "_id" in response["icp_data"]:
                            del response["icp_data"]["_id"]

                maroon_data = list(self.maroonScore_collection.aggregate([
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
                if maroon_data and maroon_data[0].get("product_list",[]):
                    response["maroon_data"] = list(filter(lambda x:x.get("activity",[]),maroon_data[0]["product_list"]))
                sfleals_data = self.sfleads_collection.find({
                    "$or":[{"Company": parameter_dict["sfdc_name"]},{"Account__c": parameter_dict["sfdc_id"]}],
                    "Solution_Interested_In__c":{"$ne": None},
                    "Id":{"$ne": None},
                    "LastModifiedDate":{"$ne": None}},
                    {"_id":0})
                current_date = datetime.utcnow()
                sfleals_data = list(filter(lambda x: (current_date - datetime.strptime(x["LastModifiedDate"],"%Y-%m-%dT%H:%M:%S.%f%z").replace(tzinfo=None)).days <=365, sfleals_data))
                if sfleals_data:
                    response["leads"] = sfleals_data
        except Exception as e:
            self.log_traceback(e)
        return response

    def getICPALLData(self,parameter_dict):
        response = []
        try:
            source_collection = self.sfdc_db["icp_5000_accounts"]   #Actual
            # source_collection = self.sfdc_db["243_Nikkei_Accounts_ICP_Parameters_06032019"]
            response = list(source_collection.find({},{"_id":0}))
            # response = list(source_collection.find({"segment":"Service Provider","suggested_products":{"$exists":True}},{"_id":0}))
            # response = list(source_collection.find({"segment":"Service Provider","suggested_products":{"$exists":False}},{"_id":0}))
            # response = list(source_collection.find({"segment":"MES"},{"_id":0}))
            # response = list(source_collection.find({"segment":"GVS"},{"_id":0}))
            # response = list(source_collection.find({"segment":"Next - Gen"},{"_id":0}))
            # response = list(source_collection.find({"segment":"Enterprise"},{"_id":0}))
        except Exception as e:
            self.log_traceback(e)
        return response

    def getICPALLDataCount(self,parameter_dict):
        response = 0
        try:
            source_collection = self.sfdc_db["icp_5000_accounts"]   #Actual
            # source_collection = self.sfdc_db["243_Nikkei_Accounts_ICP_Parameters_06032019"]
            response = source_collection.count()
        except Exception as e:
            self.log_traceback(e)
        return response

    def getSFDealsProductsData(self, parameter_dict):
        deals_data = []
        try:
            sfdc_id = parameter_dict["sfdc_id"]
            product_names = parameter_dict["sfdc_product_names"]
            if product_names:
                sfdeals_collection = self.sfdc_db["SFDeals"]
                deals_data = list(sfdeals_collection.aggregate([
                    {"$match":{
                        "AccountId": sfdc_id,
                        "Products_Services__r.records.Product_Type__c":{"$in":product_names}}},
                    {"$unwind":"$Products_Services__r.records"},
                    {"$project":{
                        "_id":0,
                        "product_name":"$Products_Services__r.records.Product_Type__c",
                        "opportunity_type":"$Opportunity_Type_Category__c",
                        "stage_name":"$StageName",
                        "last_modified_date": "$LastModifiedDate"
                        }}
                    ]))
        except Exception as e:
            print("Error in getSFDealsProductsData:\n", traceback.format_exc(), e)
        return deals_data

    def getPptFromMongo(self,parameter_dict):
        response= {}
        try:
            source_collection = self.source_db["ppt_company_list"]
            response_ = list(source_collection.find({"company_id" : parameter_dict["company_id"]},{"_id" : 0.0}).sort("generated_timestamp",DESCENDING))
            if response_:
                response = response_[0]
        except Exception as e:
           self.log_traceback(e)
        return response

    def add_propensity_data_requests(self, parameter_dict):
        print("\tcall received to get data requests on Propensity")
        data_dict = parameter_dict.get("data_dict",{})
        data_requests = {}
        try:
            work_dict = data_dict["widget_data"] if data_dict.get("widget_data","") else data_dict
            user_inputs_propensity = self.sfdc_db["propensity_user_inputs"]
            account_id = parameter_dict["account_id"]
            filter_conditions = [{"$in": ["$$items.widget_key",list(work_dict.keys())]}]
            if parameter_dict["user_type"] != "analyst":
                filter_conditions.append({"$eq": ["$$items.email", parameter_dict["email_id"]]})
            mongo_pipe = [
                {"$match":{"account_id":account_id}},
                {"$project": {
                    "data_requests": {
                        "$filter": {
                            "input": "$data_requests",
                            "as": "items",
                            "cond": {"$and": filter_conditions}
                            }
                        }
                    }
                },
                {"$unwind":"$data_requests"},
                {"$replaceRoot": {"newRoot":"$data_requests"}}
            ]
            data_requests = list(user_inputs_propensity.aggregate(mongo_pipe))
            for request in data_requests:
                if data_dict.get("widget_data",""):
                    data_dict.setdefault("data_requests",[]).append(request)
                elif request["widget_key"] in data_dict:
                    data_dict[request["widget_key"]].setdefault("data_requests",[]).append(request)
        except Exception as e:
            print("Error in add_propensity_data_requests:\n", traceback.format_exc(), e)
        print("\tRetrieved data requests successfully..!!")
        return data_dict

    def interface(self,_,g_d):
        print("CALL RECEIVED...")
        try:
            instant = json.loads(g_d.data)
            response = self.operation_function_mapper[instant['operation']](instant)
        except Exception as e:
            self.log_traceback(e)
        print("DONE WITH THE JOB...")
        return json.dumps(response)


if __name__ == '__main__':
    MongoReader().gm_worker.work()
