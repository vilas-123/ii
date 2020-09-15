import re
import json
import traceback
import pandas as pd
from unidecode import unidecode
from python3_gearman import GearmanClient, GearmanWorker

class ASMI_V3_DATA_Requests:
    def __init__(self):
        self.gm_client = GearmanClient(["localhost:4730"])
        self.gm_worker = GearmanWorker(["localhost:4730"])
        self.gm_worker.register_task(
                "asmi_v3_data_requests",
                self.data_requests_interface)
        self.operation_mapping = {
                "relationship_summary": self.get_relationship_summary,
                "regional_penetration": self.get_regional_penetration
                }
        self.sfdeals_stage_mapping = {
            "closed_won": [
                "Closed Won - Order Accepted",
                "Closed Won – COF Received",
                "Closed Won – Order Accepted",
                "Closed Won – Order Processing",
                "Closed Won- Cof Received"
            ],
            "pipeline": [
                "Identified Opportunity",
                "Proposal Sent",
                "Qualified Opportunity",
                "Short listed",
                "Verbal Agreement"
            ],
            "closed_dropped": [
                "Closed Drop",
                "Closed Dropped"
            ],
            "closed_lost": [
                "Closed Lost"
            ],
            "closed_dupicate": [
                "Closed Duplicate"
            ]
        }
        print("LOADED")

    def generate_filter(self, df, key, j_data):
        dropdown = []
        if j_data["asmi_v3_call_type"] == "filter":
            df_filter = df
            for _filter in j_data["widget_filter"]:
                if _filter["filter_name"] not in j_data["modify_filter"]:
                    j_data["modify_filter"][_filter["filter_name"]] = _filter["filter_selected"]
                if _filter["filter_name"] != key:
                    df_filter = df_filter.loc[(
                        df_filter[_filter["filter_name"]].isin(
                            _filter["filter_selected"])
                        )]
            dropdown = sorted(list(df_filter[key].dropna().unique()),reverse = True)
        else:
            dropdown = sorted(list(df[key].dropna().unique()),reverse = True)
        return dropdown

    def handle_encoding(self, text):
        try:
            text = unidecode(text)
        except Exception:
            print(traceback.format_exc())
        return text

    def edit_lob_name(self, row):
        product_dict = row.to_dict()
        lob_name = "-"
        try:
            product_type = self.handle_encoding(product_dict.get("Product",""))
            product_lob = product_dict.get("LOB","")
            if product_type:
                priority_queries = [
                    [
                        {"$match":{
                        "product_service_type": {
                            "$regex":r"^" + re.escape(product_type) + r'$',
                            "$options":"i"
                            },
                        "sfdc_lob": {
                            "$regex":r"^" + re.escape(product_lob) + r'$',
                            "$options":"i"
                            }
                        }},
                        {"$project":{"_id":0}}
                    ],
                    [
                        {"$match":{
                        "product_service_type": {
                            "$regex":r"^" + re.escape(product_type) + r'$',
                            "$options":"i"}
                        }},
                        {"$project":{"_id":0}}
                    ]
                ]

                for query in priority_queries:
                    data_to_send = {
                            "operation": "getMongoData",
                            "expected_format": {},
                            "aggregate": True,
                            "db_name": "tata_sfdc_data",
                            "collection_name": "lob_mapping",
                            "query": query
                        }
                    mongo_data = json.loads(
                        self.gm_client.submit_job(
                            "mongo_reader",
                            json.dumps(data_to_send),
                            background=False).result)
                    if mongo_data:
                        lob_name = mongo_data[0]["updated_lob"]
        except Exception:
            print(traceback.format_exc())
        return lob_name 

    def edit_opp_region(self, value):
        opp_region_mapping = {
            "Africa": "MECAA",
            "America" : "Americas",
            "Americas": "Americas",
            "APAC": "APAC",
            "Asia": "APAC",
            "Europe": "Europe",
            "GSI": "GSI",
            "IMEA": "MECAA",
            "India": "India",
            "MENA": "MECAA",
            "East": "MECAA",
            "MECAA": "MECAA",
            "MECCA": "MECAA",
            "NAM": "Americas",
            "Other": "Others",
            "Others" : "Others",
            "SEA/ANZ": "APAC",
            "South Africa": "MECAA",
            "Sri Lanka": "APAC",
            "": "Unclassified",
            "None": "Unclassified",
            "South": "Unclassified",
            "Mumbai": "India"
        }
        if not value:
            value = ""
        return opp_region_mapping.get(value,value) 

    def get_relationship_summary(self, j_data):

        def edit_financial_year(value):
            edit_value = "2020-2021"
            _v = value.split("-")
            if _v and (4 <= int(_v[1]) <= 12):
                edit_value = "{}-{}".format(int(_v[0]), int(_v[0])+1)
            elif _v:
                edit_value = "{}-{}".format(int(_v[0])-1, int(_v[0]))
            return edit_value

        response = {
            "v3_data": {},
            "filter": [],
            "v3_data_status": False
        }
        columns = self.sfdeals_stage_mapping['pipeline']
        try:
            redis_data = json.loads(
                    self.gm_client.submit_job(
                        "redis_reader",
                        json.dumps({
                            "operation": "getRedisData",
                            "account_id": j_data["account_id"],
                            "expected_format": [],
                            "avoid_json_dumps": True,
                            "redis_db": "5",
                            "redis_key": j_data["account_id"] +
                            '__asmi_v3_relation_summary'
                        }),
                        background=False).result)
            sf_deals_df = pd.DataFrame(redis_data)
            if sf_deals_df.empty:
                query = [
                    {"$match": {
                        "AccountId": j_data["account_id"],
                        "StageName": {
                            "$in":  self.sfdeals_stage_mapping['pipeline']
                            }
                        }},
                    {"$unwind": "$Products_Services__r.records"},
                    {"$match":{
                        "Products_Services__r.records.Product_Type__c":{"$ne":None},
                        "Products_Services__r.records.Product_Line_of_Business__c":{"$ne":None}
                        }},
                    {
                        "$project": {
                            "_id": 0,
                            "Financial Year": "$CreatedDate",
                            "Opportunity Type": "$Opportunity_Type_Category__c",
                            "Opportunity Owner Region": "$Opportunity_Owner_s_Region__c",
                            "Product": "$Products_Services__r.records.Product_Type__c",
                            "ACV": {
                                "$ifNull": [
                                    "$Products_Services__r.records.Product_Total_ACV__c",
                                    0]
                                },
                            "StageName": "$StageName",
                            "LOB": "$Products_Services__r.records.Product_Line_of_Business__c"
                            }
                    },
                ]
                mongo_data = json.loads(
                    self.gm_client.submit_job(
                        "mongo_reader",
                        json.dumps({
                            "operation": "getMongoData",
                            "expected_format": {},
                            "account_id": j_data["account_id"],
                            "aggregate": True,
                            "db_name": "tata_sfdc_data",
                            "collection_name": "SFDeals",
                            "query": query
                        }),
                        background=False).result)

                if mongo_data:
                    sf_deals_df = pd.DataFrame(mongo_data)
                    if not sf_deals_df.empty:
                        # pre operations
                        sf_deals_df["Financial Year"] = sf_deals_df["Financial Year"].apply(edit_financial_year)
                        # sf_deals_df["StageName"] = sf_deals_df["StageName"].apply(self.edit_stage_name)
                        sf_deals_df["LOB"] = sf_deals_df.apply(self.edit_lob_name, axis=1)
                        sf_deals_df["Opportunity Owner Region"] = sf_deals_df["Opportunity Owner Region"].apply(self.edit_opp_region)
                        sf_deals_df.dropna(subset = ["Product"], inplace=True)
                        sf_deals_df.dropna(subset = ["StageName"], inplace=True)

                        # Update mongo data
                        mongo_data = sf_deals_df.to_dict('records')
                    else:
                        mongo_data = []

                    self.gm_client.submit_job(
                        "redis_writer",
                        json.dumps({
                            "operation": "storeDataInRedis",
                            "account_id": j_data["account_id"],
                            "redis_db": "5",
                            "method": "save",
                            "redis_key": j_data["account_id"] +
                            '__asmi_v3_relation_summary',
                            "redis_data": mongo_data
                        }),
                        background=False)

            if not sf_deals_df.empty:
                j_data["modify_filter"] = {}
                response["filter"] = [{
                    "filter_name": k,
                    "filter_value": self.generate_filter(
                        sf_deals_df, k, j_data
                        ),
                    "filter_multiselect": True,
                    "filter_selected":j_data["modify_filter"].get(k,[]),
                    } for k in [
                        "Financial Year",
                        "Opportunity Owner Region",
                        "Opportunity Type",
                        "LOB"]
                    ]
                if j_data["asmi_v3_call_type"] == "filter":
                    for _filter in j_data["widget_filter"]:
                        sf_deals_df = sf_deals_df.loc[(
                            sf_deals_df[
                                _filter["filter_name"]
                                ].isin(
                                    _filter["filter_selected"]
                                    )
                                )]
                # values_unique = [{
                #     "filter_name": k,
                #     "filter_value": list(sf_deals_df[k].unique()),
                #     } for k in [
                #         # "Financial Year",
                #         "Opportunity Owner Region",
                #         "Opportunity Type",
                #         "LOB"]
                #     ]

                _v3_data = sf_deals_df.groupby(
                        'StageName')['Product'].apply(
                                lambda group_series: sorted(set(
                                    group_series.tolist()))).to_dict()

                for k in columns:
                    if k not in _v3_data:
                        _v3_data[k] = []

                v3_data = pd.DataFrame.from_dict(
                        _v3_data, orient='index').transpose().to_dict("list")
                
                response["v3_data_status"] = any(v3_data.values())
                response["v3_data"] = {
                    "data": v3_data,
                    "columns": columns
                }

                # _sf_deals_df = sf_deals_df[["StageName", "Product"]]
                # _sf_deals_df.drop_duplicates(keep=False, inplace=True)
                # _v3_data = _sf_deals_df.to_dict('records')

                print(json.dumps(
                    {
                        "filter": response["filter"],
                        # "values_unique": values_unique,
                        "v3_data_status": response["v3_data_status"],
                        # "_v3_data": _v3_data,
                        "v3_data": response["v3_data"]
                    }, indent=4))
        except Exception:
            print(traceback.format_exc())
        return response

    def get_regional_penetration(self, j_data):
        response = {
            "v3_data": [],
            "filter": [],
            "v3_data_status": False
        }
        try:
            redis_data = json.loads(
                    self.gm_client.submit_job(
                        "redis_reader",
                        json.dumps({
                            "operation": "getRedisData",
                            "account_id": j_data["account_id"],
                            "expected_format": [],
                            "redis_db": "5",
                            "redis_key": j_data["account_id"] +
                            '__asmi_v3_regional_penetration'
                        }),
                        background=False).result)
            sf_deals_df = pd.DataFrame(redis_data)
            if sf_deals_df.empty:
                query = [
                    {
                        "$match":{
                            "AccountId": j_data["account_id"],
                            # "CreatedDate": {"$gte": thres_date},
                            "Opportunity_Type_Category__c": "New Order",
                            "StageName": {"$in": self.sfdeals_stage_mapping['closed_won']}
                         }
                    },
                    {"$unwind": "$Products_Services__r.records"},
                    {"$match":{
                        "Products_Services__r.records.Product_Type__c":{"$ne":None},
                        "Products_Services__r.records.Product_Line_of_Business__c":{"$ne":None}
                        }},
                    {
                        "$project": {
                            "_id": 0,
                            "Product": "$Products_Services__r.records.Product_Type__c",
                            "Opportunity Type": "$Opportunity_Type_Category__c",
                            "Opportunity Owner Region": "$Opportunity_Owner_s_Region__c",
                            "ACV": {
                                "$ifNull": [
                                    "$Products_Services__r.records.Product_Total_ACV__c",
                                    0]
                                },
                            "StageName": "$StageName",
                            "LOB": "$Products_Services__r.records.Product_Line_of_Business__c"
                            }
                    },
                ]
                mongo_data = json.loads(
                    self.gm_client.submit_job(
                        "mongo_reader",
                        json.dumps({
                            "operation": "getMongoData",
                            "expected_format": {},
                            "account_id": j_data["account_id"],
                            "aggregate": True,
                            "db_name": "tata_sfdc_data",
                            "collection_name": "SFDeals",
                            "query": query
                        }),
                        background=False).result)

                if mongo_data:
                    sf_deals_df = pd.DataFrame(mongo_data)
                    if not sf_deals_df.empty:
                        # pre operations
                        sf_deals_df["Opportunity Owner Region"] = sf_deals_df["Opportunity Owner Region"].apply(self.edit_opp_region)
                        sf_deals_df["LOB"] = sf_deals_df.apply(self.edit_lob_name, axis=1)
                        sf_deals_df.dropna(subset = ["Opportunity Owner Region"], inplace=True)
                        # Update mongo data
                        mongo_data = sf_deals_df.to_dict('records')
                    else:
                        mongo_data = []

                    self.gm_client.submit_job(
                        "redis_writer",
                        json.dumps({
                            "operation": "storeDataInRedis",
                            "account_id": j_data["account_id"],
                            "redis_db": "5",
                            "method": "save",
                            "redis_key": j_data["account_id"] +
                            '__asmi_v3_regional_penetration',
                            "redis_data": mongo_data
                        }),
                        background=False)

            if not sf_deals_df.empty:
                j_data["modify_filter"] = {}
                response["filter"] = [{
                    "filter_name": k,
                    "filter_value": self.generate_filter(
                        sf_deals_df, k, j_data),
                    "filter_multiselect": True,
                    "filter_selected": j_data["modify_filter"].get(k,[]),
                    } for k in [
                        "LOB"]
                        # "Opportunity Type"]
                    ]
                if j_data["asmi_v3_call_type"] == "filter":
                    for _filter in j_data["widget_filter"]:
                        sf_deals_df = sf_deals_df.loc[(
                            sf_deals_df[
                                _filter["filter_name"]
                                ].isin(
                                    _filter["filter_selected"]
                                    )
                                )]
                
                v3_data = sf_deals_df.groupby(
                        'Opportunity Owner Region')['ACV'].sum().to_dict()
                param = 100/sum(v3_data.values())
                for e_region in v3_data:
                    v3_data[e_region] = v3_data[e_region]*param
                response["v3_data_status"] = bool(v3_data)
                response["v3_data"]  = v3_data

                print(json.dumps(
                    {
                        "filter": response["filter"],
                        "v3_data_status": response["v3_data_status"],
                        "v3_data": response["v3_data"]
                    }, indent=4))
        except Exception:
            print(traceback.format_exc())
        return response

    def send_to_asmi_v3_accumulator(self, j_data, response):
        j_data["asmi_v3_data"] = response
        self.gm_client.submit_job("asmi_v3_accumulator", json.dumps(j_data), background=True)

    def data_requests_interface(self, _, jd):
        j_data = json.loads(jd.data)
        print ("CALL RECEIVED")
        response = self.operation_mapping[j_data['asmi_v3_job']['job_id']](j_data)
        self.send_to_asmi_v3_accumulator(j_data, response)
        print ("DONE WITH THE JOB")
        return ""


if __name__ == "__main__":
    obj = ASMI_V3_DATA_Requests()
    obj.gm_worker.work()
    obj.get_relationship_summary({
        "asmi_v3_call_type" : "filter",
        # "account_id" : "0012000000E1z2PAAR"
        "account_id" : "0012000000BSom3AAD",
        "widget_filter" : [
            {
                "filter_name" : "Opportunity Owner Region",
                "filter_selected": ["India"]
            }
        ],
        })
    obj.get_regional_penetration({
        "asmi_v3_call_type" : "filter",
        # "account_id" : "0012000000E1z2PAAR"
        "account_id" : "0012000000BSom3AAD",
        "widget_filter" : [
            {
                "filter_name" : "LOB",
                "filter_selected": ["IPVPN"]
            }
        ],
        })
