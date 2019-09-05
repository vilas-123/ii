import json
import time
import gearman
import datetime
import traceback
import pandas as pd
from tqdm import tqdm
import multiprocessing
from numpy import array_split,percentile
from unidecode import unidecode

from collections import OrderedDict

class MARKETING_DEPENDENCY_DATA_PROCESSING(object):
    def __init__(self):
        super(MARKETING_DEPENDENCY_DATA_PROCESSING,self).__init__()
        self.getQTRMnt = {
            "01-02" : "Q1",
            "02-03" : "Q1",
            "03-04" : "Q1",
            "04-05" : "Q2",
            "05-06" : "Q2",
            "06-07" : "Q2",
            "07-08" : "Q3",
            "08-09" : "Q3",
            "09-10" : "Q3",
            "10-11" : "Q4",
            "11-12" : "Q4",
            "12-01" : "Q4",

            "01-01" : "Q1",
            "02-02" : "Q1",
            "03-03" : "Q1",
            "04-04" : "Q2",
            "05-05" : "Q2",
            "06-06" : "Q2",
            "07-07" : "Q3",
            "08-08" : "Q3",
            "09-09" : "Q3",
            "10-10" : "Q4",
            "11-11" : "Q4",
            "12-12" : "Q4",

            "01" : "Q1",
            "02" : "Q1",
            "03" : "Q1",
            "04" : "Q2",
            "05" : "Q2",
            "06" : "Q2",
            "07" : "Q3",
            "08" : "Q3",
            "09" : "Q3",
            "10" : "Q4",
            "11" : "Q4",
            "12" : "Q4",

            "Q1" : ["01-01","03-31","Q2"],
            "Q2" : ["04-01","06-30","Q3"],
            "Q3" : ["07-01","09-30","Q4"],
            "Q4" : ["10-01","12-31","Q1"]
        }
        self.starting_data = "2017-04-01T00:00:00.000+0000"
        self.category = ["Regional marketing", "GSE", "ABM", "Insights"]
        self.category_insight = {
            "Regional marketing" : "Regional Marketing can play a critical role in targeting the accounts which a decent Marketing Dependency Index.",
            "GSE" : "GSE and Insights can work together to target clusters in accounts which average MDI and some level of product penetration.",
            "Insights" : "Insights can play 2 thronged approach by providing deep account engagement which high MDI and more number of 'not-attempted' opportunities and working with GSE for identifying opportunity triggers in clusters.",
            "ABM" : "ABM is recommended for accounts which showcase high MDI and some account penetration."
        }

    def readFiles(self):
        with open("propensity/data/sfdc_products_mapped_to_icp_5_july.json","r") as rf:
            self.sfdc_mapping_icp_json = json.load(rf)
        with open("opportunity/region_mapping.json","r") as rf:
            self.region_mapping = json.load(rf)
        with open('marketing_dependence/input/SFDC_mapped_to_Projection.json') as sfdc_mapped_to_projection:
            self.sfdc_mapped_to_projection = json.load(sfdc_mapped_to_projection)
        with open('marketing_dependence/input/ICP_Mapped_to_Projection.json') as icp_mapped_to_projection:
            self.icp_mapped_to_projection = json.load(icp_mapped_to_projection)

    def getDataRange(self,instant,include_last_qtr = False):
        date_range = [self.getDate(self.starting_data,False,True),self.getDate("",False,True)]
        if instant.get("Date",[]):
            start_split = instant["Date"][0].split("-")
            end_split = instant["Date"][-1].split("-")
            start_date = start_split[1]  + "-" + self.getQTRMnt[start_split[0]][0]
            end_date = end_split[1] + "-" + self.getQTRMnt[end_split[0]][1]
            current_date_split = self.getDate("",False,True).split("-")
            current_date_quarter = self.getQTRMnt[current_date_split[1]]
            date_range = [start_date , end_date]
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

    def getQTRDateRange(self,date_filter = [] ,add_current_date = False):
        date_range = []
        date_series = pd.date_range(date_filter[0],date_filter[1], freq='MS').strftime("%Y-%m-%d").tolist() if date_filter else pd.date_range(self.getDate(self.starting_data,True,True),self.getDate("",False,True), freq='MS').strftime("%Y-%m-%d").tolist()
        # date_series = pd.date_range(self.getDate(self.starting_data,True,True),self.getDate("",False,True), freq='3MS').strftime("%Y-%m-%d").tolist()
        if date_filter and date_series[0] != date_filter[0] : date_series.insert(0,date_filter[0])
        # elif add_current_date and date_series[0] != self.getDate(self.starting_data,True,True): date_series..insert(0,self.getDate(self.starting_data,True,True))
        if date_filter and date_series[-1] != date_filter[1] : date_series.append(date_filter[1])
        elif add_current_date and date_series[-1] != self.getDate("",False,True):
            current_date = self.getDate("",False,True)
            current_date_list = current_date.split("-")
            date_series.append("-".join(current_date_list))
        # print "date_series" ,date_series
        consider_last_date = False
        for index,start_date in enumerate(date_series):
            # if index+1 < len(date_series):
            if index+1 < len(date_series)-1:
                end_date = datetime.datetime.strftime(datetime.datetime.strptime(date_series[index + 1],"%Y-%m-%d") - datetime.timedelta(1) , "%Y-%m-%d")
            elif index+1 == len(date_series)-1 and self.getQTRMnt[start_date.split("-")[1]] == self.getQTRMnt[date_series[index+1].split("-")[1]]:
                end_date = date_series[index+1]
            elif index+1 == len(date_series)-1 and self.getQTRMnt[start_date.split("-")[1]] != self.getQTRMnt[date_series[index+1].split("-")[1]]:
                consider_last_date = True
                end_date = datetime.datetime.strftime(datetime.datetime.strptime(date_series[index + 1],"%Y-%m-%d") - datetime.timedelta(1) , "%Y-%m-%d")
            elif consider_last_date: end_date = start_date
            else: break
            quarter_year = self.getQTRMnt[start_date.split("-")[1]+"-"+end_date.split("-")[1]] + "-" + start_date.split("-")[0]
            for each_date_range in date_range:
                #each_date_range [start , end ,qtr ]
                if quarter_year == each_date_range[2]:
                    each_date_range[1] = end_date
                    break
            else:
                date_range.append([start_date,end_date,quarter_year])
            # print [start_date,end_date,quarter_year]
        print "date_range : " , json.dumps(date_range)
        return date_range

    def multiprocessing_interface(self,instant,mongo_data,operation_name,additional_data = {}):
        print ("MULTIPROCESSING JOB NAME :",operation_name)
        return_data = []
        mp_data_list = multiprocessing.Manager().list()
        mongo_data_chucks = list(map(lambda i: i.tolist(),array_split(mongo_data,multiprocessing.cpu_count()*3.5)))
        proc_time = int(time.time())
        procs = []
        for i,m_d__chucks in enumerate(mongo_data_chucks):
            proc = multiprocessing.Process(target=self.operation_mapping[operation_name], args=(i,instant,m_d__chucks,mp_data_list,additional_data))
            if "daemon" in additional_data: proc.daemon = additional_data["daemon"]
            procs.append(proc)
            proc.start()
        for proc in tqdm(procs,total=len(procs)) if "daemon" not in additional_data else procs:
            proc.join()
        # # FOR TESTING
        # mp_data_list = []
        # if "group_level_account_name" in mongo_data[0]: mongo_data = filter(lambda d : d["group_level_account_name"] in ["HUL","Tata Consultancy Services"] , mongo_data)
        # print "mongo_data_lenght :" ,len(mongo_data)
        # self.operation_mapping[operation_name](1,instant,mongo_data,mp_data_list,additional_data)
        # # # ###############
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
            sfdc_dict["product_stage"] = unidecode(sfdc_dict["product_stage"]) if isinstance(sfdc_dict["product_stage"],unicode) else sfdc_dict["product_stage"]
            product_data.append(sfdc_dict)
        return product_data

    def get_correct_projections_name(self,sfdc_product_name):
        correct_projections_name = ""
        product_name_mapped = [d['projection'] for d in self.sfdc_mapped_to_projection if d['sfdc_product_name'].lower()==sfdc_product_name.lower()]
        if product_name_mapped:
            correct_projections_name = unidecode(product_name_mapped[0]) if isinstance(product_name_mapped[0],unicode) else product_name_mapped[0]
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
                temp_product_dict["sfdc_product_name"] = unidecode(product_dict["sfdc_product_name"]) if isinstance(product_dict["sfdc_product_name"],unicode) else product_dict["sfdc_product_name"]
                temp_product_dict["sfdc_product_data"] = self.modify_product_data(product_dict)
                temp_product_dict["correct_projection_name"] = self.get_correct_projections_name(temp_product_dict["sfdc_product_name"])
                if temp_product_dict["correct_projection_name"] and temp_product_dict["correct_projection_name"] not in correct_projections_names:
                    correct_projections_names.append(temp_product_dict["correct_projection_name"])
                temp_product_dict["stages"] = [unidecode(stage) if isinstance(stage,unicode) else stage for stage in product_dict["sfdc_product_stages"]]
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
            region_product_dict["opp_owner_region"] = unidecode(region_dict["opp_owner_region"]) if isinstance(region_dict["opp_owner_region"],unicode) else region_dict["opp_owner_region"]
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

    def get_qtr_series_combination(self,qtr_series):
        qtr_series_comb = []
        for index , each_qtr_series in enumerate(qtr_series):
            if index == 0 : qtr_series_comb.append([each_qtr_series])
            else:
                qtr_series_comb_temp = []
                for i in range(index + 1):
                    qtr_series_comb_temp.append(qtr_series[i])
                qtr_series_comb.append(qtr_series_comb_temp)
        return qtr_series_comb

    def get_account_health(self, account_data):
        account_health_data = []
        temp_account_health_data = []
        for each_data in account_data["projection_sfdc_data"]:
            for product in each_data["products"]:
                temp_dict = OrderedDict()
                # temp_dict["Region"] = each_data["opp_owner_region"]
                temp_dict["Projection Name"] = product["correct_projection_name"]
                temp_dict["Opportunity Stage"] = product["selected_stage"] if product["selected_stage"] != "Ignore" else "Not Attempted"
                temp_dict["rating"] = product["sfdc_score"]
                temp_account_health_data.append(temp_dict)
        df_group = pd.DataFrame(temp_account_health_data).fillna("").groupby(["Projection Name"])
        for each_data in [sorted(group.to_dict(orient = "records"),key = lambda x:x["rating"])[0] for name,group in df_group]:
            del each_data["rating"]
            account_health_data.append(each_data)
        return account_health_data

    def getAccountCategory(self,account_data):
        category,insight = [], []
        x = float(account_data["x"])
        y = float(account_data["y"])
        if (x >= 2.0 and x <= 8.0) and (y >= 1.6 and y <= 2.8):
            category.extend(["Regional marketing","GSE"])
            insight.extend([self.category_insight["Regional marketing"],self.category_insight["GSE"]])
        if (x >= 7.0 and x <= 10.0) and (y >= 2.0):
            category.append("ABM")
            insight.append(self.category_insight["ABM"])
        if (x > 9.0) and (y >= 2.5):
            category.append("Insights")
            insight.append(self.category_insight["Insights"])
        return category,insight
    
    def additional_filters(self, instant, md_data, client,operation_name):
        result = []
        categorys = []
        insights = []
        category_filter = instant.get('filters',{}).get('Category',[])
        if operation_name == "marketing_dependence":
            if category_filter:
                md_data['top_accounts'] = filter(lambda a:  bool(set(category_filter).intersection(set(a["account_category"]))),md_data['top_accounts'])
            map(lambda d : insights.extend(d["insight"]),md_data['top_accounts'])
            map(lambda a : categorys.extend(a["account_category"]),md_data['top_accounts'])
            if categorys: md_data["filters"]["Category"] = list(set(categorys))
            md_data["insights"] = list(set(insights))
        elif operation_name == "marketing_dependence_play":
            if category_filter:
                md_play = []
                for each in md_data['top_accounts_play']:
                    md_play_temp = []
                    for each_md in each["marketing_dependence"]:
                        if bool(set(category_filter).intersection(set(each_md["account_category"]))):
                            md_play_temp.append(each_md)
                            categorys.extend(each_md["account_category"])
                    if md_play_temp:
                        each["marketing_dependence"] = md_play_temp
                        md_play.append(each)
                md_data['top_accounts_play'] = md_play
    
    def getTopAccountData(self,record):
        temp = {}
        temp['tooltip'] = OrderedDict()
        temp['label'] = record['group_level_account_name']
        temp['x'] = record['marketing_dependence_calculation']['no_of_4']
        temp['y'] = round(record['marketing_dependence_calculation']['marketing_dependence_index'], 4)
        temp['r'] = round((record['marketing_dependence_calculation']['radius'] if record['marketing_dependence_calculation']['radius'] and record['marketing_dependence_calculation']['radius'] > 1.5 else 1.5) * 2, 4)
        temp["account_category"],temp["insight"] = self.getAccountCategory(temp)
        temp['tooltip']['Account Name'] = record['group_level_account_name']
        temp['tooltip']['No of "Not-Attempted" Opportunities'] = record['marketing_dependence_calculation']['no_of_4']
        temp['tooltip']['Marketing Dependency Index'] = round(record['marketing_dependence_calculation']['marketing_dependence_index'], 4)
        temp["tooltip"]["Projection Value ($M)"] = round(record['marketing_dependence_calculation']['radius']*2, 4)
        temp["tooltip"]["Intent Focus"] = record['marketing_dependence_calculation']['intent_status']
        temp["tooltip"]["Health of the Account"] = {
                "heading": "View Health of the Account",
                "health_data": {
                    "health_data" : self.get_account_health(record),
                    "campaign_data" : record["marketing_touch_data"],
                    "insight" : temp["insight"]
                }
            }
        temp["tooltip"]["account_details"] = {
            "heading": "Do you want to know more?",
            "accounts": [{"sfdc_id" : account["sfdc_id"], "sfdc_name" : account["sfdc_name"] , "link" : "/ui/propensity/#/company-info/" + account["sfdc_id"]} for account in record["accounts"]]
        }
        if record.get("play_qtr_series"):
            temp["play_qtr_series"] = record["play_qtr_series"]
        return temp

    def generate_dependency_index_and_account_mapping_data(self,top_accounts_data):
        marketing_dependency_index = []
        account_mapping = []
        for e_md_data in top_accounts_data:
            temp_mdi_data = OrderedDict()
            temp_mdi_data["Account Name"] = e_md_data['tooltip']["Account Name"]
            temp_mdi_data['No of "Not-Attempted" Opportunities'] = e_md_data['tooltip']['No of "Not-Attempted" Opportunities']
            temp_mdi_data["Projection Value ($M)"] = e_md_data['tooltip']["Projection Value ($M)"]
            temp_mdi_data["Marketing Dependency Index"] = e_md_data['tooltip']["Marketing Dependency Index"]
            for each_account in e_md_data["tooltip"]["account_details"]["accounts"]:
                temp_am = OrderedDict()
                temp_am['Group Level Account Name'] = e_md_data['tooltip']["Account Name"]
                temp_am['Account Id'] = each_account['sfdc_id']
                temp_am['Account Name'] = each_account['sfdc_name']
                account_mapping.append(temp_am)
            marketing_dependency_index.append(temp_mdi_data)
        return marketing_dependency_index,account_mapping

    def generate_marketing_dependency_sheet(self, instant,marketing_dependency_data):
        marketing_dependency_data["sheet_path"] = ""
        try:
            sheet_path = "marketing_dependence/output/" + str(instant["socket_id"]) + "_" + str(instant["userId"]) + "_" +str(int(time.time()*1000)) + ".xlsx"
            marketing_dependency_index,account_mapping = self.generate_dependency_index_and_account_mapping_data(marketing_dependency_data["top_accounts"])
            applied_filters = OrderedDict()
            if instant["filters"].get("Account Name",[]):
                applied_filters["Account Name"] = instant["filters"].get("Account Name",[])
            if instant["filters"].get("Region",[]):
                applied_filters["Region"] = instant["filters"].get("Region",[])
            if instant["filters"].get("Product",[]):
                applied_filters["Product"] = instant["filters"].get("Product",[])
            applied_filters["Date Range"] = [str(marketing_dependency_data["Date"][0]) +" - "+ str(marketing_dependency_data["Date"][1])]
            with pd.ExcelWriter("web/" + sheet_path) as writer:
               if marketing_dependency_index : pd.DataFrame(marketing_dependency_index).fillna("").to_excel(writer,sheet_name = "Top Accounts Data",index = False)
               if account_mapping : pd.DataFrame(account_mapping).fillna("").to_excel(writer,sheet_name = "Account Mapping",index = False)
               if applied_filters : pd.DataFrame.from_dict(applied_filters, orient='index').transpose().fillna("").to_excel(writer,sheet_name = "Applied Filters",index = False)
            marketing_dependency_data["sheet_path"] = "../../" + sheet_path  ##VERY IMPORTANT
        except Exception:
            print traceback.format_exc()
            
    def managePlayData(self,marketing_dependency_play_raw_data):
        md_p_qtr = []
        for index_play , each_play in enumerate(marketing_dependency_play_raw_data):
            for index,each_marketing_dependency_play_data_ in enumerate(md_p_qtr):
                if each_play["play_qtr_range"] == each_marketing_dependency_play_data_["play_qtr_range"]:
                    md_p_qtr[index]["marketing_dependence"].append(each_play["marketing_dependence"])
                    each_play_md_cal = each_play["marketing_dependence"]["marketing_dependence_calculation"]
                    if md_p_qtr[index]["axis_values"]["x_axis"]["max"] < int(each_play_md_cal["no_of_4"]):
                        md_p_qtr[index]["axis_values"]["x_axis"]["max"] = int(each_play_md_cal["no_of_4"])
                    break
            else:
                md_p_qtr.append({
                    "play_qtr_range" : each_play["play_qtr_range"],
                    "play_qtr_series" : each_play["play_qtr_series"],
                    "index" : each_play["index"],
                    "marketing_dependence" : [each_play["marketing_dependence"]],
                    "axis_values" : {
                        "x_axis" : {"max" : each_play["marketing_dependence"]["marketing_dependence_calculation"]["no_of_4"],"min" : 0 },
                        "y_axis" : {"max" : 4,"min" : 0 }
                    }
                })

        for index, each_qtr in enumerate(md_p_qtr):
            x_vals , y_vals = [],[]
            for each_qtr_acct_md in each_qtr["marketing_dependence"]:
                x_vals.append(each_qtr_acct_md["marketing_dependence_calculation"]["no_of_4"])
                y_vals.append(each_qtr_acct_md["marketing_dependence_calculation"]["marketing_dependence_index"])
            # md_p_qtr[index]["coordinate_values"] = {
            #     "x_axis": [percentile(x_vals,20), percentile(x_vals,80)],
            #     "y_axis": [percentile(y_vals,20), percentile(y_vals,80)]
            # }
        return md_p_qtr

    def mergePlayData(self,top_accounts_data):
        md_play = []
        x_axis_vals = []
        y_axis_vals = []
        # print "BEFORE :", len(top_accounts_data["marketing_dependence_play"])
        for index_play , each_play in enumerate(top_accounts_data["marketing_dependence_play"]):
            sub_md_temp = []
            for sub_index_play , sub_each_play in enumerate(each_play["marketing_dependence"]):
                for index,each in enumerate(top_accounts_data["marketing_dependence"]):
                    if sub_each_play["group_level_account_name"] == each["group_level_account_name"]:
                        sub_each_play["accounts"] = each["accounts"]
                        sub_each_play["projection_products"] = each["projection_products"]
                        sub_each_play["marketing_touch_data"] = each["marketing_touch_data"]
                        x_axis_vals.append(sub_each_play["marketing_dependence_calculation"]["no_of_4"])
                        y_axis_vals.append(sub_each_play["marketing_dependence_calculation"]["marketing_dependence_index"])
                        sub_md_temp.append(sub_each_play)
                        break
                # else:
                #     print "NOT FOUND :",sub_each_play["group_level_account_name"]
            if sub_md_temp:
                each_play["marketing_dependence"] = sub_md_temp
                md_play.append(each_play)
        ###IMPORTANT
        x_axis_max = max(x_axis_vals)
        coordinate_values = {
            "x_axis": [percentile(x_axis_vals,20), percentile(x_axis_vals,80)],
            "y_axis": [percentile(y_axis_vals,20), percentile(y_axis_vals,80)]
        }
        for each_data in md_play:
            each_data["axis_values"]["x_axis"]["max"] = x_axis_max  
            each_data["coordinate_values"] = coordinate_values
        ############
        top_accounts_data["marketing_dependence_play"] = md_play
        # print "AFTER :", len(md_play)
    
    def apply_filter_on_projection_sfdc_data(self,instant,projection_sfdc_data):
        p_s_d = []
        for each in projection_sfdc_data:
            if bool(not instant.get("filters",{}).get("Region",[]))  or bool(instant.get("filters",{}).get("Region",[]) and each["opp_owner_region"] in instant["filters"]["Region"]):
                temp_products = []
                for each_product in each["products"]:
                    if bool( not instant.get("filters",{}).get("Product",[])) or bool(instant.get("filters",{}).get("Product",[]) and each_product["correct_projection_name"] in instant["filters"]["Product"]):
                        temp_products.append(each_product)
                if temp_products:
                    each["products"] = temp_products
                    p_s_d.append(each)
                # else:
                #     print "PLAY ::: NO PRODUCT MATCHED"
        return p_s_d

    def sort_play_data(self,md_play):
        for index,each_grouped_qtr in enumerate(md_play["top_accounts_play"]):
            md_play["top_accounts_play"][index]["marketing_dependence"] = sorted(each_grouped_qtr["marketing_dependence"],key = lambda x: x['x']+x['y'],reverse=True)
        md_play["top_accounts_play"] = sorted(md_play["top_accounts_play"],key = lambda x: x['index'])