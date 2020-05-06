import json
from datetime import datetime, timedelta
from dateutil.relativedelta import relativedelta
from gearman import GearmanWorker
from pymongo import MongoClient
from common.logger import Logger
from itertools import groupby
from campaign_center.campaign_builder_worker import CampaignBuilder
import fiscalyear
from collections import Counter, OrderedDict
from unidecode import unidecode
from pprint import pprint
from socketIO_client import SocketIO
socketIO = SocketIO('localhost', 9054, transports=['websocket'])

fiscalyear.START_MONTH = 4
FY_COUNT = 5

class GetGraphData(object):

    def __init__(self):
        """gets the data to bake bar plus line dual axis graph, LOB pie chart etc."""
        self.logger = Logger.init_logger(self.__class__.__name__)
        with open("web/config.json","r") as f:
            self.config = json.load(f)
        self.gm_worker = GearmanWorker([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        if self.config["mongo_security_flag"]:
            self.client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        else:
            self.client = MongoClient()
        self.sfdc_db = self.client["tata_sfdc_data"]
        self.campaign_builder_obj = CampaignBuilder()
        self.key_header_mapping = {
            "product_name": {"header": "Product Penetration for Closed Won Products"},
            "product_lob": {"header": "Lob Penetration", "sub_header": "Basis SFDC Classification"},
            "opportunity_owner_region": {"header": "Opportunity Owner Penetration", "sub_header": "Basis SFDC Classification"}
            }
        self.gm_worker.register_task("get_data_for_graphs",self.main)

    def get_finyear_dates(self, current_date, year_diff=0):
        finyear = fiscalyear.FiscalYear((current_date - relativedelta(years=year_diff)).year)
        start_date = finyear.start.date().strftime('%Y-%m-%dT%H:%M:%S%z' + '.000+0000')
        end_date = (finyear.end.date() + timedelta(days=1))
        end_date = datetime(end_date.year, end_date.month, end_date.day, 0, 0, 0) - timedelta(seconds=1)
        end_date = end_date.strftime('%Y-%m-%dT%H:%M:%S%z' + '.000+0000')
        fy = "FY" + str(finyear.start.date().year)
        return fy, start_date, end_date

    def get_finyear_conditions(self, current_date):
        finyear_conditions = []
        for cnt in range(FY_COUNT):
            fy, start_date, end_date = self.get_finyear_dates(current_date, cnt)
            branch_condition = {'case':{
                                    "$and": [
                                        {"$gte": ["$LastModifiedDate",start_date]},
                                        {"$lt": ["$LastModifiedDate", end_date]}
                                        ]
                                    },
                                'then': int(fy.lstrip("FY"))
                                }
            finyear_conditions.append(branch_condition)
        return finyear_conditions

    def get_fy_mrc(self, sfdc_id, current_date):
        mrc_data = {}
        f_years_map = {}
        try:
            _, thres_min_date, _ = self.get_finyear_dates(current_date, FY_COUNT)
            match_contition = self.get_match_condition(sfdc_id, current_date)
            mongo_data = list(self.sfdc_db["SFDeals"].aggregate([
                {"$match": match_contition},
                {"$addFields":{"FY": self.get_mongo_switch("FY", current_date)}},
                {"$match":{"FY":{"$ne":0}}},
                {"$group":{
                    "_id":"$FY",
                    "mrc":{"$sum":"$Total_MRC__c"}
                }}]))
            if mongo_data:
                mongo_data = {i["_id"]:i["mrc"] for i in mongo_data}

                f_years = mongo_data.keys()
                f_years_map = {i:"FY{}".format(i) for i in range(min(f_years), max(f_years)+1)}
                for year, key in f_years_map.items():
                    mrc_data[key] = mongo_data.get(year,0)

                mrc_data = OrderedDict(sorted(mrc_data.items(), key=lambda x:x[0].split("FY")[-1]))
        except Exception as e:
            self.logger.error("Error in get_fy_mrc: {}".format(e), exc_info=True)
        return mrc_data, f_years_map

    def get_mongo_switch(self, field_name, current_date=""):
        if field_name == "FY":
            switch_cases = self.get_finyear_conditions(current_date)
            default = 0
        elif field_name == "opportunity_owner_region":
            distinct_regions = filter(None,self.sfdc_db["SFDeals"].distinct("Opportunity_Owner_s_Region__c"))
            switch_cases = [{"case": {"$eq": ["$Opportunity_Owner_s_Region__c",k]},"then": self.campaign_builder_obj.opportunity_obj.region_mapping[k]} for k in distinct_regions]
            default = "Unclassified"
        return {"$switch": {"branches": switch_cases,"default": default}}

    def get_match_condition(self, sfdc_id, current_date):
        _, thres_min_date, _ = self.get_finyear_dates(current_date, FY_COUNT)
        match_contition = {
            "AccountId": sfdc_id,
            "Opportunity_Type_Category__c": "New Order",
            "LastModifiedDate":{"$gte": thres_min_date},
            "Products_Services__r.records.Product_Type__c":{"$ne":None},
            "StageName": {"$in": self.campaign_builder_obj.stage_mapping['closed won']}
            }
        return match_contition

    def get_mongo_data(self, sfdc_id, current_date):
        mongo_data = {}
        try:
            _, thres_min_date, _ = self.get_finyear_dates(current_date, FY_COUNT)
            match_contition = self.get_match_condition(sfdc_id, current_date)
            mongo_data = list(self.sfdc_db["SFDeals"].aggregate([
                {"$match":match_contition},
                {"$unwind":"$Products_Services__r.records"},
                {"$project":{
                    "_id":0,
                    "opportunity_id": "$Id",
                    "product_name":"$Products_Services__r.records.Product_Type__c",
                    "product_lob":"$Products_Services__r.records.Product_Line_of_Business__c",
                    "opportunity_owner_region": self.get_mongo_switch("opportunity_owner_region"),
                    "FY":  self.get_mongo_switch("FY", current_date)
                    # "opportunity_owner_region":"$Opportunity_Owner_s_Region__c",
                    # "FY": {
                    #     "$switch":{
                    #         "branches": self.get_finyear_conditions(current_date),
                    #         'default': 0
                    #         }}
                    }},
                {"$match":{"FY":{"$ne":0}}},
                {"$group": {
                    "_id": "$FY",
                    "product_info": {"$push":"$$ROOT"}
                    }}]))
            mongo_data = {i["_id"]:i["product_info"] for i in mongo_data}
        except Exception as e:
            self.logger.error("Error in get_mongo_data: {}".format(e), exc_info=True)
        return mongo_data

    def get_counts(self, data_dict, group_key, current_date, f_years_map):
        group_key_data = {}
        count_dict = {}
        try:
            if group_key in ["product_name"]:
                flatten_data = sum(data_dict.values(),[])
                oldest_fy, _, _ = self.get_finyear_dates(current_date, 5)
                for i in flatten_data:
                    count_dict.setdefault(i["product_name"],{})
                    for year, key in f_years_map.items():
                        count_dict[i["product_name"]].setdefault(key,0)
                    if i["FY"] in f_years_map:
                        count_dict[i["product_name"]][f_years_map[i["FY"]]] += 1
                count_dict = {k: OrderedDict(sorted(v.items(), key=lambda x:x[0])) for k,v in count_dict.items()}

            if group_key in ["product_lob", "opportunity_owner_region"]:
                for fy, product_info in data_dict.items():
                    sorted_prod_info = sorted(product_info, key=lambda x:x[group_key])
                    for k, v in groupby(sorted_prod_info, key=lambda x:x[group_key]):
                        count_dict.setdefault(fy,{})
                        count_dict[fy][k] = len(set(map(lambda x:x["opportunity_id"], v)))
    
                counter = Counter()
                for each in count_dict.values():
                    counter += Counter(each)
                count_dict = dict(counter)
                count_dict = dict(filter(lambda x:x[0] and x[1], count_dict.items()))

            if count_dict:
                group_key_data = self.key_header_mapping[group_key]
                group_key_data["data"] = count_dict
        except Exception as e:
            self.logger.error("Error in get_counts: {}".format(e), exc_info=True)
        return group_key_data

    def get_mql_data(self, sfdc_id):
        mql_data = {}
        try:
            icp_data = self.sfdc_db["icp_fitment"].find_one({"sfdc_id":sfdc_id})
            if icp_data and icp_data.get("response",{}).get("mql_data",{}):
                mql_list = [dict(i,**{"lob":k}) for k, v in icp_data["response"]["mql_data"].items() for i in v]
                mql_data = {
                    "header": "Marketing Qualified Leads",
                    "data": mql_list
                    }
        except Exception as e:
            self.logger.error("Error in get_mql_data: {}".format(e), exc_info=True)
        return mql_data

    def get_campaign_data(self, sfdc_id):
        campaign_data = []
        try:
            project_condition = {"$project":{
                "_id":0, "date":1, "Campaign Name":1, "Tactic Type":1, "Reached/Touched": 1,
                "Contact":{"$concat":[{"$ifNull":["$First Name",""]}," ", {"$ifNull":["$Last Name",""]}]}}}
            marketing_touch_data = list(self.sfdc_db["MarketingTouch"].aggregate([
                {"$match": {"sfdc_id":sfdc_id}},
                {"$addFields":{"date":"$Touch Date"}},
                project_condition], allowDiskUse=True))
            reached_touch_data = list(self.sfdc_db["campaigns_reached_touched"].aggregate([
                {"$match": {"sfdc_id":sfdc_id}},
                {"$addFields":{"date":"$Date"}},
                project_condition], allowDiskUse=True))
            campaign_data = marketing_touch_data + reached_touch_data
        except Exception as e:
            self.logger.error("Error in get_campaign_data: {}".format(e), exc_info=True)
        return campaign_data

    def get_campaign_contacts(self, campaign_data):
        campaign_contacts = {}
        data_dict = {}
        try:
            campaign_data = sorted(filter(lambda x:x["Contact"], campaign_data), key=lambda x:x["Contact"])
            for k, v in groupby(campaign_data, key=lambda x:unidecode(x["Contact"]).strip().lower()):
                campaigns = sorted(v, key=lambda x:x["date"])
                if k and k not in ["blank"] and campaigns:
                    contact_name = unidecode(campaigns[0]["Contact"]).strip()
                    unique_campaigns = {i["Campaign Name"]: i["Tactic Type"] for i in campaigns}
                    data_dict[contact_name] = [{"Campaign Name":k, "Tactic Type":v} for k,v in unique_campaigns.items()]

            data_dict = OrderedDict(sorted(data_dict.items(), key=lambda x:len(x[1]), reverse=True)[:3])
            if data_dict:
                campaign_contacts = {
                    "header": "Marketing Campaign" + ("s" if len(data_dict)>1 else ""),
                    "data": data_dict
                    }
        except Exception as e:
            self.logger.error("Error in get_campaign_contacts: {}".format(e), exc_info=True)
        return campaign_contacts

    def get_top_performing_tactics(self, campaign_data):
        tactic_data = {}
        data = []
        try:
            unique_campaigns = []
            touched_percents_dict = {}
            campaign_data = sorted(campaign_data, key=lambda x:(x["Campaign Name"],x["Contact"]))
            for k, v in groupby(campaign_data, key=lambda x:(x["Campaign Name"],unidecode(x["Contact"]).strip().lower())):
                campaigns = sorted(v, key=lambda x:x["date"], reverse=True)
                if campaigns:
                    unique_campaigns.append(campaigns[0])

            unique_campaigns = sorted(unique_campaigns, key=lambda x:x["Tactic Type"])
            for k, v in groupby(campaign_data, key=lambda x:x["Tactic Type"].strip().lower()):
                v = list(v)
                if v:
                    tactic_name = v[0]["Tactic Type"]
                    touched_count = len(filter(lambda x:x["Reached/Touched"] == "Touched", v))
                    touched_percent = round((touched_count / float(len(v))) * 100, 2)
                    if touched_percent:
                        touched_percents_dict[tactic_name] = touched_percent

            data = sorted(touched_percents_dict, key=lambda x:touched_percents_dict[x], reverse=True)[:3]
            data_length = len(data)
            data = [data]
            tactic_data = {
                "header": "Top {} that have highest touch to reach ratio".format(str(data_length) + " tactics" if data_length > 1 else "tactic"),
                "data": data
                }
        except Exception as e:
            self.logger.error("Error in get_top_performing_tactics: {}".format(e), exc_info=True)
        return tactic_data

    def main(self, gjob, gdata):
        self.logger.info("Call received..!!")
        json_data = json.loads(gdata.data)
        socket_id = json_data.get("socket_id","") 
        graph_data = {}
        data_to_send = {
            "graph_data": {},
            "sId": socket_id
            }
        try:
            sfdc_id = json_data['company_data'][0]['SFAccounts_Id']
            current_date = datetime.now()

            mongo_data = self.get_mongo_data(sfdc_id, current_date)
            graph_data["mrc_data"], f_years_map = self.get_fy_mrc(sfdc_id, current_date)
            for key_name in ["product_name","product_lob","opportunity_owner_region"]:
                graph_data[key_name + "_counts"] = self.get_counts(mongo_data, key_name, current_date, f_years_map)

            campaign_data = self.get_campaign_data(sfdc_id)
            graph_data["campaign_contacts"] = self.get_campaign_contacts(campaign_data)
            graph_data["top_performing_tactics"] = self.get_top_performing_tactics(campaign_data)
            graph_data["mql_data"] = self.get_mql_data(sfdc_id)
        except Exception as e:
            self.logger.error("Error in main: {}".format(e), exc_info=True)

        data_to_send["graph_data"] = graph_data
        socketIO.emit('propensity_graph_data', data_to_send)
        self.logger.info("Emitted to ui..!! {}".format(socket_id))
        self.logger.info("----"*20)
        return json.dumps(graph_data)

if __name__ =="__main__":
    obj = GetGraphData()
    print("Waiting for call..")
    obj.gm_worker.work()
    # sfdc_id = "0010O00001uIMZ3QAO"
    sfdc_id = "0012000000BSo2MAAT"
    #obj.get_fy_mrc(sfdc_id,datetime.today())
