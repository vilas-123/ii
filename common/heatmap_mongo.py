from pymongo import MongoClient
import traceback
import json, time, re
import urllib
import time
from helper.cleaner import Cleaner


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
        self.cleaner = Cleaner()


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

    def find_excel_name(self, search_term, stripped_name, company_name):
        query, result, name_found = {}, [], ""
        try:
            search_term = self.cleaner.synonymsMatch(search_term, True)
            stripped_name = self.cleaner.synonymsMatch(stripped_name, True)
            search_list = [search_term, stripped_name]
            for each_term in search_list:
                query = {"customer_names" : {"$regex":".*"+each_term+".*","$options":"i"}}
                if search_term:
                    cursor = self.excel_collections.find(query,self.projection)
                    result = set([document['customer_names'].lower() for document in cursor]) #[document['Name'] for document in cursor]
                if result:
                    modified_result = [self.cleaner.synonymsMatch(each, True) for each in result]
                    break
    
            if result and len(result) > 1:
                if set([company_name.lower(), search_term.lower(), stripped_name.lower()]) & set(modified_result):
                    list_found = list(set([company_name.lower(), search_term.lower(), stripped_name.lower()]) & set(modified_result))[0]
                    name_found = list(result)[modified_result.index(list_found)]
    
            elif result:
                name_found = list(result)[0]
        except Exception:
            print traceback.format_exc()
        return name_found.title()


    def find_sfdc_name(self, search_term, stripped_name, company_name):
        query, result, name_found = {}, [], ""
        try:
            search_term = self.cleaner.synonymsMatch(search_term, True)
            stripped_name = self.cleaner.synonymsMatch(stripped_name, True)
            search_list = [search_term, stripped_name]
            print "search list", search_list
            for each_term in search_list:
                query = {"Name" : {"$regex":".*"+each_term+".*","$options":"i"}}
                print "inside find sfdc names", query
                if search_term:
                    cursor = self.sfdc_database.SFAccounts.find(query,self.projection)
                    result = set([document['Name'].lower() for document in cursor]) #[document['Name'] for document in cursor]
                if result:
                    modified_result = [self.cleaner.synonymsMatch(each, True) for each in result]
                    break
    
            if result and len(result) > 1:
                # if set([company_name.lower()]) & set(modified_result):
                    # list_found = list(set([company_name.lower()]) & set(modified_result))[0]
                if set([company_name.lower(), search_term.lower(), stripped_name.lower()]) & set(modified_result):
                    list_found = list(set([company_name.lower(), search_term.lower(), stripped_name.lower()]) & set(modified_result))[0]
                    name_found = list(result)[modified_result.index(list_found)]
    
                # else:
                #     list_found = [len(set(company_name.split()) & set(each.split()))*1./\
                #     len(company_name.split())*1. for each in modified_result]
                #     name_found = list(result)[list_found.index(max(list_found))]
            elif result:
                name_found = list(result)[0]
        except Exception:
            print traceback.format_exc()
        return name_found.title()

    def companySfdcAccountDataByKey(self,search_list):
        try :
            query = {};result= []
            if search_list:
                for each in search_list:
                    query = {"Name" : {"$regex":"^"+each+"$","$options":"i"}}
                    print "inside mongo", query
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
        resp = {"sfdc_analysis":{}, "sfdc_snapshot":[], "ratio": 0}
        try :
            query = {};result= []
            query = [{"$match":{"AccountId":str(AccountId)}}, {"$group":{"_id":{"product":"$Product_Type", "stage":"$StageName",
             "opportunity":"$Opportunity_Type_Category__c", "year":{"$substr": ["$LastModifiedDate",0,4]}}, "Total_MRC":{"$sum":"$Total_MRC__c"}, "count":{"$sum":1}}}]
            if AccountId:
                cursor = self.sfdc_database.Deals.aggregate(query)
                result = [document for document in cursor]
            sfdc_analysis, sfdc_snapshot, win_to_lost_ratio = self.createSfdcJson(result, AccountId)
            resp = {"sfdc_analysis":sfdc_analysis, "sfdc_snapshot":sfdc_snapshot, "ratio": win_to_lost_ratio}
        except Exception as e:
            print "ERROR in SFDC Mongo : \n", traceback.format_exc()
        return resp

    def createSfdcJson(self, mongo_data_list, AccountId):
        try:
            start = time.time()
            sfdc_analysis = {"id":AccountId}
            new_sfdc_analysis = {"id":AccountId}
            opportunity_dict, won_dict, lost_dict = {}, {}, {}
            sfdc_snapshot, opportunity_list, lost_list, won_list = [], [], [], []
            opp_prod_count, lost_prod_count, won_prod_count = [], [], []
            opportunity_pipeline = ["Qualified Opportunity", "Identified Opportunity", "Short listed", "Verbal Agreement", "Proposal Sent"]
            closed_lost = ["Closed Dropped", "Closed Lost"]
            # closed_won = ["Closed Won Order Accepted"]
            closed_won = ["Closed Won Order Accepted",  "Closed Won Order Processing", "Closed Won COF Received", "Closed Won Cof Received"]
            total_win, total_lost, win_to_lost_ratio = 0.0, 0.0, 0.0

            for each_dict in mongo_data_list:

                filter1 = re.sub(r'[^\x00-\x7F]','', each_dict.get('_id',{}).get('stage',''))
                filter1 = re.sub(' +',' ',filter1)
                filter2 = re.sub(r'[^\x00-\x7F]','', each_dict.get('_id',{}).get('opportunity',''))
                filter3 = each_dict.get('_id',{}).get('year','0000')
                count = each_dict.get('count', 0)
                product = each_dict.get('_id',{}).get('product', '')
                mrc = each_dict.get('Total_MRC', 0)
                mrc = round(float(mrc)/1000000, 5)

                if not product:
                    continue
                if filter1 in opportunity_pipeline:
                    opportunity_list.append({"filter2":filter2, "filter3":filter3,
                     "product":product, "mrc":mrc, "prod_count":count})
                    opp_prod_count.append(product)
                if filter1 in closed_lost:
                    lost_list.append({"filter2":filter2, "filter3":filter3,
                    "product":product, "mrc":mrc, "prod_count":count})
                    lost_prod_count.append(product)
                if filter1 in closed_won:
                    won_list.append({"filter2":filter2, "filter3":filter3,
                    "product":product, "mrc":mrc, "prod_count":count})
                    won_prod_count.append(product)

            for each_dict in opportunity_list:
                if each_dict["filter2"] in opportunity_dict:
                    if each_dict["filter3"] in opportunity_dict[each_dict["filter2"]]:
                        if 'products' in opportunity_dict[each_dict["filter2"]][each_dict["filter3"]]:
                            product_list = [e_dict['name'] for e_dict in opportunity_dict[each_dict["filter2"]][each_dict["filter3"]]['products']]
                            if each_dict['product'] in product_list:
                                opportunity_dict[each_dict["filter2"]][each_dict["filter3"]]['products'][product_list.index(each_dict['product'])]["product_mrc"] = opportunity_dict[each_dict["filter2"]][each_dict["filter3"]]['products'][product_list.index(each_dict['product'])]["product_mrc"] + each_dict["mrc"]
                                opportunity_dict[each_dict["filter2"]][each_dict["filter3"]]['products'][product_list.index(each_dict['product'])]["prod_count"] = opportunity_dict[each_dict["filter2"]][each_dict["filter3"]]['products'][product_list.index(each_dict['product'])]["prod_count"] + each_dict["prod_count"]
                            else:
                                opportunity_dict[each_dict["filter2"]][each_dict["filter3"]]['products'].append({"name":each_dict['product'],"prod_count":each_dict["prod_count"], "product_mrc":each_dict["mrc"]})
                        else:
                            opportunity_dict[each_dict["filter2"]][each_dict["filter3"]]['products'] = []
                            opportunity_dict[each_dict["filter2"]][each_dict["filter3"]]['products'].append({"name":each_dict['product'],"prod_count":each_dict["prod_count"], "product_mrc":each_dict["mrc"]})
                    else:
                        opportunity_dict[each_dict["filter2"]][each_dict["filter3"]] = {}
                        opportunity_dict[each_dict["filter2"]][each_dict["filter3"]]['products'] = []
                        opportunity_dict[each_dict["filter2"]][each_dict["filter3"]]['products'].append({"name":each_dict['product'],"prod_count":each_dict["prod_count"], "product_mrc":each_dict["mrc"]})

                else:
                    opportunity_dict[each_dict["filter2"]] = {}
                    opportunity_dict[each_dict["filter2"]][each_dict["filter3"]] = {}
                    opportunity_dict[each_dict["filter2"]][each_dict["filter3"]]['products'] = []
                    opportunity_dict[each_dict["filter2"]][each_dict["filter3"]]['products'].append({"name":each_dict['product'],"prod_count":each_dict["prod_count"], "product_mrc":each_dict["mrc"]})

            for each_dict in lost_list:
                if each_dict["filter2"] in lost_dict:
                    if each_dict["filter3"] in lost_dict[each_dict["filter2"]]:

                        if 'products' in lost_dict[each_dict["filter2"]][each_dict["filter3"]]:
                            product_list = [e_dict['name'] for e_dict in lost_dict[each_dict["filter2"]][each_dict["filter3"]]['products']]
                            if each_dict['product'] in product_list:
                                lost_dict[each_dict["filter2"]][each_dict["filter3"]]['products'][product_list.index(each_dict['product'])]["product_mrc"] = lost_dict[each_dict["filter2"]][each_dict["filter3"]]['products'][product_list.index(each_dict['product'])]["product_mrc"] + each_dict["mrc"]
                                lost_dict[each_dict["filter2"]][each_dict["filter3"]]['products'][product_list.index(each_dict['product'])]["prod_count"] = lost_dict[each_dict["filter2"]][each_dict["filter3"]]['products'][product_list.index(each_dict['product'])]["prod_count"] + each_dict["prod_count"]
                            else:
                                lost_dict[each_dict["filter2"]][each_dict["filter3"]]['products'].append({"name":each_dict['product'],"prod_count":each_dict["prod_count"], "product_mrc":each_dict["mrc"]})
                        else:
                            lost_dict[each_dict["filter2"]][each_dict["filter3"]]['products'] = []
                            lost_dict[each_dict["filter2"]][each_dict["filter3"]]['products'].append({"name":each_dict['product'],"prod_count":each_dict["prod_count"], "product_mrc":each_dict["mrc"]})

                    else:
                        lost_dict[each_dict["filter2"]][each_dict["filter3"]] ={}
                        lost_dict[each_dict["filter2"]][each_dict["filter3"]]['products'] = []
                        lost_dict[each_dict["filter2"]][each_dict["filter3"]]['products'].append({"name":each_dict['product'],"prod_count":each_dict["prod_count"], "product_mrc":each_dict["mrc"]})

                else:
                    lost_dict[each_dict["filter2"]] = {}
                    lost_dict[each_dict["filter2"]][each_dict["filter3"]] ={}
                    lost_dict[each_dict["filter2"]][each_dict["filter3"]]['products'] = []
                    lost_dict[each_dict["filter2"]][each_dict["filter3"]]['products'].append({"name":each_dict['product'],"prod_count":each_dict["prod_count"], "product_mrc":each_dict["mrc"]})

            for each_dict in won_list:
                if each_dict["filter2"] in won_dict:
                    if each_dict["filter3"] in won_dict[each_dict["filter2"]]:

                        if 'products' in won_dict[each_dict["filter2"]][each_dict["filter3"]]:
                            product_list = [e_dict['name'] for e_dict in won_dict[each_dict["filter2"]][each_dict["filter3"]]['products']]
                            # print product_list
                            if each_dict['product'] in product_list:
                                won_dict[each_dict["filter2"]][each_dict["filter3"]]['products'][product_list.index(each_dict['product'])]["product_mrc"] = won_dict[each_dict["filter2"]][each_dict["filter3"]]['products'][product_list.index(each_dict['product'])]["product_mrc"] + each_dict["mrc"]
                                won_dict[each_dict["filter2"]][each_dict["filter3"]]['products'][product_list.index(each_dict['product'])]["prod_count"] = won_dict[each_dict["filter2"]][each_dict["filter3"]]['products'][product_list.index(each_dict['product'])]["prod_count"] + each_dict["prod_count"]
                            else:
                                won_dict[each_dict["filter2"]][each_dict["filter3"]]['products'].append({"name":each_dict['product'],"prod_count":each_dict["prod_count"], "product_mrc":each_dict["mrc"]})

                        else:
                            won_dict[each_dict["filter2"]][each_dict["filter3"]]['products'] = []
                            won_dict[each_dict["filter2"]][each_dict["filter3"]]['products'].append({"name":each_dict['product'],"prod_count":each_dict["prod_count"], "product_mrc":each_dict["mrc"]})

                    else:
                        won_dict[each_dict["filter2"]][each_dict["filter3"]] = {}
                        won_dict[each_dict["filter2"]][each_dict["filter3"]]['products'] = []
                        won_dict[each_dict["filter2"]][each_dict["filter3"]]['products'].append({"name":each_dict['product'],"prod_count":each_dict["prod_count"], "product_mrc":each_dict["mrc"]})
                else:
                    won_dict[each_dict["filter2"]] = {}
                    won_dict[each_dict["filter2"]][each_dict["filter3"]] = {}
                    won_dict[each_dict["filter2"]][each_dict["filter3"]]['products'] = []
                    won_dict[each_dict["filter2"]][each_dict["filter3"]]['products'].append({"name":each_dict['product'],"prod_count":each_dict["prod_count"], "product_mrc":each_dict["mrc"]})
            # print won_dict
            if opportunity_dict:
                sfdc_analysis["Total Opportunities"] = opportunity_dict
                new_sfdc_analysis["Total Opportunities"] = {}

                for sub_cat in sfdc_analysis["Total Opportunities"]:
                    new_sfdc_analysis["Total Opportunities"][sub_cat] = []
                    tmp = []
                    snap_total_count, snap_product_number, snap_total_mrc = 0, 0, 0
                    snap_product_number = len(set(opp_prod_count))
                    year_list = sorted(sfdc_analysis["Total Opportunities"][sub_cat].keys(),reverse=True)
                    for year in year_list:
                        total_count, product_number, total_mrc = 0, 0, 0
                        sfdc_analysis["Total Opportunities"][sub_cat][year]["year"] = year
                        if sfdc_analysis["Total Opportunities"][sub_cat][year]:
                            new_sfdc_analysis["Total Opportunities"][sub_cat].append(sfdc_analysis["Total Opportunities"][sub_cat][year])
                        for each_list in sfdc_analysis["Total Opportunities"][sub_cat][year]['products']:
                            total_count = total_count + each_list['prod_count']
                            product_number = product_number + 1 #if each_list['product_mrc'] else product_number+ 0
                            total_mrc = total_mrc +  each_list['product_mrc']
                            total_mrc = round(float(total_mrc), 5)
                        sfdc_analysis["Total Opportunities"][sub_cat][year]['sfdc_snapshot'] = [total_count,product_number,total_mrc]
                        snap_total_count = snap_total_count + total_count
                        snap_total_mrc = snap_total_mrc + total_mrc
                        snap_total_mrc = round(float(snap_total_mrc), 5)
                    sfdc_snapshot.append(["Total Opportunities", snap_total_count, snap_product_number, snap_total_mrc])

            if lost_dict:
                sfdc_analysis["Closed Lost"] = lost_dict
                new_sfdc_analysis["Closed Lost"] = {}
                for sub_cat in sfdc_analysis["Closed Lost"]:
                    new_sfdc_analysis["Closed Lost"][sub_cat] = []
                    tmp = []
                    snap_total_count, snap_product_number, snap_total_mrc = 0, 0, 0
                    snap_product_number = len(set(lost_prod_count))
                    year_list = sorted(sfdc_analysis["Closed Lost"][sub_cat].keys(),reverse=True)
                    for year in year_list:
                        total_count, product_number, total_mrc = 0, 0, 0
                        sfdc_analysis["Closed Lost"][sub_cat][year]["year"] = year
                        if sfdc_analysis["Closed Lost"][sub_cat][year]:
                            new_sfdc_analysis["Closed Lost"][sub_cat].append(sfdc_analysis["Closed Lost"][sub_cat][year])
                        for each_list in sfdc_analysis["Closed Lost"][sub_cat][year]['products']:
                            total_count = total_count + each_list['prod_count']
                            product_number = product_number + 1 #if each_list['product_mrc'] else product_number+ 0
                            total_mrc = total_mrc +  each_list['product_mrc']
                            total_mrc = round(float(total_mrc), 5)
                        sfdc_analysis["Closed Lost"][sub_cat][year]['sfdc_snapshot'] = [total_count,product_number,total_mrc]
                        snap_total_count = snap_total_count + total_count
                        snap_total_mrc = snap_total_mrc + total_mrc
                        snap_total_mrc = round(float(snap_total_mrc), 5)
                    total_lost = snap_total_count

                    sfdc_snapshot.append(["Closed Lost", snap_total_count, snap_product_number, snap_total_mrc])

            if won_dict:
                sfdc_analysis["Closed Won"] =  won_dict
                new_sfdc_analysis["Closed Won"] = {}
                for sub_cat in sfdc_analysis["Closed Won"]:
                    new_sfdc_analysis["Closed Won"][sub_cat] = []
                    tmp = []
                    snap_total_count, snap_product_number, snap_total_mrc = 0, 0, 0
                    snap_product_number = len(set(won_prod_count))
                    year_list = sorted(sfdc_analysis["Closed Won"][sub_cat].keys(),reverse=True)
                    for year in year_list:
                        total_count, product_number, total_mrc = 0, 0, 0
                        sfdc_analysis["Closed Won"][sub_cat][year]["year"] = year
                        if sfdc_analysis["Closed Won"][sub_cat][year]:
                            new_sfdc_analysis["Closed Won"][sub_cat].append(sfdc_analysis["Closed Won"][sub_cat][year])
                        for each_list in sfdc_analysis["Closed Won"][sub_cat][year]['products']:
                            total_count = total_count + each_list['prod_count']
                            product_number = product_number + 1 #if each_list['product_mrc'] else product_number+ 0
                            total_mrc = total_mrc +  each_list['product_mrc']
                            total_mrc = round(float(total_mrc), 5)
                        sfdc_analysis["Closed Won"][sub_cat][year]['sfdc_snapshot'] = [total_count, product_number,total_mrc]
                        snap_total_count = snap_total_count + total_count
                        snap_total_mrc = snap_total_mrc + total_mrc
                        snap_total_mrc = round(float(snap_total_mrc), 5)
                    total_win = snap_total_count

                    sfdc_snapshot.append(["Closed Won", snap_total_count, snap_product_number, snap_total_mrc])
            if total_lost:
                win_to_lost_ratio = float(total_win)/float(total_lost)
                win_to_lost_ratio = round(float(win_to_lost_ratio), 5)

        except Exception as e:
            print "ERROR in SFDC JSON: \n", traceback.format_exc()
        print time.time() - start
        return new_sfdc_analysis, sfdc_snapshot, win_to_lost_ratio

if __name__ == '__main__':
    obj = HeatmapMongo()
    print obj.companySfdcDealsDataByKey("0012000000BSom3AAD")
