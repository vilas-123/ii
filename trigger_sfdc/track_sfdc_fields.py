import os
import time
import json
import traceback
from pymongo import MongoClient
from tqdm import tqdm

class FieldTracker(object):

    def __init__(self):
        uri = "mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db"
        self.client = MongoClient(uri)
        self.sfdc_database = self.client.tata_sfdc_data
        self.sfdc_opp_tracking_data = self.sfdc_database["SFDCTriggerData"]
        #
        self.collections = ["SFAccounts","SFDeals", "SFLeads"]
        #self.collections = ["SFDeals", "SFLeads"]

        self.opportunity_mapping = {
            "opportunity_stage": "StageName",
            "opportunity_bid_category": "Order_Category__c",
            "opportunity_type": "Opportunity_Type_Category__c",
            "opportunity_owner_name": "Opportunity_Owner_Name__c",
            "opportunity_name": "Name",
            "created_date": "CreatedDate",
            "opportunity_owner_region": "Opportunity_Owner_s_Region__c",
            "opportunity_tag": "Opportunity_Tag__c"
            }

        self.reference_dict = {
            "products": {
                "mapping": {
                    "profile": "Profile__c",
                    "product_type": "Product_Type__c",
                    "mss_type": "MSS_Type__c",
                    "service_type": "Service_Type__c",
                    "service_name": "Parent_Service_Name__c",
                    "cloud_provider_name": "Cloud_Provider__c",
                    "type": "Type__c",
                    "ip_transit_product_category": "IP_Transit_Product_Category__c",
                    "interconnect_type": "Interconnect_Type__c"
                    },
                "check_field": "Products_Services__r"
                },
            "copf": {
                "mapping": {
                    "status": "Status__c",
                    "product_type": "Product_Type__c",
                    "crfs_compliance": "CRFS_compliance__c",
                    "overall_circuit_status": "Overall_Circuit_Status__c",
                    "location": "Location__c"
                    },
                "check_field": "COPF_ID1__r"
                },
            "service_records": {
                "mapping": {
                    "a_end_address": "A_End_Address__c",
                    "b_end_bso": "B_End_BSO__c",
                    "service_status": "Service_Status__c",
                    "service_type": "Type_of_Service__c",
                    "b_end_city": "B_End_City__c",
                    "contract_expiry_date": "Contract_Expiry_Date__c",
                    "b_end_address": "B_End_Address__c",
                    "a_end_city": "A_End_City__c",
                    "billing_status": "Billing_Status__c",
                    "a_end_bso": "A_End_BSO__c"
                    },
                "check_field": "Service_Records__r"
                }
            }

    def get_other_changes(self, new_data, old_data, category):
        tracking_dict = {"deleted":[], "inserted":[], "updated":[]}
        try:
            check_field = self.reference_dict[category]["check_field"]
            new_records = new_data.get(check_field,{}).get("records",[])
            new_records = {i["attributes"]["url"]: i for i in new_records}
            old_records = old_data.get(check_field,{}).get("records",[])
            old_records = {i["attributes"]["url"]: i for i in old_records}
            tracking_dict["deleted"] = [old_records[key] for key in list(set(old_records.keys())-set(new_records.keys()))]
            tracking_dict["inserted"] = [new_records[key] for key in list(set(new_records.keys())-set(old_records.keys()))]
            common_data = list(set(old_records.keys()).intersection(set(new_records.keys())))
            for url in common_data:
                for name, field in self.reference_dict[category]["mapping"].items():
                    if field in new_records[url] and field in old_records[url] and new_records[url][field] != old_records[url][field]:
                        diff_dict = {
                            "url": url,
                            "field": field,
                            "field_fullname": name,
                            "db_value": old_records[url][field],
                            "updated_value": new_records[url][field]
                            }
                        tracking_dict["updated"].append(diff_dict)
        except Exception as e:
            print "Error in get_other_changes:\n", traceback.format_exc(),e
        tracking_dict = dict(filter(lambda x:x[1], tracking_dict.items()))
        return tracking_dict

    def get_opportunity_changes(self, new_opp, old_opp):
        diff_list = []
        for name, field in self.opportunity_mapping.items():
            if new_opp.get(field, "") != old_opp.get(field,""):
                diff_dict = {
                    "field": field,
                    "field_fullname": name,
                    "db_value": old_opp.get(field,""),
                    "updated_value": new_opp.get(field, "")
                    }
                diff_list.append(diff_dict)
        return diff_list

    def get_products(self, new_deal):
        product_type = []
        if new_deal and "Products_Services__r" in new_deal and new_deal["Products_Services__r"] and "records" in new_deal["Products_Services__r"] and new_deal["Products_Services__r"]["records"]:
            for doc in new_deal["Products_Services__r"]["records"]:
                if "Product_Type__c" in doc and doc["Product_Type__c"]:
                    product_type.append(doc["Product_Type__c"])
        return product_type

    def getSFAccountFields(self, data_to_insert, new_deal):
        if new_deal and "AccountId" in new_deal and new_deal["AccountId"]:
            mongo_record = self.sfdc_database["SFAccounts"].find_one({"Id":new_deal["AccountId"]})
            if mongo_record:
                mongo_record = dict(filter(lambda x:x[1], mongo_record.items()))
                data_to_insert["sfdc_name"] = mongo_record.get("Name", "")
                data_to_insert["Total_TCV_Closed__c"] = mongo_record.get("Total_TCV_Closed__c", 0.0)
                data_to_insert["Count_Opportunity__c"] = mongo_record.get("Count_Opportunity__c", 0.0)
                data_to_insert["Segment__c"] = mongo_record.get("Segment__c", "")
        return data_to_insert

    def deals_tracker(self, deals_records, collection_name):
        print "Tracking Modifications ..."
        req_keys = ["Id", "Total_MRC__c", "AccountId", "Order_Category__c", "Opportunity_Owner_s_Region__c","Type", "Name", "CreatedDate", "LastModifiedDate", "StageName", "Account_Owner__c", "Opportunity_Owner_Name__c"]
        for new_deal in tqdm(deals_records, total = len(deals_records) ):
            if "_id" in new_deal: del new_deal["_id"]
            mongo_record = self.sfdc_database[collection_name].find_one({"Id":new_deal["Id"]})
            if mongo_record:
                data_to_insert = {}
                new_deal = dict(filter(lambda x:x[1], new_deal.items()))
                mongo_record = dict(filter(lambda x:x[1], mongo_record.items()))
                data_to_insert["opportunity_updated"] = self.get_opportunity_changes(new_deal, mongo_record)
                for category in self.reference_dict.keys():
                    changes_info = self.get_other_changes(new_deal, mongo_record, category)
                    data_to_insert.update({category+"_"+key:value for key, value in changes_info.items()})
                data_to_insert = dict(filter(lambda x:x[1], data_to_insert.items()))
                if data_to_insert:
                    data_to_insert.update({key:new_deal.get(key,"") for key in req_keys})
                    data_to_insert["timestamp"] = int(time.time())
                    data_to_insert["opportunity_inserted"] = False
                    data_to_insert["product_type"] = self.get_products(new_deal)
                    data_to_insert = self.getSFAccountFields(data_to_insert, new_deal)
                    # self.sfdc_opp_tracking_data.insert(data_to_insert)
                    self.sfdc_opp_tracking_data.update({ "Id": data_to_insert["Id"] }, data_to_insert ,upsert= True)
            else:
                data_to_insert = {key:new_deal.get(key,"") for key in req_keys}
                data_to_insert["opportunity_inserted"] = True
                data_to_insert["timestamp"] = int(time.time())
                data_to_insert["product_type"] = self.get_products(new_deal)
                data_to_insert = self.getSFAccountFields(data_to_insert, new_deal)
                # self.sfdc_opp_tracking_data.insert(data_to_insert)
                self.sfdc_opp_tracking_data.update({ "Id": data_to_insert["Id"] }, data_to_insert ,upsert= True)
            self.sfdc_database[collection_name].update({ "Id": new_deal["Id"] }, new_deal ,upsert= True)

    def getNewDocs(self, collection):
        print "reading new records for ", collection
        data = []
        file_name = "trigger_sfdc/newDocumentsData/NewDocs_" + collection + ".json"
        if collection in ["SFDeals"]:
            with open(file_name, "r") as f:
                data = json.load(f)
        return data,file_name

    def updateCollection(self, collection_name, records,file_name):
        print "updating records..."
        # for record in tqdm(records, total = len(records) ):
        #     self.sfdc_database[collection_name].update({ "Id": record["Id"] }, record ,upsert= True)
        os.system('mongoimport --host 127.0.0.1 -u light_admin -p 24#XqzjqGmDgxpz_Qhh1!  --authenticationDatabase admin -c '+ collection_name + "___NEW " + '-d tata_sfdc_data --mode upsert --upsertFields Id --file ' + file_name + ' --jsonArray')


    def main(self):
        for collection_name in self.collections:
            new_records,file_name = self.getNewDocs(collection_name)
            if new_records:
                if collection_name == "SFDeals":
                    self.deals_tracker(new_records, collection_name)
                else:
                    self.updateCollection(collection_name, new_records,file_name)
        print "Done"



if __name__ == '__main__':
    obj = FieldTracker()
    obj.main()
