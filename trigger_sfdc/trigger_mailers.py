import time
import json
import traceback
from pymongo import MongoClient


class MailerTrigger(object):

    def __init__(self):
        uri = "mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db"
        self.client = MongoClient(uri)
        self.sfdc_database = self.client.tata_sfdc_data
        self.sfdc_opp_tracking_data = self.sfdc_database["SFDCTriggerData"]
        self.region_mapping = {
            "Americas": ["Americas", "NAM"],
            "Europe": ["Europe"],
            "India": ["India", "Mumbai"],
            "APAC": ["APAC", "Asia", "SEA/ANZ", "Sri Lanka"],
            "MECAA": ["Africa","IMEA", "MENA", "South Africa", "MECAA", "MECCA"],
            "GSI" : ["GSI"],
            "Other"	: ["Other","Others"]
        }
        self.nofity_change_type = ["opp owner change", "stage change", "new opp added", "new prod added"]
        
        self.sendMailersRegionWise = {
            "Americas": {
                "to": ["Praveen.Tripathi@tatacommunications.com", "Sugandh.Srivastava@tatacommunications.com", "Sakshi.Bakshi@tatacommunications.com"],
                "cc" : ["Raunaq.Bathija@tatacommunications.com"]
                },
            "Europe":{
                "to": ["Pallavi.Chauhan@tatacommunications.com", "Neeraj.Jain@tatacommunications.com"],
                "cc" : ["Siddharth.Gautam@tatacommunications.com"]
                },
            "India": {
                "to": ["Saptarshi.Mitra@tatacommunications.com", "Rakesh.Kumar8@tatacommunications.com"],
                "cc" : ["Shernia.Sawhney@tatacommunications.com"]
                },
            "APAC": {
                "to": ["Ankita.Sinha2@tatacommunications.com", "Aritro.Chatterjee@tatacommunications.com"],
                "cc" : ["Shernia.Sawhney@tatacommunications.com"]
                },
            "MECAA" : {
                "to": ["Arihant.Arora@tatacommunications.com"],
                "cc" : ["Shernia.Sawhney@tatacommunications.com"]
                }            
        }
        self.test = {
                "to": ["chinmaya@lightinfosys.com", "vishwvir@lightinfosys.com"],
                "cc" : ["shashank@lightinfosys.com"]
                }     
        
        self.bid_order= [ "CAT 4","CAT 3","CAT 1-2", "CAT 1", None ]
        self.required_stage = ["Identified Opportunity", "Proposal Sent", "Qualified Opportunity", "Short listed", "Shortlisted", "Verbal Agreement"]
    
    def getQuery(self, region, stage, opp_change_type = False ,bid = "", stage_update = False, product_update = False , owner_update = False):
        query = {"Type" : "New Order", "Opportunity_Owner_s_Region__c": {"$in" :self.region_mapping[region]}}
        if bid:
            query["Order_Category__c"] = bid
        if stage:
            query["StageName"] = {"$in" : self.required_stage}
        if opp_change_type:
            query["opportunity_inserted"] = True
        else:
            query["opportunity_inserted"] = False
        if stage_update:
            query["products_inserted"] =  None
            query["$and"] = [{"opportunity_updated.field" : "StageName" }, {"opportunity_updated.field" : {"$ne": "Opportunity_Owner_Name__c"}}]
        elif product_update:
            query["products_inserted"] = {"$ne": None}
            query["opportunity_updated.field"] = {"$ne": "Opportunity_Owner_Name__c"}
        elif owner_update:
            query["opportunity_updated.field"] = "Opportunity_Owner_Name__c"
        
        return query
        
    def getOpportunities(self, region, data, category):
        data[region][category] = []
        limit_count = 2
        for stage in [True, False]:
            for bid in self.bid_order:
                if category == "OwnerChange":
                    query = self.getQuery(region,stage, False, bid, False, False, True)
                elif category == "ProductsAdded":
                    query = self.getQuery(region,stage, False, bid, False, True, False)
                elif category == "StageChange":
                    query = self.getQuery(region,stage, False, bid, True, False, False)
                elif category == "NewOpportunity":
                    query = self.getQuery(region,stage, True, bid)
                if region in ["MECAA" ]:
                    print query
                records = self.sfdc_opp_tracking_data.find(query).limit(limit_count)
                if records:
                    for record in records:
                        if len(data[region][category] ) < limit_count:
                            del record["_id"]
                            data[region][category].append(record)
                    if len(data[region][category] ) == limit_count:
                        break
            if len(data[region][category] ) == limit_count:
                        break
        return data
        
    def processData(self,):
        pass
    
    def main(self):
        data = {}
        for region in self.sendMailersRegionWise:
            data[region] = {}
            for category in ["OwnerChange","ProductsAdded", "StageChange", "NewOpportunity"]:
                data = self.getOpportunities(region, data, category)
        

if __name__ == '__main__':
    obj = MailerTrigger()
    obj.main()