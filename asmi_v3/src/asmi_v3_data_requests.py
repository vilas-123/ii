import json
import traceback
import pandas as pd
from python3_gearman import GearmanClient, GearmanWorker

class ASMI_V3_DATA_Requests:
    def __init__(self):
        self.gm_client = GearmanClient(["localhost:4730"])
        self.gm_worker = GearmanWorker(["localhost:4730"])
        self.gm_worker.register_task(
                "asmi_v3_data_requests",
                self.data_requests_interface)
        self.operation_mapping = {
                "relationship_summary": self.get_relationship_summary
                }

    def get_relationship_summary(self, j_data):

        def generate_filter(df, key, j_data):
            dropdown = []
            if j_data["asmi_v3_call_type"] == "filter":
                df_filter = df
                for _filter in j_data["widget_filter"]:
                    if _filter["filter_name"] != key:
                        df_filter = df_filter.loc[(
                            df_filter[_filter["filter_name"]].isin(
                                _filter["filter_selected"])
                            )]
                dropdown = list(df_filter[key].unique())
            else:
                dropdown = list(df[key].unique())
            return dropdown

        def edit_financial_year(value):
            edit_value = "2020-2021"
            _v = value.split("-")
            if _v and (4 <= int(_v[1]) <= 12):
                edit_value = "{}-{}".format(int(_v[0]), int(_v[0])+1)
            elif _v:
                edit_value = "{}-{}".format(int(_v[0])-1, int(_v[0]))
            # print("{}  ----- {}".format(value, edit_value))
            return edit_value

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
                            "avoid_json_dumps": True,
                            "redis_db": "5",
                            "redis_key": j_data["account_id"] +
                            '__asmi_v3_relation_summary'
                        }),
                        background=False).result)
            sf_deals_df = pd.DataFrame(redis_data)
            if sf_deals_df.empty:
                query = [
                    {"$match": {"AccountId": j_data["account_id"]}},
                    {"$unwind": "$Products_Services__r.records"},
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
                        # Update mongo data
                        mongo_data = sf_deals_df.to_dict('records')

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
                # import pdb; pdb.set_trace()
                response["filter"] = [{
                    "filter_name": k,
                    "filter_value": generate_filter(
                        sf_deals_df, k, j_data
                        ),
                    "filter_multiselect": True,
                    "filter_selected": [],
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

                v3_data = sf_deals_df.groupby(
                        'StageName')['Product'].apply(
                                lambda group_series: list(set(
                                    group_series.tolist()))).to_dict()
                order = list(v3_data.keys())
                response["v3_data_status"] = bool(v3_data)
                response["v3_data"] = {
                    "data": v3_data,
                    "order": order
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

    def get_regional_penetration(self):
        pass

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
