import re
import json
import traceback
from socketIO_client import SocketIO
from gearman import GearmanWorker, GearmanClient
from common.mongo_get_store import MongoGetStore
from opportunity.geography_insights import GeoInsights
socketIO = SocketIO('localhost', 9054, transports=['websocket'])

class MarketingTouch():

    def __init__(self):
        self.mongo_obj = MongoGetStore()
        self.geo_insights_obj = GeoInsights()
        self.marketing_touch_collection = self.mongo_obj.sfdc_db["MarketingTouch"]
        self.gm_client = GearmanClient(["localhost:4730"])
        self.gm_worker = GearmanWorker(["localhost:4730"])
        self.gm_worker.register_task("marketing_touch",self.main)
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

    def main(self, gjob, gdata):
        print "------"*15
        print "Call received..!!"
        json_data = json.loads(gdata.data)
        company_dict = json_data["company_data"][0]
        if json_data.get("asmi_v3", False):
            if json_data.get("asmi_v3_call_type") == "filter":
                filters = dict([(
                    "quarter" if e["filter_name"] == "Quarter" else e["filter_name"],
                    e["filter_selected"]) for e in json_data["widget_filter"]])
                marketing_touch_data = self.get_filtered_campaigns(json_data["account_id"],filters)
            else:
                marketing_touch_data = self.get_marketing_touch(company_dict)
            json_data["asmi_v3_data"] = {
                    "v3_data": marketing_touch_data.get("campaign_data",{}),
                    "v3_data_status": bool(marketing_touch_data.get("campaign_data",{})),
                    "filter": [{
                            "filter_name": "Quarter" if k == "quarter" else k,
                            "filter_value": v,
                            "filter_multiselect": True,
                            "filter_selected" : marketing_touch_data.get("selected_filters",{}).get(k,[])
                        } for k, v in marketing_touch_data.get("filters",{}).items()]
                    }
            self.gm_client.submit_job("asmi_v3_accumulator", json.dumps(json_data), background=True)
            print "data sent to asmi v3 accumulator"
        else:
            data_to_send = {
                "timestamp": json_data["timestamp"],
                "uId":json_data['socket_id'],
                "propensity_data":{"marketing_touch_data": self.get_marketing_touch(company_dict)}
            }
            self.gm_client.submit_job("propensity_page_accumulator", json.dumps(data_to_send), background=True)
            print "Call to propensity accumulator"
        print "-----"*15
        return json.dumps({})

    def get_marketing_touch(self, company_dict):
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

if __name__ == '__main__':
    obj = MarketingTouch()
    print "Waiting for call.."
    obj.gm_worker.work()
