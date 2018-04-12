from pymongo import MongoClient
import traceback
import json, time, re
import urllib

class HeatmapMongo(object):
    def __init__(self):
        with open("./web/config.json") as filename :
            self.config = json.load(filename)
        self.client = MongoClient()
        if self.config["mongo_security_flag"] :
            # uri = "mongodb://asmi:" + urllib.quote("6@62MmkgS") + "@115.110.89.124:27003/?authSource=admin"
            uri = "mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db"
            self.client = MongoClient(uri)
        self.excel_collections = self.client.tata_company_data.tata_heatmap_excel_collection
        self.sfdc_database = self.client.tata_sfdc_data
        # self.sfdc_database = self.client.predictive
        self.projection = {"_id" : 0}       # exclude "_id" from result

    def companyExcelDataByKey(self,**kwargs):
        try:
            query = {};result= []
            if kwargs is not None:
                if kwargs.get('customer_names') : query = {"customer_names" : re.compile(kwargs.get('customer_names'), re.IGNORECASE)}
                if kwargs.get('sfdc_name') : query = {"sfdc_name" : re.compile(kwargs.get('sfdc_name'), re.IGNORECASE)}     #case-insensitive
            if query:
                cursor = self.excel_collections.find(query,self.projection)
                result = [document for document in cursor]
        except Exception as e:
            print "ERROR in Excel Mongo : \n", traceback.format_exc()
        print len(result)
        return result

    def companySfdcAccountDataByKey(self,search_list):
        try :
            query = {};result= []
            if search_list:
                for each in search_list:
                    query = {"Name" : {"$regex":"^"+each+"$","$options":"i"}}
                    # query = {"Name" : each)}
                    if each and not each == "-":
                        cursor = self.sfdc_database.SFAccounts.find(query,self.projection)
                        result = [document for document in cursor]
                    if result:
                        break
        except Exception as e:
            print "ERROR in SFDC Mongo : \n", traceback.format_exc()
        # print result
        return result

    def companySfdcDealsDataByKey(self, AccountId):
        try :
            query = {};result= []

            query = [{"$match":{"AccountId":str(AccountId)}}, {"$group":{"_id":{"product":"$Product_Type", "stage":"$StageName", "opportunity":"$Opportunity_Type_Category__c"}, "Total_MRC":{"$sum":"$Total_MRC__c"}, "count":{"$sum":1}}}]
            if AccountId:
                cursor = self.sfdc_database.Deals.aggregate(query)
                result = [document for document in cursor]
            sfdc_analysis, sfdc_snapshot = self.createSfdcJson(result, AccountId)
        except Exception as e:
            print "ERROR in SFDC Mongo : \n", traceback.format_exc()
        return {"sfdc_analysis":sfdc_analysis, "sfdc_snapshot":sfdc_snapshot}

    def createSfdcJson(self, mongo_data_list, AccountId):
        try:
            sfdc_analysis = {"id":AccountId}
            opportunity_dict, won_dict, lost_dict = {}, {}, {}
            sfdc_snapshot, opportunity_list, lost_list, won_list = [], [], [], []
            opportunity_pipeline = ["Qualified Opportunity", "Identified Opportunity", "Short listed", "Verbal Agreement", "Proposal Sent"]
            closed_lost = ["Closed Dropped", "Closed Lost"]
            closed_won = ["Closed Won Order Accepted"]
            for each_dict in mongo_data_list:

                filter1 = re.sub(r'[^\x00-\x7F]','', each_dict.get('_id',{}).get('stage',''))
                filter1 = re.sub(' +',' ',filter1)
                filter2 = re.sub(r'[^\x00-\x7F]','', each_dict.get('_id',{}).get('opportunity',''))
                count = each_dict.get('count', 0)
                product = each_dict.get('_id',{}).get('product', '')
                mrc = each_dict.get('Total_MRC', 0)
                mrc = round(float(mrc)/1000000, 5)

                if not product:
                    continue

                if filter1 in opportunity_pipeline:
                    opportunity_list.append({"filter2":filter2, "product":product, "mrc":mrc, "prod_count":count})
                if filter1 in closed_lost:
                    lost_list.append({"filter2":filter2, "product":product, "mrc":mrc, "prod_count":count})
                if filter1 in closed_won:
                    won_list.append({"filter2":filter2, "product":product, "mrc":mrc, "prod_count":count})

            for each_dict in opportunity_list:
                if each_dict["filter2"] in opportunity_dict:
                    if 'products' in opportunity_dict[each_dict["filter2"]]:
                        product_list = [e_dict['name'] for e_dict in opportunity_dict[each_dict["filter2"]]['products']]
                        if each_dict['product'] in product_list:
                            opportunity_dict[each_dict["filter2"]]['products'][product_list.index(each_dict['product'])]["product_mrc"] = opportunity_dict[each_dict["filter2"]]['products'][product_list.index(each_dict['product'])]["product_mrc"] + each_dict["mrc"]
                            opportunity_dict[each_dict["filter2"]]['products'][product_list.index(each_dict['product'])]["prod_count"] = opportunity_dict[each_dict["filter2"]]['products'][product_list.index(each_dict['product'])]["prod_count"] + each_dict["prod_count"]
                        else:
                            opportunity_dict[each_dict["filter2"]]['products'].append({"name":each_dict['product'],"prod_count":each_dict["prod_count"], "product_mrc":each_dict["mrc"]})
                    else:
                        opportunity_dict[each_dict["filter2"]]['products'] = []
                        opportunity_dict[each_dict["filter2"]]['products'].append({"name":each_dict['product'],"prod_count":each_dict["prod_count"], "product_mrc":each_dict["mrc"]})
                else:
                    opportunity_dict[each_dict["filter2"]] = {}
                    opportunity_dict[each_dict["filter2"]]['products'] = []
                    opportunity_dict[each_dict["filter2"]]['products'].append({"name":each_dict['product'],"prod_count":each_dict["prod_count"], "product_mrc":each_dict["mrc"]})
            for each_dict in lost_list:
                if each_dict["filter2"] in lost_dict:
                    if 'products' in lost_dict[each_dict["filter2"]]:
                        product_list = [e_dict['name'] for e_dict in lost_dict[each_dict["filter2"]]['products']]
                        if each_dict['product'] in product_list:
                            lost_dict[each_dict["filter2"]]['products'][product_list.index(each_dict['product'])]["product_mrc"] = lost_dict[each_dict["filter2"]]['products'][product_list.index(each_dict['product'])]["product_mrc"] + each_dict["mrc"]
                            lost_dict[each_dict["filter2"]]['products'][product_list.index(each_dict['product'])]["prod_count"] = lost_dict[each_dict["filter2"]]['products'][product_list.index(each_dict['product'])]["prod_count"] + each_dict["prod_count"]
                        else:
                            lost_dict[each_dict["filter2"]]['products'].append({"name":each_dict['product'],"prod_count":each_dict["prod_count"], "product_mrc":each_dict["mrc"]})
                    else:
                        lost_dict[each_dict["filter2"]]['products'] = []
                        lost_dict[each_dict["filter2"]]['products'].append({"name":each_dict['product'],"prod_count":each_dict["prod_count"], "product_mrc":each_dict["mrc"]})
                else:
                    lost_dict[each_dict["filter2"]] = {}
                    lost_dict[each_dict["filter2"]]['products'] = []
                    lost_dict[each_dict["filter2"]]['products'].append({"name":each_dict['product'],"prod_count":each_dict["prod_count"], "product_mrc":each_dict["mrc"]})

            for each_dict in won_list:
                if each_dict["filter2"] in won_dict:
                    if 'products' in won_dict[each_dict["filter2"]]:
                        product_list = [e_dict['name'] for e_dict in won_dict[each_dict["filter2"]]['products']]
                        # print product_list
                        if each_dict['product'] in product_list:
                            won_dict[each_dict["filter2"]]['products'][product_list.index(each_dict['product'])]["product_mrc"] = won_dict[each_dict["filter2"]]['products'][product_list.index(each_dict['product'])]["product_mrc"] + each_dict["mrc"]
                            won_dict[each_dict["filter2"]]['products'][product_list.index(each_dict['product'])]["prod_count"] = won_dict[each_dict["filter2"]]['products'][product_list.index(each_dict['product'])]["prod_count"] + each_dict["prod_count"]
                        else:
                            won_dict[each_dict["filter2"]]['products'].append({"name":each_dict['product'],"prod_count":each_dict["prod_count"], "product_mrc":each_dict["mrc"]})

                    else:
                        won_dict[each_dict["filter2"]]['products'] = []
                        won_dict[each_dict["filter2"]]['products'].append({"name":each_dict['product'],"prod_count":each_dict["prod_count"], "product_mrc":each_dict["mrc"]})
                else:
                    won_dict[each_dict["filter2"]] = {}
                    won_dict[each_dict["filter2"]]['products'] = []
                    won_dict[each_dict["filter2"]]['products'].append({"name":each_dict['product'],"prod_count":each_dict["prod_count"], "product_mrc":each_dict["mrc"]})
            # print won_dict
            sfdc_analysis["Opportunities In Pipeline"] = opportunity_dict
            sfdc_analysis["Closed Lost"] = lost_dict
            sfdc_analysis["Closed Won"] =  won_dict
            # print sfdc_analysis

            for each_key in sfdc_analysis.keys():
                if isinstance(sfdc_analysis[each_key], dict):
                    for sub_cat in sfdc_analysis[each_key]:
                        total_count, product_number, total_mrc = 0, 0, 0
                        for each_list in sfdc_analysis[each_key][sub_cat]['products']:
                            total_count = total_count + each_list['prod_count']
                            product_number = product_number + 1 if each_list['product_mrc'] else product_number+ 0
                            total_mrc = total_mrc +  each_list['product_mrc']
                            total_mrc = round(float(total_mrc), 5)
                        sfdc_analysis[each_key][sub_cat]['sfdc_snapshot'] = [total_count,product_number,total_mrc]

            for  each_key in sfdc_analysis.keys():
                if isinstance(sfdc_analysis[each_key], dict):
                    tmp = []
                    total_count, product_number, total_mrc = 0, 0, 0
                    for sub_cat in sfdc_analysis[each_key]:
                        if sfdc_analysis[each_key][sub_cat].get('sfdc_snapshot',[]):
                            tmp_list = sfdc_analysis[each_key][sub_cat].get('sfdc_snapshot',[])
                            total_count = total_count + tmp_list[0]
                            product_number = product_number + tmp_list[1]
                            total_mrc = total_mrc + tmp_list[2]
                            total_mrc = round(float(total_mrc), 5)

                    sfdc_snapshot.append([each_key, total_count, product_number, total_mrc])
            # print sfdc_snapshot
        except Exception as e:
            print "ERROR in SFDC JSON: \n", traceback.format_exc()
        return sfdc_analysis, sfdc_snapshot

if __name__ == '__main__':
    # print json.dumps(HeatmapMongo().companyDataByKey(sfdc_name = 'Tata Consultancy Services'),indent = 4)
    HeatmapMongo().companySfdcAccountDataByKey(["-", "oracle", "oracle corporation","oracle corp"])
