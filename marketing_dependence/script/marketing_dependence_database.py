import time
import traceback
from pymongo import MongoClient
from collections import OrderedDict
from numpy import percentile

class MARKETING_DEPENDENCY_DATABASE(object):
    def __init__(self):
        super(MARKETING_DEPENDENCY_DATABASE,self).__init__()
        self.marketing_dependency_collection = "marketing_dependence"
        self.marketing_dependency_data_collection = "marketing_dependence_data"
    
    def getMongoConnection(self):
        active = True
        while active:
            try:
                client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
            except Exception:
                print (traceback.format_exc())
            if client:
                active = False
        return client

    def disconnectMongoConnection(self,client):
        try:
            client.close()
        except Exception:
            print (traceback.format_exc())

    def storeRawMarketingDependence(self,account_data,client):
        dump_status = False
        try:
            client["tata_sfdc_data"][self.marketing_dependency_data_collection].update({"group_level_account_name" : account_data["group_level_account_name"]},account_data, upsert = True)
            # print(account_data["group_level_account_name"], ":==>> data updated in mongo!")
        except Exception:
           print (traceback.format_exc())
        dump_status = True
        return dump_status
 
    def get_sfdc_products_icp_projection_data(self,account,account_data,date_range,client):
        account_data["projection_products"] = list(client["tata_sfdc_data"]["marketing_dependence_projection"].find({"account_name" : account["group_level_account_name"]},{"_id":0}))
        account_data["projection_products_regions"] = list(client["tata_sfdc_data"]["marketing_dependence_projection"].distinct("sales_region",{"account_name" : account["group_level_account_name"]}))
        for each_account in account["accounts"]:
            account_data["icp_fitment_data"][each_account["sfdc_id"]] = self.get_icp_fitment_data(each_account["sfdc_id"],client)
            for index,otr_date in enumerate(date_range):
                if otr_date[2] not in account_data["sf_deals_products"]: account_data["sf_deals_products"][otr_date[2]] = {}
                # print "DATE QUERY: ",{"$gte": otr_date[0] , "$lte": otr_date[1]}
                account_data["sf_deals_products"][otr_date[2]][each_account["sfdc_id"]] = list(client["tata_sfdc_data"]["SFDeals"].aggregate([
                    {"$match":{
                        "AccountId":each_account["sfdc_id"],
                        "CreatedDate": {"$gte": otr_date[0] , "$lte": otr_date[1]}, # if index+1 < len(date_range) else {"$gte": otr_date[0] , "$lte": otr_date[1]},
                        "Products_Services__r":{"$ne":None},
                        "Opportunity_Type_Category__c":{"$in": ["New Order"]}
                        }
                    },
                    {"$unwind":"$Products_Services__r.records"},
                    {
                      "$group":{
                          "_id":{
                              "product_name":"$Products_Services__r.records.Product_Type__c",
                              "opp_owner_region":"$Opportunity_Owner_s_Region__c"
                          },
                          "product_details" : {
                              "$addToSet": {
                                  "product_total_acv" : "$Products_Services__r.records.Product_Total_ACV__c",
                                  "created_date" : "$CreatedDate",
                                  "last_modified_date" : "$LastModifiedDate",
                                  "product_stage" : "$StageName"
                              }
                          },
                          "sfdc_product_stages" : {"$addToSet": "$StageName"}
                      }
                    },
                    {
                      "$group":{
                          "_id":"$_id.opp_owner_region",
                          "product_list":{
                              "$push":{
                                  "sfdc_product_name":"$_id.product_name",
                                  "sfdc_product_stages":"$sfdc_product_stages",
                                  "sfdc_product_data": "$product_details"
                              }
                           }
                      }
                    },
                    {"$project":{"opp_owner_region":"$_id", "product_list":1,"sfdc_product_stages":1,"_id":0}}
                    ]))

    def get_icp_fitment_data(self, sfdc_id,client):
        icp_fitment = client["tata_sfdc_data"]["icp_fitment"].find_one({"sfdc_id":sfdc_id},{"_id":0})
        if not icp_fitment:
            icp_fitment = client["tata_sfdc_data"]["icp_fitment_backend"].find_one({"sfdc_id":sfdc_id},{"_id":0})
        if not icp_fitment: icp_fitment = {}
        return icp_fitment

    def getAccounts(self,client):
        accounts_list = []
        account_ids = []
        try:
            accounts_list = list(client['tata_sfdc_data']['marketing_dependence_account_mapping'].find({},{"_id":0}))
            if not accounts_list:
                accounts = {}
                print ("GETTING ACCOUNTS")
                mongo_data = client["coverage_status"]["asmi_user_request_collection"].find_one({"unique_id":self.asmi_data_request_id},{"_id":0})
                filtered_accounts = [x for x in list(mongo_data['SFAccounts'] + mongo_data['ASMIAccounts']) if x["SFAccounts_Id"] in mongo_data['ICP_Fitment_accounts']]
                for each in filtered_accounts:
                    if each["SFAccounts_Id"] not in account_ids:
                        marketing_dependence_mongo_data = client['tata_sfdc_data']["marketing_dependence_company_mapping"].find_one({"account_name": each["SFAccounts_Name"]},{"_id":0,"group_level_account_name":1})
                        if marketing_dependence_mongo_data:
                            account_ids.append(each["SFAccounts_Id"])
                            accounts.setdefault(marketing_dependence_mongo_data["group_level_account_name"],{
                                "group_level_account_name" : marketing_dependence_mongo_data["group_level_account_name"],
                                "accounts" : []
                                })["accounts"].append({"sfdc_id" : each["SFAccounts_Id"],"sfdc_name" : each["SFAccounts_Name"]})
                    else:
                        print ("NO MAPPING FOUND :",each["SFAccounts_Id"])
                accounts_list = accounts.values()
                for each in accounts_list: mapping_db.update({"group_level_account_name":each['group_level_account_name']},dict(each),upsert=True)
        except Exception as e:
            print (traceback.format_exc()),e
        return accounts_list 

    def mongoQuery(self,instant,filters,distinct,marketing_dependency_data,client):
        mongo_data = []
        try:
            aggregate = [{"$match":{"user_id" : str(instant["userId"])}}]
            if filters.get("Account Name",[]):
                aggregate.append({
                    "$project": {
                        "date_filter" : "$date_filter",
                        "date_range" : "$date_range",
                        "quarter_range" : "$quarter_range",
                        "quarter_filer" : "$quarter_filer",
                        "marketing_dependence" : {
                            "$filter": {
                                "input": "$marketing_dependence",
                                "as": "md",
                                "cond": { "$setIsSubset": [["$$md.group_level_account_name"],filters["Account Name"]]}
                            }
                        },
                        # "marketing_dependence_play" : {
                        #     "$filter": {
                        #         "input": {
                        #             "$map": {
                        #                 "input": "$marketing_dependence_play",
                        #                 "as": "md",
                        #                 'in':  {
                        #                     "play_qtr_range" : "$$md.play_qtr_range",
                        #                     "index" : "$$md.index",
                        #                     "play_qtr_series" : "$$md.play_qtr_series",
                        #                     "axis_values" : "$$md.axis_values",
                        #                     "coordinate_values" : "$$md.coordinate_values",
                        #                     "marketing_dependence" : {
                        #                         "$filter" : {
                        #                             "input": "$$md.marketing_dependence",
                        #                             "as" : "mdp_md",
                        #                             "cond": { "$setIsSubset": [["$$mdp_md.group_level_account_name"],filters["Account Name"]]}
                        #                         }
                        #                     }
                        #                 }
                        #             }
                        #         },
                        #         "as": "account_data",
                        #         "cond": { "$anyElementTrue": "$$account_data.marketing_dependence" }
                        #     }
                        # }
                    }           
                })
            region_condition = {"$and":[{ "$ne": ["$$region_data.products", []]}]}
            if filters.get("Region",[]):
                region_condition["$and"].append({"$setIsSubset": [ ["$$region_data.opp_owner_region"],filters.get("Region",)]})
            product_condition = { "$setIsSubset": [ ["$$products_data.correct_projection_name"],filters.get("Product",[])]} if filters.get("Product",[]) else True
            aggregate.extend([
                {
                    "$project": {
                        "_id": 0,
                        "date_range" : "$date_range",
                        "date_filter" : "$date_filter",
                        "quarter_range" : "$quarter_range",
                        "quarter_filer" : "$quarter_filer",
                        # "marketing_dependence_play" : "$marketing_dependence_play",
                        "marketing_dependence" : {
                            "$filter": {
                                "input": {
                                    "$map": {
                                        "input": "$marketing_dependence",
                                        "as": "md",
                                        'in':  {
                                            "group_level_account_name" : "$$md.group_level_account_name",
                                            "accounts" : "$$md.accounts",
                                            "marketing_touch_data" : "$$md.marketing_touch_data",
                                            "projection_products" : "$$md.projection_products",
                                            "marketing_dependence_calculation" : "$$md.marketing_dependence_calculation",
                                            "projection_sfdc_data" :{
                                                "$filter": {
                                                    "input": {
                                                        '$map': {
                                                            'input': "$$md.projection_sfdc_data",
                                                            'as': 'raw_region_data',
                                                            'in':  {
                                                                "group_account_name": "$$raw_region_data.group_account_name",
                                                                "opp_owner_region" : "$$raw_region_data.opp_owner_region",
                                                                "products" : {
                                                                    "$filter" : {
                                                                        "input": "$$raw_region_data.products",
                                                                        "as" : "products_data",
                                                                        "cond": product_condition
                                                                    }
                                                                }
                                                           }
                                                        }
                                                    },
                                                    "as": "region_data",
                                                    "cond": region_condition
                                                }
                                            }
                                        }
                                    }
                                },
                                "as": "account_data",
                                "cond": { "$anyElementTrue": "$$account_data.projection_sfdc_data" }
                            }
                        }
                    }
                }
            ])
            if distinct:
                aggregate.extend([
                    {"$unwind": "$marketing_dependence"},
                    {"$unwind": "$marketing_dependence.projection_sfdc_data"},
                    {"$unwind": "$marketing_dependence.projection_sfdc_data.products"},
                    {
                        '$group': {
                            '_id': None,
                            'distinctValues':{
                                '$addToSet': "$marketing_dependence.group_level_account_name" if "Account Name" in distinct else "$marketing_dependence.projection_sfdc_data.opp_owner_region" if "Region" in distinct else "$marketing_dependence.projection_sfdc_data.products.correct_projection_name"
                            }
                        }
                    },
                    {'$project' : {"_id":0,"distinctValues":1}}
                ])
            mongo_data = list(client["tata_sfdc_data"][self.marketing_dependency_collection].aggregate(aggregate))
        except Exception:
            print traceback.format_exc()
        return mongo_data

    def getExtractedRawData(self,client,qtr_series):
        try:
            mongo_data = []
            aggregate = []
            # if filters.get("Account Name",[]):
            #     aggregate.extend([
            #         {"$addFields": {"containsGroupNameInAccountFilter": {"$cond":[{"$setIsSubset": [["$group_level_account_name"], filters["Account Name"]]},True,False]}}},
            #         {"$match": {"containsGroupNameInAccountFilter":True}},
            #     ])
            aggregate.append(
                {
                    "$project":{
                        "sf_deals_products":{
                            "$arrayToObject": {
                                "$filter": {
                                    "input": { "$objectToArray": "$sf_deals_products" },
                                    "as": "deals_products",
                                    'cond': { "$setIsSubset": [["$$deals_products.k"],qtr_series]} if qtr_series else True
                                 }
                            }
                        },
                        "group_level_account_name" : 1,
                        "accounts" : 1,
                        "icp_fitment_data" : 1,
                        "projection_products" : 1,
                        "projection_products_regions" : 1,
                        "date_range" : 1,
                        "quarter" : 1,
                        "quarter_range" :1,
                        "_id":0
                    }
                }
            )
            mongo_data = list(client["tata_sfdc_data"][self.marketing_dependency_data_collection].aggregate(aggregate))
        except Exception: print traceback.format_exc()
        return mongo_data

    def storeMarketingDependence(self,instant,top_account_data,client,operation = "Insert"):
        dump_status = False
        try:
            if operation == "Set_marketing_dependence":
                client["tata_sfdc_data"][self.marketing_dependency_collection].update({"user_id":str(instant["userId"])}, {
                    "user_id" : str(instant["userId"]),
                    "email_id" : instant["email"],
                    "username" : instant["username"],
                    "timestamp" : str(int(time.time()*1000)),
                    "date_range" : top_account_data["date_range"],
                    "date_filter" : top_account_data["date_filter"],
                    "quarter_range" : top_account_data["quarter_range"],
                    "quarter_filer" : top_account_data["quarter_filer"],
                    "marketing_dependence" : top_account_data["marketing_dependence"]
                }, upsert = True)
                print(instant["userId"], ":==>> data updated in mongo!")
        except Exception:
           print (traceback.format_exc())
        dump_status = True
        return dump_status

    def get_marketing_campaign_mapping(self,account_data,client):
        campaign = list(client["tata_sfdc_data"]["MarketingTouch"].find({'sfdc_id':{'$in':[each_account['sfdc_id'] for each_account in account_data["accounts"]]}},{'Campaign Name':1,'_id':0}))
        account_data['marketing_touch_data'] = list(set([each['Campaign Name'] for each in campaign if each.get('Campaign Name','')]))
    
    def set_filter(self,instant,marketing_dependency_data,client):
        account_name,region_name,product_name,category = [],[],[],[]
        date_range = []
        try:
            account_name = self.mongoQuery(instant,{
                "Region": instant.get("filters",{}).get("Region",[]),
                "Product": instant.get("filters",{}).get("Product",[])
            },["Account Name"],{},client)
            region_name = self.mongoQuery(instant,{
                "Account Name": instant.get("filters",{}).get("Account Name",[]),
                "Product": instant.get("filters",{}).get("Product",[])
            },["Region"],{},client)
            product_name = self.mongoQuery(instant,{
                "Region": instant.get("filters",{}).get("Region",[]),
                "Account Name": instant.get("filters",{}).get("Account Name",[])
            },["Product"],{},client)
            mongo_data = client["tata_sfdc_data"][self.marketing_dependency_collection].find_one({"user_id" : str(instant["userId"])})
            date_filter = mongo_data["date_filter"]
            date_range = mongo_data["date_range"]
            quarter_range = mongo_data["quarter_range"]
            quarter_filer = mongo_data["quarter_filer"]
        except Exception:
            print traceback.format_exc()
        if account_name and "distinctValues" in account_name[0]:
            marketing_dependency_data["filters"]["Account Name"] = sorted(list(account_name[0]["distinctValues"]))
        if region_name and "distinctValues" in region_name[0]:
            marketing_dependency_data["filters"]["Region"] = sorted(list(region_name[0]["distinctValues"]))
        if product_name and "distinctValues" in product_name[0]:
            marketing_dependency_data["filters"]["Product"] = sorted(list(product_name[0]["distinctValues"]))
        marketing_dependency_data["Date"] = [self.getDate(date_filter[0],True,True),self.getDate(date_filter[1],True,True)]
        marketing_dependency_data["DateRange"] = [date_range[0],date_range[1]]
        marketing_dependency_data["Quarter"] = quarter_filer
        marketing_dependency_data["QuarterRange"] = quarter_range
        # print "DATE :",marketing_dependency_data["Date"]
        # print "DATE Range:",marketing_dependency_data["DateRange"]
        # print "Quarter:",marketing_dependency_data["Quarter"]
        # print "Quarter Range:",marketing_dependency_data["QuarterRange"]

        # print "Filters:",marketing_dependency_data["filters"]

    def set_margin(self,instant,md_data,client):
        md_data["axis_values"] = {
            "x_axis": {"min":0,"max": max(client["tata_sfdc_data"][self.marketing_dependency_collection].distinct("marketing_dependence.marketing_dependence_calculation.no_of_4",{"user_id" : str(instant["userId"])}))},
            "y_axis": {"min":0,"max":4}
        }
        mongo_doc = list(client["tata_sfdc_data"][self.marketing_dependency_collection].aggregate([
            {"$match":{"user_id" : str(instant["userId"])}},
            {
                "$group":{
                    "_id":None,
                    "x_vals":{"$push":"$marketing_dependence.marketing_dependence_calculation.no_of_4"},
                    "y_vals":{"$push":"$marketing_dependence.marketing_dependence_calculation.marketing_dependence_index"}
                }
            }
        ]))
        x_vals = mongo_doc[0]["x_vals"]
        y_vals = mongo_doc[0]["y_vals"]
        md_data["coordinate_values"] = {
            "x_axis": [percentile(x_vals,20), percentile(x_vals,80)],
            "y_axis": [percentile(y_vals,20), percentile(y_vals,80)]
        }

    def check_user_specific_marketing_data(self,instant,client,last_data_updated_timestamp):
        data_valid = False
        try:
            return_data = client["tata_sfdc_data"][self.marketing_dependency_collection].find_one({"user_id" : str(instant["userId"])})
            if return_data and int(return_data["timestamp"]) >= int(last_data_updated_timestamp): data_valid = True
        except Exception:
            print traceback.format_exc()
        return return_data,data_valid
    
    def get_marketing_data_timestamp(self,client):
        try:
            timestamp = client["tata_sfdc_data"][self.marketing_dependency_data_collection].find_one({})["timestamp"]
        except Exception: print traceback.format_exc()
        return timestamp
