import json
import traceback
from copy import deepcopy
from itertools import islice
from datetime import datetime
from unidecode import unidecode
from collections import Counter
from socketIO_client import SocketIO
from gearman import GearmanClient, GearmanWorker
from common.mongo_get_store import MongoGetStore
from helper.company_logo_crawler import LogoCrawler
socketIO = SocketIO('localhost', 9054, transports=['websocket'])

class InitialPlatform(object):

    def __init__(self):
        with open("web/config.json","r") as f:
            self.config = json.load(f)
        self.gm_client = GearmanClient([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.mongo_obj = MongoGetStore()
        self.logo_crawler = LogoCrawler()
        self.sfdeals_collection = self.mongo_obj.client["tata_sfdc_data"]["SFDeals"]
        self.triggers_collection = self.mongo_obj.client["tata_sfdc_data"]["SFDCTriggerData"]
        self.stage_mapping = {
            'qualified opportunity': 'opportunities in pipelines',
            'closed duplicate': 'closed duplicate',
            'closed dropped': 'closed dropped',
            'short listed': 'opportunities in pipelines',
            'identified opportunity': 'opportunities in pipelines',
            'verbal agreement': 'opportunities in pipelines',
            'proposal sent': 'opportunities in pipelines',
            'closed won - order accepted': 'closed won',
            'closed lost': 'closed dropped',
            'closed won- cof received': 'closed won',
            'closed won - order accepted': 'closed won',
            'closed won - cof received': 'closed won',
            'closed won - order processing': 'closed won',
            'shortlisted': 'opportunities in pipelines',
            'closed drop': 'closed dropped',
            }
        self.filters_mapping = {
            "opportunity_owner_regions": "Opportunity_Owner_s_Region__c",
            "opportunity_owner_names": "Opportunity_Owner_Name__c",
            "account_names": "sfdc_name",
            "product_names": "product_type"
            }
        self.gm_worker = GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task("landing_page_data",self.get_insights)

    def get_insights(self, gjob, gdata):
        print "call received"
        data = json.loads(gdata.data)
        person_email = data["email_id"]
        insights_data = {}
        try:
            if data["user_type"] == "analyst":
                # print json.dumps(data, indent=4)
                filters = data.get("filters",{})
                self.get_analyst_page(data, filters)
            else:
                insights_data = self.mongo_obj.get_landing_page_data(person_email)
                if not insights_data:
                    opportunity_info = self.sfdeals_collection.aggregate([
                        {"$match": {"Opportunity_Owner_Email__c":person_email}},
                        {"$group": {
                            "_id": {"account_id":"$AccountId"},
                            "account_id":{"$first":"$AccountId"},
                            "opportunity_details":{"$push":
                                {
                                   "opportunity_stage": "$StageName",
                                   "opportunity_bid_category": "$Order_Category__c",
                                   "opportunity_type": "$Opportunity_Type_Category__c",
                                   "opportunity_name": "$Name",
                                   "created_date": "$CreatedDate",
                                   "opportunity_owner_region": "$Opportunity_Owner_s_Region__c",
                                   "opportunity_tag": "$Opportunity_Tag__c",
                                   "opportunity_mrc": { "$ifNull": [ "$Opportunity_MRC__c", 0 ] }
                                }
                            }
                            }
                        },
                        {"$lookup": {
                            "from": "SFAccounts",
                            "localField": "_id.account_id",
                            "foreignField": "Id",
                            "as": "account_data"
                            },
                        },
                        {"$project":{
                            "account_name":{"$arrayElemAt":["$account_data.Name",0]},
                            "opportunity_details":1,
                            "account_id":1,
                            "_id":0
                            }
                        }

                    ])
                    opportunity_info = list(opportunity_info)
                    if opportunity_info:
                        # opportunity owner logs in
                        insights_data["companies"] = self.get_company_stats(opportunity_info)
                        insights_data["user_statistics"] = self.get_user_stats(insights_data, person_email)
                        # insights_data["all_statistics"] = self.get_general_stats(insights_data)
                        insights_data = self.filter_data(insights_data)
                        # insights_data["name"] = person_name
                        insights_data["email_id"] = person_email
                        self.mongo_obj.save_landing_page_data(insights_data)
                        for company in insights_data["companies"]:
                            if "opportunity_details" in company:
                                del company["opportunity_details"]
                insights_data.update({"sId":data["uId"]})
                for i in insights_data.get("companies",[]):
                     if not i["logo_path"]:
                         i["logo_path"] = "logo_images/company.jpg"
                     i["logo_path"] = "../../../" + i["logo_path"]
                socketIO.emit('landing_page_data', insights_data)
                print json.dumps(insights_data, indent=4)
                print "Landing page data emitted..!!"
                print "-------"*10
        except Exception as e:
            print "Exception in get_insights:\n", traceback.format_exc(),e
        return json.dumps({})

    def get_company_stats(self, opportunity_info):
        company_specific_stats = []
        try:
            for opp in opportunity_info:
                opp_type_info_dict = {}
                for each in opp.get("opportunity_details",[]):
                    opp_stage = self.get_updated_stage(each["opportunity_stage"])
                    opp_type_info_dict.setdefault(opp_stage,Counter({"count":0,"mrc":0}))
                    opp_type_info_dict[opp_stage] += Counter({"count":1,"mrc":each["opportunity_mrc"]})
                opp_type_info_dict = dict(map(lambda x:(x[0],dict(x[1])),opp_type_info_dict.items()))
                opp_type_info_dict["total"] = dict(sum(map(lambda x:Counter(x), opp_type_info_dict.values()), Counter()))
                for o_type in set(self.stage_mapping.values()):
                    o_type = o_type.replace(" ","_")
                    if o_type not in opp_type_info_dict:
                        opp_type_info_dict[o_type] = {"count":0,"mrc":0}
                map(lambda x:x[1].setdefault('mrc',0),opp_type_info_dict.items())
                opp_type_info_dict = self.convert_to_million(opp_type_info_dict)
                opp["opportunity_details"] = opp_type_info_dict
                opp["opportunities_in_pipelines"] = opp_type_info_dict.get("opportunities_in_pipelines",{}).get("count",0)
                # del opp["opportunity_details"]
                company_dict = self.mongo_obj.get_company_dict(opp["account_id"], opp["account_name"])
                opp["company_info"] = dict(filter(lambda x:x[0] in ["company_name","city","country"],company_dict.items())) if company_dict else {}
                opp["opportunity_page_flag"] = self.get_opportunity_page_flag(opp["account_id"])
                opp["logo_path"] = self.logo_crawler.get_image_link(company_dict)
                company_specific_stats.append(opp)
            # company_specific_stats = sorted(company_specific_stats, key=lambda x:(x["opportunity_stats"]["opportunities_in_pipelines"],x["opportunity_stats"]["total_opportunities_mrc"],x["opportunity_stats"]["closed_won"]), reverse=True)
        except Exception as e:
            print "Error in get_statistics:\n", traceback.format_exc(), e
        return company_specific_stats

    def get_opportunity_page_flag(self, account_id):
        flag_val = False
        try:
            account_deals_count = list(self.sfdeals_collection.aggregate([
                {"$match": {"AccountId":account_id}},
                {"$group": {
                    "_id": {"stage_name":"$StageName"},
                    "stage_name":{"$first":"$StageName"},
                    "count": {"$sum":1}
                    }
                }
                ]))
            vaild_opps = filter(lambda x:self.get_updated_stage(x["stage_name"]) == "opportunities_in_pipelines", account_deals_count)
            flag_val = bool(sum(map(lambda x:x['count'],vaild_opps)))
        except Exception as e:
            print "Error in get_opportunity_page_flag:\n", traceback.format_exc(), e
        return flag_val

    def get_user_stats(self,data, email_id):
        user_specific_stats = {}
        try:
            opportunity_info = {}
            user_data = self.sfdeals_collection.aggregate([
                {"$match": {"Opportunity_Owner_Email__c":email_id}},
                {"$group": {
                    "_id": {"opportunity_stage":"$StageName"},
                    "mrc":{"$sum": "$Opportunity_MRC__c"},
                    "count":{"$sum":1}
                    }
                },
                {"$project":
                    {"opportunity_stage":"$_id.opportunity_stage", "_id":0,"mrc":1,"count":1}}
                ])
            user_data = list(user_data)
            for each_stage in user_data:
                opp_stage = self.get_updated_stage(each_stage["opportunity_stage"])
                opportunity_info.setdefault(opp_stage,Counter({"count":0,"mrc":0}))
                opportunity_info[opp_stage] += Counter({"count":each_stage["count"], "mrc":each_stage["mrc"]})
            user_specific_stats["total"] = dict(sum(map(lambda x:Counter(x), opportunity_info.values()), Counter()))
            user_specific_stats["opportunities_in_pipelines"] = dict(opportunity_info.get("opportunities_in_pipelines",{"count":0,"mrc":0}))
            map(lambda x:x[1].setdefault('mrc',0),user_specific_stats.items())
            user_specific_stats = self.convert_to_million(user_specific_stats)
        except Exception as e:
            print "Error in get_user_stats:\n", traceback.format_exc(),e
        return user_specific_stats

    def convert_to_million(self, data_dict):
        for key, info in data_dict.items():
            info["mrc"] = round(info["mrc"]/1000000,4)
        return data_dict

    def get_updated_stage(self, stagename):
        stagename = unidecode(stagename.strip().lower())
        stagename = self.stage_mapping[stagename]
        stagename = stagename.replace(" ","_")
        return stagename

    # def get_general_stats(self, data):
    #     general_stats = {}
    #     documents = self.sfdeals_collection.aggregate([
    #         {"$group":{
    #             "_id":"$StageName",
    #             "count":{"$sum":1},
    #             "mrc":{"$sum":"$Opportunity_MRC__c"}
    #             }
    #         },
    #         {"$project":
    #             {"opportunity_stage":"$_id","_id":0,"count":1,"mrc":1}}
    #         ])
    #     documents = list(documents)
    #     if documents:
    #         all_opps = Counter()
    #         for each in documents:
    #             opp_stage = self.get_updated_stage(each["opportunity_stage"])
    #             del each["opportunity_stage"]
    #             general_stats.setdefault(opp_stage,Counter(each))
    #             general_stats[opp_stage] += Counter(each)
    #             all_opps += Counter(each)
    #         general_stats = dict(map(lambda x:(x[0], dict(x[1])), general_stats.items()))
    #         general_stats["total"] = dict(all_opps)
    #     return general_stats

    def filter_data(self, data):
        missing_compdict_docs = filter(lambda x:not x["company_info"], data["companies"])
        data["companies"] = filter(lambda x:x["company_info"], data["companies"])
        print "Missing: ",json.dumps(missing_compdict_docs, indent=4)
        if missing_compdict_docs:
            data_to_send = {
                "timestamp":121131,
                "uId": "TEST_ASMI_V2",
                "sfdc_accounts":missing_compdict_docs
            }
            # self.gm_client.submit_job("tata_chat_worker", json.dumps(data_to_send), background= True)
        return data


    ############################################  ANALYST PAGE SECTION STARTS ############################################################################
    def get_analyst_page(self, data, filter_inputs):
        analyst_page_data = {}
        main_category = filter_inputs.get("category","new_opportunities")
        try:
            triggers_mapping = {
                "new_owners": {"opportunity_updated.field": "Opportunity_Owner_Name__c"},
                "new_stage_names": {"opportunity_updated.field": "StageName"},
                "new_opportunities": {"opportunity_inserted":True},
                "new_products": {"products_inserted":{"$ne":None}}
            }
            for trigger_type, mongo_query in triggers_mapping.items():
                if main_category == trigger_type:
                    analyst_page_data[trigger_type] = self.get_trigger_data(mongo_query, filter_inputs, all_data=True)
                else:
                    analyst_page_data[trigger_type] = self.get_trigger_data(mongo_query, filter_inputs)
        except Exception as e:
            print "Error in get_analyst_page:\n", traceback.format_exc(), e

        print json.dumps({k:v.get("count","") for k,v in analyst_page_data.items()}, indent=4)
        analyst_page_data.update({"sId":data["uId"]})
        socketIO.emit("analyst_landing_page_data", analyst_page_data)
        print "Analyst landing page data emitted"
        print "-----"*15
        return analyst_page_data

    def get_trigger_data(self, match_condition, filter_inputs, all_data=False):
        return_data = {"count":0}
        try:
            match_condition.update({"Type": "New Order"})
            filter_condition = self.get_filter_query(filter_inputs)
            filter_match_condition = self.add_dicts(match_condition, filter_condition)
            group_condition = {"_id":None,"count":{"$sum":1}}
            if all_data:
                return_data["opportunities_list"] = []
                group_condition.update({
                    "opportunities_list":{"$push": {
                        "opportunity_name":"$Name",
                        "opportunity_id":"$Id",
                        "account_id":"$AccountId",
                        "account_name":"$sfdc_name",
                        "modified_date":"$LastModifiedDate",
                        "total_mrc":"$Total_MRC__c",
                        "product_names":"$product_type",
                        "data_requests": {"$size":{"$ifNull":[{"$arrayElemAt":["$user_inputs.data_requests",0]},[]]}}
                        }}})

            mongo_docs = list(self.triggers_collection.aggregate([
                {"$match":filter_match_condition},
                {"$lookup":{"from":"opportunity_user_inputs","localField":"Id","foreignField":"opportunity_id","as":"user_inputs"}},
                {"$group":group_condition},
                {"$project":{"_id":0}}
                ]))
            if mongo_docs:
                return_data = mongo_docs[0]
                if return_data.get("opportunities_list"):
                    for opp_data in return_data["opportunities_list"]:
                        if not opp_data["total_mrc"]: opp_data["total_mrc"] = 0
                        opp_data["modified_date"] = datetime.strftime(datetime.strptime(opp_data["modified_date"].split("T")[0],"%Y-%m-%d"),"%b %d, %Y")

                    return_data["opportunities_list"] = sorted(return_data["opportunities_list"], key=lambda x:(datetime.strptime(x["modified_date"],"%b %d, %Y"), x["total_mrc"], x["opportunity_name"]), reverse=(False if filter_inputs.get("sortBy","") == "asc" else True))
                    return_data["opportunities_list"] = self.sampling(return_data["opportunities_list"], filter_inputs)
                if all_data:
                    owner_name_condition = dict(filter(lambda x:x[0] in self.filter_keys("opportunity_owner_names"), filter_condition.items()))
                    account_name_condition = dict(filter(lambda x:x[0] in self.filter_keys("account_names"), filter_condition.items()))
                    region_condition = dict(filter(lambda x:x[0] in self.filter_keys("opportunity_owner_regions"), filter_condition.items()))
                    product_condition = dict(filter(lambda x:x[0] in self.filter_keys("product_names"), filter_condition.items()))
                    return_data["filters"] = {
                        "opportunity_owner_regions": self.triggers_collection.distinct("Opportunity_Owner_s_Region__c", self.add_dicts(match_condition,region_condition)),
                        "opportunity_owner_names": self.triggers_collection.distinct("Opportunity_Owner_Name__c", self.add_dicts(match_condition, owner_name_condition)),
                        "account_names": self.triggers_collection.distinct("sfdc_name", self.add_dicts(match_condition, account_name_condition)),
                        "product_names": self.triggers_collection.distinct("product_type", self.add_dicts(match_condition, product_condition))
                        }
                    # print "Filter ----> ", json.dumps({k:len(v) for k,v in return_data["filters"].items()}, indent=4)
        except Exception as e:
            print "Error in get_trigger_data:\n", traceback.format_exc(), e
        return return_data

    def get_filter_query(self, filter_inputs):
        query = {}
        try:
            for key, value in filter_inputs.items():
                if key in self.filters_mapping and value:
                    query[self.filters_mapping[key]] = value
        except Exception as e:
            print "Error in get_filter_query:\n", traceback.format_exc(), e
        return query

    def filter_keys(self, key_name):
        return dict(filter(lambda x:x[0] != key_name, self.filters_mapping.items())).values()

    def sampling(self, data_list, filter_inputs):
        offset = filter_inputs.get("offset",0)
        limit = filter_inputs.get("limit",10)
        return list(islice(islice(data_list, offset, None), limit))

    def add_dicts(self, dict1, dict2):
        result_dict = deepcopy(dict1)
        result_dict.update(dict2)
        return result_dict

if __name__ == '__main__':
    obj = InitialPlatform()
    print "Waiting for call.."
    obj.gm_worker.work()
    # obj.get_analyst_page({})
