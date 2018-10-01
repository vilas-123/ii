import json
import traceback
from pymongo import MongoClient
from socketIO_client import SocketIO
from initial_platform import InitialPlatform
from gearman import GearmanClient, GearmanWorker
socketIO = SocketIO('localhost', 9054, transports=['websocket'])

class Opportunity(object):

    def __init__(self):
        with open("web/config.json","r") as f:
            self.config = json.load(f)
        if self.config["mongo_security_flag"]:
            mongo_conn = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        else:
            mongo_conn = MongoClient()
        self.platform_obj = InitialPlatform()
        self.sfdeals_collection = mongo_conn["tata_sfdc_data"]["SFDeals"]
        self.gm_client = GearmanClient([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker = GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task("opportunity_page_call",self.main)

    def main(self,gjob,gdata):
        print "Call received..!!"
        json_data = json.loads(gdata.data)
        data_to_send = {
            "opportunity_data":{},
            "sId":json_data["uId"]
            }
        try:
            email_id = json_data["email_id"]
            account_id = json_data["account_id"]
            opportunity_id = json_data.get("opportunity_id","")
            account_opportunities, insights_data = self.get_opportunities(account_id, email_id)
            if not opportunity_id:
                opportunity_id = account_opportunities[0]["opportunity_id"]
            opp_data = self.get_opp_data(opportunity_id)
            opp_data["opportunities_list"] = account_opportunities
            opp_data["insights"] = insights_data
            opp_data["selected_opp_id"] = opportunity_id
            data_to_send["opportunity_data"] = opp_data
            print json.dumps(opp_data["insights"], indent=4)
        except Exception as e:
            print "Error in main:\n", traceback.format_exc(), e
        socketIO.emit('opportunity_page_data', data_to_send)
        print "Emitted to ui..!!", json_data["uId"]
        print "------"*15
        return json.dumps({})

    def get_opportunities(self, account_id, email_id):
        opportunity_list = []
        user_opportunities = []
        other_opportunities = []
        account_deals = list(self.sfdeals_collection.aggregate([
                {"$match":{"AccountId":account_id}},
                {"$project":{
                    "opportunity_name":"$Name",
                    "stage_name":"$StageName",
                    "mrc": {"$ifNull":["$Total_MRC__c",0]},
                    "owner_name": "$Opportunity_Owner_Name__c",
                    "owner_email": "$Opportunity_Owner_Email__c",
                    "modified_date":"$LastModifiedDate",
                    "opportunity_id":"$Id",
                    "_id":0,
                    }
                }
            ]))
        # account_deals = account_deals[:20]
        for each in account_deals:
            each["stage_name"] = self.platform_obj.get_updated_stage(each["stage_name"])
            if each["owner_email"] == email_id:
                user_opportunities.append(each)
            else:
                other_opportunities.append(each)
        user_opportunities = sorted(user_opportunities, key = lambda x:(x["stage_name"],x["modified_date"], x["mrc"]), reverse= True)
        other_opportunities = sorted(other_opportunities, key = lambda x:(x["stage_name"],x["modified_date"], x["mrc"]), reverse= True)
        opportunity_list = user_opportunities + other_opportunities
        insights_data = {
            "total_count":len(opportunity_list),
            "total_mrc": round(sum(map(lambda x:x["mrc"], opportunity_list))/1000000,4),
            "user_opportunities_count": len(user_opportunities),
            "user_opportunities_mrc": round(sum(map(lambda x:x["mrc"],user_opportunities))/1000000,4)
            }
        opportunity_list = map(lambda x:dict(filter(lambda x:x[0] in ["opportunity_id","opportunity_name"], x.items())),opportunity_list)
        return opportunity_list, insights_data

    def get_opp_data(self, opportunity_id):
        deal_data = self.sfdeals_collection.find_one({"Id":opportunity_id})
        data_dict = {
            "bid_category":deal_data.get("Order_Category__c",""),
            "region": deal_data.get("Opportunity_Owner_s_Region__c",""),
            "stage": self.platform_obj.get_updated_stage(deal_data["StageName"]),
            "opportunity_owner": deal_data["Opportunity_Owner_Name__c"],
            "product_type": "",
            "product_lob": "",
            }
        if deal_data.get("Products_Services__r",{}) and deal_data.get("Products_Services__r",{}).get("records",[]):
            #need clarification
            product_dict = deal_data["Products_Services__r"]["records"][0]
            data_dict["product_type"] = product_dict.get("Product_Type__c")
            data_dict["product_lob"] = product_dict.get("Product_Line_of_Business__c","")
        return data_dict

if __name__ == '__main__':
    obj = Opportunity()
    # data = {"account_id": "0012000000BSqMpAAL", "opportunity_owner_name": "Ishita Aishwarya"}
    # obj.get_data(data)
    obj.gm_worker.work()
