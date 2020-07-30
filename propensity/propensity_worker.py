import json
import time
import redis
import traceback
from copy import deepcopy
from datetime import datetime
from unidecode import unidecode
from socketIO_client import SocketIO
from gearman import GearmanWorker, GearmanClient
from common.mongo_get_store import MongoGetStore
from opportunity.geography_insights import GeoInsights
from common.network_IO_requests import Helper as IO_requests
socketIO = SocketIO('localhost', 9054, transports=['websocket'])

class Propensity(object):

    def __init__(self):
        self.mongo_obj = MongoGetStore()
        self.geo_insights_obj = GeoInsights()
        self.io_requests = IO_requests()
        self.sfdeals_collection = self.mongo_obj.sfdc_db["SFDeals"]
        self.sfaccounts_collection = self.mongo_obj.sfdc_db["SFAccounts"]
        self.user_inputs_propensity = self.mongo_obj.sfdc_db["propensity_user_inputs"]
        self.propensity_feedback_collection = self.mongo_obj.sfdc_db["propensity_feedback"]
        self.gm_worker = GearmanWorker(["localhost:4730"])
        self.gm_client = GearmanClient(["localhost:4730"])
        self.gm_worker.register_task("propensity_page_call", self.get_propensity_grid)

    def get_propensity_grid(self, gjob, gdata):
        print "-----"*15
        print "Call received..!!"
        json_data = json.loads(gdata.data)
        json_data["propensity_data"] = {}
        propensity_data = {}
        account_id = json_data["account_id"]
        account_id_exists = bool(self.sfaccounts_collection.find_one({"Id":account_id},{"Name":1}))
        if account_id_exists:
            try:
                followed_accounts = self.mongo_obj.sfdc_db["account_followers"].distinct("followed_accounts.account_id",{"email_id": json_data["email_id"]})
                if account_id in followed_accounts: propensity_data["following"] = True
                
                propensity_data["account_id"] = account_id
                propensity_data["show_adp_button"] = self.check_adp_condition(account_id)
                propensity_data["products_sold_data"] = self.geo_insights_obj.get_products_data(account_id, propensity_page=True)

                # added this section to mask MRC entries from relationship_analysis widget
                if propensity_data["products_sold_data"]:
                    access_info = self.mongo_obj.handle_account_access(json_data, [{"account_id": account_id}])
                    propensity_data["products_sold_data"]["access"] = access_info[0].get("account_access", True) if access_info else False
                ##########################################################################

                propensity_data["header_data"] = {
                    "account_name": self.sfaccounts_collection.find_one({"Id":account_id},{"Name":1,"_id":0})["Name"],
                    "lob_names": self.get_products_lob(account_id),
                    # "ppr_count": len(set(map(lambda x:x["product"].strip().lower(),filter(lambda y:y["stage_name"] == "closed won", propensity_data["products_sold_data"].get("product_list",[]))))),
                    "ask_feedback": self.track_feedback(json_data)
                    }
                self.call_workers(json_data, account_id, propensity_data)
            except Exception as e:
                print "Error in get_propensity_grid:\n", traceback.format_exc(), e

            propensity_data["receiver_data"] = deepcopy(json_data)
            json_data["propensity_data"]["sfdc_widgets"] = propensity_data
            self.gm_client.submit_job("propensity_page_accumulator", json.dumps(json_data), background=True)
            print "Call to propensity_accumulator"
        else:
            # socket emit call to render 404 HTML
            print "Account ID does not exists: ", json_data.get("account_id","")
            socketIO.emit("page_not_found",{"sId":json_data["uId"]})
        print "------"*15
        return json.dumps({})

    def check_adp_condition(self, account_id):
        flag = False
        try:
            research_api_url = "https://tataresearchstag.lightinfosys.com/asmi/show_adp_button"
            params = {"account_id": account_id}
            response = json.loads(self.io_requests.requestHandlerGET("tata_reserach", research_api_url, params=params)[-1])
            if response and response["status"] == 200 and response["data"]:
                flag= True
        except Exception as e:
            print "Error in check_adp_condition:\n", traceback.format_exc(), e
        return flag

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

    def track_feedback(self, json_data):
        ask_feedback = True
        current_timestamp = int(time.time())
        try:
            current_date = datetime.utcnow()
            mongo_doc = list(self.propensity_feedback_collection.find({"email": json_data["email_id"], "account_id": json_data["account_id"]},{"_id":0}))
            if mongo_doc:
                last_feedback_date = datetime.utcfromtimestamp(max(map(lambda x:int(x["time"]), mongo_doc)) / 1000)
                if (current_date - last_feedback_date).days <= 2:
                    ask_feedback = False

            if ask_feedback:
                redis_obj = redis.StrictRedis(host='localhost', port=6379, db=5)
                key_name = json_data["email_id"] + "_feedback_closed_propensity"
                current_closed_feedbacks = filter(lambda x:x["account_id"] == json_data["account_id"], json.loads(redis_obj.get(key_name)) if key_name in redis_obj.keys() else [])
                recent_timestamp = max(map(lambda x:x.get("timestamp",0), current_closed_feedbacks)) if current_closed_feedbacks else 0
                if current_timestamp - recent_timestamp <= 3600:
                    ask_feedback = False
                del redis_obj
        except Exception as e:
            print "Error in track_feedback:\n", traceback.format_exc(), e
        return ask_feedback

    def call_workers(self, json_data, account_id, propensity_data):
        try:
            data_dict = deepcopy(json_data)
            company_dict = self.mongo_obj.get_company_dict(account_id)
            if company_dict:
                data_to_send = {
                    "user_id":data_dict.get("user_id",1),
                    "company_data": [company_dict],
                    "socket_id": data_dict["uId"],
                    "channel":data_dict["channel"],
                    "timestamp": str(data_dict["timestamp"]),
                    "ppt_found": False,
                    "feedback_flag": data_dict.get("feedback_flag", False),
                    "query": data_dict.get("query",""),
                    # "page": "propensity_page",
                    "email_id": data_dict["email_id"],
                    "user_type": data_dict["user_type"],
                    "redirect_page_data": propensity_data,
                    "redirect_page_name": "propensity_page",
                    "coverage_unique_id": data_dict.get("coverage_unique_id",""),
                    "coverage_task":True if data_dict["channel"] == "excel_interface" else False
                    }
                # if data_to_send["coverage_task"]:
                #     self.gm_client.submit_job("icp_prediction_receiver", json.dumps(data_to_send), background=True)
                #     print "COVERAGE CALL :: ICP worker"
                # else:
                self.gm_client.submit_job("tata_ict", json.dumps(data_to_send), background=True)
                self.gm_client.submit_job("tata_recent_development", json.dumps(data_to_send), background=True)
                self.gm_client.submit_job("tata_geographic", json.dumps(data_to_send), background=True)
                self.gm_client.submit_job("swot_strategy", json.dumps(data_to_send), background=True)
                self.gm_client.submit_job("icp_prediction_receiver", json.dumps(data_to_send), background=True)
                self.gm_client.submit_job("marketing_touch", json.dumps(data_to_send), background=True)
                self.gm_client.submit_job("get_data_for_graphs", json.dumps(data_to_send), background=True)
                print "Call to ict and marketing_touch worker | ICP worker"
            else:
                print "\t Warning: company_dict not present, redirecting through company name identification."
                if "page" in data_dict: del data_dict["page"]
                data_dict["redirect_page_name"] = "propensity_page"
                data_dict["redirect_page_data"] = propensity_data
                self.gm_client.submit_job("tata_chat_worker", json.dumps(data_dict), background=True)
        except Exception as e:
            print "Error in call_workers:\n", traceback.format_exc(),e

if __name__ == '__main__':
    obj = Propensity()
    print "Waiting for call.."
    obj.gm_worker.work()
