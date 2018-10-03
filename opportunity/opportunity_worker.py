import re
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
        self.lob_mapping_collection = mongo_conn["tata_sfdc_data"]["lob_mapping"]
        self.gm_client = GearmanClient([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker = GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task("opportunity_page_call",self.main)
        with open("opportunity/region_mapping.json") as f:
            self.region_mapping = json.load(f)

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
            opp_data["opportunity_id"] = opportunity_id
            data_to_send["opportunity_data"] = opp_data
            print json.dumps({x: opp_data[x] for x in opp_data if x!="opportunities_list"}, indent=4)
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
        product_info_list = []
        deals_data = self.sfdeals_collection.aggregate([
                {"$match":{"Id":opportunity_id}},
                {"$project":{
                    "bid_category": {"$ifNull":["$Order_Category__c",""]},
                    "db_region": {"$ifNull":["$Opportunity_Owner_s_Region__c",""]},
                    "db_stage_name": {"$ifNull":["$StageName",""]},
                    "owner_name": {"$ifNull":["$Opportunity_Owner_Name__c",""]},
                    "owner_email": {"$ifNull":["$Opportunity_Owner_Email__c",""]},
                    "total_mrc": {"$ifNull":["$Total_MRC__c",0]},
                    "opportunity_name": {"$ifNull":["$Name",""]},
                    "product_info_list":{"$ifNull": ["$Products_Services__r.records",[]]},
                    "service_info_list":{"$ifNull": ["$Service_Records__r.records",[]]},
                    "copf_info_list":{"$ifNull": ["$COPF_ID__r.records",[]]},
                    "_id":0
                    }
                }
            ])
        data_dict = list(deals_data)[0]
        data_dict.update({
            "region":self.region_mapping[data_dict["db_region"]],
            "stage_name_updated": self.platform_obj.get_updated_stage(data_dict["db_stage_name"]),
            "stage_name": self.get_clean_stagename(data_dict["db_stage_name"]),
            "product_type": "",
            "product_lob": "",
            "service_type": "",
            "updated_lob": ""
            })
        for each in data_dict["product_info_list"]:
            product_dict = dict(filter(lambda x:x[1], each.items()))
            product_info_list.append({
                "product_type": product_dict.get("Product_Type__c",""),
                "product_lob": product_dict.get("Product_Line_of_Business__c",""),
                "service_type": product_dict.get("Service_Type__c",""),
                "updated_lob":self.get_updated_lob(product_dict)
                })
        if product_info_list:
            print json.dumps(product_info_list, indent=4)
            data_dict.update(product_info_list[0])
        del data_dict["product_info_list"]
        del data_dict["service_info_list"]
        del data_dict["copf_info_list"]
        return data_dict

    def get_clean_stagename(self, stagename):
        clean_stagename = self.platform_obj.get_updated_stage(stagename)
        if clean_stagename == "opportunities_in_pipelines":
            if stagename.strip().lower() == "short listed":
                stagename = "shortlisted"
            clean_stagename = re.sub(r' \bopportunity\b','', stagename, flags=re.I).strip().lower()
        return clean_stagename

    def get_updated_lob(self, product_dict):
        product_type, product_lob = product_dict.get("Product_Type__c",""),product_dict.get("Product_Line_of_Business__c",""),
        lob_name = ""
        try:
            mongo_doc = self.lob_mapping_collection.find_one({
                "product_service_type":{"$regex":r"^"+ re.escape(product_type) + r'$', "$options":"i"},
                "sfdc_lob":{"$regex":r"^"+ re.escape(product_lob) + r'$', "$options":"i"}
                })
            if mongo_doc:
                lob_name = mongo_doc["updated_lob"]
        except Exception as e:
            print "Error in get_updated_lob:\n", traceback.format_exc(), e
        return lob_name

    # def get_chase_content(self, )

if __name__ == '__main__':
    obj = Opportunity()
    # data = {"account_id": "0012000000BSqMpAAL", "opportunity_owner_name": "Ishita Aishwarya"}
    # obj.get_data(data)
    obj.gm_worker.work()
