import json
import time
import gearman
import datetime
import traceback
import numpy as np
import pandas as pd
from tqdm import tqdm
import multiprocessing
from unidecode import unidecode
from pymongo import MongoClient
from collections import OrderedDict
from socketIO_client import SocketIO
socketIO = SocketIO('localhost', 9054, transports=['websocket'])

class Helper(object):
    def __init__(self):
        super(Helper,self).__init__()
        print "LOADED HELPER"

    def mongoQuery(self,instant,filters,distinct,marketing_dependency_data,client):
        mongo_data = []
        try:
            aggregate = [{"$match":{"user_id" : str(instant["userId"])}}]
            if filters.get("Account Name",[]):
                aggregate.append({
                    "$project": {
                        "date_range" : "$date_range",
                        "marketing_dependence" : {
                            "$filter": {
                                "input": "$marketing_dependence",
                                "as": "md",
                                "cond": { "$setIsSubset": [["$$md.group_level_account_name"],filters["Account Name"]]}
                            }
                        }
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
                        "marketing_dependence" : {
                            "$filter": {
                                "input": {
                                    "$map": {
                                        "input": "$marketing_dependence",
                                        "as": "md",
                                        'in':  {
                                            "radius" : "$$md.radius",
                                            "no_of_4" : "$$md.no_of_4",
                                            "accounts" : "$$md.accounts",
                                            "region_name" : "$$md.region_name",
                                            "product_name" : "$$md.product_name",
                                            "intent_status" : "$$md.intent_status",
                                            "marketing_dependence_index" : "$$md.marketing_dependence_index",
                                            "products_with_icp_and_projection" : "$$md.products_with_icp_and_projection",
                                            "group_level_account_name" : "$$md.group_level_account_name",
                                            "sum_icp_fitment_and_sfdc_score" : "$$md.sum_icp_fitment_and_sfdc_score",
                                            "data" :{
                                                "$filter": {
                                                    "input": {
                                                        '$map': {
                                                            'input': "$$md.data",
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
                                "cond": { "$anyElementTrue": "$$account_data.data" }
                            }
                        }
                    }
                }
            ])
            if distinct:
                aggregate.extend([
                    {"$unwind": "$marketing_dependence"},
                    {"$unwind": "$marketing_dependence.data"},
                    {"$unwind": "$marketing_dependence.data.products"},
                    {
                        '$group': {
                            '_id': 'null',
                            'distinctValues':{
                                '$addToSet': "$marketing_dependence.group_level_account_name" if "Account Name" in distinct else "$marketing_dependence.data.opp_owner_region" if "Region" in distinct else "$marketing_dependence.data.products.correct_projection_name"
                            }
                        }
                    },
                    {'$project' : {"_id":0,"distinctValues":1}}
                ])
            mongo_data = list(client["tata_sfdc_data"][self.marketing_dependency_collection].aggregate(aggregate))
        except Exception:
            print traceback.format_exc()
        return mongo_data

    def get_sfdc_products_icp_data(self,account,account_data,client,instant):
        for each_account in account["accounts"]:
            # print ">>",account["group_level_account_name"]," ::: ",each_account["sfdc_name"]
            account_data["marketing_dependence_raw"]["sf_deals_products"][each_account["sfdc_id"]] = list(client["tata_sfdc_data"]["SFDeals"].aggregate([
                {"$match":{
                    "AccountId":each_account["sfdc_id"],
                    "CreatedDate": {"$gte": instant["filters"]["Date"][0] , "$lte": instant["filters"]["Date"][1]} if instant.get("filters",{}).get("Date",[]) else {"$gte": self.starting_data, "$lte": self.getDate("",False)},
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
            account_data["marketing_dependence_raw"]["icp_fitment_data"][each_account["sfdc_id"]] = self.get_icp_fitment_data(each_account["sfdc_id"],client)

    def get_icp_fitment_data(self, sfdc_id,client):
        icp_fitment = client["tata_sfdc_data"]["icp_fitment"].find_one({"sfdc_id":sfdc_id},{"_id":0})
        if not icp_fitment:
            icp_fitment = client["tata_sfdc_data"]["icp_fitment_backend"].find_one({"sfdc_id":sfdc_id},{"_id":0})
        if not icp_fitment: icp_fitment = {}
        return icp_fitment

    def preoperation_on_sfdc_products(self,account,account_data,client,instant):
        """
        This function is for mapping owner region with given 5 categories,
        and merge the common products for different regions
        """
        sf_deals_products = sum(account_data["marketing_dependence_raw"]["sf_deals_products"].values(),[])
        final_result = []
        for each_product in sf_deals_products:
            if each_product["opp_owner_region"]:
                each_product["opp_owner_region"] = self.region_mapping[each_product["opp_owner_region"]]
                if each_product["opp_owner_region"] not in account_data["marketing_dependence_raw"]["all_regions"]:
                    account_data["marketing_dependence_raw"]["all_regions"].append(each_product["opp_owner_region"])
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
                account_data["marketing_dependence_raw"]["sfdc_products_data"].append(region_dict)

    def get_projection_products_data(self,account,account_data,client,instant):
        account_data["marketing_dependence_raw"]["projection_products"] = list(client["tata_sfdc_data"]["marketing_dependence_projection"].find({"account_name" : account["group_level_account_name"]},{"_id":0}))
        account_data["marketing_dependence_raw"]["projection_products_regions"] = list(client["tata_sfdc_data"]["marketing_dependence_projection"].distinct("sales_region",{"account_name" : account["group_level_account_name"]}))

    def get_sfdc_projection_mapping(self,account,account_data,client,instant):
        mapped_projections_regions = []
        for region_dict in account_data["marketing_dependence_raw"]["sfdc_products_data"]:
            correct_projections_names = []
            region_product_dict = self.get_mapped_region_product_dict(account)
            region_product_dict["opp_owner_region"] = unidecode(region_dict["opp_owner_region"])
            projection_products = self.get_region_projection_products(region_product_dict["opp_owner_region"],account_data["marketing_dependence_raw"]["projection_products"])
            if region_product_dict["opp_owner_region"] not in mapped_projections_regions:
                mapped_projections_regions.append(region_product_dict["opp_owner_region"])
            products = self.get_region_mapped_products(account,region_dict,correct_projections_names)
            for each_correct_proj in products:
                if each_correct_proj["correct_projection_name"] :
                    each_correct_proj = self.get_product_dict(each_correct_proj,account,account_data,projection_products,client)
                    if each_correct_proj["projection_score"]:
                        region_product_dict["products"].append(each_correct_proj)
            missed_products = self.get_projections_product_not_present_in_sfdc(correct_projections_names,projection_products,account,account_data,client)
            if missed_products:
                # print account["group_level_account_name"]," :: ",region_product_dict["opp_owner_region"]," ::: PRODUCTS NOT PRESENTS IN REGION"
                region_product_dict["products"].extend(missed_products)
            if region_product_dict["products"]: account_data["marketing_dependence"]["data"].append(region_product_dict)
        missed_region_products = self.get_projections_region_not_present_in_sfdc(account,mapped_projections_regions,account_data,client)
        if missed_region_products:
            # print account["group_level_account_name"]," :: ","REGION NOT PRESENTS"
            account_data["marketing_dependence"]["data"].extend(missed_region_products)
        account_data["marketing_dependence"] = self.get_final_score_calculations(account_data["marketing_dependence"],account_data["marketing_dependence_raw"]["projection_products"],instant)

    def get_correct_projections_name(self,sfdc_product_name):
        correct_projections_name = ""
        product_name_mapped = [d['projection'] for d in self.sfdc_mapped_to_projection if d['sfdc_product_name'].lower()==sfdc_product_name.lower()]
        if product_name_mapped:
            correct_projections_name = unidecode(product_name_mapped[0])
        # if not correct_projections_name:
        #     print "sfdc_product_name PROJECT NOT PRESENT :",sfdc_product_name
        return correct_projections_name

    def modify_product_data(self,product_dict):
        product_data = []
        for sfdc_dict in product_dict["sfdc_product_data"]:
            sfdc_dict["product_stage"] = unidecode(sfdc_dict["product_stage"])
            product_data.append(sfdc_dict)
        return product_data

    def get_stage_and_rating(self,stages,client):
        mapped_stages = []
        selected_stage = ""
        rating = 0
        for stage in stages:
            mapped_stages.extend(list(client["tata_sfdc_data"]["marketing_dependence_opportunity_status"].find({"sfdc_opportunity_stage":stage.lower()},{"_id":0,"our_stage":1,"rating":1})))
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

    def get_product_dict(self,each_correct_proj,account,account_data,projection_products,client):
        prod_dict = OrderedDict()
        prod_dict["sfdc_product_name"] = each_correct_proj.get("sfdc_product_name",[])
        prod_dict["sfdc_product_data"] = each_correct_proj.get("sfdc_product_data",[])
        prod_dict["correct_projection_name"] = each_correct_proj["correct_projection_name"]
        prod_dict["stages"] = each_correct_proj.get("stages",[])
        prod_dict["selected_stage"],prod_dict["sfdc_score"] = self.get_stage_and_rating(each_correct_proj.get("stages",[]),client)
        prod_dict["projection_score"], prod_dict["projection_fy_20"] = self.get_projection_score(each_correct_proj["correct_projection_name"],projection_products)
        prod_dict["icp_fitment"],prod_dict['intent_status'] = self.get_icp_fitment_score(each_correct_proj.get("sfdc_product_name",[]),each_correct_proj["correct_projection_name"],account,account_data)
        prod_dict["icp_fit_and_sfdc_score"] = prod_dict["icp_fitment"] * prod_dict["sfdc_score"]
        prod_dict["icp_fit_and_projection"] = prod_dict["icp_fitment"] * prod_dict["projection_score"]
        return prod_dict

    def get_projections_product_not_present_in_sfdc(self, mapped_region_products, projection_products,account,account_data,client):
       rem_product_data = []
       projection_product_names = [p["product"] for p in projection_products]
       remaining_products = list(set(projection_product_names).difference(set(mapped_region_products)))
       if remaining_products:
           for prod in remaining_products:
                prod_dict = self.get_product_dict({"correct_projection_name":prod},account,account_data,projection_products,client)
                if prod_dict["projection_score"]:
                    rem_product_data.append(prod_dict)
       return rem_product_data

    def get_projections_region_not_present_in_sfdc(self,account,mapped_projection_regions,account_data,client):
        all_regions = account_data["marketing_dependence_raw"]["all_regions"]
        all_projection_regions = account_data["marketing_dependence_raw"]["projection_products_regions"]
        group_account_name = account["group_level_account_name"]
        new_products = []
        remaining_regions = list(set(all_projection_regions).difference(set(mapped_projection_regions)))
        if remaining_regions:
            # print "REMAINING REGIONS:",remaining_regions
            # print "ACCOUNT :",json.dumps(account,indent =4)
            for region in remaining_regions:
                region_product_dict = OrderedDict()
                projection_products = self.get_region_projection_products(region,account_data["marketing_dependence_raw"]["projection_products"])
                region_product_dict["opp_owner_region"] = region
                region_product_dict["group_account_name"] = group_account_name
                region_product_dict["products"] = []
                for prod in projection_products:
                    prod_dict = self.get_product_dict({"correct_projection_name":prod["product"]},account,account_data,projection_products,client)
                    if prod_dict["projection_score"]:
                        region_product_dict["products"].append(prod_dict)
                if region_product_dict["products"]: new_products.append(region_product_dict)
        return new_products

    def get_totalFY(self,list_dicts,instant = {}):
        region_filters = [d.strip().lower() for d in instant.get("filters",{}).get("Region",[])]
        product_filters = [d.strip().lower() for d in instant.get("filters",{}).get("Product",[])]
        total_fy = 0.0
        try:
             if region_filters:
               list_dicts =  [d for d in list_dicts if d['sales_region'].strip().lower() in region_filters]
             if product_filters:
               list_dicts =  [d for d in list_dicts if d['product'].strip().lower() in product_filters]
             total_fy_values = [d['total_fy20'] for d in list_dicts]
             total_fy = sum(total_fy_values)
        except Exception:
            print (traceback.format_exc())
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

    def get_region_mapped_products(self,account,region_dict,correct_projections_names):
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

    def get_final_score_calculations(self,company_data,projection_products,instant):
        region_name,product_name = [],[]
        all_region_products,intent_status = [],[]
        sum_icp_fit_and_sfdc = 0
        sum_icp_fit_and_projection = 0
        no_of_4 = 0
        for region_dict in company_data["data"]:
            all_region_products.extend(region_dict["products"])
            region_name.append(region_dict['opp_owner_region'])
        for each_product in all_region_products:
            intent_status.append(each_product["intent_status"])
            product_name.append(each_product['correct_projection_name'])
            sum_icp_fit_and_sfdc += each_product["icp_fit_and_sfdc_score"]
            sum_icp_fit_and_projection += each_product["icp_fit_and_projection"]
            if each_product["sfdc_score"] == 4: no_of_4 += 1
        company_data["marketing_dependence_index"] = sum_icp_fit_and_sfdc/float(sum_icp_fit_and_projection) if float(sum_icp_fit_and_projection)  else 0
        company_data["sum_icp_fitment_and_sfdc_score"] = sum_icp_fit_and_sfdc
        company_data["products_with_icp_and_projection"] = sum_icp_fit_and_projection
        company_data["no_of_4"] = no_of_4
        company_data["region_name"] = list(set(region_name))
        company_data["product_name"] = list(set(product_name))
        company_data["radius"] = self.get_totalFY(projection_products,instant)
        company_data['intent_status'] = self.sort_intent_status(intent_status)
        return company_data

    def get_icp_fitment_score(self,sfdc_product_name_list,correct_projection_name,account,account_data):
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
        product_intent_status = []
        for prior_product in sfdc_product_name_dicts:
            try:
                for icp_account in account_data["marketing_dependence_raw"]["icp_fitment_data"].values():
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
                                product_intent_status.append(icp_account["score_sheet"][product].get('intent_status','Unestablished'))
                                break
                        product_rating_list.append(icp_rating)
                    else:
                        non_icp_mapped_sfdc_products.append(prior_product['SFDC Product Name'])
                if product_rating_list and max(product_rating_list) == 1: break
            except Exception as e:
                print ("Error in fitmentFromProjection",traceback.format_exc())
        if not prior_product_name_list: product_rating_list.append(1)
        if product_rating_list:final_icp_rating = max(product_rating_list)
        intent_status = self.sort_intent_status(product_intent_status)
        return final_icp_rating,intent_status

    def sort_intent_status(self,intent_status_list):
        intent_status = 'Unestablished'
        re_priority_intent= [
                'Unestablished',
                'Researching (Low)',
                'Researching (High)',
                'Qualifying (Low)',
                'Qualifying (High)',
                'Engaging (Low)',
                'Engaging (High)',
                'Focusing (Low)',
                'Focusing (High)'
            ]
        try:
            intent_status_ = []
            if intent_status_list : intent_status_ = sorted(intent_status_list,key=lambda x: (re_priority_intent.index(x)), reverse=True)
            if intent_status_: intent_status =  intent_status_[0]
        except Exception as e:
            print traceback.format_exc(),e
        return intent_status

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

    def set_margin(self,instant,md_data,client):
        md_data["axis_values"] = {
            "x_axis": {"min":0,"max": max(client["tata_sfdc_data"][self.marketing_dependency_collection].distinct("marketing_dependence.no_of_4",{"user_id" : str(instant["userId"])}))},
            "y_axis": {"min":0,"max":4}
        }
        mongo_doc = list(client["tata_sfdc_data"][self.marketing_dependency_collection].aggregate([
            {"$match":{"user_id" : str(instant["userId"])}},
            {
            "$group":{
                "_id":None,
                "x_vals":{"$push":"$marketing_dependence.no_of_4"},
                "y_vals":{"$push":"$marketing_dependence.marketing_dependence_index"}
            }
        }]))
        x_vals = mongo_doc[0]["x_vals"]
        y_vals = mongo_doc[0]["y_vals"]
        md_data["coordinate_values"] = {
            "x_axis": [np.percentile(x_vals,20), np.percentile(x_vals,80)],
            "y_axis": [np.percentile(y_vals,20), np.percentile(y_vals,80)]
        }

    def set_top_accounts_data(self,instant, mongo_data,marketing_dependency_data,client):
        marketing_dependency_data["top_accounts"] = []
        try:
            for record in mongo_data["marketing_dependence"]:
                if instant.get("filters",{}).get("Region",[]) or instant.get("filters",{}).get("Product",[]):
                    correct_projection_data = list(client["tata_sfdc_data"]["marketing_dependence_projection"].find({"account_name" : record['group_level_account_name']},{"_id":0}))
                    record = self.get_final_score_calculations(record,correct_projection_data,instant)
                temp = {}
                temp['tooltip'] = OrderedDict()
                temp['label'] = record['group_level_account_name']
                temp['x'] = record['no_of_4']
                temp['y'] = round(record['marketing_dependence_index'], 4)
                temp['r'] = round((record['radius'] if record['radius'] and record['radius'] > 1.5 else 1.5) * 2, 4)
                temp['tooltip']['Account Name'] = record['group_level_account_name']
                temp['tooltip']['No of "Not-Attempted" Opportunities'] = record['no_of_4']
                temp['tooltip']['Marketing Dependency Index'] = round(record['marketing_dependence_index'], 4)
                temp["tooltip"]["Projection Value ($M)"] = round(record['radius']*2, 4)
                temp["tooltip"]["Intent Focus"] = record['intent_status']
                temp["tooltip"]["Health of the Account"] = {
                    "heading": "View Health of the Account",
                    "health_data": self.get_account_health(record)
                    }
                temp["tooltip"]["account_details"] = {
                    "heading": "Do you want to know more?",
                    "accounts": [dict(account, link="/ui/propensity/#/company-info/" + account["sfdc_id"]) for account in record["accounts"]]
                    }
                marketing_dependency_data["top_accounts"].append(temp)
            marketing_dependency_data["top_accounts"] = sorted(marketing_dependency_data["top_accounts"],key = lambda x: x['x']+x['y'],reverse=True)
        except Exception:
            print traceback.format_exc()

    def set_filter(self,instant,marketing_dependency_data,client):
        account_name,region_name,product_name = [],[],[]
        marketing_dependency_data["filters"] = OrderedDict()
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
            date_range = client["tata_sfdc_data"][self.marketing_dependency_collection].find_one({"user_id" : str(instant["userId"])})["date_range"]
        except Exception:
            print traceback.format_exc()
        if account_name and "distinctValues" in account_name[0]:
            marketing_dependency_data["filters"]["Account Name"] = sorted(list(account_name[0]["distinctValues"]))
        if region_name and "distinctValues" in region_name[0]:
            marketing_dependency_data["filters"]["Region"] = sorted(list(region_name[0]["distinctValues"]))
        if product_name and "distinctValues" in product_name[0]:
            marketing_dependency_data["filters"]["Product"] = sorted(list(product_name[0]["distinctValues"]))
        marketing_dependency_data["Date"] = [self.getDate(date_range[0],True,True),self.getDate(date_range[1],True,True)]
        marketing_dependency_data["DateRange"] = [self.getDate(self.starting_data,True,True),self.getDate("",True,True)]
        # print "DATE :",json.dumps(marketing_dependency_data["Date"],indent =4)
        # print "DATE Range:",json.dumps(marketing_dependency_data["DateRange"],indent =4)

    def generate_dependency_index_and_account_mapping_data(self,top_accounts_data):
        marketing_dependency_index = []
        account_mapping = []
        for e_md_data in top_accounts_data:
            temp_mdi_data = OrderedDict()
            temp_mdi_data["Account Name"] = e_md_data['tooltip']["Account Name"]
            temp_mdi_data['No of "Not-Attempted" Opportunities'] = e_md_data['tooltip']['No of "Not-Attempted" Opportunities']
            temp_mdi_data["Projection Value ($M)"] = e_md_data['tooltip']["Projection Value ($M)"]
            temp_mdi_data["Marketing Dependency Index"] = e_md_data['tooltip']["Marketing Dependency Index"]
            for each_account in e_md_data["tooltip"]["account_details"]["accounts"]:
                temp_am = OrderedDict()
                temp_am['Group Level Account Name'] = e_md_data['tooltip']["Account Name"]
                temp_am['Account Id'] = each_account['sfdc_id']
                temp_am['Account Name'] = each_account['sfdc_name']
                account_mapping.append(temp_am)
            marketing_dependency_index.append(temp_mdi_data)
        return marketing_dependency_index,account_mapping

    def generate_marketing_dependency_sheet(self, instant,marketing_dependency_data):
        marketing_dependency_data["sheet_path"] = ""
        try:
            sheet_path = "marketing_dependence/output/" + str(instant["socket_id"]) + "_" + str(instant["userId"]) + "_" +str(int(time.time()*1000)) + ".xlsx"
            marketing_dependency_index,account_mapping = self.generate_dependency_index_and_account_mapping_data(marketing_dependency_data["top_accounts"])
            applied_filters = OrderedDict()
            if instant["filters"].get("Account Name",[]):
                applied_filters["Account Name"] = instant["filters"].get("Account Name",[])
            if instant["filters"].get("Region",[]):
                applied_filters["Region"] = instant["filters"].get("Region",[])
            if instant["filters"].get("Product",[]):
                applied_filters["Product"] = instant["filters"].get("Product",[])
            applied_filters["Date Range"] = [str(marketing_dependency_data["Date"][0]) +" - "+ str(marketing_dependency_data["Date"][1])]
            with pd.ExcelWriter("web/" + sheet_path) as writer:
               if marketing_dependency_index : pd.DataFrame(marketing_dependency_index).fillna("").to_excel(writer,sheet_name = "Top Accounts Data",index = False)
               if account_mapping : pd.DataFrame(account_mapping).fillna("").to_excel(writer,sheet_name = "Account Mapping",index = False)
               if applied_filters : pd.DataFrame.from_dict(applied_filters, orient='index').transpose().fillna("").to_excel(writer,sheet_name = "Applied Filters",index = False)
            marketing_dependency_data["sheet_path"] = "../../" + sheet_path  ##VERY IMPORTANT
        except Exception:
            print traceback.format_exc()

    def get_account_health(self, account_data):
        account_health_data = []
        temp_account_health_data = []
        for each_data in account_data["data"]:
            for product in each_data["products"]:
                temp_dict = OrderedDict()
                # temp_dict["Region"] = each_data["opp_owner_region"]
                temp_dict["Projection Name"] = product["correct_projection_name"]
                temp_dict["Opportunity Stage"] = product["selected_stage"] if product["selected_stage"] != "Ignore" else "Not Attempted"
                temp_dict["rating"] = product["sfdc_score"]
                temp_account_health_data.append(temp_dict)
        df_group = pd.DataFrame(temp_account_health_data).fillna("").groupby(["Projection Name"])
        for each_data in [sorted(group.to_dict(orient = "records"),key = lambda x:x["rating"])[0] for name,group in df_group]:
            del each_data["rating"]
            account_health_data.append(each_data)
        return account_health_data

    def gen_chucks(self,data,size):
        return list(map(lambda i: i.tolist(),np.array_split(data,size)))

    def multiprocessing_interface(self,instant,mongo_data,operation_name):
        print ("MULTIPROCESSING JOB NAME :",operation_name)
        return_data = []
        manager = multiprocessing.Manager()
        return_data_list = manager.list()
        mongo_data_chucks = self.gen_chucks(mongo_data,multiprocessing.cpu_count())
        proc_time = int(time.time())
        procs = []
        i = 1
        for m_d__chucks in mongo_data_chucks:
            proc = multiprocessing.Process(target=self.operation_mapping[operation_name], args=(i,instant,m_d__chucks,return_data_list))
            procs.append(proc)
            proc.start()
            i += 1
        for proc in tqdm(procs,total=len(procs)):
            proc.join()
        # ####FOR TESTING
        # return_data_list = []
        # mongo_data = filter(lambda d : d["group_level_account_name"] == "Tata Consultancy Services" , mongo_data)
        # print "mongo_data_lenght :" ,len(mongo_data)
        # self.operation_mapping[operation_name](1,instant,mongo_data,return_data_list)
        # ###############

        return_data = list(return_data_list)
        print(i ,"PROCESSES COMPLETED JOB IN :",int(time.time()) - proc_time," SECONDS")
        return return_data

    def storeMarketingDependence(self,instant,top_account_data,client):
        dump_status = False
        try:
            client["tata_sfdc_data"][self.marketing_dependency_collection].update({"user_id":str(instant["userId"])}, {
                "user_id" : str(instant["userId"]),
                "email_id" : instant["email"],
                "username" : instant["username"],
                "timestamp" : str(int(time.time()*1000)),
                "marketing_dependence" : top_account_data["marketing_dependence"],
                "date_range" : top_account_data["date_range"]
            }, upsert = True)
            print(instant["userId"], ":==>> data updated in mongo!")
        except Exception:
           print (traceback.format_exc())
        dump_status = True
        return dump_status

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

    def readFiles(self):
        with open("propensity/data/sfdc_products_mapped_to_icp_5_july.json","r") as rf:
            self.sfdc_mapping_icp_json = json.load(rf)
        with open("opportunity/region_mapping.json","r") as rf:
            self.region_mapping = json.load(rf)
        with open('marketing_dependence/input/SFDC_mapped_to_Projection.json') as sfdc_mapped_to_projection:
            self.sfdc_mapped_to_projection = json.load(sfdc_mapped_to_projection)
        with open('marketing_dependence/input/ICP_Mapped_to_Projection.json') as icp_mapped_to_projection:
            self.icp_mapped_to_projection = json.load(icp_mapped_to_projection)

    def getDataRange(self,instant):
        date_range = [self.starting_data,self.getDate("",False)]
        if instant.get("Date",[]):
            date_range = [self.getDate(instant["Date"][0],True),self.getDate(instant["Date"][1],False)]
        return date_range

    def getDate(self,date_,starting_time,to_ui=False):
        return_date = ""
        if to_ui:
            year, month, day = date_.split("T")[0].split("-") if date_ else datetime.datetime.utcfromtimestamp(int(time.time())).strftime('%Y/%m/%d').split("/")
            #return_date = day + "/" + month + "/" + year  #FORMAT GETTING FROM UI
            return_date = year + "-" + month + "-" + day  #FORMAT GETTING FROM UI
        else:
            time_obj = "T00:00:00.000+0000" if starting_time else "T23:59:59.000+0000"
            year,month,day = date_.split("-") if date_ else datetime.datetime.utcfromtimestamp(int(time.time())).strftime('%Y/%m/%d').split("/")
            return_date = year+"-"+month+"-"+day+time_obj  #FORMAT USING AT BACKEND
        return return_date

    def check_user_specific_marketing_data(self,instant,client):
        data_present = False
        try:
            return_data = client["tata_sfdc_data"][self.marketing_dependency_collection].find_one({"user_id" : str(instant["userId"]), "timestamp" : {"$gt":self.timestamp_of_data_creation}})
            if return_data: data_present = True
        except Exception:
            print traceback.format_exc()
        return data_present

    def getAccounts(self,client):
        accounts_list = []
        account_ids = []
        mapping_db = client['tata_sfdc_data']['marketing_dependence_account_mapping']
        try:
            accounts_list = list(mapping_db.find({},{"_id":0}))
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
                for each in accounts_list:
                    mapping_db.update({"group_level_account_name":each['group_level_account_name']},dict(each),upsert=True)
        except Exception as e:
            print (traceback.format_exc()),e
        return accounts_list

class MarketingDependence(Helper):
    def __init__(self):
        super(MarketingDependence,self).__init__()
        self.gm_worker = gearman.GearmanWorker(["localhost:4730"])
        self.gm_worker.register_task("marketing_dependency_call", self.mainInterface)
        self.asmi_data_request_id = "0tLKSDmUl5-sGNABAAAV__397__1562743144499"
        self.timestamp_of_data_creation = "1564396880000"
        self.starting_data = "2017-04-01T00:00:00.000+0000"
        self.marketing_dependency_collection = "marketing_dependence"
        self.readFiles()
        self.request_type = {
            "get_marketing_dependence_data" : self.getMarketingDependenceData,
        }
        self.operation_mapping = {
            "calculate_marketing_dependence" : self.calculateMarketingDependence
        }

    def calculateMarketingDependence(self,p_id,instant,m_d__chucks,return_data_list):
        client = self.getMongoConnection()
        print (len(m_d__chucks))
        for each_account in m_d__chucks:
            account_data = {
                "group_level_account_name" : each_account["group_level_account_name"],
                "marketing_dependence_raw" : {
                    "sf_deals_products" : {},
                    "icp_fitment_data" : {},
                    "all_regions" : [],
                    "sfdc_products_data" : []
                },
                "marketing_dependence" : {
                    "group_level_account_name" : each_account["group_level_account_name"],
                    "accounts" : each_account["accounts"],
                    "radius" : {},
                    "data" : [],
                    "marketing_dependence_index" : 0,
                    "sum_icp_fitment_and_sfdc_score" : 0,
                    "products_with_icp_and_projection" : 0,
                    "no_of_4": 0,
                    "region_name" : [],
                    "product_name" : [],
                    "intent_status" : "Unestablished"
                }
            }
            self.get_sfdc_products_icp_data(each_account,account_data,client,instant)
            self.preoperation_on_sfdc_products(each_account,account_data,client,instant)
            self.get_projection_products_data(each_account,account_data,client,instant)
            self.get_sfdc_projection_mapping(each_account,account_data,client,instant)
            return_data_list.append(account_data["marketing_dependence"])
        self.disconnectMongoConnection(client)

    def getMarketingDependenceData(self,instant):
        md_data = {}
        client = self.getMongoConnection()
        if instant.get("Date",[]) or not self.check_user_specific_marketing_data(instant,client):
            top_accounts = self.getAccounts(client)
            instant["filters"]["Date"] = self.getDataRange(instant)
            top_accounts_data = {
                "date_range" : instant["filters"]["Date"],
                "marketing_dependence": self.multiprocessing_interface(instant,top_accounts,"calculate_marketing_dependence")
            }
            self.storeMarketingDependence(instant,top_accounts_data,client)
            if instant.get("filters",{}):
                top_accounts_data = self.mongoQuery(instant,instant.get("filters",{}),{},md_data,client)[0]
        else:
            top_accounts_data = self.mongoQuery(instant,instant.get("filters",{}),{},md_data,client)[0]
        self.set_top_accounts_data(instant, top_accounts_data, md_data,client)
        self.set_filter(instant,md_data,client)
        self.set_margin(instant,md_data,client)
        if instant.get("generate_sheet",False): self.generate_marketing_dependency_sheet(instant,md_data)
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
    MarketingDependence().gm_worker.work()
    MarketingDependence().getMarketingDependenceData({
        'username': 'SANJEEV NAIR',
        'socket_id': 'bV2BSw2Kbxds3PDfAAAC',
        'userId': 397,
        'request_type':
        'get_marketing_dependence_data',
        'filters': {},
        "Date" : ["2017-04-01","2019-04-01"],
        'email': 'Sanjeev.Nair2@contractor.tatacommunications.com'
    })
