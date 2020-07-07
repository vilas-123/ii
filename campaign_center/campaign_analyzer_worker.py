import time,json,operator,redis,traceback
from common.logger import Logger
from gearman import GearmanWorker
from socketIO_client import SocketIO
from campaign_center.campaign_builder_worker import CampaignBuilder
from collections import OrderedDict,Counter 
import numpy as np
socketIO = SocketIO('localhost', 9054, transports=['websocket'])

class CampaignAnalyzer(object):
    def __init__(self):
        self.logger = Logger.init_logger(self.__class__.__name__)
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=5)
        self.gm_worker = GearmanWorker(["localhost:4730"])
        self.gm_worker.register_task("campaign_analyzer_call", self.main)
        self.campaign_builder_obj = CampaignBuilder()
        self.page_limit=5
        self.ttl = 86400
    
    def updateManager(self,account):
        try:
            if "Deals" in account : updated_details= {k:v for k,v in account["Deals"].items()}
            else : updated_details = {k:v for k,v in account.items() if k not in ["Manager","AccountId",'Campaign']}
            account["Manager"].sort(reverse = True)
            updated_details["Account Id"] = account["AccountId"]
            if 'Campaign' in account : updated_details["Campaign Name"] = account["Campaign"]
            if "Account Name" not in account and 'Name' in account : updated_details["Account Name"] = account["Name"]
            updated_details["Account Manager"] =  account["Manager"][0].split(" || ")[1] if account["Manager"] else ""
        except Exception as e:
           self.logger.error("Error in updateManager: {0}\n{1}".format(traceback.format_exc(),e))
        return updated_details
    
    def getCampaigns(self,filter_value,section,db_update):
        try:
            data = list(self.campaign_builder_obj.sfdeals_collection.aggregate([
                {'$match':{'AccountId':{'$exists':True,'$ne':None},'Opportunity_Tag__c':{'$exists':True,'$ne':None}}},
                {'$addFields':{'AccountManager': [{'$concat': [ "$CreatedDate", " || ", "$Account_Owner__c" ] }] } },
                {'$group': {'_id': '$AccountId','AccountManagerList': {'$push':'$AccountManager'},'Deals': {'$push':'$$ROOT'},"total_mrc":{"$sum":"$$ROOT.Total_MRC__c"}}},
                {'$project': {"total_mrc":1,'Deals':1,'manager':{'$reduce':{'input': '$AccountManagerList','initialValue': [],'in':{'$concatArrays':["$$value","$$this"]}}}}},
                {'$unwind':'$Deals'},
                {'$match':{'Deals.Campaign.records.Name': {"$in": filter_value},'Deals.Opportunity_Tag__c': { "$regex" : '\\b(MSQL|MIO)\\b','$options':'i'}}},
                {"$group":{ "_id":"$_id",
                    'total_mrc':{"$addToSet":"$total_mrc"},
                    "Manager":{"$addToSet":"$manager"},
                    "CampaignId":{"$addToSet":"$Deals.CampaignId"},
                    "Products":{"$addToSet":"$Deals.Products_Services__r.records.Product_Type__c"},
                    "Opportunity":{"$addToSet": {'opportunity_name':"$Deals.Name",'opportunity_id':"$Deals.Id" }}
                }},
                {"$project":{"_id":0,
                    "Products":{'$reduce': {'input': "$Products",'initialValue': [],'in': {'$concatArrays': ["$$value", "$$this"]}}},
                    "Campaign Id":{"$ifNull":[{"$arrayElemAt":["$CampaignId",0]},[]]},
                    "Total Mrc":{"$ifNull":[{"$arrayElemAt":["$total_mrc",0]},[]]},
                    "Opportunity":1,
                    "AccountId":"$_id",
                    "Manager":{"$ifNull":[{"$arrayElemAt":["$Manager",0]},[]]}
                }},
                {'$sort':{'Total Mrc':-1}}
                ],allowDiskUse=True))
            
            accountIds,final_result,analyzer_search_criteria = self.processData(data,section,filter_value,db_update)
            if accountIds:
                sfaccounts_data = list(self.campaign_builder_obj.sfaccounts_collection.aggregate([{'$match':{'Id':{'$exists':True,'$in':accountIds}}},{'$project': {'_id':0,'Id':1,"Name":{ '$ifNull': ['$Name','']}}},],allowDiskUse=True))
                sfaccounts_data = {each["Id"]:each['Name'] for each in sfaccounts_data if each["Id"]}
                for each in final_result: each['Account Name'] = sfaccounts_data.get(each['Account Id'])
        except Exception as e:
            self.logger.error("Error in getCampaigns: {0}\n{1}".format(traceback.format_exc(),e))
        
        return accountIds,final_result,analyzer_search_criteria
        
    def getTactics(self,filter_value,section,db_update,tatic_filter_value):
        data,accountIds,products=[],[],[]
        try:
            # campaign_data = list(self.campaign_builder_obj.campaigns_reached_touched_collection.aggregate([
            campaign_data = list(self.campaign_builder_obj.marketing_touch_collection.aggregate([
                {'$match':{"Campaign Name":{'$in':filter_value},'sfdc_id':{'$exists':True,'$ne':None}}},
                {'$group': {'_id': "$Account Name","campaign": { '$push': "$$ROOT" },"Name": { '$push': "$Account Name" },'reachedCount': {'$sum': {'$cond':[{'$eq':['$Reached/Touched','Reached']},1, 0]}},'totalCount': {'$sum':1}}},
                {'$addFields':{'average':{'$divide': ['$reachedCount', '$totalCount']},'Name':{ '$arrayElemAt': [ '$Name', 0 ]},'AccountId':{ '$arrayElemAt': [ '$campaign.sfdc_id', 0 ]}}},
                {'$sort':{'average':-1}},
                {'$project': {'AccountId':1,'Name':1,'average':1,'_id':0,'Campaign Name' :{ '$ifNull': ['$campaign.Campaign Name',[]]}}}]))

            if campaign_data:
                perc_array = [each['average'] for each in campaign_data]
                lower_point,higher_point = np.percentile(perc_array, 20),np.percentile(perc_array, 80)
                
                for each in campaign_data:
                    if each['AccountId']:
                        each['Engagement Effectiveness'] = "High" if each['average'] >= higher_point else "Medium" if each['average'] <= lower_point else "Low"
                        each['Campaign'] = list(set(each['Campaign Name']))
                        accountIds.append(each['AccountId'])
                
                sfdeals_data = list(self.campaign_builder_obj.sfdeals_collection.aggregate([
                    {'$match':{'Opportunity_Tag__c':{'$exists':True,'$ne':None},'AccountId':{'$exists':True,'$in':accountIds}}},
                    {'$addFields':{ "AccountManager": [{'$concat': [ "$CreatedDate", " || ", "$Account_Owner__c" ] }] } },
                    {'$group': {'_id': '$AccountId','AccountManagerList': { '$push': '$AccountManager' },'AccountIdList': {'$push':'$AccountId'},'Deals': {'$push':'$$ROOT'}}},
                    {'$unwind':'$Deals'},
                    {'$match':{'Deals.Opportunity_Tag__c': { "$regex" : '\\b(MSQL|MIO)\\b','$options':'i'}}},
                    {'$project': {'_id':0,
                        "Products":{ '$ifNull': ['$Deals.Products_Services__r.records.Product_Type__c',[]]},
                        'AccountId':{ '$arrayElemAt': ['$AccountIdList',0]},
                        'Manager':{'$reduce':{'input': '$AccountManagerList','initialValue': [],'in':{'$concatArrays':["$$value","$$this"]}}}
                    }},
                ],allowDiskUse=True))
                sfdeals_data = {each["AccountId"]:each for each in sfdeals_data if each["AccountId"]}  
                for each in campaign_data:
                    if sfdeals_data.get(each["AccountId"],{}):
                        each['Manager'] = sfdeals_data[each["AccountId"]].get('Manager',[])
                        if each not in data : data.append({k:v for k,v in each.items() if k != 'average'})
                        produ = sfdeals_data[each["AccountId"]].get('Products',[])
                        if produ:products.extend(produ)
                        
        except Exception as e:
            self.logger.error("Error in getTactics: {0}\n{1}".format(traceback.format_exc(),e))  
        accountIds,data,analyzer_search_criteria = self.processData(data,section,tatic_filter_value,db_update)
        return accountIds,data,analyzer_search_criteria,list(set(products))
    
    def processData(self,data,section,filter_value,db_update):
        accountIds,final_result = [],[]
        try:
            for each in data:
                accountIds.append(each.get('AccountId',each.get('Account Id','')))
                final_result.append(self.updateManager(each))
    
            analyzer_search_criteria = {'section':section,'value':filter_value}
            if db_update :self.campaign_builder_obj.analyzer_collection.update(analyzer_search_criteria,{'$set': {'accountIds': accountIds}},upsert=True)
        except Exception as e:
            self.logger.error("Error in processData: {0}\n{1}".format(traceback.format_exc(),e))
        return accountIds,final_result,analyzer_search_criteria
    
    def formatFinalData(self,data):
        final_data=[]
        try:
            order = ['Account Id','Account Name','Account Manager','Total Mrc', 'Opportunity','Engagement Effectiveness', 'Campaign Name']
            final_data = [OrderedDict([(k,v if k != 'Opportunity' else ', '.join([e['opportunity_name'] for e in v if e.get('opportunity_name','')])) for k,v in each.items() if k in order]) for each in data]           
        except Exception as e:
            self.logger.error("Error in formatFinalData: {0}\n{1}".format(traceback.format_exc(),e))
        return final_data
    
    def getInsightsStatements(self,final_result,section='',total=0,filter_value='') :
        insights = {'values':[],'heading':'','table_view':[],'pagination_data':{},'select_campaign':False}
        try:
            if section in ['campaigns','tactics']:
                insights['values'] = [each.get('Name',each.get('Account Name','')) for each in final_result]
                count=len(insights['values'])
                insights['heading'] = "Top {count} Accounts ".format(count=count) if count >1  else "Top Account "
                if section == 'tactics':insights['heading'] = insights['heading'] + "based on Engagement Effectiveness (Touched to Reached Ratio)"
                if section == 'campaigns':
                    if filter_value : insights['heading'] = insights['heading'] + 'of ' + (filter_value if isinstance(filter_value,str) else ", ".join(filter_value))
                    else: insights['heading'] = insights['heading'] + "based on Total MRC"
                
                insights['table_view'] = final_result
                insights['pagination_data']={'total':total,'limit':self.page_limit,'pagination_section':section}
            elif final_result:
                final_result.reverse()
                insights['values'] = [each[0] for each in (final_result if len(final_result)<2 else final_result[:2])]
                count = len(insights['values'])
                # insights['heading']= "Top {count} ".format(count=count) if count >1 else "Top "
                insights['heading']= "Top "
                if section == 'products' :insights['heading'] = insights['heading'] + ("Products" if count >1 else "Product")
                if section == 'designation' :
                    insights['heading'] = insights['heading'] + "{desig} that responded positively".format(desig='Designations' if count >1 else 'Designation')
        except Exception as e:
            self.logger.error("Error in getInsightsStatements: {0}\n{1}".format(traceback.format_exc(),e))
            
        return insights if insights['heading'] else {}
    
    def getProductInsights(self,products):
        products = sorted(Counter(products).items(), key=operator.itemgetter(1))
        return self.getInsightsStatements(products,'products')
    
    def getDesignationInsights(self,accountIds):
        designation=[]
        accountNames = self.campaign_builder_obj.sfaccounts_collection.distinct('Name',{'Id':{'$exists':True,"$in": accountIds}})
        if accountNames:
            # accountNames = list(self.campaign_builder_obj.campaigns_reached_touched_collection.aggregate([
            accountNames = list(self.campaign_builder_obj.marketing_touch_collection.aggregate([
                {'$match':{
                    "Account Name":{'$exists':True,"$in": accountNames},
                    "Reached/Touched" : {'$exists':True,'$eq':"Reached"}}},
                {'$addFields':{ "full_name": {'$toLower': {'$concat': ['$Account Name',' ',"$First Name", " ","$Last Name" ] }} } },
                {'$project': {"full_name":1,'_id':0}},
            ]))
            accountNames = [each['full_name'] for each in accountNames]
            if accountNames:
                designation = list(self.campaign_builder_obj.contacts_collection.aggregate([
                    {'$match':{'Designation':{'$exists':True,"$ne": None},"SFDC Account Name":{'$exists':True}}},
                    {'$addFields':{ "full_name": {'$toLower': {'$concat': ['$SFDC Account Name',' ',"$FirstName", " ","$LastName" ] }} } },
                    {'$project': {"full_name":1,'_id':0,'Designation':1}},
                    {'$match':{'full_name':{'$exists':True,"$in": accountNames}}}
                ]))
                designation = [each['Designation'] for each in designation]
                designation = sorted(Counter(designation).items(), key=operator.itemgetter(1))
        return self.getInsightsStatements(designation,'designation')
    
    def getOtherInsights(self,filter_value,section,other_section):
        data,final_dict=[],{}
        try:            
            if section == 'tactics' :
                _,data,_ = self.getCampaigns(filter_value,other_section,False)
                filter_value = ''
            if section == 'campaigns' : _,data,_, _ = self.getTactics(filter_value,other_section,False,'')
            final_dict = self.getInsightsStatements(data if len(data)<5 else data[:5],other_section,len(data),filter_value) if data else {}
        except Exception as e:
            self.logger.error("Error in getOtherInsights: {0}\n{1}".format(traceback.format_exc(),e))
        return final_dict,data
        
    def getInsights(self,json_data,redis_key):
        dataToSend = {'insights':[],'analyzer_search_criteria':{}}
        data,redis_data,other_data,final_result = [],[],[],[]
        section = json_data.get("section",'')
        products = []
        if section == 'campaigns': filter_value = json_data['filters'].get('campaign_names',[])
        if section == 'tactics': filter_value = [json_data['filters'].get('tactic','')]
        other_section = 'campaigns' if section == 'tactics' else 'tactics' 
        
        self.logger.info("inside section: " + section)
        try:
            if section == 'campaigns' :
                accountIds, final_result, dataToSend['analyzer_search_criteria'] = self.getCampaigns(filter_value,section,True)
                accName = {each_acc['Id']:each_acc['Name']for each_acc in list(self.campaign_builder_obj.sfaccounts_collection.find({"Id":{'$in':accountIds}},{'_id':0,'Id':1,'Name':1}))}
                for each in final_result:
                    each['Name'] = accName[each['Account Id']]
                    products.extend(each['Products'])                
                
                if final_result:
                    insight = self.getInsightsStatements(final_result if len(final_result)<5 else final_result[:5],section,len(final_result),filter_value)
                    if insight: dataToSend['insights'].append(insight)
                other_insight,other_data = self.getOtherInsights(filter_value,section,other_section)
                if other_insight :dataToSend['insights'].append(other_insight)
                if products :dataToSend['insights'].append(self.getProductInsights(products))
                designation = self.getDesignationInsights(accountIds)
                if designation:dataToSend['insights'].append(designation)
                    
            if section == 'tactics' :
                #campaign_fillter = self.campaign_builder_obj.campaigns_reached_touched_collection.distinct("Campaign Name",{"Tactic Type":{"$exists":True,'$in':filter_value}})
                campaign_fillter = self.campaign_builder_obj.marketing_touch_collection.distinct("Campaign Name",{"Tactic Type":{"$exists":True,'$in':filter_value}})
                if campaign_fillter:
                    accountIds, final_result, dataToSend['analyzer_search_criteria'], products = self.getTactics(campaign_fillter,section,True,filter_value)
                    if final_result:
                        insight = self.getInsightsStatements(final_result if len(final_result)<5 else final_result[:5],section,len(final_result),filter_value)
                        if insight:
                            insight['select_campaign'] = True
                            dataToSend['insights'].append(insight)
                        
                    other_insight,other_data = self.getOtherInsights(campaign_fillter,section,other_section)
                    if other_insight :dataToSend['insights'].append(other_insight)
                    if products :dataToSend['insights'].append(self.getProductInsights(products))
                    designation = self.getDesignationInsights(accountIds)
                    if designation:dataToSend['insights'].append(designation)
            
            redis_data = {other_section:[],section: [final_result[i * self.page_limit:(i + 1) * self.page_limit] for i in range((len(final_result) + self.page_limit - 1) // self.page_limit )]}
            if other_data:redis_data[other_section] = [other_data[i * self.page_limit:(i + 1) * self.page_limit] for i in range((len(other_data) + self.page_limit - 1) // self.page_limit )]
            self.redis_obj.setex(redis_key, self.ttl, json.dumps(redis_data))
            
        except Exception as e:
            self.logger.error("Error in main: {0}\n{1}".format(traceback.format_exc(),e))
        return  dataToSend
    
    def getRedisData(self,offset,pagination_section,redis_key) :
        redis_data = json.loads(self.redis_obj.get(redis_key).decode('utf-8')) if self.redis_obj.exists(redis_key) else []
        redis_data =  redis_data.get(pagination_section,[])
        total = (len(redis_data)*self.page_limit) - (self.page_limit- len(redis_data[-1])) if len(redis_data)>1 else len(redis_data[1])
        return {"insights":[{'pagination_data':{'total':total,'limit':self.page_limit,'pagination_section':pagination_section},'table_view':redis_data[offset] if redis_data and offset < len(redis_data)+1 else []}]}
    
    def main(self, gjob, gdata):
        start_time = time.time()
        self.logger.info("Call received..!!")
        socket_event = "campaign_analyzer"
        json_data = json.loads(gdata.data)
        marketing_view_data = {}
        socket_id = json_data["uId"]
        
        redis_key = 'campaign_analyzer_'+socket_id
        data_to_send = {"marketing_view_data":{}, "sId":socket_id}
        print json.dumps(json_data, indent=4)
        # json_data['offset']=1
        try:
            if 'offset' in json_data:
                offset = json_data.get('offset',0)
                pagination_section = json_data.get('pagination_section','')
                data_to_send['marketing_view_data']["analyzer_view"] = self.getRedisData(offset,pagination_section,redis_key) if pagination_section else []
                socket_event = 'campaign_analyzer_pagination'
            else:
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
                    marketing_view_data["analyzer_view"] = self.getInsights(json_data,redis_key)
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
                
                data_to_send["marketing_view_data"] = self.campaign_builder_obj.change_filter_keynames(marketing_view_data)           
                marketing_view_data["asmi_campaign_id"] = asmi_campaign_id
            
        except Exception as e:
            self.logger.error("Error in main: {0}\n{1}".format(traceback.format_exc(),e))
        
        if data_to_send['marketing_view_data'].get("analyzer_view",{}).get('insights',[]):
            for each in data_to_send['marketing_view_data'].get("analyzer_view",{}).get('insights',[]):
                if each['table_view'] :each['table_view'] = self.formatFinalData(each['table_view'])
        print json.dumps(data_to_send['marketing_view_data'].get("analyzer_view",{}).get('analyzer_search_criteria',[]),indent=4)
        # print json.dumps(data_to_send['marketing_view_data'].get("analyzer_view",{}).get('insights',[]))        
        socketIO.emit(socket_event, data_to_send)
        self.logger.info("Data send to ui "+ socket_event)
        self.logger.info("Total Time: " + str(time.time() - start_time) + " seconds")
        print "----"*30
        return json.dumps({})

if __name__ == '__main__':
    obj = CampaignAnalyzer()
    obj.logger.info("Waiting for call...")
    obj.gm_worker.work()
