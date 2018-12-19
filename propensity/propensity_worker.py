import re
import json
import traceback
from copy import deepcopy
from pymongo import MongoClient
from unidecode import unidecode
from socketIO_client import SocketIO
from gearman import GearmanWorker, GearmanClient
from common.mongo_get_store import MongoGetStore
from opportunity.vendor_insights_worker import VendorInsights
from opportunity.geography_insights import GeoInsights
socketIO = SocketIO('localhost', 9054, transports=['websocket'])

class Propensity(object):

    def __init__(self):
        self.mongo_obj = MongoGetStore()
        self.vendor_obj = VendorInsights()
        self.geo_insights_obj = GeoInsights()
        mongo_conn = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        self.sfdeals_collection = mongo_conn["tata_sfdc_data"]["SFDeals"]
        self.sfaccounts_collection = mongo_conn["tata_sfdc_data"]["SFAccounts"]
        self.marketing_touch_collection = mongo_conn["tata_sfdc_data"]["MarketingTouch"]
        self.gm_worker = GearmanWorker(["localhost:4730"])
        self.gm_client = GearmanClient(["localhost:4730"])
        self.gm_worker.register_task("propensity_page_call", self.get_propensity_grid)
        self.gm_worker.register_task("propensity_filters", self.send_propensity_filters)

    def send_propensity_filters(self, gjob, gdata):
        print "Propensity filters call received..!!"
        json_data = json.loads(gdata.data)
        filter_data = {}
        try:
            account_id = json_data["accountId"]
            if json_data.get("type","") == "maketing campaign":
                filter_data = self.get_filtered_campaigns(account_id, json_data["filters"])
            else:
                filter_data = self.geo_insights_obj.get_filtered_products(account_id, json_data["filters"])
            filter_data["type"] = json_data.get("type","")
        except Exception as e:
            print "Error in send_propensity_filters:\n", traceback.format_exc(),e
        data_to_send = {
            "sId": json_data["uId"],
            "propensity_data": filter_data
            }
        socketIO.emit("propensity_filters_data", data_to_send)
        print "propensity filter call sent..!!"
        print "------"*15
        return json.dumps({})

    def get_propensity_grid(self, gjob, gdata):
        print "-----"*15
        print "Call received..!!"
        json_data = json.loads(gdata.data)
        data_to_send = {
            "propensity_data":{},
            "sId":json_data["uId"]
            }
        propensity_data = {}
        try:
            account_id = json_data["account_id"]
            company_dict = self.mongo_obj.get_company_dict(account_id)
            propensity_data["vendor_data"] = self.vendor_obj.get_vendor_data({"company_data": [company_dict]})
            propensity_data["contracts_info"] = self.vendor_obj.get_contracts(company_dict)
            propensity_data["products_sold_data"] = self.geo_insights_obj.get_products_data(account_id, propensity_page=True)
            propensity_data["marketing_touch_data"] = self.get_marketing_touch(company_dict)
            logo_path = self.vendor_obj.logo_crawler.get_image_link(company_dict)
            if not logo_path:
                logo_path = "logo_images/company.jpg"
            logo_path = "../../../" + logo_path
            propensity_data["header_data"] = {
                "Account Name": self.sfaccounts_collection.find_one({"Id":account_id},{"Name":1,"_id":0})["Name"],
                "logo_path": logo_path,
                "lob_names": self.get_products_lob(account_id),
                "ppr_count": len(set(map(lambda x:x["product"].strip().lower(),filter(lambda y:y["stage_name"] == "closed won", propensity_data["products_sold_data"].get("product_list",[]))))),
                "mql_data": [{"name":"Move","link":""},{"name":"Ethernet","link":""}]
                }
            self.call_workers(json_data, account_id, company_dict)
        except Exception as e:
            print "Error in get_propensity_grid:\n", traceback.format_exc(), e
        data_to_send["propensity_data"] = propensity_data
        socketIO.emit('propensity_page_data', data_to_send)
        # with open("propensity/propensity_grid_data.json","r") as f:
        #     grid_data = json.load(f)
        # grid_data.update({"sId": json_data["uId"]})
        # socketIO.emit('propensity_grid_data', grid_data)
        print "Emitted to ui..!!", json_data["uId"]
        print "-----"*15
        return json.dumps({})

    def get_marketing_touch(self, company_dict, filters_inputs={}):
        market_data = {}
        try:
            sfdc_name = company_dict["SFAccounts_Name"]
            company_name = company_dict["company_name"]
            stripped_name = company_dict["stripped_name"]
            delete_fields = ["First Name", "Last Name", "Touch Date"]
            for match_name in [sfdc_name, company_name, stripped_name]:
                mongo_condition = {"Account Name":{"$regex":"^" + re.escape(match_name) + "$", "$options":"i"}}
                mongo_doc = list(self.marketing_touch_collection.find(mongo_condition, {"_id":0}))
                for each in mongo_doc:
                    each["name"] = (each["First Name"] + " " + each["Last Name"]).strip()
                    each["quarter"] = self.date_to_quarter(each["Touch Date"])
                    for field in delete_fields:
                        if field in each: del each[field]
                if mongo_doc:
                    market_data["campaign_data"] = sorted(mongo_doc, key=lambda x:(int(x["quarter"].split(", ")[-1]),x["quarter"]), reverse=True)
                    market_data["filters"] = {
                        "Status": list(set(map(lambda x:x["Status"], mongo_doc))),
                        "Tactic Type": list(set(map(lambda x:x["Tactic Type"], mongo_doc))),
                        "quarter": sorted(list(set(map(lambda x:x["quarter"], mongo_doc))), key=lambda x:(int(x.split(", ")[-1]), x), reverse=True)
                        }
                    break
        except Exception as e:
            print "Error in get_contracts:\n", traceback.format_exc(),e
        return market_data

    def date_to_quarter(self, date):
        # input date: datetime object
        prev_quarter_map = ((4, -1), (1, 0), (2, 0), (3, 0))
        quarter, yd = prev_quarter_map[(date.month - 1) // 3]
        return "Q{q_val}, {yr}".format(q_val=quarter, yr=date.year + yd)

    def get_filtered_campaigns(self, account_id, filters_inputs):
        filtered_campaigns = []
        market_data = {}
        try:
            company_dict = self.mongo_obj.get_company_dict(account_id)
            filters_inputs = dict(filter(lambda x:filter(None,list(set(map(lambda y:y.strip().lower() != "all", x[1])))),filters_inputs.items()))
            print "\tCampaigns Filters: ", filters_inputs
            market_data = self.get_marketing_touch(company_dict)
            market_data["filters"] = self.geo_insights_obj.update_propensity_filters(market_data, filters_inputs, "campaign_data")
            if market_data["filters"].get("quarter",[]):
                market_data["filters"]["quarter"] = sorted(market_data["filters"]["quarter"], key=lambda x:(int(x.split(", ")[-1]),x), reverse=True)
            for products_info in market_data["campaign_data"]:
                if all([any([x in products_info.items() for x in [(cond[0],i) for i in cond[1]]]) for cond in filters_inputs.items()]):
                    filtered_campaigns.append(products_info)
            market_data["campaign_data"] = sorted(filtered_campaigns, key=lambda x:-x.get("mrc",0))
            market_data["selected_filters"] = filters_inputs
        except Exception as e:
            print "Error in get_filtered_products:\n", traceback.format_exc(), e
        return market_data

    def get_products_lob(self, account_id):
        lob_list = []
        try:
            all_products = list(self.sfdeals_collection.aggregate([
                {"$match":{"AccountId":account_id, "Products_Services__r.records":{"$exists":True}}},
                {"$project":
                    {"products":
                        {"$map":{
                            "input": "$Products_Services__r.records",
                            "as": "products",
                            "in": {
                                "stage_name":{"$ifNull":["$StageName",""]},
                                "Product_Type__c": {"$ifNull":["$$products.Product_Type__c",""]},
                                "Product_Line_of_Business__c": {"$ifNull":["$$products.Product_Line_of_Business__c",""]},
                                }
                            }
                        }
                    }
                },
                {"$unwind":"$products"},
                {"$group":{
                    "_id":None,
                    "product_list":{"$addToSet":"$products"}
                    }}
                ]))
            if all_products:
                closed_won_variations = [k for k,v in self.geo_insights_obj.opportunity_obj.stage_mapping.items() if v == "closed won"]
                for each in all_products[0].get("product_list",[]):
                    if unidecode(each["stage_name"]).strip().lower() in closed_won_variations:
                        lob_list.append(self.geo_insights_obj.opportunity_obj.get_updated_lob(each))
            lob_list = list(set(filter(None,lob_list)))
        except Exception as e:
            print "Error in get_products_lob:\n", traceback.format_exc(), e
        return lob_list

    def call_workers(self, json_data, account_id, company_dict):
        try:
            data_dict = deepcopy(json_data)
            data_to_send = {
                "user_id":data_dict.get("user_id",1),
                "company_data": [company_dict],
                "socket_id": data_dict["uId"],
                "channel":data_dict["channel"],
                "timestamp": str(data_dict["timestamp"]),
                "ppt_found": False,
                "feedback_flag": data_dict.get("feedback_flag", False),
                "query": data_dict.get("query",""),
                }
            self.gm_client.submit_job("tata_ict", json.dumps(data_to_send), background=True)
            self.gm_client.submit_job("icp_prediction_receiver", json.dumps(data_to_send), background=True)
            print "Call to ICT worker"
        except Exception as e:
            print "Error in call_workers:\n", traceback.format_exc(),e

if __name__ == '__main__':
    obj = Propensity()
    print "Waiting for call.."
    obj.gm_worker.work()
