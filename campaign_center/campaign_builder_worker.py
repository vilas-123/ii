import os
import time
import uuid
import redis
import hashlib
import itertools
import traceback
import numpy as np
import pandas as pd
from copy import deepcopy
import simplejson as json
from itertools import islice
from datetime import datetime
from unidecode import unidecode
from common.logger import Logger
from gearman import GearmanWorker
from socketIO_client import SocketIO
from pymongo import MongoClient, ASCENDING
from collections import OrderedDict, defaultdict, Counter
from opportunity.opportunity_worker import Opportunity
from campaign_center.pyexcelerate_export import PyExcelerate
from openpyxl import load_workbook
socketIO = SocketIO('localhost', 9054, transports=['websocket'])

class CampaignBuilder(object):
    def __init__(self):
        self.logger = Logger.init_logger(self.__class__.__name__)
        self.opportunity_obj = Opportunity()
        self.pyexcelerate_obj = PyExcelerate()
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=5)
        self.prefix_name, self.redis_ttl = "campaign_intelligence_center", 86400
        self.directory = "./web/docs/campaign_intelligence_center/"
        # with open("./propensity/data/sfdc_icp_aop_product_name_mapping.json") as product_name:
        #     self.product_name = dict(map(lambda x:(x["sfdc_product_name"], x["icp_product_name"]),json.load(product_name)))
        with open("./propensity/data/sfdc_products_mapped_to_icp_5_july.json", "r") as f:
            product_mapping = json.load(f)
            self.sfdc_to_icp_products_mapping = {i["SFDC Product Name"].strip().lower():i for i in product_mapping}
        with open("./campaign_center/filter_data.json", "r") as f:
            self.filter_data = json.load(f)
        mongo_conn = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        self.sfdc_db = mongo_conn["tata_sfdc_data"]
        self.coverage_status = mongo_conn["coverage_status"]
        self.campaign_builder_collection = self.sfdc_db[self.prefix_name]
        self.campaigns_metadata = self.sfdc_db["campaigns_metadata"]
        self.icp_fitment_collection = self.sfdc_db['icp_fitment_backend']
        self.sfaccounts_collection = self.sfdc_db['SFAccounts']
        self.sfdeals_collection = self.sfdc_db['SFDeals']
        self.sfcampaigns_collection = self.sfdc_db['SFCampaigns']
        self.billing_info_collection = self.sfdc_db['billing_info']
        self.svc_data_collection = self.sfdc_db['svc_data']
        self.contacts_collection = self.sfdc_db['ContactsMasterData']
        self.marketing_touch_collection = self.sfdc_db['MarketingTouch']
        self.campaigns_reached_touched_collection = self.sfdc_db['campaigns_reached_touched']
        self.top_100_account_ids = self.sfdc_db['Top_accounts'].distinct("sfdc_id",{"Top100":"Yes"})
        self.top_800_account_ids = self.sfdc_db['Top_accounts'].distinct("sfdc_id",{"Top800":"Yes"})
        self.top_1100_account_ids = filter(None, self.sfdc_db['top_1100'].distinct("SFDC Account ID (18 Digit)"))

        self.stage_mapping = self.get_stage_mapping()
        self.am_region_mapping = {k.strip().lower(): v for k,v in self.opportunity_obj.region_mapping.items()}
        self.gm_worker = GearmanWorker(["localhost:4730"])
        self.gm_worker.register_task("campaign_builder_call", self.main)
        self.excel_field_name_map = self.filter_data["field_names_mapping"]
        # self.check_data(True)
        self.section_steps = [("accounts",3),("tactics",1),("campaigns",1),("contacts",1)]
        self.section_mapping = {
            "accounts": self.get_accounts,
            "tactics": self.get_tactics,
            "campaigns": self.get_campaigns,
            "contacts": self.get_contacts,
            "track": self.track_campaigns
            }
        self.analyzer_collection = self.sfdc_db['campaign_analyzer_accountIds']

    def get_stage_mapping(self):
        final_stage_mapping = {}
        distinct_stagenames = self.sfdeals_collection.distinct('StageName')
        for each in distinct_stagenames:
            updated_stage = self.opportunity_obj.get_updated_stage(each)
            if updated_stage:
                final_stage_mapping.setdefault(updated_stage.replace("_", " "),[]).append(each)
            else:
                self.logger.info("Stage Not Mapped ===>" + each)
        return final_stage_mapping

    def getIcpFitment(self):
        try:
            fitment_data = list(self.icp_fitment_collection.aggregate([
                {"$addFields":{
                    "marketing_view_data": {
                        "$objectToArray":"$response.product_propensity_grid"
                        }
                    }},
                {"$unwind":"$marketing_view_data"},
                {"$addFields":{
                    "related_score_sheet":{
                        "$ifNull":[
                            {"$arrayElemAt":[{
                                "$filter": {
                                    "input": {"$objectToArray":"$score_sheet"},
                                    "as": "score_sheet",
                                    "cond": {"$eq":["$$score_sheet.k","$marketing_view_data.k"]}
                                    }
                                },0]},{}]},
                    "tooltip_data": {
                        "$arrayToObject": {
                            "$map": {
                                "input": "$marketing_view_data.v.tooltip_data",
                                "as": "tooltip",
                                "in": {
                                    "k": "$$tooltip.key",
                                    "v": "$$tooltip.value"
                                    }
                                }
                            }
                        },
                    "hq_region":{
                        "$switch": {
                            "branches": [
                                {"case":{"$eq": ["$region","MECCA"]},"then": "MECAA"},
                                {"case":{"$eq": ["$region","Spain"]},"then": "Europe"}
                                ],
                            "default": "$region"
                            }
                        },
                    "hq_country": "$icp_data.hq_country",
                    "industry": "$icp_data.industry"
                    }},
                {"$addFields":{
                    "deals_info":{
                        "$ifNull":["$related_score_sheet.v.deals_info",{}]
                        }}},
                {"$project":{
                    "_id": 0,
                    "sfdc_id":1,
                    "sfdc_name":1,
                    "product_name":"$marketing_view_data.k",
                    "industry":{"$ifNull":["$industry",""]},
                    "hq_region":{"$ifNull":["$hq_region",""]},
                    "hq_country": {"$ifNull":["$hq_country",""]},
                    "segment": {"$ifNull":["$segment","No Segment"]},
                    "icp_rating": {"$ifNull":["$marketing_view_data.v.icp_rating","0"]},
                    "propensity_grid_matrix": {"$ifNull": ["$response.propensity_grid_matrix",{}]},
                    "engagment_rating": {"$ifNull":["$marketing_view_data.v.engagment_rating","0"]},
                    "related_qualified_lead_from_marketing?": {"$ifNull":[{"$toLower":"$tooltip_data.Related Qualified Lead?"},"no"]},
                    "intent_status": {"$arrayElemAt":[{"$split":[{"$ifNull":["$tooltip_data.Degree of Account's focus","Unestablished"]},":"]},0]},
                    "execution_type": "$execution_type",

                    "deals_info":1,
                    "sfdc_product_names":{"$ifNull":["$related_score_sheet.v.sfdc_product_names",[]]},
                    "past_success_in_the_product?":{"$cond":{'if':{"$gte": [{"$size":{"$ifNull":["$deals_info.closed_won",[]]}}, 1]}, 'then':"yes", "else": "no"}},
                    "related_opportunity_in_the_pipeline?":{"$cond":{"if":{"$gte": [{"$size":{"$ifNull":["$deals_info.opportunities_in_pipelines",[]]}}, 1]}, "then":"yes", "else": "no"}},
                    }}]))

            for each in fitment_data:
                each["industry"] = each["industry"].strip().title()
                each["hq_country"] = each["hq_country"].strip().title()
                each["hq_region"] = each["hq_region"].strip().title() if each["hq_region"].strip().lower() not in ["apac","mecaa"] else each["hq_region"].strip().upper()
        except Exception as e:
            self.logger.error("Error in getIcpFitment: {0}\n{1}".format(traceback.format_exc(),e))
        return fitment_data

    def getSFDeals(self, accountIds):
        try:
            self.logger.info("Getting SFDeals data..")
            sfdeals = list(self.sfdeals_collection.aggregate([
                {"$match":{"AccountId":{"$in":accountIds}, "Opportunity_Type_Category__c":"New Order"}},
                {"$unwind":"$Products_Services__r.records"},
                {"$group":{
                    "_id":{
                        "account_id":"$AccountId",
                        "product_name":"$Products_Services__r.records.Product_Type__c"
                        },
                    "deals": {"$push":"$$ROOT"},
                    "deals_ids":{"$addToSet":"$$ROOT.Id"}
                    }},
                {"$addFields":{
                    "closed_won": {
                        "$filter": {
                            "input": "$deals",
                            "as": "deals",
                            "cond": {"$in": ["$$deals.StageName", self.stage_mapping['closed won']]}
                            }},
                    "opportunity_in_the_pipeline": {
                        "$filter": {
                            "input": "$deals",
                            "as": "deals",
                            "cond": {"$in": ["$$deals.StageName", self.stage_mapping['opportunities in pipelines']]}
                            }},
                    "closed_dropped": {
                        "$filter": {
                            "input": "$deals",
                            "as": "deals",
                            "cond": {"$in": ["$$deals.StageName", self.stage_mapping['closed dropped']]}
                            }},
                    "closed_duplicate": {
                        "$filter": {
                            "input": "$deals",
                            "as": "deals",
                            "cond": {"$in": ["$$deals.StageName", self.stage_mapping['closed duplicate']]}
                            }}
                    }},
                {"$addFields":{
                    "deals_info":{
                        "all":"$deals_ids",
                        "closed_won":{"$ifNull":["$closed_won.Id",[]]},
                        "opportunity_in_the_pipeline":{"$ifNull":["$opportunity_in_the_pipeline.Id",[]]},
                        "closed_dropped":{"$ifNull":["$closed_dropped.Id",[]]},
                        "closed_duplicate":{"$ifNull":["$closed_duplicate.Id",[]]}
                        }
                    }},
                {"$project":{
                    "_id":0,
                    "deals_info":1,
                    "sfdc_id": "$_id.account_id",
                    "product_name": "$_id.product_name",
                    "past_success_in_the_product?":{"$cond":{'if':{"$gte": [{"$size":"$closed_won"}, 1]}, 'then':"yes", "else": "no"}},
                    "related_opportunity_in_the_pipeline?":{"$cond":{"if":{"$gte": [{"$size":"$opportunity_in_the_pipeline"}, 1]}, "then":"yes", "else": "no"}},
                    }}
                ],allowDiskUse=True))
        except Exception as e:
            self.logger.error("Error in getSFDeals: {0}\n{1}".format(traceback.format_exc(),e))
        return sfdeals

    def process_deals_data(self, sfdeals, account_segment_mapping):
        try:
            grouped_sfdeals, temp = [],[]
            for d in sfdeals:
                if d['product_name']:
                    sfdeals_product_name = d['product_name']
                    segment = account_segment_mapping[d["sfdc_id"]]
                    updated_product_name = self.sfdc_to_icp_products_mapping.get(sfdeals_product_name.strip().lower(),{}).get(segment,"")
                    d['sfdeals_product_name'] = sfdeals_product_name
                    d['product_name'] = updated_product_name
                    if not updated_product_name: temp.append(sfdeals_product_name)

            if temp: self.logger.warning("No Mapping on product_name: {}".format(list(set(temp))))

            for x,y in itertools.groupby(sorted(sfdeals,key=lambda x: (x['sfdc_id'],x['product_name'])),lambda x: (x['sfdc_id'],x['product_name'])):
                if x[1]:
                    grouped_list = list(y)
                    temp = {k:"yes" if any([True if each[k].lower() == 'yes' else False for each in grouped_list]) else "no" for k in ["past_success_in_the_product?","related_opportunity_in_the_pipeline?"]}

                    sfdc_product_names, deals_info_list = zip(*map(lambda x:(x["sfdeals_product_name"], x["deals_info"]), grouped_list))
                    temp["sfdc_product_names"] = list(set(sfdc_product_names))
                    temp["deals_info"] = self.add_deals_info(deals_info_list)
                    temp["product_name"], temp["sfdc_id"], temp["sfdeals"] = x[1],x[0], grouped_list
                    grouped_sfdeals.append(temp)
        except Exception as e:
            self.logger.error("Error in process_deals_data: {0}\n{1}".format(traceback.format_exc(),e))
        return grouped_sfdeals

    def add_deals_info(self, data_list):
        deals_info = {}
        for each in data_list:
            for k,v in each.items(): deals_info.setdefault(k,[]).extend(v)
        deals_info = {k:list(set(v)) for k,v in deals_info.items()}
        return deals_info

    def add_mapped_segment(self,icp_fitment_data):
        new_icp_fitment_data = []
        account_segment_mapping = {}
        for icp_account in icp_fitment_data:
            account_id = icp_account["sfdc_id"]
            segment = ""
            if icp_account["segment"].lower() in ["enterprise","gvs","next - gen"]:
                segment = "Enterprise"
            if icp_account['segment'].lower() in ["mes"]:
                segment = "MES"
            if icp_account['segment'].lower() in ["service provider"] and icp_account['execution_type'].upper() in ['SUGGESTED FITMENT']:
                segment = "SP -Telco"
            elif icp_account['segment'].lower() in ["service provider"] and icp_account['execution_type'].upper() in ['RULE BASED FITMENT CALCULATION']:
                segment = "SP- Non Telco"

            if segment:
                account_segment_mapping[account_id] = segment
                icp_account["mapped_segment"] = segment
                new_icp_fitment_data.append(icp_account)

        filtered_out_count = str(len(icp_fitment_data) - len(new_icp_fitment_data))
        if filtered_out_count.isdigit() and bool(int(filtered_out_count)):
            self.logger.warning("Filtered out wrong segment accounts: " + filtered_out_count)
        return new_icp_fitment_data, account_segment_mapping

    def getMongoData(self):
        final_data = []
        try:
            icp_fitment_data = self.getIcpFitment()
            icp_fitment_data, account_segment_mapping = self.add_mapped_segment(icp_fitment_data)
            #
            # account_ids = list(set(map(lambda x:x["sfdc_id"], icp_fitment_data)))
            # self.logger.info("Total ICP accounts: " + str(len(account_ids)))
            #
            # sfdeals_data = self.getSFDeals(account_ids)
            # sfdeals_data = self.process_deals_data(sfdeals_data, account_segment_mapping)
            # self.logger.info("Total Deals: " + str(len(sfdeals_data)))
            #
            # merged_data = icp_fitment_data + sfdeals_data
            # merged_data = [{k: v for d in list(y) for k, v in d.items()} for x,y in itertools.groupby(sorted(merged_data,key=lambda x: (x['sfdc_id'],x['product_name'])),lambda x: (x['sfdc_id'],x['product_name']))]
            # for i in merged_data:
            #     if set(["sfdeals","icp_rating"]) <= set(i.keys()):
            #         del i["sfdeals"]
            #         final_data.append(i)
            #     elif set(["icp_rating"]) <= set(i.keys()):
            #         i["past_success_in_the_product?"] = "no"
            #         i["related_opportunity_in_the_pipeline?"] = "no"
            #         i["sfdc_product_names"] = []
            #         i["deals_info"] = {}
            #         final_data.append(i)

            final_data = self.add_sfdc_fields(icp_fitment_data)
        except Exception as e:
            self.logger.error("Error in getMongoData: {0}\n{1}".format(traceback.format_exc(),e))
        return final_data

    def add_account_ids(self, data_list, account_id__c_mapping):
        for each in data_list:
            each["account_id"] = account_id__c_mapping[each["account_id__c"]]
        return data_list

    def add_sfdc_fields(self, final_data):
        self.logger.info("Adding SFDC fields")
        try:
            account_ids = list(set(map(lambda x:x["sfdc_id"],final_data)))
            sfaccounts_doc = list(self.sfaccounts_collection.aggregate([
                {"$match":{"Id":{"$in":account_ids}}},
                {"$project":{
                    "account_id":"$Id",
                    "account_id__c":"$Account_ID__c",
                    "rtm":"$Account_RTM__c",
                    "am_region": "$Account_Manager_Region__c",
                    "_id":0}}
                ]))

            account_id__c_mapping = dict(map(lambda x:(x["account_id__c"],x["account_id"]), sfaccounts_doc))

            sfdeals_doc = list(self.sfdeals_collection.aggregate([
                {"$match":{"AccountId":{"$in":account_ids}, "Opportunity_Type_Category__c":"New Order"}},
                {"$group":{
                    "_id":"$AccountId",
                    "account_owners":{"$push":{
                        "name":"$Account_Owner__c",
                        "last_modified_date":"$LastModifiedDate",
                        "opp_owner_region":"$Opportunity_Owner_s_Region__c"
                        }}
                    }},
                {"$unwind":"$account_owners"},
                {"$sort":{"account_owners.last_modified_date":-1}},
                {"$group": {
                    "_id": "$_id",
                    "account_owners":{"$push":"$account_owners"}
                }},
                {"$addFields":{
                    "recent_owner":{"$arrayElemAt":["$account_owners",0]}
                    }
                },
                {"$project":{
                    "_id":0,
                    "account_id":"$_id",
                    "recent_owner":{"$ifNull":["$recent_owner.name",""]},
                    "opp_owner_region":{"$ifNull":["$recent_owner.opp_owner_region",""]}
                    }}
                ], allowDiskUse=True))

            svc_doc = list(self.svc_data_collection.aggregate([
                {"$match":{"Account ID":{"$in":account_id__c_mapping.keys()}}},
                {"$addFields":{
                    "reached_frequency":{"$ifNull":["$Reached Frequency","none"]},
                    "touched_frequency":{"$ifNull":["$Touched Frequency","none"]},
                    }},
                {"$project":{
                    "_id":0,
                    "account_id__c":"$Account ID",
                    "reached_in_fy18":"$Reached in FY18",
                    "touched_in_fy18":"$Touched in FY18",
                    "reached_frequency":{"$cond":{"if":{"$eq":["$reached_frequency",""]}, 'then':"none", "else": "$reached_frequency"}},
                    "touched_frequency":{"$cond":{"if":{"$eq":["$touched_frequency",""]}, 'then':"none", "else": "$touched_frequency"}},
                    }}
                ]))

            svc_doc = self.add_account_ids(svc_doc, account_id__c_mapping)
            merged_dict = self.merge_dict_lists(["account_id"], sfaccounts_doc, sfdeals_doc, svc_doc)
            for each in final_data:
                account_data = merged_dict.get(each.get("sfdc_id",""),{})
                sfdc_data = {
                    "rtm": account_data.get("rtm",""),
                    "account_owner": account_data.get("recent_owner",""),
                    "am_region": self.am_region_mapping[account_data.get("am_region","").strip().lower()],
                    "opp_owner_region": self.opportunity_obj.region_mapping.get(account_data.get("opp_owner_region",""),""),
                    "reached_in_fy18": account_data.get("reached_in_fy18","no").strip().lower(),
                    "touched_in_fy18": account_data.get("touched_in_fy18","no").strip().lower(),
                    "reached_frequency": account_data.get("reached_frequency","none"),
                    "touched_frequency": account_data.get("touched_frequency","none"),
                    "top_100": "yes" if each['sfdc_id'] in self.top_100_account_ids else "no",
                    #"top_800": "yes" if each['sfdc_id'] in self.top_800_account_ids else "no",
                    "top_1100": "yes" if each['sfdc_id'] in self.top_1100_account_ids else "no",
                    }
                each.update(sfdc_data)
        except Exception as e:
            self.logger.error("Error in add_sfdc_fields: {0}\n{1}".format(traceback.format_exc(),e))
        return final_data

    def merge_dict_lists(self, keys, *args):
        merged_dict = defaultdict(dict)
        all_lists = args
        for l in all_lists:
            for elem in l:
                common_key = "_".join(map(lambda x: str(unidecode(elem[x])), keys))
                merged_dict[common_key].update(elem)
        return merged_dict

    def storeData(self, data, redis_key):
        try:
            data_to_save = json.dumps(data)
            self.redis_obj.setex(redis_key, self.redis_ttl, data_to_save)
        except Exception as e:
            self.logger.error("Error in storeData: {0}\n{1}".format(traceback.format_exc(),e))
        self.logger.info("Saved data in redis: " + redis_key)

    def getRedisData(self,redis_key):
        redis_data = []
        try:
            if self.redis_obj.exists(redis_key):
                redis_data = self.redis_obj.get(redis_key)
                redis_data = json.loads(redis_data)
        except Exception as e:
            self.logger.error("Error in getRedisData: {0}\n{1}".format(traceback.format_exc(),e))
        return redis_data

    def check_data(self, init_call=False):
        try:
            data_exists = bool(self.campaign_builder_collection.count())
            recent_saved_date = self.campaign_builder_collection.find_one()["_id"].generation_time.replace(tzinfo=None) if data_exists else ""
            if not data_exists:
                self.logger.warning("Data not exists in collection: " + self.prefix_name)
                accounts_list = self.getMongoData()
                self.campaign_builder_collection.insert_many(accounts_list)
                self.campaign_builder_collection.create_index([("product_name", ASCENDING), ("sfdc_id", ASCENDING)], name="unique_product_account_index", unique=True)
                self.logger.info("Data saved in " + self.prefix_name + " collection")
            elif recent_saved_date and (datetime.now() - recent_saved_date).days >=1:
                self.logger.warning("Old data found in collection: " + self.prefix_name + " | " + str(recent_saved_date))
                self.campaign_builder_collection.drop()
                accounts_list = self.getMongoData()
                self.campaign_builder_collection.insert_many(accounts_list)
                self.campaign_builder_collection.create_index([("product_name", ASCENDING), ("sfdc_id", ASCENDING)], name="unique_product_account_index", unique=True)
                self.logger.info("Data saved in " + self.prefix_name + " collection")

                if self.prefix_name in self.redis_obj.keys():
                    self.redis_obj.delete(self.prefix_name)
            elif init_call:
                self.logger.info("Data already exists in " + self.prefix_name + " collection" + " | " + str(recent_saved_date))

            if self.prefix_name not in self.redis_obj.keys():
                all_account_records = list(self.campaign_builder_collection.find({},{"_id":0}))
                self.storeData(all_account_records, self.prefix_name)
        except Exception as e:
            self.logger.critical("Error in check_data: {}".format(e), exc_info=True)

    def accountsView(self, redis_key, rating_combinations):
        data = []
        try:
            redis_data = self.getRedisData(redis_key)
            if rating_combinations:
                for r_dict in rating_combinations:
                    e_rating = r_dict.get("engagment_rating","")
                    icp_rating = r_dict.get("icp_rating","")
                    for each in redis_data:
                        if each['engagment_rating'] == str(e_rating) and each['icp_rating'] == str(icp_rating):
                            data.append(each)
            else:
                data = redis_data
            data = sum(map(lambda x:x.get("accounts"), data),[])
            data = self.sort_accounts_list(data)
        except Exception as e:
            self.logger.error("Error in accountsView: {0}\n{1}".format(traceback.format_exc(),e))
        return data

    def sort_accounts_list(self, data):
        data = sorted(data, key=lambda x:x.get("sfdc_name"))
        return data

    def process_accounts_list(self, data):
        ordered_columns = ["sfdc_id", "sfdc_name", "segment", "industry", "hq_country", "hq_region", "account_owner", "am_region", "opp_owner_region", "rtm", "product_name", "icp_rating", "engagment_rating", "intent_status", "reached_frequency", "touched_frequency"]
        data = map(lambda x:OrderedDict(map(lambda k:(self.excel_field_name_map.get(k,k.title()), x[k]),ordered_columns)), data)
        return data

    def sampling(self, data_list, limit, offset):
        offset = offset * limit
        return list(islice(islice(data_list, offset, None), limit))

    def get_filter_excel_dump(self, identifier_dict, path, section):
        try:
            mongo_data = self.campaigns_metadata.find_one(identifier_dict,{'_id':0})
            # df = pd.io.json.json_normalize(selected_values.get('selected_values',{}).get('accounts',{}) if section=='accounts' else selected_values.get('selected_values',{}))
            selected_values = mongo_data.get('selected_values',{})
            if selected_values:
                final_data = []
                user_data = OrderedDict()
                user_data["Email Id"] = mongo_data["email"]
                user_data["Date"] = datetime.utcfromtimestamp(int(time.time())).strftime('%d/%b/%Y')
                user_data["Time"] = datetime.utcfromtimestamp(int(time.time())).strftime("%I:%M %p")
                for section_type, section_filters in selected_values.items():
                    if section_filters:
                        for field_name, field_value_list in section_filters.items():
                            temp_dict = OrderedDict()
                            temp_dict["Section"] = section_type.title()
                            mapped_field_name = unidecode(self.filter_data["field_names_mapping"].get(field_name,""))
                            temp_dict["Selected Field Name"] = mapped_field_name if mapped_field_name else " ".join(field_name.split("_")).title()
                            temp_dict["Applied Filters"] = ", ".join(field_value_list) if isinstance(field_value_list,list) else field_value_list
                            final_data.append(temp_dict)
                if final_data:
                    if section == "accounts":
                        final_data = list(filter(lambda x:x["Section"] in ["Accounts"],final_data))
                    else:
                        section_order = [section[0].title() for section in self.section_steps]
                        final_data = sorted(final_data, key = lambda x : section_order.index(x["Section"]))

                    final_df1 = pd.DataFrame().from_dict({"":user_data})
                    final_df2 = pd.DataFrame(final_data).fillna(value = "").set_index(["Section","Selected Field Name"])
                    book = load_workbook(path)
                    with pd.ExcelWriter(path, engine='openpyxl') as writer:
                        writer.book = book
                        writer.sheets = dict((ws.title, ws) for ws in book.worksheets)
                        final_df1.to_excel(writer, sheet_name = 'Applied Filters',startrow = 0 , startcol=0)
                        final_df2.to_excel(writer, sheet_name = 'Applied Filters',startrow = final_df1.shape[0] + 3 , startcol=0)
                        writer.save()
        except Exception as e:
            self.logger.error("Error in get_filter_excel_dump: {0}\n{1}".format(traceback.format_exc(),e))


    def export_excel(self, json_data, data, section, identifier_dict, campaign_contacts=[]):
        excel_name = ""
        try:
            self.logger.info("Generating excel..")
            email = json_data["email"]
            timestamp = datetime.now().strftime("%s")
            asmi_campaign_id = identifier_dict["asmi_campaign_id"]
            directory_path = self.directory + email + "/" + asmi_campaign_id + "/"
            valid_column_names = self.excel_field_name_map.values()
            excel_name = self.prefix_name + ("_contacts" if section == "contacts" else "") +"_"+timestamp + ".xlsx"
            if data:
                df = pd.DataFrame(data)
                df = df.fillna('')
                df = df.applymap(lambda x:x.encode('ascii', 'replace'))
                if section == "accounts":
                    df = df.rename(columns={str(each):str(each if each in valid_column_names else each.replace("_"," ").title()) for each in df.columns})

                if not os.path.exists(directory_path):os.makedirs(directory_path)
                # excel_writer = pd.ExcelWriter(directory_path + excel_name, engine='xlsxwriter')
                # df.to_excel(excel_writer, index=False, sheet_name=section)
                pyexecel_wb = self.pyexcelerate_obj.get_workbook()
                self.pyexcelerate_obj.convert_to_excel(pyexecel_wb, df, sheet_name=section.title())
                if campaign_contacts:
                    ordered_columns = ["FirstName", "LastName", "Title", "Type", "CompanyOrAccount", "LeadSource"]
                    campaign_contacts = map(lambda x:OrderedDict(filter(lambda val:val[1], map(lambda k:(k, x.get(k)), ordered_columns))), campaign_contacts)
                    cmp_df = pd.DataFrame(campaign_contacts)
                    cmp_df = cmp_df.fillna('')
                    # cmp_df.to_excel(excel_writer, index=False, sheet_name="Previous Campaign Contacts")
                    self.pyexcelerate_obj.convert_to_excel(pyexecel_wb, cmp_df, sheet_name="Previous Campaign Contacts")
                # worksheet_names = excel_writer.sheets.values()
                # for worksheet in worksheet_names:
                #     col_widths = [max([len(str(s)) for s in df[col].values] + [len(col)]) + 2 for col in df.columns]
                #     for i, width in enumerate(col_widths):
                #         worksheet.set_column(i, i, width)
                # excel_writer.save()
                pyexecel_wb.save(directory_path + excel_name)
                self.get_filter_excel_dump(identifier_dict, directory_path + excel_name, section)
                excel_name = "../../" + directory_path.lstrip("./web/") + excel_name
                to_insert_dict = {
                        "section": section,
                        "path": excel_name,
                        "timestamp": timestamp
                         }
                #print to_insert_dict
                self.campaigns_metadata.update(identifier_dict,{ "$push": { "campaign_download_details": to_insert_dict }})
                #print list(self.campaigns_metadata.find(identifier_dict))
                self.logger.info("Excel File genrated Succesfully.. {}".format(excel_name))
        except Exception as e:
            self.logger.error("Error in export_excel: {0}\n{1}".format(traceback.format_exc(),e))
        return excel_name

    def update_account_filters(self, match_condition, step):
        filters_dict = OrderedDict({})
        current_step_keys = sum(map(lambda x:x["filter_keys"], self.filter_data["accounts"]["filter_section"][step]),[])
        filter_keys = ["segment", "product_name", "rtm", "industry", "hq_country", "hq_region", "am_region", "opp_owner_region", "reached_frequency", "touched_frequency"]
        for each_key in filter_keys:
            if each_key in current_step_keys:
                filters_dict[each_key] = sorted(filter(None,self.campaign_builder_collection.distinct(each_key, self.filter_keys(each_key, match_condition))))
        return filters_dict

    def update_contact_filters(self, match_condition, contacts_list):
        filters_dict = OrderedDict({})
        try:
            filter_keys = ["Desig_Level", "FunctionName", "Region", "Company Name"]
            for each_key in filter_keys:
                filters_dict[each_key] = sorted(filter(None,self.contacts_collection.distinct(each_key, self.filter_keys(each_key, match_condition))))
            filters_dict["engagement"] = list(set(map(lambda x:x["engagement"], contacts_list)))
        except Exception as e:
            self.logger.error("Error in update_contact_filters: {0}\n{1}".format(traceback.format_exc(),e))
        return filters_dict

    def filter_keys(self, key_name, filters_inputs):
        return dict(filter(lambda x:x[0] != key_name, filters_inputs.items()))

    def get_match_query(self, input_filters, multiselect_filters, section):
        multiselect_query = {k:{"$in":v} for k,v in multiselect_filters.items()}
        if section == "accounts":
            match_condition = deepcopy(input_filters)
        else:
            phone_keys = ["MobileNo", "OfficeDirectTelNo", "Tel1", "Tel2", "Tel3", "Tel4", "Tel5", "Tel6"]
            yes_no_mapping = {"have_phone": phone_keys, "have_email": ["Email ID"]}
            yes_no_filters = {k:v for k,v in input_filters.items() if k not in multiselect_filters and k in yes_no_mapping}
            exceptional_yes_no = {k:v for k,v in input_filters.items() if k not in multiselect_filters and k not in yes_no_mapping}
            inner_cond = [dict({"$or" if v == "yes" else "$and":map(lambda x:{x:{"$exists": True if v == "yes" else False}}, yes_no_mapping[k])}) for k,v in yes_no_filters.items()]
            match_condition = {"$and": inner_cond} if inner_cond else {}
            match_condition.update(exceptional_yes_no)
        match_condition.update(multiselect_query)
        return match_condition

    def handle_filters(self, json_data, default_yes_no_filters):
        input_filters = dict(default_yes_no_filters, **json_data.get("filters",{}))
        input_filters = dict(filter(lambda x:x[1], input_filters.items()))
        multiselect_filters = dict(filter(lambda x:x[0] not in default_yes_no_filters.keys(), input_filters.items()))
        self.logger.info("Multi select: {}".format(multiselect_filters))
        return input_filters, multiselect_filters

    def main(self, gjob, gdata):
        start_time = time.time()
        self.logger.info("Call received..!!")
        json_data = json.loads(gdata.data)
        marketing_view_data = {}
        socket_id = json_data["uId"]
        data_to_send = {
            "marketing_view_data":{},
            "sId":socket_id
            }
        print json.dumps(json_data, indent=4)
        try:
            self.check_data()
            ############# prerequisite ################
            if "section" not in json_data:
                self.logger.warning("section is missing in json_data")
                json_data["section"] = "accounts"
            ###########################################
            section = json_data["section"]
            email = json_data["email"]
            key_to_save = self.prefix_name + "_" + socket_id

            asmi_campaign_id = json_data.get("asmi_campaign_id","")
            if not asmi_campaign_id:
                asmi_campaign_id = self.get_asmi_campaign_id(email, socket_id)

            identifier_dict = {"email": email,"asmi_campaign_id": asmi_campaign_id}

            self.logger.info("Campaign identifier: {}".format(identifier_dict))
            if json_data.get('build_campaign',False):
                json_data['accounts_from_flow'] = self.getAccountEnrichmentData(json_data)
            else :
                campaigns_identifier = {'accounts_from_flow':{'$exists':True},'flow_key':'account_enrichment','email':identifier_dict['email'],'asmi_campaign_id':identifier_dict['asmi_campaign_id']}
                mongo_doc = self.campaigns_metadata.find_one(campaigns_identifier)
                if mongo_doc:
                    json_data['accounts_from_flow'] = mongo_doc.get("accounts_from_flow",[])
            if 'accounts_from_flow' in  json_data: json_data['flow_key_from'] = 'account_enrichment'
            json_data = self.change_filter_keynames(json_data, True)
            if not json_data.get("table_view",False) and not json_data.get("export",False) : json_data = self.get_stepwise_filters(json_data, section, identifier_dict)
            box_values = json_data.get("accounts_view", {})
            marketing_view_data = self.section_mapping[section](json_data, box_values, key_to_save, identifier_dict)
            marketing_view_data["asmi_campaign_id"] = asmi_campaign_id
        except Exception as e:
            self.logger.error("Error in main: {0}\n{1}".format(traceback.format_exc(),e))
        data_to_send["marketing_view_data"] = self.change_filter_keynames(marketing_view_data)

        if json_data.get("flow_key_from","")=="campaign_analyzer" :
            data_to_send['marketing_view_data']["flow_key_from"]=json_data["flow_key_from"]
            data_to_send['marketing_view_data']["analyzer_search_criteria"] = json_data.get("analyzer_search_criteria",{})
        if json_data.get('clear',False) :
            self.campaigns_metadata.update(identifier_dict,{"$set":{"selected_values."+section: {}}}, upsert=True)
            data_to_send['marketing_view_data']["selected_filters"]={}
        socketIO.emit("marketing_view_data", data_to_send)
        self.logger.info("Data send to ui")
        self.logger.info("Total Time: " + str(time.time() - start_time) + " seconds")
        print "----"*30
        return json.dumps({})

    def get_contact_insights(self, contacts_list):
        insight_statements = []
        try:
            designation_data = {}
            function_data = {}
            invalid_funcs = ["No Desig","Others"]
            invalid_desg_level = ["No Desig", "Others"]
            function_data = {}
            designation_data = {}
            for each in contacts_list:
                percent_val = each.get("touched_percent")
                engage_val = each.get("engagement")
                if percent_val and each["FunctionName"] not in invalid_funcs:
                    function_data.setdefault(each['FunctionName'],[]).append(percent_val)
                    del each["touched_percent"]
                if engage_val:
                    designation_data.setdefault(engage_val, []).append(each['Desig_Level'])

            if designation_data.get("High",[]):
                desg_level_counts = Counter(designation_data["High"]).most_common()
                if len(desg_level_counts) > 1 and desg_level_counts[0][0] not in invalid_desg_level:
                    insight_statements.append("Contacts having {desg_level} level designations has high engagement for the selected contacts".format(desg_level=desg_level_counts[0][0]))

            if function_data and len(function_data) > 1:
                function_data = dict(map(lambda x:(x[0],np.mean(x[1])), function_data.items()))
                function_data = OrderedDict(sorted(function_data.items(), key=lambda x:x[1], reverse=True))
                statement = "Contacts with {func} as job function has highest ".format(
                    func=", ".join(function_data.keys()[:2])
                    )
                if max(function_data.values()) - min(function_data.values()) >= 40:
                    statement += "while {func} contacts has lowest ".format(func=function_data.keys()[-1])
                statement += "touched ratio for the selected contacts"
                insight_statements.append(statement)
        except Exception as e:
            self.logger.error("Error in get_contact_insights: {0}\n{1}".format(traceback.format_exc(),e))
        return insight_statements

    def get_prod_ind_insights(self, accounts_data, step):
        insights_data = {}
        try:
            ins_key = "product_name" if step == 1 else "industry"
            insights_data["top_list"] = self.get_top_prod_ind_data(accounts_data, ins_key)
            top_graph_data = {}
            valid_graph_accounts = filter(lambda x:x.get("deals_info"), accounts_data)
            for each in valid_graph_accounts:
                top_graph_data.setdefault(each[ins_key],{}).setdefault("icp_rating",[]).append(int(each["icp_rating"]))
                top_graph_data.setdefault(each[ins_key],{}).setdefault("engagment_rating",[]).append(int(each["engagment_rating"]))

            for ins_val, data in top_graph_data.items():
                avg_icp = np.mean(data["icp_rating"])
                avg_engagement = np.mean(data["engagment_rating"])
                top_graph_data[ins_val] = avg_icp * avg_engagement

            top_graph_keys = dict(sorted(top_graph_data.items(), key=lambda x:x[1], reverse=True)[:5]).keys()

            graph_data = {}
            for each in valid_graph_accounts:
                ins_val = each[ins_key]
                if ins_val in top_graph_keys:
                    graph_data.setdefault(ins_val,{"past_success":0,"in_pipeline":0,"untapped":0, "closed_dropped":0, "total":0})

                    graph_data[ins_val]["total"] += 1
                    num_added = False
                    if each["deals_info"].get("closed_won",[]):
                        graph_data[ins_val]["past_success"] += 1
                        num_added = True
                    elif each["deals_info"].get("opportunities_in_pipelines",[]):
                        graph_data[ins_val]["in_pipeline"] += 1
                        num_added = True
                    elif int(each["icp_rating"]) >= 2:
                        graph_data[ins_val]["untapped"] += 1

                    if not num_added and each["deals_info"].get("closed_dropped",[]):
                        graph_data[ins_val]["closed_dropped"] += 1

            if graph_data:
                insights_data["hot_tips"], graph_data = self.get_hot_tips(graph_data, ins_key)
                insights_data["insights_graph"] = {
                    "heading": "{ins_type} level insights basis fit, engagement and past success".format(ins_type=("Product" if step == 1 else "Industry")),
                    "label_info": {
                        "past_success": "Accounts with past success",
                        "in_pipeline": "In Pipeline",
                        "untapped": "Untapped Accounts"
                        },
                    "graph_data": graph_data
                    }

            if insights_data.get("top_list",[]) and not insights_data.get("hot_tips",[]):
                insights_data["default_insight_heading"] = "View top {ins_type} with highest Engagement and ICP rating".format(ins_type=("Products" if step == 1 else "Industries"))
        except Exception as e:
            self.logger.error("Error in get_prod_ind_insights: {0}\n{1}".format(traceback.format_exc(), e))
        return insights_data

    def get_hot_tips(self, graph_data, ins_key):
        hot_tips = []
        valid_keys = ["past_success", "in_pipeline", "untapped"]
        try:
            if ins_key == "product_name":
                highest_val = sorted(graph_data.items(), key=lambda x:x[1]["untapped"], reverse=True)[0]
                statement = "{ins_val} has high fitment and engagement for {total_accounts} accounts out of which there are {untapped_accounts} accounts that have still not had a success in {ins_val}".format(
                    ins_val=highest_val[0],
                    total_accounts=sum(highest_val[1].values()),
                    untapped_accounts=highest_val[1]["untapped"]
                    )
                hot_tips.append(statement)
            else:
                industry_rate_info = {}
                for ins_val, data in graph_data.items():
                    closed_won_accounts = data["past_success"]
                    closed_won_dropped_accounts = data["past_success"] + data["closed_dropped"]
                    total_accounts = data["total"]
                    success_rate = round(((closed_won_accounts / float(closed_won_dropped_accounts)) * 100), 2) if closed_won_dropped_accounts else 0
                    penetration_rate = round(((closed_won_accounts / float(total_accounts)) * 100), 2) if total_accounts else 0
                    industry_rate_info.setdefault(ins_val,{}).setdefault("success_rate", success_rate)
                    industry_rate_info.setdefault(ins_val,{}).setdefault("penetration_rate", penetration_rate)

                industry_rate_info = sorted(industry_rate_info.items(), key=lambda x:x[1]["success_rate"], reverse=True)
                for ins_val, data in industry_rate_info:
                    if data["success_rate"] >= 30 and data["penetration_rate"] <= 30:
                        statement = "{ins_val} is the most preferred industry as it has success rate of {success_rate}% and penetration rate of {penetration_rate}%".format(
                            ins_val=ins_val,
                            success_rate=data["success_rate"],
                            penetration_rate=data["penetration_rate"]
                            )
                        hot_tips.append(statement)
                        break
        except Exception as e:
            self.logger.error("Error in get_hot_tips: {}".format(e), exc_info=True)
        graph_data = dict(map(lambda x:(x[0], dict(filter(lambda y:y[0] in valid_keys, x[1].items()))), graph_data.items()))
        graph_data = OrderedDict(sorted(graph_data.items(), key=lambda x:sum(x[1].values())))
        return hot_tips, graph_data

    def get_top_prod_ind_data(self, accounts_data, ins_key):
        top_prod_ind_data = []
        try:
            icp, engagment = zip(*map(lambda x:(x["icp_rating"], x["engagment_rating"]), accounts_data))
            max_icp, max_engagement = sorted(icp, reverse=True)[0], sorted(engagment, reverse=True)[0]
            top_items_metadata = {
                "icp_rating": {"value": max_icp, "text": "ICP Fitment rating"},
                "engagment_rating": {"value": max_engagement, "text": "Engagement rating"}
                }

            for k_name, metadata in top_items_metadata.items():
                top_items = []
                other_k_name = [i for i in top_items_metadata.keys() if i != k_name][0]
                max_accounts_data = sorted(filter(lambda x: x[k_name] == top_items_metadata[k_name]["value"], accounts_data), key=lambda x:int(x[other_k_name]), reverse=True)
                for each in max_accounts_data:
                    if each[ins_key] not in top_items:
                        top_items.append(each[ins_key])
                    if len(top_items) >= 5:
                        break

                if top_items:
                    if len(top_items) == 1:
                        prefix = "Product" if ins_key == "product_name" else "Industry"
                    else:
                        prefix = "Top {list_len} {list_type}".format(
                            list_len=len(top_items),
                            list_type=("products" if ins_key == "product_name" else "industries")
                            )

                    statement = prefix + " with the highest {insights_type}.".format(insights_type=top_items_metadata[k_name]["text"])
                    top_prod_ind_data.append({
                        "heading": statement,
                        "values": deepcopy(top_items)
                        })
        except Exception as e:
            self.logger.error("Error in get_top_prod_ind_data: {0}\n{1}".format(traceback.format_exc(), e))
        return top_prod_ind_data

    def modify_selected_filters(self, default_yes_no_filters, input_filters, section, step):
        selected_filters = dict(default_yes_no_filters, **input_filters)
        valid_keys = sum(map(lambda x:x["filter_keys"], self.filter_data[section]["filter_section"][step]),[]) + default_yes_no_filters.keys()
        selected_filters = OrderedDict(map(lambda x:(x,selected_filters[x]), filter(lambda k:k in selected_filters, valid_keys)))
        # selected_filters = dict(filter(lambda x:x[0] in valid_keys, selected_filters.items()))
        selected_filters = OrderedDict(map(lambda x:(self.excel_field_name_map.get(x[0],x[0]),x[1]), selected_filters.items()))
        return selected_filters

    def process_contacts_list(self, contacts_list, export=False):
        #ordered_all_fields = ["Desig_Level","Designation", "engagement", "FunctionName","Region","Company Name","Email ID", "OfficeDirectTelNo", "MobileNo","Tel1", "Tel2", "Tel3", "Tel4", "Tel5", "Tel6"]
        ordered_all_fields = ["Desig_Level","Designation", "engagement", "FunctionName","Region","Company Name"]
        person_name_keys = ["PrefixDesc", "FirstName", "MiddleName", "LastName"]
        ordered_all_fields.insert(0, "Name")

        additional_fields = ["Country", "Segments", "SFDC Account Name", "Website", "BuildingNo", "BuildingName", "StreetNo", "StreetName", "Locality", "CityDesc", "StateDesc", "PINCode", "STDAccessNo"]
        if export:
            ordered_all_fields = ordered_all_fields + additional_fields

        for contact in contacts_list:
            contact["Name"] = " ".join(filter(None,map(lambda x:unidecode(contact.get(x,"")), person_name_keys))).strip()
            if "previously_reached_touched" in contact: del contact["previously_reached_touched"]
            if "touched_percent" in contact: del contact["touched_percent"]

        contacts_list = map(lambda x:OrderedDict(filter(lambda val:val[1], map(lambda k:(self.excel_field_name_map.get(k,k.title()), x.get(k)),ordered_all_fields))), contacts_list)
        return contacts_list

    def process_campaigns_list(self, campaigns_list):
        modified_list = deepcopy(campaigns_list)
        ordered_all_fields = ["Id", "Name", "Product Portfolio", "No of Members", "Audience Type"]
        for each in modified_list:
            each["Product Portfolio"] = ", ".join(each["Product Portfolio"].split(";"))
            each["No of Members"] = str(each["No of Members"])
            if each.get("current_account_contacts",[]): del each["current_account_contacts"]
        modified_list = map(lambda x:OrderedDict(filter(lambda val:val[1], map(lambda k:(k, x.get(k)),ordered_all_fields))), modified_list)
        return modified_list

    def get_contacts_count(self, sfdc_account_names):
        count = 0
        try:
            # currently 12 accounts are missing out of 12889 due to special characters. E.g. O?Connor?s Engineering Sdn Bhd
            sfdc_account_names = filter(None, sfdc_account_names)
            count = self.contacts_collection.find(
                {"$or":[
                    {"SFDC Account Name":{"$in": sfdc_account_names}},
                    {"Company Name":{"$in": sfdc_account_names}}
                    ]}
                ).count()
        except Exception as e:
            self.logger.error("Error in get_contacts_count: {0}\n{1}".format(traceback.format_exc(), e))
        return count

    def add_reached_touched_info(self, contacts_list, account_mapping_dict):
        try:
            previously_reached_touched = {}
            match_condition = {"sfdc_id":{"$in": account_mapping_dict.keys()}}
            marketing_touch_data = list(self.marketing_touch_collection.aggregate([
                {"$match": match_condition},
                {"$addFields":{"collection_name": self.marketing_touch_collection.name, "date":"$Touch Date"}},
                {"$project": {"_id":0,"Touch Date":0, "Account ID":0}}], allowDiskUse=True))
            # reached_touch_data = list(self.campaigns_reached_touched_collection.aggregate([
            #     {"$match": match_condition},
            #     {"$addFields":{"collection_name": self.campaigns_reached_touched_collection.name, "date":"$Date"}},
            #     {"$project": {"_id":0,"Date":0, "AccountID":0}}], allowDiskUse=True))

            matched_fiels = ["First Name", "Last Name", "Account Name"]
            # for each in (marketing_touch_data + reached_touch_data):
            for each in marketing_touch_data:
                key = "_".join(map(lambda x:each.get(x,"_").strip().lower(), matched_fiels))
                previously_reached_touched.setdefault(key,[])
                if each not in previously_reached_touched[key]:
                    previously_reached_touched[key].append(each)

            if previously_reached_touched:
                for each in contacts_list:
                    key = "_".join(map(lambda x:each.get(x,"_").strip().lower(), ["FirstName", "LastName", "SFDC Account Name"]))
                    if previously_reached_touched.get(key,[]):
                        each["previously_reached_touched"] = previously_reached_touched[key]

            contacts_list = sorted(contacts_list, key=lambda x: len(x.get("previously_reached_touched",[])), reverse=True)
        except Exception as e:
            self.logger.error("Error in add_reached_touched_info: {0}\n{1}".format(traceback.format_exc(), e))
        return contacts_list

    def add_contact_engagement(self, contacts_list):
        try:
            contact_sort_order = {"High":3, "Medium":2, "Low":1, "No Engagement":0}
            touched_percent_vals = []
            for each in contacts_list:
                touched_percent = None
                if each.get("previously_reached_touched",[]):
                    touched_campaigns = filter(lambda x:x["Reached/Touched"] == "Touched", each["previously_reached_touched"])
                    touched_percent = round((len(touched_campaigns) / float(len(each["previously_reached_touched"]))) * 100, 2)
                    # del each["previously_reached_touched"]

                touched_percent_vals.append(touched_percent)
                each["touched_percent"] = touched_percent

            not_none_vals = list(set(filter(lambda x: x is not None, touched_percent_vals)))
            lower_limit = np.percentile(not_none_vals, 20) if not_none_vals else None
            upper_limit = np.percentile(not_none_vals, 80) if not_none_vals else None

            for each in contacts_list:
                each["engagement"] = "No Engagement"
                if upper_limit and upper_limit <= each["touched_percent"]:
                    each["engagement"] = "High"
                elif lower_limit and lower_limit < each["touched_percent"] < upper_limit:
                    each["engagement"] = "Medium"
                elif each["touched_percent"] is not None:
                    each["engagement"] = "Low"

            contacts_list = sorted(contacts_list, key=lambda x: contact_sort_order.get(x["engagement"],0), reverse=True)
        except Exception as e:
            self.logger.error("Error in add_contact_rating: {0}\n{1}".format(traceback.format_exc(), e))
        return contacts_list

    def handle_special_contact_filters(self, match_condition, account_mapping_dict):
        match_condition.update(
            {"$or":[
                {"SFDC Account Name":{"$in":account_mapping_dict.values()}},
                {"Company Name":{"$in": account_mapping_dict.values()}}
                ]})
        additional_filters = {}
        special_filters_keys = ["engagement", "reached_in_this_fy", "touched_in_this_fy"]

        for spl_key in special_filters_keys:
            if match_condition.get(spl_key):
                if isinstance(match_condition[spl_key], str):
                    additional_filters[spl_key] = match_condition[spl_key]
                else:
                    additional_filters[spl_key] = match_condition[spl_key].get("$in",[])
                del match_condition[spl_key]
        return match_condition, additional_filters

    def get_additional_filtered_contacts(self, additional_filters, contacts_list):
        if additional_filters.get("engagement",[]):
            contacts_list = filter(lambda x:x["engagement"] in additional_filters["engagement"], contacts_list)

        current_fy_start_date = self.get_financial_year_start_date()
        if additional_filters.get("reached_in_this_fy"):
            value = additional_filters["reached_in_this_fy"]
            if value == "yes":
                contacts_list = filter(lambda cnt:any(map(lambda x: x["date"] >= current_fy_start_date, cnt.get("previously_reached_touched",[]))), contacts_list)
            else:
                contacts_list = filter(lambda cnt:all(map(lambda x: x["date"] < current_fy_start_date, cnt.get("previously_reached_touched",[]))), contacts_list)

        if additional_filters.get("touched_in_this_fy"):
            value = additional_filters["touched_in_this_fy"]
            if value == "yes":
                contacts_list = filter(lambda cnt:any(map(lambda x: x["date"] >= current_fy_start_date and x["Reached/Touched"] == "Touched", cnt.get("previously_reached_touched",[]))), contacts_list)
            else:
                contacts_list = filter(lambda cnt:all(map(lambda x: x["date"] < current_fy_start_date or x["Reached/Touched"] == "Reached", cnt.get("previously_reached_touched",[]))), contacts_list)

        for each in contacts_list:
            if "previously_reached_touched" in each: del each["previously_reached_touched"]
        return contacts_list

    def get_financial_year_start_date(self):
        date = datetime.today()
        year_of_date = date.year
        financial_year_start_date = datetime.strptime(str(year_of_date) + "-04-01","%Y-%m-%d")
        if date < financial_year_start_date:
            return datetime.strptime(str(financial_year_start_date.year - 1) + "-04-01","%Y-%m-%d")
        else:
            return datetime.strptime(str(financial_year_start_date.year) + "-04-01","%Y-%m-%d")

    def get_matrix_dim(self, data):
        matrix_dim = {"y": 3, "x": 3}
        try:
            all_dims = filter(None,sum(map(lambda secdata:map(lambda x: x["propensity_grid_matrix"], secdata["accounts"]), data),[]))
            all_dims = {i['y']:i for i in all_dims}
            if all_dims:
                matrix_dim = all_dims[max(all_dims)]
        except Exception as e:
            self.logger.error("Error in get_matrix_dim: {0}\n{1}".format(traceback.format_exc(),e))
        return matrix_dim

    def get_filtered_accounts(self, mongo_match_cond, box_values):
        filtered_results = []
        try:
            if not mongo_match_cond:
                filtered_results = self.getRedisData(self.prefix_name)
            if not filtered_results:
                filtered_results = list(self.campaign_builder_collection.aggregate([
                    {"$match": mongo_match_cond},
                    {"$project":{"_id":0}}
                    ], allowDiskUse=True))
            filtered_results = self.handle_grid_section(filtered_results, box_values)
        except Exception as e:
            self.logger.error("Error in get_filtered_accounts: {0}\n{1}".format(traceback.format_exc(),e))
        return filtered_results

    def handle_grid_section(self, data, box_values):
        try:
            all_segments = set(map(lambda x:x["mapped_segment"], data))
            to_change_segments = set(["SP -Telco","MES"])

            other_segments = all_segments - to_change_segments
            req_segments = all_segments.intersection(to_change_segments)
            if other_segments and req_segments:
                self.logger.info("Changing ICP values from 1 to 3 for {}".format(req_segments))
                self.logger.info("Current Segments: {}".format(all_segments))
                for each in data:
                    if each["mapped_segment"] in to_change_segments and each["icp_rating"] == '1':
                        each["icp_rating"] = '3'

            if box_values:
                data = filter(lambda x:dict(icp_rating=int(x["icp_rating"]), engagment_rating=int(x["engagment_rating"])) in box_values, data)
        except Exception as e:
            self.logger.error("Error in handle_grid_section\n" + traceback.format_exc() + e)
        return data

    def get_section_wise_info(self, filtered_results):
        section_wise_info = []
        try:
            for x,y in itertools.groupby(sorted(filtered_results,key=lambda x: (x['icp_rating'],x['engagment_rating'])),lambda x: (x['icp_rating'],x['engagment_rating'])):
                section_accounts = list(y)
                distinct_accounts = list(set(map(lambda x:x['sfdc_id'], section_accounts)))
                section_data = {
                    "icp_rating":x[0],
                    "engagment_rating":x[1],
                    "count":len(distinct_accounts),
                    "accounts": section_accounts
                    }
                section_wise_info.append(section_data)
        except Exception as e:
            self.logger.error("Error in get_section_wise_info\n" + traceback.format_exc() + e)
        return section_wise_info

    def get_stepwise_filters(self, json_data, section, identifier_dict):
        try:
            step = json_data.get("step",0)
            if section == "accounts":
                box_values = json_data.get("accounts_view", {}) if not json_data.get("back", False) else {}
                if section != "accounts": step = 0

                # step_grids = []
                step_filters = {}
                step_filters = {}
                selected_filters = {}
                previous_sections = self.section_steps[:zip(*self.section_steps)[0].index(section)]
                if previous_sections:
                    step = step + sum(zip(*previous_sections)[1]) + 1

                mongo_doc = self.campaigns_metadata.find_one(identifier_dict)
                mongo_filters = mongo_doc.get("filters",{}) if mongo_doc else {}
                mongo_grids = mongo_doc.get("grid_sections",{}) if mongo_doc else {}

                if mongo_filters and mongo_filters.get(str(step),{}):
                    step_filters = mongo_filters[str(step)]

                # step_grids = box_values
                # if not step_grids and mongo_grids and mongo_grids.get(str(step),{}):
                #     step_grids = mongo_grids[str(step)]
                # elif not step_grids and mongo_grids and mongo_grids.get(str(step - 1),{}):
                #     step_grids = mongo_grids[str(step - 1)]

                if json_data.get("clear", False):
                    step_filters = {}

                if json_data.get("filters",{}) and not json_data.get("back", False):
                    step_filters = json_data["filters"]

                invalid_keys = sum(map(lambda y:y.keys(),dict(filter(lambda x:int(x[0]) != step, mongo_filters.items())).values()),[])
                step_filters = dict(filter(lambda x:x[1] and x[0] not in invalid_keys, step_filters.items()))
                previous_step_filters = dict(filter(lambda x:int(x[0]) < step, mongo_filters.items())).values()
                for each in previous_step_filters:
                    selected_filters.update(each)
                selected_filters.update(step_filters)

                self.campaigns_metadata.update(identifier_dict, {
                    "$set":{"filters.{}".format(step): step_filters},
                    "$setOnInsert": {"insert_date": datetime.today()}
                    }, upsert=True)

                # if not json_data.get("table_view", False):
                #     mongo_grids[str(step)] = step_grids
                #     mongo_grids = dict(filter(lambda x:int(x[0]) <= step, mongo_grids.items()))
                #     self.campaigns_metadata.update(identifier_dict,{"$set":{"grid_sections": mongo_grids}}, upsert=True)

                self.campaigns_metadata.update(identifier_dict,{"$set":{"selected_values.{}".format(section): selected_filters}}, upsert=True)
                json_data["filters"] = selected_filters
                # json_data["accounts_view"] = step_grids
                # print "=====SELETE===>", selected_filters
                # print "=====S--GRID ==>", step_grids
            elif section == "contacts":
                mongo_doc = self.campaigns_metadata.find_one(identifier_dict)
                selected_filters = json_data.get("filters",{})
                if json_data.get("back",False) and mongo_doc:
                    selected_filters = mongo_doc.get("selected_values",{}).get(section,{})
                if json_data.get("clear", False):
                    selected_filters = {}
                json_data["filters"] = selected_filters
        except Exception as e:
            self.logger.error("Error in get_previous_filters: {0}\n{1}".format(traceback.format_exc(),e))
        return json_data

    def get_campaign_names(self, campaigns_list, current_display_campaigns):
        campaign_names = []
        try:
            for each in (current_display_campaigns + campaigns_list):
                if each.get("Name") not in campaign_names:
                    campaign_names.append(each["Name"])
        except Exception as e:
            self.logger.error("Error in get_campaign_names: {0}\n{1}".format(traceback.format_exc(), e))
        return campaign_names

    def get_count_dist(self, accounts_list):
        account_mapping_dict = self.get_account_mapping_dict(accounts_list)
        count_dist = {
            "accounts": len(account_mapping_dict.keys()),
            "contacts": self.get_contacts_count(account_mapping_dict.values())
            }
        return count_dist

    def get_account_mapping_dict(self, accounts_list):
        id_to_name_mapping = {}
        try:
            id_to_name_mapping = {x["sfdc_id"]: x["sfdc_name"] for x in accounts_list}
        except Exception as e:
            self.logger.error("Error in get_account_mapping_dict: {0}\n{1}".format(traceback.format_exc(), e))
        return id_to_name_mapping

    def get_filter_section_keys(self, section, step):
        data = deepcopy(self.filter_data[section]["filter_section"][step])
        for each in data:
            each["filter_keys"] = map(lambda x:self.excel_field_name_map.get(x,x), each["filter_keys"])
        return data

    def change_filter_keynames(self, data_dict, map_reverse=False):
        try:
            # note that the order of function excecution is important as Key names are changing
            if data_dict.get("filters",{}):
                if map_reverse:
                    reverse_keyname_mapping = {v:k for k,v in self.excel_field_name_map.items()}
                    data_dict["filters"] = OrderedDict(map(lambda x:(reverse_keyname_mapping.get(x[0],x[0]),x[1]), data_dict["filters"].items()))
                else:
                    data_dict["filters"] = OrderedDict(map(lambda x:(self.excel_field_name_map.get(x[0],x[0]),x[1]), data_dict["filters"].items()))
        except Exception as e:
            self.logger.error("Error in change_filter_keynames: {0}\n{1}".format(traceback.format_exc(),e))
        return data_dict

    def get_previous_section(self, section):
        pre_section = section
        ordered_sections = zip(*self.section_steps)[0]
        pre_index = ordered_sections.index(section) - 1
        if pre_index in range(len(ordered_sections)):
            pre_section = ordered_sections[pre_index]
        return pre_section

    def get_asmi_campaign_id(self, socket_id, email):
        unique_str = email + socket_id + str(int(time.time()))
        asmi_campaign_id = str(uuid.UUID(bytes=hashlib.md5(unique_str).digest()))
        return asmi_campaign_id

    ########################### sections ###########################
    def get_accounts(self, json_data, box_values, key_to_save, identifier_dict):
        section = "accounts"
        self.logger.info("inside section: " + section)
        accounts_data = {}
        accounts_list = []
        filtered_results = []
        try:
            step = json_data.get("step",0)
            table_view = json_data.get("table_view", False)
            if not table_view and not json_data.get("export", False):
                default_yes_no_filters = self.filter_data[section]["default_yes_no_filters"] if step == 3 else {}
                input_filters, multiselect_filters = self.handle_filters(json_data, default_yes_no_filters)
                match_condition = self.get_match_query(input_filters, multiselect_filters, section)

                if json_data.get('flow_key_from','') == 'account_enrichment':
                    match_condition['sfdc_id'] = {'$in':json_data.get('accounts_from_flow',[])}

                if json_data.get('analyzer_search_criteria',{}) and json_data.get('flow_key_from','') == 'campaign_analyzer':
                    selected_campaign = list(set(json_data.get('analyzer_search_criteria',{}).get('selected_campaign',[])))
                    if 'selected_campaign' in json_data['analyzer_search_criteria'] : del json_data['analyzer_search_criteria']['selected_campaign']
                    match_condition['sfdc_id'] = {'$in':self.analyzer_collection.find_one(json_data.get('analyzer_search_criteria',{})).get('accountIds',[])}
                    if selected_campaign and match_condition['sfdc_id'] :
                        # match_condition['sfdc_id']['$in'] = self.campaigns_reached_touched_collection.distinct("sfdc_id",{"sfdc_id":match_condition['sfdc_id'],"Campaign Name":{"$in":selected_campaign}})
                        match_condition['sfdc_id']['$in'] = self.marketing_touch_collection.distinct("sfdc_id",{"sfdc_id":match_condition['sfdc_id'],"Campaign Name":{"$in":selected_campaign}})

                accounts_data["filters"] = self.update_account_filters(match_condition, step)

                if step:
                    mongo_match_cond = deepcopy(match_condition)
                    if step in [1,2]:
                        key_to_ignore = "product_name" if step == 1 else "industry"
                        if key_to_ignore in mongo_match_cond: del mongo_match_cond[key_to_ignore]

                    filtered_results = self.get_filtered_accounts(mongo_match_cond, box_values)

                    if step in [1,2]:
                        accounts_data["account_insights"] = self.get_prod_ind_insights(filtered_results, step)
                    else:
                        section_wise_info = self.get_section_wise_info(filtered_results)
                        self.storeData(section_wise_info, key_to_save)
                        accounts_data["account_counts"] = map(lambda secdata:dict(filter(lambda x:x[0] not in ["accounts"],secdata.items())), section_wise_info)
                        accounts_data["propensity_grid_matrix"] = self.get_matrix_dim(section_wise_info)

                accounts_data["filter_section"] = self.get_filter_section_keys(section, step)
                accounts_data["selected_filters"] = self.modify_selected_filters(default_yes_no_filters, input_filters, section, step)
                distinct_account_names = self.campaign_builder_collection.distinct("sfdc_name", match_condition)
                accounts_data["count_dist"] = {
                    "accounts": len(distinct_account_names),
                    "contacts": self.get_contacts_count(distinct_account_names)
                    }

                variable = {"count_dist": accounts_data["count_dist"],"flow_key":json_data.get('flow_key_from','campaign_builder')}
                if json_data.get('flow_key_from','')=='account_enrichment': variable["accounts_from_flow"]=json_data.get('accounts_from_flow',[])

                self.campaigns_metadata.update(
                    identifier_dict, {
                        "$set": variable,
                        "$setOnInsert": {"insert_date": datetime.today()},
                        }, upsert=True)

            else:
                accounts_list = self.accountsView(key_to_save, box_values)
                print "===>", len(accounts_list)
                view_limit = 10
                offset = json_data.get("offset",0)
                accounts_data["accounts_view"] = {
                    "accounts": self.process_accounts_list(self.sampling(accounts_list, view_limit, offset)),
                    "total_count": len(accounts_list),
                    "limit": view_limit
                    }

                if json_data.get("export", False):
                    accounts_list = self.process_accounts_list(accounts_list)
                    accounts_data["excel_path"] = self.export_excel(json_data, accounts_list, section, identifier_dict)
        except Exception as e:
            self.logger.error("Error in get_accounts: {0}\n{1}".format(traceback.format_exc(), e))

        return accounts_data

    def get_tactic_dist(self,campaign_categories,match_condition):
        tactic_dist = {}
        try:
            if not campaign_categories: campaign_categories = self.sfcampaigns_collection.distinct("Campain_Category__c")
            if not match_condition: match_condition = {"Tactic Type":{"$in": campaign_categories}}
            #mongo_docs = list(self.campaigns_reached_touched_collection.aggregate([
            mongo_docs = list(self.marketing_touch_collection.aggregate([
                {"$match": match_condition},
                {"$group":{
                    "_id":"$Tactic Type",
                    "campaigns":{"$push":"$$ROOT"}
                    }},
                {"$addFields":{
                    "reached":{
                        "$filter": {
                            "input": "$campaigns",
                            "as": "campaigns",
                            "cond": {"$eq": ["$$campaigns.Reached/Touched", "Reached"]}
                            }},
                    "touched":{
                        "$filter": {
                            "input": "$campaigns",
                            "as": "campaigns",
                            "cond": {"$eq": ["$$campaigns.Reached/Touched", "Touched"]}
                            }}
                    }},
                {"$project":{
                    "_id":0,
                    "tactic":"$_id",
                    "reached_count":{"$size":"$reached"},
                    "touched_count":{"$size":"$touched"}
                    }},
                {"$sort":{"tactic":1}}
                ],allowDiskUse=True))

            for each in mongo_docs:
                total_count = float(each["reached_count"] + each["touched_count"])
                tactic_dist[each["tactic"]] = {
                    "total_count": int(total_count),
                    "reached_count": int(total_count - each["touched_count"]),
                    "touched_count": each["touched_count"],
                    "reached_percent": min(round((int(total_count - each["touched_count"]) / total_count) * 100, 2), 100.0),
                    "touched_percent": min(round((each["touched_count"] / total_count) * 100, 2), 100.0)
                    }
            # tactic_dist = dict(filter(lambda x:x[1].get("touched_percent"), tactic_dist.items()))
            tactic_dist = OrderedDict(sorted(tactic_dist.items(), key=lambda x:(x[1].get("touched_percent",0), x[1].get("total_count",0)), reverse=True))
        except Exception as e:
            self.logger.error("Error in get_tactics: {0}\n{1}".format(traceback.format_exc(), e))
        return tactic_dist

    def get_tactics(self, json_data, box_values, key_to_save, identifier_dict):
        section = "tactics"
        self.logger.info("inside section: " + section)
        tactic_data = {}
        tactic_dist = {}
        insight = ""
        try:
            if not json_data.get("back", False):
                accounts_list = self.accountsView(key_to_save, box_values)
                account_mapping_dict = self.get_account_mapping_dict(accounts_list)
            else:
                mongo_doc = self.campaigns_metadata.find_one(identifier_dict)
                account_mapping_dict = mongo_doc.get("accounts",{}) if mongo_doc else {}

            campaign_categories = self.sfcampaigns_collection.distinct("Campain_Category__c")

            match_condition = {
                "$or":[
                    {"Account Name":{"$in":account_mapping_dict.values()}},
                    {"sfdc_id": {"$in":account_mapping_dict.keys()}}
                    ],
                "Tactic Type":{"$in": campaign_categories}
                }
            # mongo_docs = list(self.campaigns_reached_touched_collection.aggregate([
            #     {"$match": match_condition},
            #     {"$group":{
            #         "_id":"$Tactic Type",
            #         "campaigns":{"$push":"$$ROOT"}
            #         }},
            #     {"$addFields":{
            #         "reached":{
            #             "$filter": {
            #                 "input": "$campaigns",
            #                 "as": "campaigns",
            #                 "cond": {"$eq": ["$$campaigns.Reached/Touched", "Reached"]}
            #                 }},
            #         "touched":{
            #             "$filter": {
            #                 "input": "$campaigns",
            #                 "as": "campaigns",
            #                 "cond": {"$eq": ["$$campaigns.Reached/Touched", "Touched"]}
            #                 }}
            #         }},
            #     {"$project":{
            #         "_id":0,
            #         "tactic":"$_id",
            #         "reached_count":{"$size":"$reached"},
            #         "touched_count":{"$size":"$touched"}
            #         }},
            #     {"$sort":{"tactic":1}}
            #     ],allowDiskUse=True))
            # for each in mongo_docs:
            #     total_count = float(each["reached_count"] + each["touched_count"])
            #     tactic_dist[each["tactic"]] = {
            #         "total_count": int(total_count),
            #         "reached_count": each["reached_count"],
            #         "touched_count": each["touched_count"],
            #         "reached_percent": round((each["reached_count"] / total_count) * 100),
            #         "touched_percent": round((each["touched_count"] / total_count) * 100)
            #         }

            tactic_dist = self.get_tactic_dist(campaign_categories,match_condition)
            if tactic_dist:
                touched_tactics = sorted(filter(lambda x:x[1]["touched_percent"],tactic_dist.items()), key=lambda x:(x[1]["touched_percent"],x[1]["total_count"]), reverse=True)
                if touched_tactics:
                    insight = "{tactic_name} has worked best for the accounts you have selected with {percent}% of touched success rate.".format(
                        tactic_name=touched_tactics[0][0],
                        percent=touched_tactics[0][1]["touched_percent"]
                        )
                    tactic_data.setdefault("insights",[]).append(insight)
            tactic_data["filter_section"] = self.get_filter_section_keys(section, 0)
            tactic_data["tactics_view"] = tactic_dist
            tactic_data["count_dist"] = {
                "accounts": len(account_mapping_dict.keys()),
                "contacts": self.get_contacts_count(account_mapping_dict.values())
                }
            tactic_data["filters"] = {"tactic":filter(None,campaign_categories)}

            mongo_doc = self.campaigns_metadata.find_one(identifier_dict)
            selected_tactic_val = mongo_doc.get("selected_values",{}).get("tactics",{}).get("tactic","") if mongo_doc else ""
            tactic_data["selected_filters"] = {"tactic": [selected_tactic_val]} if selected_tactic_val else {}

            self.campaigns_metadata.update(
                identifier_dict,
                {"$set":{
                    "accounts": account_mapping_dict,
                    "count_dist": tactic_data["count_dist"]
                    }}, upsert=True)

        except Exception as e:
            self.logger.error("Error in get_tactics: {0}\n{1}".format(traceback.format_exc(), e))
        return tactic_data

    def get_campaigns(self, json_data, box_values, key_to_save, identifier_dict):
        section = "campaigns"
        self.logger.info("inside section: " + section)
        campaigns_data = {}
        campaigns_list = []
        try:
            previous_section = self.get_previous_section(section)
            campaign_type = json_data["filters"].get("tactic","")
            if campaign_type:
                self.campaigns_metadata.update(identifier_dict,{"$set":{"selected_values.{}".format(previous_section): json_data["filters"]}}, upsert=True)
            else:
                campaign_type = self.campaigns_metadata.find_one(identifier_dict)["selected_values"][previous_section]["tactic"]

            mongo_doc = self.campaigns_metadata.find_one(identifier_dict)
            accounts_dict = mongo_doc.get("accounts",{}) if mongo_doc else {}
            account_names = map(lambda x:x.strip().lower(), accounts_dict.values())

            campaigns_data["count_dist"] = {
                "accounts": len(accounts_dict.keys()),
                "contacts": self.get_contacts_count(accounts_dict.values())
                }

            campaign_redis_key = key_to_save + "_" + "_".join(campaign_type.split() + map(lambda x:str(x), campaigns_data["count_dist"].values()))

            campaigns_list = self.getRedisData(campaign_redis_key)
            if not campaigns_list:
                campaigns_list = list(self.sfcampaigns_collection.aggregate([
                    {"$match":{"Campain_Category__c":campaign_type, "CampaignMembers.records":{"$exists":True}}},
                    {"$addFields":{
                        "current_account_contacts":{
                            "$filter":{
                                "input": "$CampaignMembers.records",
                                "as": "person",
                                "cond": {"$in": [{"$toLower":"$$person.CompanyOrAccount"}, account_names]}
                                }
                            }
                        }},
                    {"$project":{
                        "_id":0,
                        "Id":1,
                        "Name":1,
                        "current_account_contacts":1,
                        "Product Portfolio":"$Product_Portfolio__c",
                        "Audience Type":"$Audience__c",
                        "No of Members": {"$size":"$current_account_contacts"}
                        }},
                    {"$match":{"No of Members":{"$gt":0}}},
                    {"$sort":{"No of Members":-1}}
                    ], allowDiskUse=True))
                self.storeData(campaigns_list, campaign_redis_key)

            if campaigns_list:
                view_limit = 10
                offset = json_data.get("offset",0)
                campaigns_data["campaigns_view"] = {
                    "campaigns": self.process_campaigns_list(self.sampling(campaigns_list, view_limit, offset)),
                    "total_count": len(campaigns_list),
                    "limit": view_limit
                    }

                default_yes_no_filters = self.filter_data[section]["default_yes_no_filters"]
                input_filters = mongo_doc.get("selected_values",{}).get(section,{}) if mongo_doc and not json_data.get("clear", False) else {}
                current_selected_campaigns = json_data.get("selected_campaigns",[]) if not json_data.get("clear", False) else []

                campaigns_data["selected_filters"] = self.modify_selected_filters(default_yes_no_filters, input_filters, section, 0)
                campaigns_data["filter_section"] = self.get_filter_section_keys(section, 0)

                selected_campaigns_list = list(set(input_filters.get("selected_campaigns",[]) + current_selected_campaigns))
                campaigns_data["selected_campaigns"] = selected_campaigns_list

                self.campaigns_metadata.update(
                    identifier_dict,
                    {"$set":{
                        "selected_values.{}".format(section): input_filters,
                        "campaigns_list": campaigns_list,
                        "tactic": campaign_type,
                        "count_dist": campaigns_data["count_dist"]
                        }}, upsert=True)
            else:
                campaigns_data = self.get_contacts(json_data, box_values, key_to_save, identifier_dict)

            # temporarry call | need to remove this
            if json_data.get("clear", False):
                self.campaigns_metadata.update(identifier_dict,{"$set":{"selected_values.{}".format(section): {}}}, upsert=True)
        except Exception as e:
            self.logger.error("Error in get_campaigns: {0}\n{1}".format(traceback.format_exc(), e))
        return campaigns_data

    def get_contacts(self, json_data, box_values, key_to_save, identifier_dict):
        section = "contacts"
        self.logger.info("inside section: " + section)
        contacts_data = {}
        campaign_contacts = []
        try:
            previous_section = self.get_previous_section(section)
            mongo_doc = self.campaigns_metadata.find_one(identifier_dict)
            account_mapping_dict = mongo_doc.get("accounts",{}) if mongo_doc else {}
            if json_data.get('analyzer_search_criteria',{}) and json_data.get('flow_key_from','') == 'campaign_analyzer' and (json_data.get('analyzer_search_criteria',{}).get('section') or json_data["filters"].get('tactic','')):
                if not json_data.get('back',False) and json_data.get('analyzer_search_criteria',{}).get("section","")=='campaigns':
                    self.campaigns_metadata.update(identifier_dict,{"$set":{"selected_values.tactics": json_data["filters"]}}, upsert=True)
                if not account_mapping_dict:
                    accounts_list = self.accountsView(key_to_save, box_values)
                    account_mapping_dict = self.get_account_mapping_dict(accounts_list)
                self.campaigns_metadata.update(identifier_dict,{"$set":{"accounts": account_mapping_dict}})

            include_exclude_keys = ["previous_campaign_contacts", "campaign_names", "tactic"]
            if json_data.get("back", False):
                include_exclude_data = self.campaigns_metadata.find_one(identifier_dict).get("selected_values",{}).get(previous_section,{})
            else:
                include_exclude_data = dict(filter(lambda x:x[0] in include_exclude_keys and x[1], json_data.get("filters",{}).items()))
                if include_exclude_data:
                    include_exclude_data["selected_campaigns"] = json_data.get('selected_campaigns',[])
                self.campaigns_metadata.update(identifier_dict,{"$set":{"selected_values.{}".format(previous_section): include_exclude_data}}, upsert=True)

            if include_exclude_data.get("previous_campaign_contacts","").strip().lower() == "include" and include_exclude_data.get("selected_campaigns",[]):
                campaign_contacts = mongo_doc.get("campaigns_list",[]) if mongo_doc else []
                campaign_contacts = filter(lambda x:x.get("Id","") in include_exclude_data.get("selected_campaigns",[]), campaign_contacts)
                campaign_contacts = filter(None,sum(map(lambda x:x.get("current_account_contacts",[]), campaign_contacts),[]))

            json_data["filters"] = dict(filter(lambda x:x[0] not in include_exclude_keys and x[1], json_data.get("filters",{}).items()))

            default_yes_no_filters = self.filter_data[section]["default_yes_no_filters"]
            input_filters, multiselect_filters = self.handle_filters(json_data, default_yes_no_filters)
            match_condition = self.get_match_query(input_filters, multiselect_filters, section)
            match_condition, additional_filters = self.handle_special_contact_filters(match_condition, account_mapping_dict)
            contacts_list = list(self.contacts_collection.aggregate([
                {"$match": match_condition},
                {"$project":{"_id":0}}
                ], allowDiskUse=True))

            # NOTE: Order of execution is important

            contacts_list = self.add_reached_touched_info(contacts_list, account_mapping_dict)
            contacts_list = self.add_contact_engagement(contacts_list)
            contacts_data["filters"] = self.update_contact_filters(match_condition, contacts_list)
            contacts_list = self.get_additional_filtered_contacts(additional_filters, contacts_list)
            contacts_data["selected_filters"] = self.modify_selected_filters(default_yes_no_filters, input_filters, section, 0)
            contacts_data["filter_section"] = self.get_filter_section_keys(section, 0)
            contacts_data["insights"] = self.get_contact_insights(contacts_list)
            contacts_data["campaign_data"] = bool(mongo_doc.get("campaigns_list",[]) if mongo_doc else [])

            view_limit = 10
            offset = json_data.get("offset",0)
            contacts_data["contacts_view"] = {
                "contacts": self.process_contacts_list(self.sampling(contacts_list, view_limit, offset)),
                "total_count": len(contacts_list),
                "limit": view_limit
                }
            contacts_data["count_dist"] = {
                "accounts": len(account_mapping_dict.keys()),
                "contacts": len(contacts_list) + len(campaign_contacts)
                }

            if json_data.get("export", False):
                contacts_list = self.process_contacts_list(contacts_list, True)
                contacts_data["excel_path"] = self.export_excel(json_data, contacts_list, section, identifier_dict, campaign_contacts)

            self.campaigns_metadata.update(
                identifier_dict,
                {"$set":{
                    "selected_values.{}".format(section): json_data["filters"],
                    "count_dist": contacts_data["count_dist"]
                    }}, upsert=True)

            self.storeData(contacts_list, key_to_save + "_" + section)
        except Exception as e:
            self.logger.error("Error in get_contacts: {0}\n{1}".format(traceback.format_exc(), e))
        return contacts_data

    def track_campaigns(self, json_data, box_values, key_to_save, identifier_dict):
        section = "track"
        self.logger.info("inside section: " + section)
        tracking_data = {}

        tracking_val = True
        tracking_keys = ["campaign_name","campaign_id","start_date","end_date"]
        try:
            campaign_data = self.campaigns_metadata.find_one(identifier_dict)

            if json_data.get("tracking_status",{}):
                track_details = json_data["tracking_status"]
                if track_details.get("tracking",""):
                    tracking_val = True if track_details["tracking"].strip().lower() == "yes" else False
                    campaign_data["tracking"] = tracking_val
                    if not tracking_val:
                        campaign_data = dict(filter(lambda x:x[0] not in tracking_keys, campaign_data.items()))

                track_details = dict(filter(lambda x:x[0] in tracking_keys and x[1] and x[1].strip().lower() != "invalid date", track_details.items()))
                if tracking_val and campaign_data and track_details.get("campaign_name",""):
                    campaign_data.update(track_details)
                self.campaigns_metadata.update(identifier_dict, campaign_data, upsert=True)
            else:
                form_data = {}
                track_performance = ""
                if "tracking" in campaign_data:
                    track_performance = "yes" if campaign_data["tracking"] else "no"
                    if campaign_data["tracking"]:
                        form_data = dict(filter(lambda x:x[0] in tracking_keys, campaign_data.items()))

                tracking_data["count_dist"] = campaign_data.get("count_dist",{})
                tracking_data["tracking_status"] = form_data
                tracking_data["track_performance"] = track_performance
        except Exception as e:
            self.logger.error("Error in track_campaigns: {0}\n{1}".format(traceback.format_exc(), e))
        return tracking_data

    def getAccountEnrichmentData(self, json_data):
        coverage_account_ids = []
        socket_id = ""
        unique_id = json_data["unique_id"]
        coverage_data = self.coverage_status['asmi_user_request_collection'].find_one({"unique_id":unique_id},{"_id":0})
        if coverage_data:
            socket_id = coverage_data["socket_id"]
            sheet_data = coverage_data["ASMIAccounts"] + coverage_data["SFAccounts"]
            coverage_account_ids = [acc["SFAccounts_Id"] for acc in sheet_data]
        return coverage_account_ids

if __name__ == '__main__':
    obj = CampaignBuilder()
    obj.logger.info("Waiting for call...")
    obj.gm_worker.work()
