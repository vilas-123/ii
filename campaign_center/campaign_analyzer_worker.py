import time,json
from common.logger import Logger
from gearman import GearmanWorker
from socketIO_client import SocketIO
from campaign_center.campaign_builder_worker import CampaignBuilder
import numpy as np
socketIO = SocketIO('localhost', 9054, transports=['websocket'])

class CampaignAnalyzer(object):
    def __init__(self):
        self.logger = Logger.init_logger(self.__class__.__name__)
        self.gm_worker = GearmanWorker(["localhost:4730"])
        self.gm_worker.register_task("campaign_analyzer_call", self.main)
        self.campaign_builder_obj = CampaignBuilder()
    
    def updateManager(self,account):
        try:
            if "Deals" in account : updated_details= {k:v for k,v in account["Deals"].items()}
            else : updated_details = {k:v for k,v in account.items() if k not in ["Manager","AccountId"]}
            account["Manager"].sort(reverse = True)
            updated_details["Account Id"] = account["AccountId"]
            updated_details["Account Manager"] =  account["Manager"][0].split(" || ")[1] if account["Manager"] else ""
        except Exception as e:
           self.logger.error("Error in updateManager: {0}\n{1}".format(traceback.format_exc(),e))   
        return updated_details

    def getInsights(self,json_data):       
        data,insights = [],''
        section = json_data.get("section",'')
        
        if section == 'campaigns': filter_value = json_data['filters'].get('campaign_names',[])
        if section == 'tactics': filter_value = [json_data['filters'].get('tactic','')]
        
        self.logger.info("inside section: " + section)
        try:
            opportunities = self.campaign_builder_obj.sfdeals_collection.distinct("Opportunity_Tag__c",{"Opportunity_Tag__c":{ "$regex" : '^MSQL'}})
            opportunities.extend(self.campaign_builder_obj.sfdeals_collection.distinct("Opportunity_Tag__c",{"Opportunity_Tag__c":{ "$regex" : '^MIO'}}))
            if section == 'campaigns' :
                accounts = self.campaign_builder_obj.marketing_touch_collection.distinct("sfdc_id",{"Campaign Name":{'$in':filter_value}})
                data = list(self.campaign_builder_obj.sfdeals_collection.aggregate([
                    {'$match':{'AccountId':{'$exists':True,'$ne':None},'Opportunity_Tag__c':{'$exists':True,'$ne':None}}},
                    {'$addFields':{'AccountManager': [{'$concat': [ "$CreatedDate", " || ", "$Account_Owner__c" ] }] } },
                    {'$group': {'_id': '$AccountId','AccountManagerList': {'$push':'$AccountManager'},'Deals': {'$push':'$$ROOT'},"total_mrc":{"$sum":"$$ROOT.Total_MRC__c"}}},
                    {'$project': {"total_mrc":1,'Deals':1,'manager':{'$reduce':{'input': '$AccountManagerList','initialValue': [],'in':{'$concatArrays':["$$value","$$this"]}}}}},
                    {'$unwind':'$Deals'},
                    {'$match':{'Deals.AccountId':{'$in':accounts},'Deals.Opportunity_Tag__c': {'$in':opportunities}}},
                    {'$sort':{'total_mrc':-1}},
                    {"$group":{"_id":"$_id","Manager":{"$addToSet":"$manager"}}},
                    {"$project":{"_id":0,"AccountId":"$_id","Manager":{"$ifNull":[{"$arrayElemAt":["$Manager",0]},[]]}}}
                    ],allowDiskUse=True))
                
            if section == 'tactics' :
                campaign_data = list(self.campaign_builder_obj.camapigns_reached_touched_collection.aggregate([
                    {'$match':{"Tactic Type":{'$in':filter_value},'sfdc_id':{'$exists':True,'$ne':None}}},
                    {'$group': {'_id': "$Account Name","campaign": { '$push': "$$ROOT" },"Name": { '$push': "$Account Name" },'reachedCount': {'$sum': {'$cond':[{'$eq':['$Reached/Touched','Reached']},1, 0]}},'totalCount': {'$sum':1}}},
                    {'$addFields':{'average':{'$divide': ['$reachedCount', '$totalCount']},'Name':{ '$arrayElemAt': [ '$Name', 0 ]},'AccountId':{ '$arrayElemAt': [ '$campaign.sfdc_id', 0 ]}}},
                    {'$sort':{'average':1}},
                    {'$project': {'AccountId':1,'Name':1,'average':1,'_id':0}}]))
                
                if campaign_data:
                    sfdeals_data = list(self.campaign_builder_obj.sfdeals_collection.aggregate([
                        {'$match':{'AccountId':{'$exists':True,'$ne':None},'Opportunity_Tag__c':{'$exists':True,'$ne':None}}},
                        {'$addFields':{ "AccountManager": [{'$concat': [ "$CreatedDate", " || ", "$Account_Owner__c" ] }] } },
                        {'$group': {'_id': '$AccountId','AccountManagerList': { '$push': '$AccountManager' },'AccountIdList': {'$push':'$AccountId'},'Deals': {'$push':'$$ROOT'}}},
                        {'$unwind':'$Deals'},
                        {'$match':{'Deals.AccountId':{'$in':[x["AccountId"] for x in campaign_data]},'Deals.Opportunity_Tag__c': {'$in':opportunities}}},
                        {'$project': {'_id':0,'AccountId':{ '$arrayElemAt': ['$AccountIdList',0]},'Manager':{'$reduce':{'input': '$AccountManagerList','initialValue': [],'in':{'$concatArrays':["$$value","$$this"]}}}}},
                    ],allowDiskUse=True))
                    
                    perc_array = [each['average'] for each in campaign_data]
                    lower_point,higher_point = np.percentile(perc_array, 20),np.percentile(perc_array, 80)
                    
                    sfdeals_data = {each["AccountId"]:each['Manager'] for each in sfdeals_data}
                    for each in campaign_data:
                        if sfdeals_data.get(each["AccountId"],[]):
                            each['Engagement Effectiveness'] = "High" if each['average'] >= higher_point else "Medium" if each['average'] <= lower_point else "Low"
                            each['Manager'] = sfdeals_data.get(each["AccountId"],[])
                            if each not in data : data.append({k:v for k,v in each.items() if k != 'average'})
                
            accountIds = list(set([each['AccountId'] for each in data]))
            if len(data)>5: data = data[:5]
            final_result = [self.updateManager(x,) for x in data]  if data and section in ['tactics','campaigns'] else []
            analyzer_search_criteria = {'section':section,'value':filter_value}

            self.campaign_builder_obj.analyzer_collection.update(analyzer_search_criteria,{'$set': {'accountIds': accountIds}},upsert=True)
            
            if section == 'campaigns' :
                accName = {each_acc['Id']:each_acc['Name']for each_acc in list(self.campaign_builder_obj.sfaccounts_collection.find({"Id":{'$in':[each['Account Id'] for each in final_result]}},{'_id':0,'Id':1,'Name':1}))}
                for each in final_result:each['Name'] = accName[each['Account Id']]        
        except Exception as e:
            self.logger.error("Error in main: {0}\n{1}".format(traceback.format_exc(),e))        
            data =[]
            
        if final_result :
            # insights = ["{ins_val} are most enggaged account of {filter_value}".format(ins_val= ", ".join([each['Name'] for each in final_result]),filter_value = filter_value if isinstance(filter_value,str) else ", ".join(filter_value))]
            insights = {'values':[each['Name'] for each in final_result]}
            insights['heading']= "Top {count} accounts of {filter_value}.".format(count=len(insights['values']),filter_value = filter_value if isinstance(filter_value,str) else ", ".join(filter_value)),
            insights=[insights]
        return  {'analyzer_data':final_result,'insights':insights,'analyzer_search_criteria':analyzer_search_criteria}
            
    def main(self, gjob, gdata):
        start_time = time.time()
        self.logger.info("Call received..!!")
        json_data = json.loads(gdata.data)
        marketing_view_data = {}
        socket_id = json_data["uId"]
        data_to_send = {
            "marketing_view_data":{},
            "sId":socket_id
            }
        print json.dumps(json_data, indent=4)
        try:
            self.campaign_builder_obj.check_data()
            ############# prerequisite ################
            if json_data.get('analyzer_search_criteria',{}):
                json_data['section'] = json_data.get('analyzer_search_criteria',{}).get("section",'')
                if json_data['section'] == "campaigns":json_data["filters"]["campaign_names"] = json_data.get('analyzer_search_criteria',{}).get("value",[])
                if json_data['section'] == "tactics":
                    json_data["filters"]["tactic"] = json_data.get('analyzer_search_criteria',{}).get("value",[])
                    json_data["filters"]["tactic"] = json_data["filters"]["tactic"][0] if json_data["filters"]["tactic"]  else ""
            
            if "section" not in json_data:
                self.logger.warning("section is missing in json_data")
                json_data["section"] = "campaigns"
            ###########################################
            section = json_data["section"]
            email = json_data["email"]
            key_to_save = self.campaign_builder_obj.prefix_name + "_" + socket_id
        
            asmi_campaign_id = json_data.get("asmi_campaign_id","")
            if not asmi_campaign_id: asmi_campaign_id = self.campaign_builder_obj.get_asmi_campaign_id(email, socket_id)
            
            if json_data.get("filters",{}) :
                marketing_view_data["analyzer_view"] = self.getInsights(json_data)
                if json_data.get('analyzer_search_criteria',{}): json_data["filters"]={}
                
            if not json_data.get("filters",{}):
                json_data = self.campaign_builder_obj.change_filter_keynames(json_data, True)
                marketing_view_data["filters"],marketing_view_data["selected_filters"]={},{}
                if section == "tactics":
                    marketing_view_data["filter_section"] = self.campaign_builder_obj.get_filter_section_keys('tactics', 0)
                    marketing_view_data["filters"]["tactic"] = filter(None,self.campaign_builder_obj.sfcampaigns_collection.distinct("Campain_Category__c")),
                    marketing_view_data["filters"]["tactic"] = marketing_view_data["filters"]["tactic"][0] if marketing_view_data["filters"]["tactic"] and isinstance(marketing_view_data["filters"]["tactic"][0],list) else []
                    marketing_view_data["tactics_view"] = self.campaign_builder_obj.get_tactic_dist({},{})
                    if json_data.get('analyzer_search_criteria',{}): marketing_view_data["selected_filters"]["tactic"] = json_data.get('analyzer_search_criteria',{}).get("value",[])
                
                if section == "campaigns":
                    campaigns_filter = self.campaign_builder_obj.get_filter_section_keys('analyzer_campaigns', 0)
                    campaigns_filter = [each for each in campaigns_filter if each.get("filter_keys",[]) == ["campaign_names"]]
                    marketing_view_data["filter_section"] = campaigns_filter
                    marketing_view_data["filters"]["campaign_names"]= filter(None,self.campaign_builder_obj.marketing_touch_collection.distinct('Campaign Name'))
                    if json_data.get('analyzer_search_criteria',{}): marketing_view_data["selected_filters"]["campaign_names"] = json_data.get('analyzer_search_criteria',{}).get("value",[])

            marketing_view_data["asmi_campaign_id"] = asmi_campaign_id
            data_to_send["marketing_view_data"] = self.campaign_builder_obj.change_filter_keynames(marketing_view_data)
            
        except Exception as e:
            self.logger.error("Error in main: {0}\n{1}".format(traceback.format_exc(),e))

        socketIO.emit("campaign_analyzer", data_to_send)
        self.logger.info("Data send to ui")
        self.logger.info("Total Time: " + str(time.time() - start_time) + " seconds")
        print "----"*30
        return json.dumps({})

if __name__ == '__main__':
    obj = CampaignAnalyzer()
    obj.logger.info("Waiting for call...")
    obj.gm_worker.work()
