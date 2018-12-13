import json
import traceback
from copy import deepcopy
from pymongo import MongoClient
from unidecode import unidecode
from socketIO_client import SocketIO
from gearman import GearmanWorker, GearmanClient
from common.mongo_get_store import MongoGetStore
from opportunity.vendor_insights_worker import VendorInsights
from opportunity.opportunity_worker import Opportunity
socketIO = SocketIO('localhost', 9054, transports=['websocket'])

class Propensity(object):

    def __init__(self):
        self.mongo_obj = MongoGetStore()
        self.vendor_obj = VendorInsights()
        self.opportunity_obj = Opportunity()
        mongo_conn = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        self.sfdeals_collection = mongo_conn["tata_sfdc_data"]["SFDeals"]
        self.sfaccounts_collection = mongo_conn["tata_sfdc_data"]["SFAccounts"]
        self.gm_worker = GearmanWorker(["localhost:4730"])
        self.gm_client = GearmanClient(["localhost:4730"])
        self.gm_worker.register_task("propensity_page_call", self.get_propensity_grid)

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
            propensity_data["products_sold_data"] = self.get_products_data(account_id)
            logo_path = self.vendor_obj.logo_crawler.get_image_link(company_dict)
            if not logo_path:
                logo_path = "logo_images/company.jpg"
            logo_path = "../../../" + logo_path
            propensity_data["header_data"] = {
                "account_name": self.sfaccounts_collection.find_one({"Id":account_id},{"Name":1,"_id":0})["Name"],
                "logo_path": logo_path,
                "lob_names": self.get_products_lob(account_id),
                "ppr_count": len(set(map(lambda x:x["product"].strip().lower(),filter(lambda y:y["stage_name"]=="closed_won", propensity_data["products_sold_data"].get("product_list",[]))))),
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

    def get_products_data(self, account_id):
        products_data= {}
        try:
            product_list = []
            mongo_docs = list(self.sfdeals_collection.aggregate(
                [
                  {
                    "$match": {
                      "AccountId": account_id,
                      "Products_Services__r.records": {"$exists": True}
                    }
                  },
                  {
                    "$project": {
                      "product_list": {
                        "$map": {
                          "input": "$Products_Services__r.records",
                          "as": "product_info",
                          "in": {
                            "stage_name": {"$ifNull":["$StageName",""]},
                            "opportunity_owner_region": {"$ifNull":["$Opportunity_Owner_s_Region__c",""]},
                            "product": "$$product_info.Product_Type__c",
                            "mrc": {"$ifNull": ["$$product_info.Product_Total_MRC__c",0]
                            }
                          }
                        }
                      }
                    }
                  },
                  {"$unwind": "$product_list"},
                  {"$replaceRoot": {"newRoot": "$product_list"}},
                  {
                    "$group": {
                      "_id": {
                        "stage_name": "$stage_name",
                        "opportunity_owner_region": "$opportunity_owner_region",
                        "product": "$product"
                      },
                      "mrc": {"$sum": "$mrc"}
                    }
                  },
                  {
                    "$project": {
                      "_id": 0,
                      "stage_name": "$_id.stage_name",
                      "opportunity_owner_region": "$_id.opportunity_owner_region",
                      "product": "$_id.product",
                      "mrc": "$mrc"
                    }
                  }
                ]))
            modified_data = {}
            for prod_info in mongo_docs:
                if prod_info["product"]:
                    prod_info["stage_name"] = self.opportunity_obj.get_updated_stage(prod_info["stage_name"])
                    prod_info["opportunity_owner_region"] = self.opportunity_obj.region_mapping[prod_info["opportunity_owner_region"]]
                    key_name = "_".join(map(lambda x:prod_info[x].strip().lower(),["product","stage_name","opportunity_owner_region"]))
                    modified_data.setdefault(key_name,[]).append(prod_info)
            for same_products in modified_data.values():
                final_product_doc = deepcopy(same_products[0])
                final_product_doc["mrc"] = sum(map(lambda x:x['mrc'],same_products))
                product_list.append(final_product_doc)
            if product_list:
                products_data["product_list"] = product_list
                products_data["filters"] = {
                    "stage_name": list(set(map(lambda x:x["stage_name"],product_list))),
                    "opportunity_owner_region": list(set(map(lambda x:x["opportunity_owner_region"],product_list)))
                    }
        except Exception as e:
            print "Error in get_products_list:\n", traceback.format_exc(),e
        return products_data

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
                closed_won_variations = [k for k,v in self.opportunity_obj.stage_mapping.items() if v == "closed won"]
                for each in all_products[0].get("product_list",[]):
                    if unidecode(each["stage_name"]).strip().lower() in closed_won_variations:
                        lob_list.append(self.opportunity_obj.get_updated_lob(each))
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
