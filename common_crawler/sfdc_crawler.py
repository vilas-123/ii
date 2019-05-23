import json
import re
import gearman
import requests
import traceback
from common.network_IO_requests import Helper
from pymongo import MongoClient
from helper.cleaner import Cleaner
from itertools import groupby
import sys
reload(sys)
sys.setdefaultencoding('utf8')

class SfdcCrawler(Helper):
    """docstring fo GetSFDCData."""
    def __init__(self):
        with open("./web/config.json") as filename:self.config = json.load(filename)
        self.clean_obj = Cleaner()
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task("tata_sfdc", self.main )
        if self.config["mongo_security_flag"]: self.client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        else: self.client = MongoClient()
        self.quest_mongo_collection = self.client.tata_company_data.new_quest_september
        self.heat_mongo_collection = self.client.tata_company_data.tata_heatmap_excel_collection
        self.sfaccounts_mongo_collection = self.client.tata_sfdc_data.SFAccounts


    def receptionist(self, instant, diary):
        instant["module_name"] = "overview" if "overview" in instant.keys() else "geography"
        instant["crawler_name"] = "sfdc"
        diary.update({
            "data" : {
                instant["module_name"] : {},
                "source_link" : []
            },
            "company_name" : instant["company_data"][0]["company_name"],
            "company_id" : instant["company_data"][0]["id"],
            "source_link" :  ''
        })
    
    def getDict(self,name,quest):
        val_list = [d for d in quest if d['SFDC Account Name'].lower()==name.lower()]
        value = val_list[0] if val_list else {}
        return value

    def mostFrequentDataInQuest(self,data,key,default_dict,temp_quest):
        var_mapping = {'RTM':'account_rtm','Tier':'tier','Industry':'industry'}
        result = []
        temp = {key : len(list(group)) for key, group in groupby([each[key] for each in data if each[key]])}
        if temp.keys() == 1 or set(temp.values()) == 1 :result = temp.keys()
        else: result = [k for k, v in temp.items() if v == max(temp.values())]

        temp_key = var_mapping[key]
        if not default_dict[temp_key]:
            # print temp_key,result
            if len(result) == 1 : default_dict[temp_key] = result[0]
            else : temp_quest[temp_key] = result

    def extractData(self,instant):
        default_dict = {'website':'','client_sites':None, 'global_footprint': None,'industry': '','account_rtm': '', 'hq_region': '', 'tier': ''}
        company_name = instant["company_data"][0]["company_name"]
        company_id = instant["company_data"][0]["id"]
        SFAccounts_Name = instant["company_data"][0]["SFAccounts_Name"]
        SFAccounts_Id = instant["company_data"][0]["SFAccounts_Id"]
        variations = []
        quest = []
        variations.append(company_name)
        variations.append(SFAccounts_Name)

        stripped_company_SFA = self.clean_obj.synonymsMatch(str(SFAccounts_Name), True)
        company_name_SFA = self.clean_obj.synonymsMatch(SFAccounts_Name)

        variations.append(stripped_company_SFA)
        variations.append(company_name_SFA)

        company_name_synonym = self.clean_obj .synonymsMatch(company_name)
        variations.append(company_name_synonym)
        variations.append(instant["company_data"][0].get('stripped_name'))


        variations = [x.title() for x in variations]
        variations = list(set(variations))
        quest = list( self.quest_mongo_collection.find({'SFDC Account Name':{ '$exists': True, '$in': variations},'Sheets':{'$ne': []}},{'Sheets':1,'_id':0,'SFDC Account Name':1}))
        if quest:
            if len(quest)==1:
                quest = quest[0]
            else:
                 value = self.getDict(SFAccounts_Name,quest)
                 if not value:value = self.getDict(company_name,quest)
                 if not value:value = self.getDict(company_name_SFA,quest)
                 if not value:value = self.getDict(company_name_synonym,quest)
                 if not value:value = self.getDict(instant["company_data"][0].get('stripped_name'),quest)
                 quest = value
        try :
            sfaccounts = self.sfaccounts_mongo_collection.find_one({'Id':SFAccounts_Id},{"Website":1,"Industry":1,"Account_RTM__c":1,"_id":0})
            if sfaccounts :
                default_dict['website'],default_dict['industry'],default_dict['account_rtm'] = sfaccounts.get('Website',''),sfaccounts.get('Industry',''),sfaccounts.get('Account_RTM__c','')
                print "after sfaccounts :",json.dumps(default_dict,indent=4)

            temp_quest = {}
            if quest:
                for each in ['RTM','Tier','Industry'] :
                    self.mostFrequentDataInQuest(quest['Sheets'],each,default_dict,temp_quest)
                print "after quest :",json.dumps(default_dict,indent=4)

            # heat_map = self.heat_mongo_collection.find_one({'sfdc_name':SFAccounts_Name},{'global_footprint':1,'industry':1,'account_rtm':1,'tier':1,'hq_region':1,'client_sites':1,"_id":0})
            
            heat_map = list(self.heat_mongo_collection.find({'quest_sfdc_names':SFAccounts_Name},{'global_footprint':1,'industry':1,'account_rtm':1,'tier':1,'hq_region':1,'client_sites':1,"_id":0,'customer_names':1}))
            if len(heat_map)>1 and variations:
                heat_map = [each for each in heat_map if each.get('customer_names','').lower() in [e.lower() for e in variations]]
            
            if len(heat_map)!= 1 and variations:                
                heat_map = list(self.heat_mongo_collection.find({'customer_names':{ '$exists': True, '$in': variations}},{'global_footprint':1,'industry':1,'account_rtm':1,'tier':1,'hq_region':1,'client_sites':1,"_id":0}))
                if len(heat_map)>1 and default_dict['industry']:
                    heat_map = [each for each in heat_map if each.get('industry','').lower() == default_dict['industry'].lower()]
            heat_map = heat_map[0] if len(heat_map)==1 else {}
            if heat_map and 'customer_names' in heat_map : del heat_map['customer_names']
            
            if [k for k, v in default_dict.items() if not v] and heat_map:
                heat_map_dict = {k:v for k,v in heat_map.items() if not default_dict[k]}
                if heat_map_dict: default_dict.update(heat_map_dict)
                print "after heat_map :",json.dumps(default_dict,indent=4)

            for k,v in temp_quest.items():
                if not default_dict[k]:default_dict[k]= v[0] if v else ''
            if temp_quest:print "after temp_quest",json.dumps(default_dict,indent=4)
        except Exception:
            print traceback.format_exc()

        # print json.dumps({'sfaccounts' :sfaccounts,'quest' :quest['Sheets'] if quest else [],'heat_map' : heat_map},indent=4)
        return default_dict

    def main(self,_, gdata):
        print "Waiting for request..."
        instant = json.loads(gdata.data)
        diary = {}
        self.receptionist(instant, diary)
        try:
            if instant["module_name"]=='overview':
                accumulator = "tata_overview_accumulator"
                mv = {"industry":"industry_type","hq_region":"headquarter"}
                diary["data"]["overview"] = {k if not mv.get(k,'') else mv[k] : v for k, v in  self.extractData(instant).items()}
            if instant["module_name"]=='geography':
                accumulator = "tata_geography_accumulator"
                diary["data"]["geography"] = {}
    
            if diary["data"]["overview"]: diary["data"]["source_link"] = [diary["source_link"]]
        except Exception:
            print traceback.format_exc()
        instant["data"] = diary["data"]
        self.gm_client.submit_job(accumulator, json.dumps(instant), background= True)
        print "Call to Accumulator.."
        return ""

if __name__ == "__main__":
    try:
        obj = SfdcCrawler()
        obj.gm_worker.work()
    except Exception as e:
        print e
