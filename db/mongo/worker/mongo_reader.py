from pymongo import MongoClient,DESCENDING
import traceback
import json
import urllib.parse
from datetime import datetime
from collections import OrderedDict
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
        self.recrawl_status_db = self.client["configuration"]
        self.crawler_db = self.client["tata_crawlers_data"]
        # uri = "mongodb://ASMI:" + urllib.parse.quote("KL5z2VnnfU") + "@52.170.90.238:27003/?authSource=admin"
        # production_client = MongoClient(uri)
        # production_sfdc_database = production_client.ASMI
        # if production_sfdc_database.collection_names(): print("\tConnected to Production Server MongoDB")
        # self.maroonScore_collection = production_sfdc_database["predictive"]
        # self.sfleads_collection = production_sfdc_database["SFLeads"]
        self.maroonScore_collection = self.sfdc_db["maroonScore"]
        self.sfleads_collection = self.sfdc_db["SFLeads"]
        self.coverage_db = self.client["coverage_status"]
        self.compname_db = self.client["tata_compname_resolution"]


        self.operation_function_mapper = {
          "getCompanyData"              :   self.getCompanyData,
          "readRecentBlacklist"         :   self.readRecentBlacklist,
          "getRDCrawledTimestamp"       :   self.getRDCrawledTimestamp,
          "getSSCrawledTimestamp"       :   self.getSSCrawledTimestamp,
          "getICPData"                  :   self.getICPData,
          "getICPALLData"               :   self.getICPALLData,
          "getPptFromMongo"             :   self.getPptFromMongo,
          "getPropensityDataRequests"   :   self.add_propensity_data_requests,
          "getAsmiIcpData"              :   self.getAsmiIcpData,
          "getCrawledTimestamp"         :   self.getCrawledTimestamp,
          "getSFDealsProductsData"      :   self.getSFDealsProductsData,
          "getCountryCityRegion"        :   self.getCountryCityRegion,
          "getSecPdfLink"               :   self.getSecPdfLink,
          "getAnnualReport"             :   self.getAnnualReport,
          "getAsmiRequestData"          :   self.getAsmiRequestData,
          "getAsmiCoverageData"         :   self.getAsmiCoverageData,
          "getSFAccountsEnrichment"     :   self.getSFAccountsEnrichment,
          "getKableRawData"             :   self.getKableRawData,
          "getFilteredProducts"         :   self.getFilteredProducts,
          "getMongoData"                :   self.getMongoData
        }
        print ("LOADED")

    def getSecPdfLink(self,event_data):
        cursor = []
        try:
            del event_data["operation"]
            cursor = list(self.source_db["sec_data"].find(event_data,{"_id":0}).sort(
                    [
                        ("year", DESCENDING),
                        ("quarter", DESCENDING)
                    ]
                ))
        except Exception as e:
            self.log_traceback(e)
        return cursor

    def getAnnualReport(self,event_data):
        response = {}
        try:
            if event_data["task"] in ["read"]:
                response = self.source_db["annual_report_links"].find_one({"company_id": event_data["company_id"]},{"_id":0})
                if not response: response = {}

            elif event_data["task"] in ["analyst_read"]:
                response = self.source_db["analyst_annual_report_source"].find_one({"company_id": event_data["company_id"]},{"_id":0})
                if not response: response = {}
        except Exception as e:
            self.log_traceback(e)
        return response


    def getCountryCityRegion(self,req_obj):
        records={}
        search_key = req_obj.get("search_key","")
        country_code = req_obj.get("country_code","")
        if search_key and country_code : search_key=search_key+'.'+country_code
        try:
            if search_key:
                source_collection = self.source_db["country_city_region"]
                records = source_collection.find_one({"id":"1"},{"_id":0,search_key:1})
        except Exception as e:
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
        print (alert["alert"])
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
        account_id = req_obj.get("account_id","")
        collection_name = req_obj["collection_name"]
        records = []
        try:
            source_collection = self.source_db[str(collection_name)]
            if company_id:
                records = source_collection.find({"company_id": company_id})
            elif account_id:
                records = source_collection.find({"SFAccounts_Id": account_id})
            for record  in records:
                del record["_id"]
                result.append(record)
        except Exception as e:
            self.log_traceback(e)
        return result

    def getRDCrawledTimestamp(self, parameter_dict):
        record = {}
        try:
            records = list(self.source_db["recent_development_collection"].aggregate([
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
                            }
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
                    "recrawl_status" : {}
                }
                ICP_collection = self.sfdc_db["icp_fitment"]
                recrawl_status_collection = self.recrawl_status_db["recrawl_status_collection"]
                calculated_icp = ICP_collection.find_one({
                    "sfdc_id" : parameter_dict["sfdc_id"]
                },{"_id":0})
                recrawl_status = recrawl_status_collection.find_one({
                    "module_name" : "icp_prediction"
                },{"_id":0})
                if calculated_icp:
                    response["calculated_icp"] = calculated_icp
                    response["recrawl_status"] = recrawl_status
            else:
                response = {
                    "sfdeals_data" : [],
                    "account_id" : "",
                    "maroon_data": {},
                    "leads":[]
                }
                maroon_data = []
                sfleals_data = []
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
                        },{"_id":0})
                        response["sfdeals_data"] = list(SFDeals_collection.distinct(
                            "Products_Services__r.records.Product_Type__c",
                            {"AccountId" : parameter_dict["sfdc_id"]}
                        ))

                if parameter_dict.get("sfdc_id"):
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

                    sfleals_data = self.sfleads_collection.find({
                        "$or":[{"Company": parameter_dict["sfdc_name"]},{"Account__c": parameter_dict["sfdc_id"]}],
                        "Solution_Interested_In__c":{"$ne": None},
                        "Id":{"$ne": None},
                        "LastModifiedDate":{"$ne": None}},
                        {"_id":0})
                elif parameter_dict.get("sfdc_name"):
                    sfleals_data = self.sfleads_collection.find({
                        "Company": parameter_dict["sfdc_name"],
                        "Solution_Interested_In__c":{"$ne": None},
                        "Id":{"$ne": None},
                        "LastModifiedDate":{"$ne": None}},
                        {"_id":0})
                current_date = datetime.utcnow()
                sfleals_data = list(filter(lambda x: (current_date - datetime.strptime(x["LastModifiedDate"][:-5],"%Y-%m-%dT%H:%M:%S.%f").replace(tzinfo=None)).days <=365, sfleals_data))
                if sfleals_data:
                    response["leads"] = sfleals_data
                if maroon_data and maroon_data[0].get("product_list",[]):
                    response["maroon_data"] = list(filter(lambda x:x.get("activity",[]),maroon_data[0]["product_list"]))
        except Exception as e:
            self.log_traceback(e)
        return response

    def getICPALLData(self,parameter_dict):
        response = []
        try:
            source_collection = self.sfdc_db[parameter_dict["collection_name"]]
            if parameter_dict.get("method","") == 'distinct':
                response = list(source_collection.distinct(parameter_dict["path"]))
            elif parameter_dict["sheet_name"]:
                response = list(source_collection.find({"sheet_name":parameter_dict["sheet_name"]},{"_id":0}))
            else:
                response = list(source_collection.find({},{"_id":0}))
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
                        "Products_Services__r.records.Product_Type__c":{"$in":product_names},
                        "Opportunity_Type_Category__c": "New Order"}},
                    {"$unwind":"$Products_Services__r.records"},
                    {"$project":{
                        "_id":0,
                        "opportunity_id": "$Id",
                        "product_name":"$Products_Services__r.records.Product_Type__c",
                        "opportunity_type":"$Opportunity_Type_Category__c",
                        "stage_name":"$StageName",
                        "last_modified_date": "$LastModifiedDate"
                        }}
                    ]))
        except Exception as e:
            self.log_traceback(e)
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
            widget_keys = []
            if parameter_dict.get("widget_key",""):
                widget_keys.append(parameter_dict["widget_key"])
            else:
                widget_keys.extend(data_dict.keys())
            user_inputs_propensity = self.sfdc_db["propensity_user_inputs"]
            account_id = parameter_dict["account_id"]
            filter_conditions = [{"$in": ["$$items.widget_key",list(widget_keys)]}]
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
            self.log_traceback(e)
        print("\tRetrieved data requests successfully..!!")
        return data_dict

    def getAsmiRequestData(self,req_obj):
        data_to_return = {}
        try:
            collection_name = req_obj["collection_name"]
            if req_obj["request_type"] == "status":
                if req_obj["user_specific"]:
                    data_to_return["mongo_data"] = list(self.coverage_db[str(collection_name)].find({"user_id": req_obj["user_id"]},{"_id":0}))
                else:
                    data_to_return["mongo_data"] = list(self.coverage_db[str(collection_name)].find({},{"_id":0}))
                data_to_return["mongo_data"] = sorted(data_to_return["mongo_data"] ,key = lambda x: x["timestamp"],reverse=True)

            elif req_obj["request_type"] == "sfdc_presence_asmi_mapping":
                company_search_sfdc_data = {}
                tata_sfdc_companies_data = {}
                tata_sfdc_companies_data = self.compname_db["tata_sfdc_companies"].find_one(
                    { "$or": [{"SFAccounts_Id": req_obj["account_id"]}, {"SFAccounts_Account_ID__c": req_obj["account_id"]}]},
                    {"_id":0})
                if tata_sfdc_companies_data:
                     company_search_sfdc_data = self.source_db["tata_company_search_sfdc"].find_one({"SFAccounts_Id": tata_sfdc_companies_data["SFAccounts_Id"]},{"_id":0})
                data_to_return = {
                    "company_search_sfdc_data" : [company_search_sfdc_data] if company_search_sfdc_data else [],
                    "tata_sfdc_companies_data" : [tata_sfdc_companies_data] if tata_sfdc_companies_data else []}
            elif req_obj["request_type"] == "get_data":
                data_to_return = self.coverage_db[str(collection_name)].find_one({"user_id": req_obj["user_id"],"unique_id":req_obj["unique_id"]},{"_id":0})
            elif req_obj["request_type"] == "task_status":
                data_to_return["mongo_data"] = list(self.coverage_db[str(collection_name)].find({ "task_status":"InProgress"},{"_id":0}))
        except Exception as e:
            self.log_traceback(e)
        return data_to_return

    def getAsmiCoverageData(self, req_obj):
        data_to_return = {}
        collection_name = req_obj["collection_name"]
        account_id = req_obj["account_id"]
        request_type = req_obj["request_type"]
        try:
            if request_type == "coverage_data":
                data_to_return = self.coverage_db[str(collection_name)].find_one({"account_id":account_id},{"_id":0})
            elif request_type == "icp_fitment_data":
                data_to_return = self.sfdc_db[str(collection_name)].find_one({"sfdc_id":account_id},{"_id":0,"crawl_timestamp":1})
        except Exception as e:
            self.log_traceback(e)
        return data_to_return

    def getSFAccountsEnrichment(self,param_dict):
       response = []
       try:
            id_chunks = param_dict["id_chunks"]
            SFAccounts_collection = self.sfdc_db["SFAccounts"]
            response = SFAccounts_collection.find_one({"Id":{"$in":id_chunks}},{"_id":0})
            if not response:
                response = SFAccounts_collection.find_one({"Account_ID__c":{"$in":id_chunks}},{"_id":0})
       except Exception as e:
           self.log_traceback(e)
       return response

    def getKableRawData(self,param_dict):
        raw_data = {}
        try:
            kable_id = param_dict["kable_id"]
            raw_data = self.crawler_db["kable_ict"].find_one({"kable_id":kable_id},{"_id":0})
        except:
           print("\t\t Exception in getKableRawData: ", traceback.format_exc())
           raw_data = {}
        return raw_data


    def getFilteredProducts(self, data):
        """Output format :
        result = data : { ASMI:'',
                          Product categories:'',
                          Official Spots:'',
                          Access Links:'',
                          Customer Ready Mailers: ''
                          }
                filter: { asmi:[],
                          prod_category:[],
                          spots:[]
                          },
                status : Boolean
                }
        """
        result = {"data":{},"filter":{},"status" : False}
        condn = {}
        asmi_filter = data.get("ASMI" , [])
        prod_filter =  data.get("Product Categories" , [])
        spot_filter = data.get("Official spots", [])
        values_to_search = data.get("values_to_search",[])
        if not asmi_filter : asmi_filter = values_to_search
        # filter drop down values calculated according to other columns except itself
        # for asmi
        condn = {"$and":[{"ASMI":{"$in": values_to_search}}]}
        if spot_filter and prod_filter:
            condn = {"$and":[{"Official spots":{"$in":spot_filter}},{"Product Categories":{"$in":prod_filter}},{"ASMI":{"$in": values_to_search}}]}
        elif prod_filter :
            condn = {"$and":[{"Product Categories":{"$in": prod_filter}},{"ASMI":{"$in": values_to_search}}]}
        elif spot_filter :
            condn = {"$and":[{"Official spots":{"$in":spot_filter}},{"ASMI":{"$in": values_to_search}}]}
        result["filter"]["asmi"] = self.source_db["chase_spot_link"].distinct("ASMI" ,condn )

        # for prod
        condn = {"$and":[{"ASMI":{"$in": asmi_filter}}]}
        if asmi_filter and spot_filter:
            condn = {"$and":[{"ASMI":{"$in":asmi_filter}},{"Official spots":{"$in":spot_filter}}]}
        result["filter"]["prod_category"] = self.source_db["chase_spot_link"].distinct("Product Categories",condn)

        #for spot
        condn = {"$and":[{"ASMI":{"$in": asmi_filter}}]}
        if asmi_filter and prod_filter:
            condn = {"$and":[{"ASMI":{"$in":asmi_filter}},{"Product Categories":{"$in":prod_filter}}]}
        result["filter"]["spots"] = self.source_db["chase_spot_link"].distinct("Official spots" , condn )

        condn = {}
        if asmi_filter or spot_filter or  prod_filter :
            condn = {"$and":[]}
            if asmi_filter: condn["$and"].append({"ASMI":{"$in":asmi_filter}})
            if spot_filter: condn["$and"].append({"Official spots":{"$in":spot_filter}})
            if prod_filter: condn["$and"].append({"Product Categories":{"$in":prod_filter}})

        result["data"] = list(self.source_db["chase_spot_link"].find(condn , {"_id" : 0}))
        # status is true only for the data found for values to search
        if values_to_search and result["data"]: result["status"] = True
        return result

    def getMongoData(self, job):
        try:
            response = job["expected_format"]
            source_collection = self.client[job["db_name"]][job["collection_name"]]
            if job.get("aggregate"):
                response = list(source_collection.aggregate(job["query"]))
        except Exception as e:
            self.log_traceback(e)
        return response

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
