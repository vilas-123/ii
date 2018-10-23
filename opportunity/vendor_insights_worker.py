import json
import gearman
import traceback
import operator
import random
import itertools
from pymongo import MongoClient
from pprint import pprint

class VendorInsights(object):
    def __init__(self):
        print "\nInside VENDOR Insights Data"
        self.mongo_obj = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        self.source_db = self.mongo_obj["tata_sfdc_data"]
        self.coll_name = self.source_db["PivotalInstallBase"]
        with open("./web/config.json") as filename:self.config = json.load(filename)
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task("vendor_insights", self.main)
            
    def makeVendorDict(self,vendor_list,keys_to_pick,record):
        vendor_dict = {}
        for key in keys_to_pick:
            value = record.get(key,"")
            vendor_dict[key] = value 
        vendor_list.append(vendor_dict)
        return vendor_list    
    
    
    # def makeFinalData(self,data_to_send,product_category_level,product_filter,product_category_level_1=''):
    #     product_list  = []
    #     vendor_data_dict = {}
    #     try:
    #         for key,value in data_to_send.items():
    #             vendor_data_list = []
    #             for each in value:                            
    #                 temp_dict = {}
    #                 temp_dict['product_id'] =  each.get("product_id","")
    #                 temp_dict['category_name'] = each.get(product_category_level,"")
    #                 if not temp_dict['category_name'] and product_category_level_1:
    #                     temp_dict['category_name'] = each.get(product_category_level_1,"")
    #                 temp_dict['product_name'] = each.get("product_name","")
    #                 temp_dict['product_category_id'] = each.get("product_category_id","")
    #             
    #                 if product_filter:
    #                     if temp_dict['category_name'] == product_filter:
    #                         vendor_data_list.append(temp_dict)
    #                         product_list.append(temp_dict['category_name'])
    #                         vendor_data_dict[key] = vendor_data_list
    #                 else:
    #                     vendor_data_list.append(temp_dict)
    #                     product_list.append(temp_dict['category_name'])
    #                     vendor_data_dict[key] = vendor_data_list
    # 
    #         product_list = list(set(product_list))
    #     except Exception as e:
    #         traceback.format_exc,e
    #     return product_list,vendor_data_dict
    
    def main(self,job,gearman_job):
        print "Recieved"
        json_data = json.loads(gearman_job.data)
        try:
            if json_data["company_data"]:
                if "company_name" in json_data["company_data"][0]: company_name = json_data["company_data"][0]["company_name"]
                if "id" in json_data["company_data"][0]: company_id = str(json_data["company_data"][0]["id"])
                company_dict = json_data["company_data"]
                SFAccounts_Name =json_data["company_data"][0].get("SFAccounts_Name","")
                company_name_search = str(company_dict[0].get('search_term',''))
            records = self.coll_name.find({"sfdc_names":SFAccounts_Name}).collation({"locale": "en", "strength": 2})
            keys_to_pick = ["vendor_name","product_category_level2_name","product_category_level1_name",
                            "product_category_level3_name","product_category_level4_name","product_category_level5_name",
                            "product_category_id","product_name","vendor_id","product_lob","product_id"]
            vendor_list = []
            map(lambda d: self.makeVendorDict(vendor_list,keys_to_pick,d),records)
            product_filter = ''
            lob_filter = ''
            if lob_filter=='NWS': lob_filter ='Network Services' 
            vendor_dict = {}
            
            for d in vendor_list:
                vendor_dict.setdefault(d['product_lob'],[]).append(d)
                lob_list = vendor_dict.keys()
            final_vendor_list = []
            final_vendor_dict = {}
            
            for key,value in vendor_dict.items():
                vendor_data_dict={}
                for each in value:
                    vendor_data_dict.setdefault(each['vendor_name'],[]).append(each)
                pre_vendor_dict={}
                vendor_pre_list = []
                for key1,value1 in  vendor_data_dict.items():
                    vendor_data = {}
                    products_list = []
                    for dicts in value1:
                        product_category_level = 'product_category_level4_name'
                        product_category_level_1 = 'product_category_level3_name'
                        vendor_name = key1
                        product_list = []
                        temp_dict ={}
                        temp_dict['product_id'] =  dicts.get("product_id","")
                        temp_dict['category_name'] = dicts.get(product_category_level,"")
                        if not temp_dict['category_name'] and product_category_level_1:
                            temp_dict['category_name'] = dicts.get(product_category_level_1,"")
                        temp_dict['product_name'] = dicts.get("product_name","")
                        temp_dict['product_category_id'] = dicts.get("product_category_id","")
                        products_list.append(temp_dict)
                    vendor_data["vendor_name"] = key1
                    vendor_data["products_list"] =  products_list
                    vendor_pre_list.append(vendor_data)
                
                pre_vendor_dict["accounts_info"] = vendor_pre_list
                pre_vendor_dict["product_categories"] = list(set(map(lambda y:y.get("category_name",""),sum(map(lambda x:x.get("products_list",[]),vendor_pre_list),[]))))
                
                final_vendor_dict[key] = pre_vendor_dict
            
            
            
            # if lob_filter in ['UCC','MSS','Network Services']:
            #     product_category_level = 'product_category_level4_name'
            #     product_category_level_1 = 'product_category_level3_name'
            #     data_to_send = vendor_dict[lob_filter]
            #     product_list,vendor_data_dict = self.makeFinalData(data_to_send,product_category_level,product_filter,product_category_level_1)
            # 
            # elif lob_filter == "Cloud and DC":
            #     product_category_level = 'product_category_level3_name'
            #     product_category_level_1 = 'product_category_level2_name'
            #     data_to_send = vendor_dict[lob_filter]
            #     product_list,vendor_data_dict = self.makeFinalData(data_to_send,product_category_level,product_filter)
            # response = {'lob_list':lob_list,'product_category_list':product_list,'data':vendor_data_dict}
            # 
            data_for_opportunity = {
            "timestamp": json_data["timestamp"],
            "uId":json_data['socket_id'],
            "opportunity_data":{"vendor_data":final_vendor_dict}
            }
            self.gm_client.submit_job("opportunity_page_accumulator", json.dumps(data_for_opportunity), background=True)
            print "\tCall to opportunity_page_accumulator"
            
        except Exception as e:
            print " Error in VendorInsights", traceback.format_exc(),e
        return ""

        
        
if __name__ == '__main__':
    obj = VendorInsights()
    obj.gm_worker.work()
    #obj.main("Oracle")