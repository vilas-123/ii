import json
import gearman
import numpy as np
import pandas as pd
from pymongo import MongoClient
from unidecode import unidecode
from collections import OrderedDict
from socketIO_client import SocketIO
from tqdm import tqdm
import traceback
socketIO = SocketIO('localhost', 9054, transports=['websocket'])

class Helper(object):
    def __init__(self):
        super(Helper,self).__init__()
        print "LOADED HELPER"

    def get_sfdc_products_icp_data(self,account,diary):
        diary["marketing_dependence_raw"][account["group_level_account_name"]] = {}
        diary["marketing_dependence_raw"][account["group_level_account_name"]]["sf_deals_products"] = {}
        diary["marketing_dependence_raw"][account["group_level_account_name"]]["icp_fitment_data"] = {}
        for each_account in account["accounts"]:
            # print ">>",account["group_level_account_name"]," ::: ",each_account["sfdc_name"]
            diary["marketing_dependence_raw"][account["group_level_account_name"]]["sf_deals_products"][each_account["sfdc_id"]] = list(self.sfdc_db["SFDeals"].aggregate([
                {"$match":{
                    "AccountId":each_account["sfdc_id"],
                    "CreatedDate":{"$gt": "2017-04-01T16:55:04.000+0000"},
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
            diary["marketing_dependence_raw"][account["group_level_account_name"]]["icp_fitment_data"][each_account["sfdc_id"]] = self.get_icp_fitment_data(each_account["sfdc_id"])

            # print "SEGMENT :",diary["marketing_dependence_raw"][account["group_level_account_name"]]["icp_fitment_data"][each_account["sfdc_id"]].get("segment")

    def preoperation_on_sfdc_products(self, account,diary):
        """
        This function is for mapping owner region with given 5 categories,
        and merge the common products for different regions
        """
        diary["marketing_dependence"][account["group_level_account_name"]] = {}
        diary["marketing_dependence_raw"][account["group_level_account_name"]]["all_regions"] = []
        diary["marketing_dependence_raw"][account["group_level_account_name"]]["sfdc_products_data"] = []
        sf_deals_products = sum(diary["marketing_dependence_raw"][account["group_level_account_name"]]["sf_deals_products"].values(),[])
        final_result = []
        for each_product in sf_deals_products:
            if each_product["opp_owner_region"]:
                each_product["opp_owner_region"] = self.region_mapping[each_product["opp_owner_region"]]
                if each_product["opp_owner_region"] not in diary["marketing_dependence_raw"][account["group_level_account_name"]]["all_regions"]:
                    diary["marketing_dependence_raw"][account["group_level_account_name"]]["all_regions"].append(each_product["opp_owner_region"])
                final_result.append(each_product)
        # print "all_regions : ",diary["marketing_dependence_raw"][account["group_level_account_name"]]["all_regions"]
        if final_result:
            df_groups = pd.DataFrame(final_result).groupby("opp_owner_region")
            for grp_name,grp_data in df_groups:
                product_dict = {}
                region_dict = OrderedDict()
                product_data = grp_data.to_dict(orient = 'records')
                region_dict["opp_owner_region"] = grp_name
                for prod_dict in product_data:
                    for p_dict in prod_dict["product_list"]:
                        sfdc_product_name = p_dict["sfdc_product_name"]
                        if sfdc_product_name in product_dict:
                            product_dict[sfdc_product_name]["sfdc_product_data"].extend(p_dict["sfdc_product_data"])
                            stages = product_dict[sfdc_product_name]["sfdc_product_stages"]
                            product_dict[sfdc_product_name]["sfdc_product_stages"] = list(set(stages + p_dict["sfdc_product_stages"]))
                        else:
                            product_dict[sfdc_product_name] = p_dict
                region_dict["product_list"] = list(map(lambda (k,v): v ,product_dict.items()))
                diary["marketing_dependence_raw"][account["group_level_account_name"]]["sfdc_products_data"].append(region_dict)

    def get_projection_products_data(self,account,diary):
        diary["marketing_dependence_raw"][account["group_level_account_name"]]["projection_products"] = list(self.sfdc_db["marketing_dependence_projection"].find({"account_name" : account["group_level_account_name"]},{"_id":0}))
        diary["marketing_dependence_raw"][account["group_level_account_name"]]["projection_products_regions"] = list(self.sfdc_db["marketing_dependence_projection"].distinct("sales_region",{"account_name" : account["group_level_account_name"]}))
        # print "projection regions :",diary["marketing_dependence_raw"][account["group_level_account_name"]]["projection_products_regions"]

    def get_correct_projections_name(self,sfdc_product_name):
        correct_projections_name = ""
        product_name_mapped = [d['projection'] for d in self.sfdc_mapped_to_projection if d['sfdc_product_name'].lower()==sfdc_product_name.lower()]
        if product_name_mapped:
            correct_projections_name = unidecode(product_name_mapped[0])
        # if not correct_projections_name:
        #     print "sfdc_product_name PROJECT NOT PRESENT :",sfdc_product_name
        return correct_projections_name

    def get_icp_fitment_data(self, sfdc_id):
        icp_fitment_data = {}
        icp_fitment = self.sfdc_db["icp_fitment"].find_one({"sfdc_id":sfdc_id},{"_id":0})
        if not icp_fitment:
            icp_fitment_backend = self.sfdc_db["icp_fitment_backend"].find_one({"sfdc_id":sfdc_id},{"_id":0})
            if icp_fitment_backend:
                icp_fitment_data = icp_fitment_backend
        else:
            icp_fitment_data = icp_fitment
        return icp_fitment_data

    def modify_product_data(self,product_dict):
        product_data = []
        for sfdc_dict in product_dict["sfdc_product_data"]:
            sfdc_dict["product_stage"] = unidecode(sfdc_dict["product_stage"])
            product_data.append(sfdc_dict)
        return product_data

    def get_stage_and_rating(self,stages):
        mapped_stages = []
        selected_stage = ""
        rating = 0
        for stage in stages:
            mapped_stages.extend(list(self.sfdc_db["marketing_dependence_opportunity_status"].find({"sfdc_opportunity_stage":stage.lower()},{"_id":0,"our_stage":1,"rating":1})))
        if mapped_stages:
            mapped_stages = sorted(mapped_stages, key = lambda x : x["rating"])
            selected_stage = list(map(lambda x : x["our_stage"],mapped_stages ))[0]
            rating = int(list(map(lambda x : x["rating"],mapped_stages))[0])
        else:
            selected_stage = "Ignore"
            rating = 4
        return selected_stage, rating

    def get_segment_to_pick(self,icp_account):
        segment = ""
        if icp_account:
            if icp_account["segment"].lower() in ["enterprise","gvs","next - gen"]:
                segment = "Enterprise"
            if icp_account['segment'].lower() in ["mes"]:
                segment = "MES"
            if icp_account['segment'].lower() in ["service provider"] and icp_account['execution_type'].upper() in ['SUGGESTED FITMENT']:
                segment = "SP -Telco"
            elif icp_account['segment'].lower() in ["service provider"] and icp_account['execution_type'].upper() in ['RULE BASED FITMENT CALCULATION']:
                segment = "SP- Non Telco"
        return segment

    def get_projection_score(self, correct_projection_name, projection_products):
        projection_score = 0
        fy_20 = 0
        for each in projection_products:
            if correct_projection_name == each["product"]:
                    projection_score =  1
                    fy_20 =  each["total_fy20"]
                    break
        return projection_score,fy_20

    def get_region_projection_products(self, region_name, projection_list):
        filtered_projections = []
        if region_name in ["America"]:
            region_name == "Americas"
        filtered_projections = list(filter(lambda p : p["sales_region"].lower() == region_name.lower(), projection_list))
        return filtered_projections

    def get_mapped_region_product_dict(self,account):
        region_product_dict = OrderedDict()
        region_product_dict["group_account_name"] = account["group_level_account_name"]
        region_product_dict["opp_owner_region"] = ""
        region_product_dict["products"] = []
        return region_product_dict

    def get_product_dict(self,each_correct_proj,account,diary,projection_products):
        prod_dict = OrderedDict()
        prod_dict["sfdc_product_name"] = each_correct_proj.get("sfdc_product_name",[])
        prod_dict["sfdc_product_data"] = each_correct_proj.get("sfdc_product_data",[])
        prod_dict["correct_projection_name"] = each_correct_proj["correct_projection_name"]
        prod_dict["stages"] = each_correct_proj.get("stages",[])
        prod_dict["selected_stage"],prod_dict["sfdc_score"] = self.get_stage_and_rating(each_correct_proj.get("stages",[]))
        prod_dict["projection_score"], prod_dict["projection_fy_20"] = self.get_projection_score(each_correct_proj["correct_projection_name"],projection_products)
        prod_dict["icp_fitment"] = self.get_icp_fitment_score(each_correct_proj.get("sfdc_product_name",[]),each_correct_proj["correct_projection_name"],account,diary)
        prod_dict["icp_fit_and_sfdc_score"] = prod_dict["icp_fitment"] * prod_dict["sfdc_score"]
        prod_dict["icp_fit_and_projection"] = prod_dict["icp_fitment"] * prod_dict["projection_score"]
        return prod_dict

    def get_projections_product_not_present_in_sfdc(self, mapped_region_products, projection_products,account,diary):
       rem_product_data = []
       projection_product_names = [p["product"] for p in projection_products]
       remaining_products = list(set(projection_product_names).difference(set(mapped_region_products)))
       if remaining_products:
           for prod in remaining_products:
                prod_dict = self.get_product_dict({"correct_projection_name":prod},account,diary,projection_products)
                if prod_dict["projection_score"]:
                    rem_product_data.append(prod_dict)
       return rem_product_data

    def get_projections_region_not_present_in_sfdc(self,account,mapped_projection_regions,diary):
        all_regions = diary["marketing_dependence_raw"][account["group_level_account_name"]]["all_regions"]
        all_projection_regions = diary["marketing_dependence_raw"][account["group_level_account_name"]]["projection_products_regions"]
        group_account_name = account["group_level_account_name"]
        new_products = []
        remaining_regions = list(set(all_projection_regions).difference(set(mapped_projection_regions)))
        if remaining_regions:
            # print "REMAINING REGIONS:",remaining_regions
            # print "ACCOUNT :",json.dumps(account,indent =4)
            for region in remaining_regions:
                region_product_dict = OrderedDict()
                projection_products = self.get_region_projection_products(region,diary["marketing_dependence_raw"][account["group_level_account_name"]]["projection_products"])
                region_product_dict["opp_owner_region"] = region
                region_product_dict["group_account_name"] = group_account_name
                region_product_dict["products"] = []
                for prod in projection_products:
                    prod_dict = self.get_product_dict({"correct_projection_name":prod["product"]},account,diary,projection_products)
                    if prod_dict["projection_score"]:
                        region_product_dict["products"].append(prod_dict)
                new_products.append(region_product_dict)
        return new_products

    def get_totalFY(self,list_dicts):
       total_fy = 0.0
       try:
           total_fy_values = [d['total_fy20'] for d in list_dicts]
           total_fy = sum(total_fy_values)
       except Exception:
           print traceback.format_exc()
       return total_fy

    def merge_products_on_correct_projection_name(self, company_products_list):
        df_groups = pd.DataFrame(company_products_list).groupby("correct_projection_name")
        correct_projection_data = []
        for grp_name,grp_data in df_groups:
            projection_data = grp_data.to_dict(orient = 'records')
            if projection_data:
                product_dict = OrderedDict()
                product_dict["sfdc_product_name"] = []
                product_dict["sfdc_product_data"] = []
                product_dict["correct_projection_name"] = grp_name
                product_dict["stages"] = []
                for projection_dict in projection_data:
                    if projection_dict["sfdc_product_name"] in ["Other", "Others"]:
                        projection_dict["sfdc_product_name"] = "Others"
                    product_dict["sfdc_product_name"].append(projection_dict["sfdc_product_name"])
                    product_dict["sfdc_product_data"].extend(projection_dict["sfdc_product_data"])
                    product_dict["stages"].extend(projection_dict["stages"])
                product_dict["stages"] = list(set(product_dict["stages"]))
                product_dict["sfdc_product_name"] = list(set(product_dict["sfdc_product_name"]))
                correct_projection_data.append(product_dict)
        return correct_projection_data

    def get_region_mapped_products(self,account,region_dict,diary,correct_projections_names):
        products = []
        products_ = []
        for product_dict in region_dict["product_list"]:
            if product_dict["sfdc_product_name"] and product_dict["sfdc_product_name"] != None:
                temp_product_dict = {}
                temp_product_dict["sfdc_product_name"] = unidecode(product_dict["sfdc_product_name"])
                temp_product_dict["sfdc_product_data"] = self.modify_product_data(product_dict)
                temp_product_dict["correct_projection_name"] = self.get_correct_projections_name(temp_product_dict["sfdc_product_name"])
                if temp_product_dict["correct_projection_name"] and temp_product_dict["correct_projection_name"] not in correct_projections_names:
                    correct_projections_names.append(temp_product_dict["correct_projection_name"])
                temp_product_dict["stages"] = [unidecode(stage) for stage in product_dict["sfdc_product_stages"]]
                products_.append(temp_product_dict)
        products = self.merge_products_on_correct_projection_name(products_)
        return products

    def get_sfdc_projection_mapping(self,account,diary):
        diary["marketing_dependence"][account["group_level_account_name"]]["company_data"] = OrderedDict()
        diary["marketing_dependence"][account["group_level_account_name"]]["company_data"]["accounts"] = account["accounts"]
        diary["marketing_dependence"][account["group_level_account_name"]]["company_data"]["radius"] = self.get_totalFY(diary["marketing_dependence_raw"][account["group_level_account_name"]]["projection_products"])
        diary["marketing_dependence"][account["group_level_account_name"]]["company_data"]["data"] = []
        #diary["marketing_dependence_raw"][account["group_level_account_name"]]["company_data"]["sfdc_projection_mapping"] = []
        mapped_projections_regions = []
        for region_dict in diary["marketing_dependence_raw"][account["group_level_account_name"]]["sfdc_products_data"]:
            correct_projections_names = []
            region_product_dict = self.get_mapped_region_product_dict(account)
            region_product_dict["opp_owner_region"] = unidecode(region_dict["opp_owner_region"])
            projection_products = self.get_region_projection_products(region_product_dict["opp_owner_region"],diary["marketing_dependence_raw"][account["group_level_account_name"]]["projection_products"])
            if region_product_dict["opp_owner_region"] not in mapped_projections_regions:
                mapped_projections_regions.append(region_product_dict["opp_owner_region"])
            products = self.get_region_mapped_products(account,region_dict,diary,correct_projections_names)
            for each_correct_proj in products:
                if each_correct_proj["correct_projection_name"] :
                    each_correct_proj = self.get_product_dict(each_correct_proj,account,diary,projection_products)
                    if each_correct_proj["projection_score"]:
                        region_product_dict["products"].append(each_correct_proj)
            missed_products = self.get_projections_product_not_present_in_sfdc(correct_projections_names,projection_products,account,diary)
            if missed_products:
                # print account["group_level_account_name"]," :: ",region_product_dict["opp_owner_region"]," ::: PRODUCTS NOT PRESENTS IN REGION"
                region_product_dict["products"].extend(missed_products)
            diary["marketing_dependence"][account["group_level_account_name"]]["company_data"]["data"].append(region_product_dict)
        missed_region_products = self.get_projections_region_not_present_in_sfdc(account,mapped_projections_regions,diary)
        if missed_region_products:
            # print account["group_level_account_name"]," :: ","REGION NOT PRESENTS"
            diary["marketing_dependence"][account["group_level_account_name"]]["company_data"]["data"].extend(missed_region_products)
        diary["marketing_dependence"][account["group_level_account_name"]]["company_data"] = self.get_final_score_calculations(diary["marketing_dependence"][account["group_level_account_name"]]["company_data"])

    def storeMarketingDependence(self,resp_obj):
        dump_status = False
        source_collection = self.sfdc_db["marketing_dependence"]
        for group_level_account_name,market_dict in resp_obj['marketing_dependence'].items():
             try:
                 query_dict = {"group_level_account_name":group_level_account_name}
                 market_dict["group_level_account_name"] = group_level_account_name
                 source_collection.update(query_dict, market_dict, upsert = True)
                 print(market_dict["group_level_account_name"], ":==>> data updated in mongo!")
             except Exception:
                print traceback.format_exc()
        dump_status = True
        return dump_status

    def get_final_score_calculations(self,company_data):
        all_region_products = []
        sum_icp_fit_and_sfdc = 0
        sum_icp_fit_and_projection = 0
        no_of_4 = 0
        for region_dict in company_data["data"]:
            all_region_products.extend(region_dict["products"])
        for each_product in all_region_products:
            sum_icp_fit_and_sfdc += each_product["icp_fit_and_sfdc_score"]
            sum_icp_fit_and_projection += each_product["icp_fit_and_projection"]
            if each_product["sfdc_score"] == 4:
                no_of_4 += 1
        company_data["sum_icp_fitment_and_sdfc_score"] = sum_icp_fit_and_sfdc
        company_data["products_with_icp_and_projection"] = sum_icp_fit_and_projection
        company_data["no_of_4"] = no_of_4
        if sum_icp_fit_and_projection == 0:
            company_data["final_score"] = 0
        else:
            company_data["final_score"] = sum_icp_fit_and_sfdc/float(sum_icp_fit_and_projection)
        return company_data

    def get_icp_fitment_score(self,sfdc_product_name_list,correct_projection_name,account,diary):
        sfdc_product_name_dicts = []
        sfdc_product_name_list_not_mapped = []
        final_icp_rating = 0
        product_rating_list = []
        group_level_account_name = account["group_level_account_name"]
        func =""
        if not sfdc_product_name_list and correct_projection_name:
            func = "PROJECTION"
            sfdc_product_name_dicts = [d for d in self.icp_mapped_to_projection if d["projections"]==correct_projection_name]
            # print "REVERSE MAPPING :: sfdc_product_name_dicts :",json.dumps(sfdc_product_name_dicts)
        else :
            func = "SFDC_PRODUCT"
            for sfdc_product_name in sfdc_product_name_list:
                if sfdc_product_name:
                    for each in self.sfdc_mapping_icp_json:
                        if each["SFDC Product Name"] and unidecode(each["SFDC Product Name"]).lower() == sfdc_product_name.lower():
                            sfdc_product_name_dicts.append(each)
                            break
                    else:
                        sfdc_product_name_list_not_mapped.append(sfdc_product_name)
            # print "SFDC MAPPING :: sfdc_product_name_dicts :",json.dumps(sfdc_product_name_dicts)
        prior_product_name_list = []
        prior_product_name_list_icp_accounts = []
        non_icp_mapped_sfdc_products = []
        for prior_product in sfdc_product_name_dicts:
            try:
                for icp_account in diary["marketing_dependence_raw"][group_level_account_name]["icp_fitment_data"].values():
                    if func == "SFDC_PRODUCT":
                        segment_to_pick = self.get_segment_to_pick(icp_account)
                        prior_product_name = prior_product[segment_to_pick] if segment_to_pick else ""
                    else:
                        if prior_product['segment'].lower() == self.get_segment_to_pick(icp_account).lower():
                            segment_to_pick = self.get_segment_to_pick(icp_account)
                            prior_product_name = prior_product['icp_name'] if prior_product.get('icp_name','') else ""
                        else:continue
                    if prior_product_name:
                        prior_product_name_list.append(prior_product_name)
                        icp_rating = 0
                        for product,product_dict in icp_account["response"]["product_propensity_grid"].items():
                            if product.lower() == prior_product_name.lower():
                                prior_product_name_list_icp_accounts.append(prior_product_name)
                                if segment_to_pick in ['MES','SP -Telco']:
                                    icp_rating = 1 if product_dict["color"] == "green" else 0
                                elif segment_to_pick in ['SP- Non Telco','Enterprise']:
                                    icp_rating = 1 if product_dict["icp_rating"] > 1 else 0
                                break
                        product_rating_list.append(icp_rating)
                    else:
                        non_icp_mapped_sfdc_products.append(prior_product['SFDC Product Name'])
                if product_rating_list and max(product_rating_list) == 1: break
            except Exception as e:
                print "Error in fitmentFromProjection",traceback.format_exc()
        if not prior_product_name_list: product_rating_list.append(1)
        if product_rating_list:final_icp_rating = max(product_rating_list)
        return final_icp_rating

    def fmtEmits(self,instant, response, job_type):
        data_to_send = {
            "socket_id" : instant["socket_id"]
        }
        if job_type == "get_marketing_dependence_data":
            data_to_send["request_type"] = "get_marketing_dependence_data"
            data_to_send["dependency_data"] = response
        self.uiEmits(instant,data_to_send)

    def uiEmits(self,instant,data_to_send):
        socketIO.emit("marketing_dependency_call", data_to_send)
        # print json.dumps(data_to_send,indent =4)
        print "USER DATA EMITTED"

class MarketingDependence(Helper):
    def __init__(self):
        super(MarketingDependence,self).__init__()
        self.client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        self.sfdc_db = self.client["tata_sfdc_data"]
        self.coverage_db = self.client["coverage_status"]
        self.gm_client = gearman.GearmanClient(["localhost:4730"])
        self.gm_worker = gearman.GearmanWorker(["localhost:4730"])
        with open("propensity/data/sfdc_products_mapped_to_icp_5_july.json","r") as rf:
            self.sfdc_mapping_icp_json = json.load(rf)
        with open("opportunity/region_mapping.json","r") as rf:
            self.region_mapping = json.load(rf)
        with open('marketing_dependence/input/SFDC_mapped_to_Projection.json') as sfdc_mapped_to_projection:
            self.sfdc_mapped_to_projection = json.load(sfdc_mapped_to_projection)
        with open('marketing_dependence/input/ICP_Mapped_to_Projection.json') as icp_mapped_to_projection:
            self.icp_mapped_to_projection = json.load(icp_mapped_to_projection)
        self.request_type = {
            "get_marketing_dependence_data" : self.getMarketingDependenceData,
            "backend_interface" : self.backendInterface
        }
        self.gm_worker.register_task("marketing_dependency_call", self.mainInterface)

    def calculateMarketingDependence(self,diary):
        print "CALCULATING MARKETING DEPENDENCY"
        for index, each_account in enumerate(tqdm(diary["accounts"])):
            self.get_sfdc_products_icp_data(each_account,diary)
            self.preoperation_on_sfdc_products(each_account,diary)
            self.get_projection_products_data(each_account,diary)
            self.get_sfdc_projection_mapping(each_account,diary)
        self.storeMarketingDependence(diary)

    def getAccounts(self,unique_id,diary):
        accounts ={}
        print "GETTING ACCOUNTS"
        mongo_data = self.coverage_db["asmi_user_request_collection"].find_one({"unique_id":unique_id},{"_id":0})
        for index, each in enumerate(tqdm(mongo_data['SFAccounts'] + mongo_data['ASMIAccounts'])):
            if each["SFAccounts_Id"] not in diary["account_ids"] and each["SFAccounts_Id"] in mongo_data["SFAccounts_mapped"]:
                marketing_dependence_mongo_data = self.sfdc_db["marketing_dependence_company_mapping"].find_one({"account_name": each["SFAccounts_Name"]},{"_id":0,"group_level_account_name":1})
                if marketing_dependence_mongo_data:
                    diary["account_ids"].append(each["SFAccounts_Id"])
                    accounts.setdefault(marketing_dependence_mongo_data["group_level_account_name"],{
                        "group_level_account_name" : marketing_dependence_mongo_data["group_level_account_name"],
                        "accounts" : []
                        })["accounts"].append({"sfdc_id" : each["SFAccounts_Id"],"sfdc_name" : each["SFAccounts_Name"]})
        diary["accounts"] = accounts.values()

    def backendInterface(self,instant):
        diary = {
            "accounts" : [],
            "account_ids" : [],
            "marketing_dependence" : {},
            "marketing_dependence_raw" : {}
        }
        unique_id = instant["unique_id"]
        self.getAccounts(unique_id,diary)
        self.calculateMarketingDependence(diary)
        print "DONE WITH THE JOB"

    def getMarketingDependenceData(self,instant):
        data_dict = {}
        final_list = []
        match_condition = {}
        try:
            if instant.get("filters",{}).get("Account Name",[]):
                match_condition = {"group_level_account_name":{"$in": instant["filters"]["Account Name"]}}
            mongo_data = self.sfdc_db["marketing_dependence"].find(match_condition,{"_id":0})
            if mongo_data:
                for record in mongo_data:
                    temp = {}
                    temp["label"] = record['group_level_account_name']
                    temp["x"] = record.get('company_data',{}).get('no_of_4',0)
                    temp["y"] = round(record.get('company_data',{}).get('final_score',0.0),4)
                    temp["r"] = round(record.get('company_data',{}).get('radius',0.0) * 2,4)
                    temp['tooltip'] = OrderedDict()
                    temp['tooltip']['Account Name'] = record['group_level_account_name']
                    temp['tooltip']['No of 4\'s'] = record.get('company_data',{}).get('no_of_4',0)
                    temp['tooltip']['Marketing Dependency Index'] = round(record.get('company_data',{}).get('final_score',0.0),4)
                    temp["tooltip"]["Projection Score"] = round(record.get('company_data',{}).get('radius',0.0),4)
                    final_list.append(temp)
        except Exception:
            print traceback.format_exc()
        final_list = sorted(final_list, key=lambda x: x.get("x",0) + x.get("y",0), reverse=True)
        data_dict["top_accounts"] = final_list
        data_dict["filters"] = {
            "Account Name": sorted(self.sfdc_db["marketing_dependence"].distinct("group_level_account_name"))
            }

        data_dict["axis_values"] = {
            "x_axis": {"min":0,"max": max(self.sfdc_db["marketing_dependence"].distinct("company_data.no_of_4"))},
            "y_axis": {"min":0,"max":4}
            }

        mongo_doc = list(self.sfdc_db["marketing_dependence"].aggregate([
            {"$group":{
                "_id":None,
                "x_vals":{"$push":"$company_data.no_of_4"},
                "y_vals":{"$push":"$company_data.final_score"}
                }}
            ]))
        x_vals = mongo_doc[0]["x_vals"]
        y_vals = mongo_doc[0]["y_vals"]
        data_dict["coordinate_values"] = {
            "x_axis": [np.percentile(x_vals,20), np.percentile(x_vals,80)],
            "y_axis": [np.percentile(y_vals,20), np.percentile(y_vals,80)]
            }
        for i, each in enumerate(final_list):
            if i >= 10:
                each["label"] = ""
        self.fmtEmits(instant,data_dict,"get_marketing_dependence_data")
        return ""

    def mainInterface(self,_,gd):
        print "CALL RECIVED"
        instant = json.loads(gd.data)
        print ("REQUEST TYPE :",instant['request_type'])
        self.request_type[instant['request_type']](instant)
        print "DONE WITH THE JOB"
        return ""

if __name__ == "__main__":
    MarketingDependence().gm_worker.work()
    #MarketingDependence().backendInterface({"unique_id":"0tLKSDmUl5-sGNABAAAV__397__1562743144499"})
