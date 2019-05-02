import re
import json
import gearman
import traceback
from datetime import datetime
from pymongo import MongoClient
from unidecode import unidecode
from helper.company_logo_crawler import LogoCrawler
from tatabot.extractor.add_new_sfdc_companies import AddResolution

class VendorInsights(object):
    def __init__(self):
        self.logo_crawler = LogoCrawler()
        self.resolution_obj = AddResolution()
        self.mongo_obj = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        self.source_db = self.mongo_obj["tata_sfdc_data"]
        self.coll_name = self.source_db["PivotalInstallBase"]
        self.contracts_collection = self.source_db["ContractsData"]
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

    def get_vendor_data(self,json_data):
        final_vendor_dict = {}
        lob_mapping_dict = {"NWS":"Network Services", "Cloud & MHS":"Cloud and DC", "UCC":"UCC", "MSS":"MSS"}
        try:
            if json_data["company_data"]:
                SFAccounts_Name = json_data["company_data"][0].get("SFAccounts_Name","")
            # records = list(self.coll_name.find({"sfdc_names":SFAccounts_Name}).collation({"locale": "en", "strength": 2}))
            records = list(self.coll_name.find({"sfdc_names":{"$options":"i","$regex":"^" + re.escape(SFAccounts_Name) + "$"}}))
            keys_to_pick = ["vendor_name","product_category_level2_name","product_category_level1_name",
                            "product_category_level3_name","product_category_level4_name","product_category_level5_name",
                            "product_category_id","product_name","vendor_id","product_lob","product_id","asmi_statements"]
            vendor_list = []
            map(lambda d: self.makeVendorDict(vendor_list,keys_to_pick,d),records)
            lob_filter = ''
            if lob_filter=='NWS': lob_filter ='Network Services'
            vendor_dict = {}
            for d in vendor_list:
                vendor_dict.setdefault(d['product_lob'],[]).append(d)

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
                        temp_dict ={}
                        temp_dict['product_id'] =  dicts.get("product_id","")
                        temp_dict['category_name'] = dicts.get(product_category_level,"")
                        if not temp_dict['category_name'] and product_category_level_1:
                            temp_dict['category_name'] = dicts.get(product_category_level_1,"")
                        temp_dict['product_name'] = dicts.get("product_name","")
                        temp_dict['product_category_id'] = dicts.get("product_category_id","")
                        temp_dict["insights"] = dicts.get("asmi_statements",[])
                        products_list.append(temp_dict)
                    vendor_data["vendor_name"] = key1
                    vendor_data["products_list"] = products_list
                    vendor_pre_list.append(vendor_data)

                pre_vendor_dict["accounts_info"] = vendor_pre_list
                pre_vendor_dict["product_categories"] = list(set(map(lambda y:y.get("category_name",""),sum(map(lambda x:x.get("products_list",[]),vendor_pre_list),[]))))

                final_vendor_dict[key] = pre_vendor_dict

            if final_vendor_dict and json_data.get('redirect_page_data',{}).get('updated_lob',"") in lob_mapping_dict:
                default_lob_val = lob_mapping_dict[json_data['redirect_page_data']['updated_lob']]
                if default_lob_val in final_vendor_dict:
                    final_vendor_dict["default_filter_value"] = default_lob_val
        except Exception as e:
            print " Error in VendorInsights", traceback.format_exc(),e
        return final_vendor_dict

    def get_contracts(self, company_dict):
        contract_data = {}
        try:
            contract_info = {}
            sfdc_name = company_dict["SFAccounts_Name"]
            company_name = company_dict["company_name"]
            stripped_name = company_dict["stripped_name"]
            direct_match = self.contracts_collection.find_one({"account_name":{"$regex":"^"+re.escape(sfdc_name)+"$","$options":"i"}},{"_id":0, "account_name":0})
            company_match = self.contracts_collection.find_one({"account_name":{"$regex":"^"+re.escape(company_name)+"$","$options":"i"}},{"_id":0, "account_name":0})
            stripped_match = self.contracts_collection.find_one({"account_name":{"$regex":"^"+re.escape(stripped_name)+"$","$options":"i"}},{"_id":0, "account_name":0})
            loose_match = list(self.contracts_collection.find({"account_name":{"$regex":re.escape(stripped_name),"$options":"i"}},{"_id":0}))
            if not loose_match:
                loose_match = list(self.contracts_collection.find({"account_name":{"$regex":re.escape(company_name),"$options":"i"}},{"_id":0}))
            if direct_match:
                contract_info = direct_match
            elif company_match:
                contract_info = company_match
            elif stripped_match:
                contract_info = stripped_match
            elif loose_match:
                company_mapping = self.get_comp_mapping(loose_match)
                for cleaned_name, info_dict in company_mapping.items():
                    if company_name == cleaned_name or stripped_name == cleaned_name:
                        if "account_name" in info_dict: del info_dict["account_name"]
                        contract_info = info_dict
                        break
            for section, c_list in contract_info.items():
                if section in ["it_contracts","iot_deployment","telecom_contracts"]:
                    for contract in c_list:
                        for key, val in contract.items():
                            if isinstance(val,datetime):
                                contract[key] = val.strftime("%d-%m-%Y")
                if c_list:
                    if section in ["it_contracts","telecom_contracts"]:
                        section = "contracts"
                        c_list = [dict(filter(lambda x:x[0].strip().lower() in ["client name","end date","primary vendor","primary it service type"], i.items())) for i in c_list]
                        c_list = [dict(map(lambda x:(x[0].title(),x[1]), i.items())) for i in c_list]
                    contract_data.setdefault(section,[]).extend(c_list)
        except Exception as e:
            print "Error in get_contracts:\n", traceback.format_exc(),e
        return contract_data

    def get_comp_mapping(self, companies_list):
        mapping_dict = {}
        try:
            for comp in companies_list:
                cleaned_name, _ = self.resolution_obj.process_bracket_text(unidecode(comp["account_name"]))
                cleaned_name = re.sub("\'s", " ", cleaned_name).strip()
                cleaned_name = self.resolution_obj.cleaner_obj.synonymsMatch(cleaned_name)
                stripped_name = self.resolution_obj.cleaner_obj.synonymsMatch(cleaned_name, True)
                mapping_dict[cleaned_name] = comp
                mapping_dict[stripped_name] = comp
        except Exception as e:
            print "Error in get_comp_mapping:\n", traceback.format_exc(), e
        return mapping_dict

    def main(self,job,gearman_job):
        print "Recieved"
        json_data = json.loads(gearman_job.data)
        vendor_data = {}
        contracts_info = [],
        logo_path = ""
        try:
            company_dict = json_data['company_data'][0]
            vendor_data = self.get_vendor_data(json_data)
            contracts_info = self.get_contracts(company_dict)
            logo_path = self.logo_crawler.get_image_link(company_dict)
            if not logo_path:
                logo_path = "logo_images/company.jpg"
            logo_path = "../../../" + logo_path
        except Exception as e:
            print "Error in main:\n", traceback.format_exc(), e

        vendor_contracts_data = {
            "vendor_data": vendor_data,
            "contracts_info": contracts_info,
            "logo_path": logo_path
            }
        if "icp_prediction" in json_data and json_data["icp_prediction"]:
            json_data["source_data"] = vendor_contracts_data
            json_data["source_name"] = "vendor_data"
            self.gm_client.submit_job("icp_prediction_accumulator", json.dumps(json_data), background=True)
            print "Call to icp_prediction accumulator"
        # elif json_data.get("redirect_page_name","") == "propensity_page":
        #     data_for_opportunity = {
        #         "timestamp": json_data["timestamp"],
        #         "uId":json_data['socket_id'],
        #         "propensity_data":{
        #             "vendor_landscape": vendor_contracts_data
        #             }
        #         }
        #     self.gm_client.submit_job("propensity_page_accumulator", json.dumps(data_for_opportunity), background=True)
        #     print "\tCall propensity_page_accumulator"
        else:
            data_for_opportunity = {
                "timestamp": json_data["timestamp"],
                "uId":json_data['socket_id'],
                "opportunity_data":{
                    "vendor_landscape": vendor_contracts_data
                    }
                }
            self.gm_client.submit_job("opportunity_page_accumulator", json.dumps(data_for_opportunity), background=True)
            print "\tCall to opportunity_page_accumulator"
        return json.dumps({})


if __name__ == '__main__':
    obj = VendorInsights()
    print "Waiting for call..."
    obj.gm_worker.work()
