import os
import json
import redis
import itertools
import traceback
import pandas as pd
from copy import deepcopy
from itertools import islice
from pymongo import MongoClient
from gearman import GearmanWorker
from socketIO_client import SocketIO
from collections import OrderedDict, defaultdict
from opportunity.opportunity_worker import Opportunity
socketIO = SocketIO('localhost', 9054, transports=['websocket'])

class MarketingWorker(object):
    def __init__(self):
        self.opportunity_obj = Opportunity()
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=5)
        self.redis_key,self.redis_ttl = "propensity_marketing_view",86400
        self.directory = "./web/docs/marketing_view/"
        with open("./propensity/data/Product_Name_SFDC_mapping.json") as product_name:
            self.product_name = json.load(product_name)
        mongo_conn = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        self.icp_fitment_collection = mongo_conn["tata_sfdc_data"]['icp_fitment_backend']
        self.sfaccounts_collection = mongo_conn["tata_sfdc_data"]['SFAccounts']
        self.sfdeals_collection = mongo_conn["tata_sfdc_data"]['SFDeals']
        self.stage_mapping = self.get_stage_mapping()
        self.am_region_mapping = {k.strip().lower(): v for k,v in self.opportunity_obj.region_mapping.items()}
        self.gm_worker = GearmanWorker(["localhost:4730"])
        self.gm_worker.register_task("propensity_marketing_view", self.main)
        self.excel_field_name_map = {"sfdc_id": "Account ID", "sfdc_name": "Account Name", "rtm":"RTM", "hq_country": "HQ Country"}
        self.extract_data(True)

    def get_stage_mapping(self):
        opp_mapping = self.opportunity_obj.stage_mapping
        opp_stage_mapping = {}
        for k,v in opp_mapping.items():
            opp_stage_mapping.setdefault(v,[]).append(k)
        sfdeals_stage_mapping = dict(map(lambda x:(x.lower().replace(u"\u2013", "-"),x), self.sfdeals_collection.distinct('StageName')))
        final_stage_mapping = dict(map(lambda x:(x[0],map(lambda y:sfdeals_stage_mapping.get(y,y), x[1])), opp_stage_mapping.items()))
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
                {"$project":{
                    "_id": 0,
                    "sfdc_id":1,
                    "sfdc_name":1,
                    "product_name":"$marketing_view_data.k",
                    "industry":{"$ifNull":["$industry",""]},
                    "hq_region":{"$ifNull":["$hq_region",""]},
                    "hq_country": {"$ifNull":["$hq_country",""]},
                    "icp_rating": {"$ifNull":["$marketing_view_data.v.icp_rating","0"]},
                    "engagment_rating": {"$ifNull":["$marketing_view_data.v.engagment_rating","0"]},
                    "related_qualified_lead_from_marketing?": {"$ifNull":[{"$toLower":"$tooltip_data.Related Qualified Lead?"},"no"]},
                    "intent_status": {"$arrayElemAt":[{"$split":[{"$ifNull":["$tooltip_data.Degree of Account's focus","Unestablished"]},":"]},0]}
                    }}]))
            for each in fitment_data:
                each["industry"] = each["industry"].strip().title()
                each["hq_country"] = each["hq_country"].strip().title()
                each["hq_region"] = each["hq_region"].strip().title() if each["hq_region"].strip().lower() not in ["apac","mecaa"] else each["hq_region"].strip().upper()
        except Exception as e:
            print "Error in getIcpFitment:\n", traceback.format_exc(),e
        return fitment_data

    def getSFDeals(self, accountIds):
        try:
            sfdeals = list(self.sfdeals_collection.aggregate([
                {"$match":{"AccountId":{"$in":accountIds}}},
                {"$unwind":"$Products_Services__r.records"},
                {"$group":{
                    "_id":{
                        "account_id":"$AccountId",
                        "product_name":"$Products_Services__r.records.Product_Type__c"
                        },
                    "deals": {"$push":"$$ROOT"}
                    }
                },
                {"$addFields":{
                    "past_success_in_the_product?": {
                        "$filter": {
                            "input": "$deals",
                            "as": "deals",
                            "cond": {"$in": ["$$deals.StageName", self.stage_mapping['closed won']]}
                            }},
                    "related_opportunity_in_the_pipeline?": {
                        "$filter": {
                            "input": "$deals",
                            "as": "deals",
                            "cond": {"$in": ["$$deals.StageName", self.stage_mapping['opportunities in pipelines']]}
                            }}}
                },
                {"$project":{
                    "_id":0,
                    "sfdc_id": "$_id.account_id",
                    "product_name": "$_id.product_name",
                    "past_success_in_the_product?":{"$cond":{'if':{"$gte": [{"$size":"$past_success_in_the_product?"}, 1]}, 'then':"yes", "else": "no"}},
                    "related_opportunity_in_the_pipeline?":{"$cond":{"if":{"$gte": [{"$size":"$related_opportunity_in_the_pipeline?"}, 1]}, "then":"yes", "else": "no"}},
                   }}
                ],allowDiskUse=True))
        except Exception as e:
            print "Error in getSFDeals:\n", traceback.format_exc(),e
        return sfdeals

    def process_deals_data(self,sfdeals):
        try:
            grouped_sfdeals, temp = [],[]
            for d in sfdeals:
                if d['product_name']:
                    if "-" in d['product_name'] and not self.product_name.get(d['product_name']): temp.append(d['product_name'])
                    d['sfdeals_product_name'] = d['product_name']
                    d['product_name'] = self.product_name.get(d['product_name'],'')
            print "\t\tNo Mapping on product_name :",set(temp)

            for x,y in itertools.groupby(sorted(sfdeals,key=lambda x: (x['sfdc_id'],x['product_name'])),lambda x: (x['sfdc_id'],x['product_name'])):
                if x[1]:
                    grouped_list = list(y)
                    temp = {k:"yes" if any([True if each[k].lower() == 'yes' else False for each in grouped_list]) else "no" for k in ["past_success_in_the_product?","related_opportunity_in_the_pipeline?"]}
                    temp["product_name"], temp["sfdc_id"], temp["sfdeals"] = x[1],x[0], grouped_list
                    grouped_sfdeals.append(temp)
        except Exception as e:
            print "Error in process_deals_data", traceback.format_exc(),e
        return grouped_sfdeals

    def getMongoData(self):
        final_data = []
        try:
            icp_fitment_data = self.getIcpFitment()
            account_ids = list(set(map(lambda x:x["sfdc_id"], icp_fitment_data)))
            print "\tTotal ICP accounts: ",len(account_ids)
            sfdeals_data = self.getSFDeals(account_ids)
            sfdeals_data = self.process_deals_data(sfdeals_data)
            print "\tTotal Deals: ", len(sfdeals_data)
            merged_data = icp_fitment_data + sfdeals_data
            merged_data = [{k: v for d in list(y) for k, v in d.items()} for x,y in itertools.groupby(sorted(merged_data,key=lambda x: (x['sfdc_id'],x['product_name'])),lambda x: (x['sfdc_id'],x['product_name']))]
            for i in merged_data:
                if set(["sfdeals","icp_rating"]) <= set(i.keys()):
                    del i["sfdeals"]
                    final_data.append(i)
                elif set(["icp_rating"]) <= set(i.keys()):
                    i["past_success_in_the_product?"] = "no"
                    i["related_opportunity_in_the_pipeline?"] = "no"
                    final_data.append(i)

            final_data = self.add_sfdc_fields(final_data)
        except Exception as e:
            print "Error in getMongoData:\n", traceback.format_exc(),e
        return final_data

    def add_sfdc_fields(self, final_data):
        print "Adding Account owner names and RTM..."
        try:
            account_ids = list(set(map(lambda x:x["sfdc_id"],final_data)))
            sfaccounts_doc = list(self.sfaccounts_collection.aggregate([
                {"$match":{"Id":{"$in":account_ids}}},
                {"$project":{
                    "account_id":"$Id",
                    "rtm":"$Account_RTM__c",
                    "am_region": "$Account_Manager_Region__c",
                    "_id":0}}
                ]))
            sfdeals_doc = list(self.sfdeals_collection.aggregate([
                {"$match":{"AccountId":{"$in":account_ids}}},
                {"$group":{
                    "_id":"$AccountId",
                    "account_owners":{"$push":{"name":"$Account_Owner__c","last_modified_date":"$LastModifiedDate"}}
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
                    "recent_owner":{"$ifNull":["$recent_owner.name",""]}
                    }}
                ], allowDiskUse=True))
            merged_dict = self.merge_dict_lists(sfaccounts_doc, sfdeals_doc)
            for each in final_data:
                each["rtm"] = merged_dict.get(each.get("sfdc_id",""),{}).get("rtm","")
                each["account_owner"] = merged_dict.get(each.get("sfdc_id",""),{}).get("recent_owner","")
                each["am_region"] = self.am_region_mapping[merged_dict.get(each.get("sfdc_id",""),{}).get("am_region","").strip().lower()]
        except Exception as e:
            print "Error in add_sfdc_fields:\n", traceback.format_exc(), e
        return final_data

    def merge_dict_lists(self,l1, l2):
        merged_dict = defaultdict(dict)
        for l in (l1, l2):
            for elem in l:
                merged_dict[elem['account_id']].update(elem)
        return merged_dict

    def storeData(self, data, redis_key):
        try:
            self.redis_obj.setex(redis_key, self.redis_ttl, json.dumps(data))
        except Exception as e:
            print "Error in storeData:\n", traceback.format_exc(), e
        print "Saved data in redis: ", redis_key

    def getRedisData(self,redis_key):
        redis_data = []
        try:
            if self.redis_obj.exists(redis_key):
                redis_data = json.loads(self.redis_obj.get(redis_key))
        except Exception as e:
            print "Error in getRedisData:\n", traceback.format_exc(),e
        return redis_data

    def extract_data(self, init_call=False):
        data_dict = {}
        accounts_list = self.getRedisData(self.redis_key)
        if not accounts_list:
            print "Data not exists in Redis: ", self.redis_key
            accounts_list = self.getMongoData()
            self.storeData(accounts_list, self.redis_key)
        if not init_call:
            data_dict = {
                "accounts_list": accounts_list,
                "filters": {
                    "product_name": filter(None,list(set(map(lambda x:x["product_name"], accounts_list)))),
                    "hq_region": filter(None,list(set(map(lambda x:x["hq_region"], accounts_list)))),
                    "am_region": filter(None,list(set(map(lambda x:x["am_region"], accounts_list)))),
                    "hq_country": filter(None,list(set(map(lambda x:x["hq_country"], accounts_list)))),
                    "industry": filter(None,list(set(map(lambda x:x["industry"], accounts_list)))),
                    "rtm": filter(None,list(set(map(lambda x:x["rtm"], accounts_list))))
                    }
                }
        else:
            print "Data Succesfully saved in redis on INIT call..!!"
            print "****"*20
        return data_dict

    def applyFilter(self, data, input_filters):
        if data and input_filters:
            print "Filtered By : ",json.dumps(input_filters,indent=4)
            all_filter_combinations = self.get_dict_product(input_filters)
            data = filter(lambda x:any(map(lambda cond: self.is_subdict(cond,x), all_filter_combinations)), data)
        return data

    def is_subdict(self, small, big):
        return dict(big, **small) == big

    def get_dict_product(self, input_filters):
        dict_obj = deepcopy(input_filters)
        for k, v in dict_obj.items():
            if not isinstance(v, list):
                dict_obj[k] = [v]
        dict_product = []
        keys = dict_obj.keys()
        for element in itertools.product(*dict_obj.values()):
            dict_product.append(dict(zip(keys, element)))
        return dict_product

    def accountsView(self, redis_key, rating_combinations):
        data = []
        try:
            redis_data = self.getRedisData(redis_key)
            for r_dict in rating_combinations:
                e_rating = r_dict.get("engagment_rating","")
                icp_rating = r_dict.get("icp_rating","")
                for each in redis_data:
                    if each['engagment_rating'] == str(e_rating) and each['icp_rating'] == str(icp_rating):
                        data.append(each)
            data = sum(map(lambda x:x.get("accounts"), data),[])
            data = sorted(data, key=lambda x:x.get("sfdc_name"))
            print "Total Count:", len(data)
            ordered_columns = ["sfdc_id", "sfdc_name", "industry", "hq_country", "hq_region", "account_owner", "am_region", "rtm", "product_name", "icp_rating", "engagment_rating", "intent_status"]
            data = map(lambda x:OrderedDict(map(lambda k:(self.excel_field_name_map.get(k,k), x[k]),ordered_columns)), data)
        except Exception as e:
            print "Error in accountsView:\n", traceback.format_exc(),e
        return data

    def sampling(self, data_list, limit, offset):
        offset = offset * limit
        return list(islice(islice(data_list, offset, None), limit))

    def export_excel(self, socket_id, data):
        excel_name = ""
        try:
            directory_path = self.directory + socket_id + "/"
            if data:
                excel_name = self.redis_key + ".xlsx"
                df = pd.DataFrame(data)
                df = df.fillna('')
                df = df.applymap(lambda x:x.encode('ascii', 'replace'))
                df = df.rename(columns={str(each):str(self.excel_field_name_map.get(each,each)).replace("_"," ").title() for each in df.columns})
                if not os.path.exists(directory_path):os.makedirs(directory_path)
                excel_writer = pd.ExcelWriter(directory_path + excel_name, engine='xlsxwriter')
                df.to_excel(excel_writer, index=False)
                worksheet = excel_writer.sheets.values()[0]
                col_widths = [max([len(str(s)) for s in df[col].values] + [len(col)]) + 2 for col in df.columns]
                for i, width in enumerate(col_widths):
                    worksheet.set_column(i, i, width)
                print "Excel File genrated Succesfully.."
                excel_writer.save()
                excel_name = "../../" + directory_path.lstrip("./web/") + excel_name
        except Exception as e:
            print "Error in export_excel:\n", traceback.format_exc(),e
        return excel_name

    def update_filters(self, data_dict, filters_inputs):
        filter_dict = {}
        for each_key in data_dict["filters"].keys():
            filtered_items = []
            match_condition = self.filter_keys(each_key, filters_inputs)
            for account_info in data_dict["accounts_list"]:
                if all([any([x in account_info.items() for x in [(cond[0],i) for i in cond[1]]]) for cond in match_condition.items()]):
                    filtered_items.append(account_info)
            filter_dict[each_key] = sorted(filter(None,list(set(map(lambda x:x[each_key],filtered_items)))))
        return filter_dict

    def filter_keys(self, key_name, filters_inputs):
        return dict(filter(lambda x:x[0] != key_name, filters_inputs.items()))

    def main(self, gjob, gdata):
        print "Call received..!!"
        json_data = json.loads(gdata.data)
        marketing_view_data = {}
        socket_id = json_data["uId"]
        data_to_send = {
            "marketing_view_data":{},
            "sId":socket_id
            }
        try:
            json_data = self.change_filter_keynames(json_data, True)
            key_to_save = self.redis_key + "_" + socket_id
            if not json_data.get("accounts_view", {}):
                default_yes_no_filters = {
                    "past_success_in_the_product?": "no",
                    "related_qualified_lead_from_marketing?": "no",
                    "related_opportunity_in_the_pipeline?": "no"
                    }
                input_filters = dict(default_yes_no_filters, **json_data.get("filters",{}))
                input_filters = dict(filter(lambda x:x[1], input_filters.items()))
                multiselect_filters = dict(filter(lambda x:x[0] not in default_yes_no_filters.keys(), input_filters.items()))
                print "Multi select: ", multiselect_filters
                segment_wise_info = []
                marketing_view_data = self.extract_data()
                marketing_view_data["filters"] = self.update_filters(marketing_view_data, multiselect_filters)

                data = self.applyFilter(marketing_view_data["accounts_list"], input_filters)
                for x,y in itertools.groupby(sorted(data,key=lambda x: (x['icp_rating'],x['engagment_rating'])),lambda x: (x['icp_rating'],x['engagment_rating'])):
                    segment_accounts = list(y)
                    distinct_accounts = list(set(map(lambda x:x['sfdc_id'], segment_accounts)))
                    segment_data = {
                        "icp_rating":x[0],
                        "engagment_rating":x[1],
                        "count":len(distinct_accounts),
                        "accounts": segment_accounts
                        }
                    segment_wise_info.append(segment_data)

                self.storeData(segment_wise_info, key_to_save)

                marketing_view_data["account_counts"] = map(lambda segdata:dict(filter(lambda x:x[0] not in ["accounts"],segdata.items())), segment_wise_info)
                marketing_view_data["selected_filters"] = input_filters
                if "accounts_list" in marketing_view_data: del marketing_view_data["accounts_list"]
            else:
                print "Call for Accounts View: ", json_data
                accounts_data = self.accountsView(key_to_save, json_data["accounts_view"])
                if json_data.get("export", False):
                    marketing_view_data["excel_path"] = self.export_excel(socket_id, accounts_data)
                else:
                    view_limit = 10
                    offset = json_data.get("offset",0)
                    marketing_view_data["accounts_view"] = {
                        "accounts": self.sampling(accounts_data, view_limit, offset),
                        "total_count": len(accounts_data),
                        "limit": view_limit
                        }
        except Exception as e:
            print "Error in main\n", traceback.format_exc(),e
        data_to_send["marketing_view_data"] = self.change_filter_keynames(marketing_view_data)
        socketIO.emit("marketing_view_data", data_to_send)
        print "Data send to ui"
        print "----"*15
        return json.dumps({})

    def change_filter_keynames(self, data_dict, map_reverse=False):
        keyname_mapping = {
            "rtm": "RTM",
            "hq_region": "HQ Region",
            "industry": "Industry",
            "hq_country": "HQ Country",
            "am_region": "AM Region",
            "product_name": "Product Name"
            }
        if data_dict.get("filters",{}):
            if map_reverse:
                reverse_keyname_mapping = {v:k for k,v in keyname_mapping.items()}
                data_dict["filters"] = {reverse_keyname_mapping.get(k,k):v for k,v in data_dict["filters"].items()}
            else:
                data_dict["filters"] = {keyname_mapping.get(k,k):v for k,v in data_dict["filters"].items()}
        return data_dict

if __name__ == '__main__':
    obj = MarketingWorker()
    print "Waiting for call..."
    obj.gm_worker.work()
