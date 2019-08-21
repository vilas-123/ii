import json
import time
import gearman
import datetime
import traceback
import pandas as pd
from tqdm import tqdm
import multiprocessing
from numpy import array_split
from unidecode import unidecode

from collections import OrderedDict

class MARKETING_DEPENDENCY_DATA_PROCESSING(object):
    def __init__(self):
        super(MARKETING_DEPENDENCY_DATA_PROCESSING,self).__init__()
    
    def readFiles(self):
        with open("propensity/data/sfdc_products_mapped_to_icp_5_july.json","r") as rf:
            self.sfdc_mapping_icp_json = json.load(rf)
        with open("opportunity/region_mapping.json","r") as rf:
            self.region_mapping = json.load(rf)
        with open('marketing_dependence/input/SFDC_mapped_to_Projection.json') as sfdc_mapped_to_projection:
            self.sfdc_mapped_to_projection = json.load(sfdc_mapped_to_projection)
        with open('marketing_dependence/input/ICP_Mapped_to_Projection.json') as icp_mapped_to_projection:
            self.icp_mapped_to_projection = json.load(icp_mapped_to_projection)

    def getDataRange(self,instant):
        date_range = [self.getDate(self.starting_data,False,True),self.getDate("",False,True)]
        if instant.get("Date",[]):
            date_range = [self.getDate(instant["Date"][0],True),self.getDate(instant["Date"][1],False)]
        return date_range

    def getDate(self,date_,starting_time,to_ui=False):
        return_date = ""
        if to_ui:
            year, month, day = date_.split("T")[0].split("-") if date_ else datetime.datetime.utcfromtimestamp(int(time.time())).strftime('%Y/%m/%d').split("/")
            return_date = year + "-" + month + "-" + day  #FORMAT GETTING FROM UI
        else:
            time_obj = "T00:00:00.000+0000" if starting_time else "T23:59:59.000+0000"
            year,month,day = date_.split("-") if date_ else datetime.datetime.utcfromtimestamp(int(time.time())).strftime('%Y/%m/%d').split("/")
            return_date = year+"-"+month+"-"+day+time_obj  #FORMAT USING AT BACKEND
        return return_date

    def getQTRDateRange(self,date_filter = [] ,add_current_date = True):
        date_series = pd.date_range(date_filter[0],date_filter[1], freq='MS').strftime("%Y-%m-%d").tolist() if date_filter else pd.date_range(self.getDate(self.starting_data,True,True),self.getDate("",False,True), freq='MS').strftime("%Y-%m-%d").tolist()
        # date_series = pd.date_range(self.getDate(self.starting_data,True,True),self.getDate("",False,True), freq='3MS').strftime("%Y-%m-%d").tolist()
        if date_filter and date_series[0] != date_filter[0] : date_series.insert(0,date_filter[0])
        elif add_current_date and date_series[0] != self.getDate(self.starting_data,True,True): date_series.append(self.getDate(self.starting_data,True,True))
        if date_filter and date_series[-1] != date_filter[1] : date_series.append(date_filter[1])
        elif add_current_date and date_series[-1] != self.getDate("",False,True): date_series.append(self.getDate("",False,True))
        len_data_series = len(date_series)
        date_range = [[date_series[index],date_series[index + 1], str(date_series[index] +" - "+ date_series[index + 1])] for index,ds in enumerate(date_series) if index+1 < len_data_series]
        return date_range

    def multiprocessing_interface(self,instant,mongo_data,operation_name):
        print ("MULTIPROCESSING JOB NAME :",operation_name)
        return_data = []
        mp_data_list = multiprocessing.Manager().list()
        mongo_data_chucks = list(map(lambda i: i.tolist(),array_split(mongo_data,multiprocessing.cpu_count()*3.5)))
        proc_time = int(time.time())
        procs = []
        for i,m_d__chucks in enumerate(mongo_data_chucks):
            proc = multiprocessing.Process(target=self.operation_mapping[operation_name], args=(i,instant,m_d__chucks,mp_data_list))
            procs.append(proc)
            proc.start()
        for proc in tqdm(procs,total=len(procs)): proc.join()
        #FOR TESTING
        # mp_data_list = []
        # mongo_data = filter(lambda d : d["group_level_account_name"] == "Tata Consultancy Services" , mongo_data)
        # print "mongo_data_lenght :" ,len(mongo_data)
        # self.operation_mapping[operation_name](1,instant,mongo_data,mp_data_list)
        # ###############
        return_data = list(mp_data_list)
        print("COMPLETED JOB IN :",int(time.time()) - proc_time," SECONDS")
        return return_data

    def preoperation_on_sfdc_products(self,account_data,client,instant):
        """
        This function is for mapping owner region with given 5 categories,
        and merge the common products for different regions
        """
        sf_deals_products = []
        for date_range, date_range_data in account_data["sf_deals_products"].items():
            for account_id , account_date_range_data in date_range_data.items():
                for each_region_data in account_date_range_data:
                    if each_region_data["opp_owner_region"]:
                        each_region_data["opp_owner_region"] = self.region_mapping[each_region_data["opp_owner_region"]]
                        if each_region_data["opp_owner_region"] not in account_data["all_regions"]: account_data["all_regions"].append(each_region_data["opp_owner_region"])
                        sf_deals_products.append(each_region_data)
        if sf_deals_products:
            for grp_name,grp_data in pd.DataFrame(sf_deals_products).groupby("opp_owner_region"):
                region_dict = OrderedDict()
                region_dict["opp_owner_region"] = grp_name
                product_dict = {}
                for prod_dict in grp_data.to_dict(orient = 'records'):
                    for p_dict in prod_dict["product_list"]:
                        sfdc_product_name = p_dict["sfdc_product_name"]
                        if sfdc_product_name in product_dict:
                            product_dict[sfdc_product_name]["sfdc_product_data"].extend(p_dict["sfdc_product_data"])
                            stages = product_dict[sfdc_product_name]["sfdc_product_stages"]
                            product_dict[sfdc_product_name]["sfdc_product_stages"] = list(set(stages + p_dict["sfdc_product_stages"]))
                        else:
                            product_dict[sfdc_product_name] = p_dict
                region_dict["product_list"] = map(lambda (k,v): v ,product_dict.items())
                account_data["sfdc_products_data"].append(region_dict)
    
    def get_mapped_region_product_dict(self,account_data):
        region_product_dict = OrderedDict()
        region_product_dict["group_account_name"] = account_data["group_level_account_name"]
        region_product_dict["opp_owner_region"] = ""
        region_product_dict["products"] = []
        return region_product_dict
    
    def get_region_projection_products(self, region_name, projection_list):
        return list(filter(lambda p : p["sales_region"].lower() == region_name.lower(), projection_list))

    def modify_product_data(self,product_dict):
        product_data = []
        for sfdc_dict in product_dict["sfdc_product_data"]:
            sfdc_dict["product_stage"] = unidecode(sfdc_dict["product_stage"])
            product_data.append(sfdc_dict)
        return product_data

    def get_correct_projections_name(self,sfdc_product_name):
        correct_projections_name = ""
        product_name_mapped = [d['projection'] for d in self.sfdc_mapped_to_projection if d['sfdc_product_name'].lower()==sfdc_product_name.lower()]
        if product_name_mapped:
            correct_projections_name = unidecode(product_name_mapped[0])
        # if not correct_projections_name: print "sfdc_product_name PROJECT NOT PRESENT :",sfdc_product_name
        return correct_projections_name

    def merge_products_on_correct_projection_name(self, company_products_list):
        df_groups = pd.DataFrame(company_products_list).groupby("correct_projection_name")
        correct_projection_data = []
        for grp_name,grp_data in df_groups:
            projection_data = grp_data.to_dict(orient = 'records')
            if projection_data:
                product_dict = OrderedDict()
                product_dict["sfdc_product_name"] = []
                product_dict["sfdc_product_data"] = []
                product_dict["correct_projection_name"] = grp_name
                product_dict["stages"] = []
                for projection_dict in projection_data:
                    if projection_dict["sfdc_product_name"] in ["Other", "Others"]: projection_dict["sfdc_product_name"] = "Others"
                    product_dict["sfdc_product_name"].append(projection_dict["sfdc_product_name"])
                    product_dict["sfdc_product_data"].extend(projection_dict["sfdc_product_data"])
                    product_dict["stages"].extend(projection_dict["stages"])
                product_dict["stages"] = list(set(product_dict["stages"]))
                product_dict["sfdc_product_name"] = list(set(product_dict["sfdc_product_name"]))
                correct_projection_data.append(product_dict)
        return correct_projection_data
    
    def get_region_mapped_products(self,region_dict,correct_projections_names):
        products = []
        products_ = []
        for product_dict in region_dict["product_list"]:
            if product_dict["sfdc_product_name"] and product_dict["sfdc_product_name"] != None:
                temp_product_dict = {}
                temp_product_dict["sfdc_product_name"] = unidecode(product_dict["sfdc_product_name"])
                temp_product_dict["sfdc_product_data"] = self.modify_product_data(product_dict)
                temp_product_dict["correct_projection_name"] = self.get_correct_projections_name(temp_product_dict["sfdc_product_name"])
                if temp_product_dict["correct_projection_name"] and temp_product_dict["correct_projection_name"] not in correct_projections_names:
                    correct_projections_names.append(temp_product_dict["correct_projection_name"])
                temp_product_dict["stages"] = [unidecode(stage) for stage in product_dict["sfdc_product_stages"]]
                products_.append(temp_product_dict)
        products = self.merge_products_on_correct_projection_name(products_)
        return products
    
    def get_stage_and_rating(self,stages,client):
        mapped_stages = []
        selected_stage = ""
        rating = 0
        for stage in stages:
            mapped_stages.extend(list(client["tata_sfdc_data"]["marketing_dependence_opportunity_status"].find({"sfdc_opportunity_stage":stage.lower()},{"_id":0,"our_stage":1,"rating":1})))
        if mapped_stages:
            mapped_stages = sorted(mapped_stages, key = lambda x : x["rating"])
            selected_stage = list(map(lambda x : x["our_stage"],mapped_stages ))[0]
            rating = int(list(map(lambda x : x["rating"],mapped_stages))[0])
        else:
            selected_stage = "Ignore"
            rating = 4
        return selected_stage, rating
    
    def get_projection_score(self, correct_projection_name, projection_products):
        projection_score = 0
        fy_20 = 0
        for each in projection_products:
            if correct_projection_name == each["product"]:
                    projection_score =  1
                    fy_20 =  each["total_fy20"]
                    break
        return projection_score,fy_20
    
    def sort_intent_status(self,intent_status_list):
        intent_status = 'Unestablished'
        re_priority_intent= [
                'Unestablished',
                'Researching (Low)',
                'Researching (High)',
                'Qualifying (Low)',
                'Qualifying (High)',
                'Engaging (Low)',
                'Engaging (High)',
                'Focusing (Low)',
                'Focusing (High)'
            ]
        try:
            intent_status_ = []
            if intent_status_list : intent_status_ = sorted(intent_status_list,key=lambda x: (re_priority_intent.index(x)), reverse=True)
            if intent_status_: intent_status =  intent_status_[0]
        except Exception: print traceback.format_exc()
        return intent_status
    
    def get_segment_to_pick(self,icp_account):
        segment = ""
        if icp_account:
            if icp_account["segment"].lower() in ["enterprise","gvs","next - gen"]:
                segment = "Enterprise"
            if icp_account['segment'].lower() in ["mes"]:
                segment = "MES"
            if icp_account['segment'].lower() in ["service provider"] and icp_account['execution_type'].upper() in ['SUGGESTED FITMENT']:
                segment = "SP -Telco"
            elif icp_account['segment'].lower() in ["service provider"] and icp_account['execution_type'].upper() in ['RULE BASED FITMENT CALCULATION']:
                segment = "SP- Non Telco"
        return segment
    
    def get_icp_fitment_score(self,sfdc_product_name_list,correct_projection_name,account_data):
        sfdc_product_name_dicts = []
        sfdc_product_name_list_not_mapped = []
        final_icp_rating = 0
        product_rating_list = []
        func =""
        if not sfdc_product_name_list and correct_projection_name:
            func = "PROJECTION"
            sfdc_product_name_dicts = [d for d in self.icp_mapped_to_projection if d["projections"]==correct_projection_name]
            # print "REVERSE MAPPING :: sfdc_product_name_dicts :",json.dumps(sfdc_product_name_dicts)
        else :
            func = "SFDC_PRODUCT"
            for sfdc_product_name in sfdc_product_name_list:
                if sfdc_product_name:
                    for each in self.sfdc_mapping_icp_json:
                        if each["SFDC Product Name"] and unidecode(each["SFDC Product Name"]).lower() == sfdc_product_name.lower():
                            sfdc_product_name_dicts.append(each)
                            break
                    else:
                        sfdc_product_name_list_not_mapped.append(sfdc_product_name)
            # print "SFDC MAPPING :: sfdc_product_name_dicts :",json.dumps(sfdc_product_name_dicts)
        prior_product_name_list = []
        prior_product_name_list_icp_accounts = []
        non_icp_mapped_sfdc_products = []
        product_intent_status = []
        for prior_product in sfdc_product_name_dicts:
            try:
                for icp_account in account_data["icp_fitment_data"].values():
                    if func == "SFDC_PRODUCT":
                        segment_to_pick = self.get_segment_to_pick(icp_account)
                        prior_product_name = prior_product[segment_to_pick] if segment_to_pick else ""
                    else:
                        if prior_product['segment'].lower() == self.get_segment_to_pick(icp_account).lower():
                            segment_to_pick = self.get_segment_to_pick(icp_account)
                            prior_product_name = prior_product['icp_name'] if prior_product.get('icp_name','') else ""
                        else:continue
                    if prior_product_name:
                        prior_product_name_list.append(prior_product_name)
                        icp_rating = 0
                        for product,product_dict in icp_account["response"]["product_propensity_grid"].items():
                            if product.lower() == prior_product_name.lower():
                                prior_product_name_list_icp_accounts.append(prior_product_name)
                                if segment_to_pick in ['MES','SP -Telco']:
                                    icp_rating = 1 if product_dict["color"] == "green" else 0
                                elif segment_to_pick in ['SP- Non Telco','Enterprise']:
                                    icp_rating = 1 if product_dict["icp_rating"] > 1 else 0
                                product_intent_status.append(icp_account["score_sheet"][product].get('intent_status','Unestablished'))
                                break
                        product_rating_list.append(icp_rating)
                    else:
                        non_icp_mapped_sfdc_products.append(prior_product['SFDC Product Name'])
                if product_rating_list and max(product_rating_list) == 1: break
            except Exception as e:
                print ("Error in fitmentFromProjection",traceback.format_exc())
        if not prior_product_name_list: product_rating_list.append(1)
        if product_rating_list:final_icp_rating = max(product_rating_list)
        intent_status = self.sort_intent_status(product_intent_status)
        return final_icp_rating,intent_status
    
    def get_product_dict(self,each_correct_proj,account_data,projection_products,client):
        prod_dict = OrderedDict()
        prod_dict["sfdc_product_name"] = each_correct_proj.get("sfdc_product_name",[])
        prod_dict["sfdc_product_data"] = each_correct_proj.get("sfdc_product_data",[])
        prod_dict["correct_projection_name"] = each_correct_proj["correct_projection_name"]
        prod_dict["stages"] = each_correct_proj.get("stages",[])
        prod_dict["selected_stage"],prod_dict["sfdc_score"] = self.get_stage_and_rating(each_correct_proj.get("stages",[]),client)
        prod_dict["projection_score"], prod_dict["projection_fy_20"] = self.get_projection_score(each_correct_proj["correct_projection_name"],projection_products)
        prod_dict["icp_fitment"],prod_dict['intent_status'] = self.get_icp_fitment_score(each_correct_proj.get("sfdc_product_name",[]),each_correct_proj["correct_projection_name"],account_data)
        prod_dict["icp_fit_and_sfdc_score"] = prod_dict["icp_fitment"] * prod_dict["sfdc_score"]
        prod_dict["icp_fit_and_projection"] = prod_dict["icp_fitment"] * prod_dict["projection_score"]
        return prod_dict

    def get_projections_product_not_present_in_sfdc(self, mapped_region_products, projection_products,account_data,client):
       rem_product_data = []
       projection_product_names = [p["product"] for p in projection_products]
       remaining_products = list(set(projection_product_names).difference(set(mapped_region_products)))
       if remaining_products:
           for prod in remaining_products:
                prod_dict = self.get_product_dict({"correct_projection_name":prod},account_data,projection_products,client)
                if prod_dict["projection_score"]:
                    rem_product_data.append(prod_dict)
       return rem_product_data

    def get_projections_region_not_present_in_sfdc(self,mapped_projection_regions,account_data,client):
        all_regions = account_data["all_regions"]
        all_projection_regions = account_data["projection_products_regions"]
        group_account_name = account_data["group_level_account_name"]
        new_products = []
        remaining_regions = list(set(all_projection_regions).difference(set(mapped_projection_regions)))
        if remaining_regions:
            # print "REMAINING REGIONS:",remaining_regions
            # print "ACCOUNT :",json.dumps(account,indent =4)
            for region in remaining_regions:
                region_product_dict = OrderedDict()
                projection_products = self.get_region_projection_products(region,account_data["projection_products"])
                region_product_dict["opp_owner_region"] = region
                region_product_dict["group_account_name"] = group_account_name
                region_product_dict["products"] = []
                for prod in projection_products:
                    prod_dict = self.get_product_dict({"correct_projection_name":prod["product"]},account_data,projection_products,client)
                    if prod_dict["projection_score"]:
                        region_product_dict["products"].append(prod_dict)
                if region_product_dict["products"]: new_products.append(region_product_dict)
        return new_products
    
    def get_totalFY(self,list_dicts,instant = {}):
        region_filters = [d.strip().lower() for d in instant.get("filters",{}).get("Region",[])]
        product_filters = [d.strip().lower() for d in instant.get("filters",{}).get("Product",[])]
        total_fy = 0.0
        try:
             if region_filters:
               list_dicts =  [d for d in list_dicts if d['sales_region'].strip().lower() in region_filters]
             if product_filters:
               list_dicts =  [d for d in list_dicts if d['product'].strip().lower() in product_filters]
             total_fy_values = [d['total_fy20'] for d in list_dicts]
             total_fy = sum(total_fy_values)
        except Exception:
            print (traceback.format_exc())
        return total_fy
    
    def calculateMarketingDependenceData(self,account_data,instant):
        region_name,product_name = [],[]
        company_data =  {
            "radius" : {},
            "marketing_dependence_index" : 0,
            "sum_icp_fitment_and_sfdc_score" : 0,
            "products_with_icp_and_projection" : 0,
            "no_of_4": 0,
            "region_name" : [],
            "product_name" : [],
            "intent_status" : "Unestablished",
        }
        all_region_products,intent_status = [],[]
        sum_icp_fit_and_sfdc = 0
        sum_icp_fit_and_projection = 0
        no_of_4 = 0
        for region_dict in account_data["projection_sfdc_data"]:
            all_region_products.extend(region_dict["products"])
            region_name.append(region_dict['opp_owner_region'])
        for each_product in all_region_products:
            intent_status.append(each_product["intent_status"])
            product_name.append(each_product['correct_projection_name'])
            sum_icp_fit_and_sfdc += each_product["icp_fit_and_sfdc_score"]
            sum_icp_fit_and_projection += each_product["icp_fit_and_projection"]
            if each_product["sfdc_score"] == 4: no_of_4 += 1
        company_data["marketing_dependence_index"] = sum_icp_fit_and_sfdc/float(sum_icp_fit_and_projection) if float(sum_icp_fit_and_projection)  else 0
        company_data["sum_icp_fitment_and_sfdc_score"] = sum_icp_fit_and_sfdc
        company_data["products_with_icp_and_projection"] = sum_icp_fit_and_projection
        company_data["no_of_4"] = no_of_4
        company_data["region_name"] = list(set(region_name))
        company_data["product_name"] = list(set(product_name))
        company_data["radius"] = self.get_totalFY(account_data["projection_products"],instant)
        company_data['intent_status'] = self.sort_intent_status(intent_status)
        return company_data

    def get_sfdc_projection_mapping(self,account_data,client,instant):
        mapped_projections_regions = []
        for region_dict in account_data["sfdc_products_data"]:
            correct_projections_names = []
            region_product_dict = self.get_mapped_region_product_dict(account_data)
            region_product_dict["opp_owner_region"] = unidecode(region_dict["opp_owner_region"])
            projection_products = self.get_region_projection_products(region_product_dict["opp_owner_region"],account_data["projection_products"])
            if region_product_dict["opp_owner_region"] not in mapped_projections_regions:
                mapped_projections_regions.append(region_product_dict["opp_owner_region"])
            products = self.get_region_mapped_products(region_dict,correct_projections_names)
            for each_correct_proj in products:
                if each_correct_proj["correct_projection_name"] :
                    each_correct_proj = self.get_product_dict(each_correct_proj,account_data,projection_products,client)
                    if each_correct_proj["projection_score"]: region_product_dict["products"].append(each_correct_proj)
            missed_products = self.get_projections_product_not_present_in_sfdc(correct_projections_names,projection_products,account_data,client)
            if missed_products: region_product_dict["products"].extend(missed_products)
            if region_product_dict["products"]: account_data["projection_sfdc_data"].append(region_product_dict)
        missed_region_products = self.get_projections_region_not_present_in_sfdc(mapped_projections_regions,account_data,client)
        if missed_region_products: account_data["projection_sfdc_data"].extend(missed_region_products)
