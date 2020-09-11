import re
import os
import sys
import json
import traceback
import time
from math import floor
from copy import deepcopy
from datetime import datetime
from collections import OrderedDict
from dateutil.relativedelta import relativedelta
from gearman import GearmanClient,GearmanWorker
from tqdm import tqdm
from socketIO_client import SocketIO
from opportunity.opportunity_worker import Opportunity
from common.network_IO_requests import Helper as IO_requests
socketIO = SocketIO('localhost', 9054, transports=['websocket'])
def exception_import_pdb(diary,operation):
    try:
        print traceback.format_exc()
        if not diary["ASMI_FLOW_CALL"]:
            print json.dumps(diary,indent =4)
    except Exception:
        print traceback.format_exc()

class ICP_DATA(object):
    def __init__(self):
        super(ICP_DATA, self).__init__()
        self.opportunity_obj = Opportunity()
        self.io_requests = IO_requests()
        with open('propensity/data/intent_mapping.json') as mapp:
            self.blended_category_map = json.load(mapp)
        with open('propensity/data/blended_product_mapping.json') as c:
            self.blended_intent_map = json.load(c)
        with open('propensity/data/leads_lob_mapping.json') as f:
            self.leads_lob_mapping = json.load(f)
        # with open("propensity/data/sfdc_icp_aop_product_name_mapping.json") as f:
        #     product_name_map_data = json.load(f)
        #     product_name_map = {}
        #     for each in product_name_map_data:
        #         product_name_map.setdefault(each["icp_product_name"],[]).append(each["sfdc_product_name"])
        #     self.product_name_map = product_name_map
        with open("./propensity/data/sfdc_products_mapped_to_icp_5_july.json", "r") as f:
            self.product_name_map = json.load(f)

        with open("./propensity/data/product_content_map.json", "r") as f:
            self.product_content_map = json.load(f)
        print ("LOADED ICP_DATA_FUNCT")

    def blended_category_operation(self,blended_intent_data):
        category = "Unestablished"
        try:
            response_dict = {
                "supporting_action": "No action.",
                "description": "Customer is showing inconsistent / low interest (not able to establish a behaviour)",
                "primary_action": "No action.",
                "engagment_on_tcl_website":"no",
                "engagment_on_other websites/journals/review portals":"no"
            }
            if blended_intent_data and "final_category" in blended_intent_data:
               category = blended_intent_data["final_category"]
            if category: response_dict = self.blended_category_map[category]
        except Exception:
            print traceback.format_exc()
        response_dict["final_category"] = category
        return response_dict

    def get_relative_threshold(self, diary, erg_product):
        above_threshold = "no"
        current_score = 0
        threshold_score = 0
        try:
            maroon_data = diary['icp_prediction'].get('maroon_data',[])
            if maroon_data:
                for statement in maroon_data[0].get("activity",[]):
                    if re.search(r'Current Activty Score :(.+?)$',statement, flags=re.I):
                        current_score = float(statement.split(":")[-1].strip())
                    if re.search(r'Ripe Opportunity Threshold :(.+?)$',statement, flags=re.I):
                        threshold_score = float(statement.split(":")[-1].strip())

            if current_score > 0 and current_score >= threshold_score:
                above_threshold = "yes"
        except Exception as e:
            print "Error in get_relative_threshold:\n", traceback.format_exc(), e
        return above_threshold

    def related_qualified_opportunity_lead(self, diary, erg_product):
        qualified_lead = "no"
        try:
            leads_data = diary.get("icp_prediction",{}).get("leads",[])
            solution_value = self.leads_lob_mapping.get(erg_product['Product'].strip().lower(),"")
            valid_qualified_leads = filter(lambda x:x.get("Status","") in ["Marketing Qualified Lead","Qualified"] and solution_value in x.get("Solution_Interested_In__c","").split(";"), leads_data)
            if valid_qualified_leads:
                qualified_lead = "yes"
        except Exception as e:
            print "Error in related_qualified_opportunity_lead:\n", traceback.format_exc(), e
        return qualified_lead

    def get_segment_to_pick(self, diary):
        segment = ""
        icp_account = diary['icp_prediction']['icp_data']
        if icp_account:
            if icp_account["segment"].lower() in ["enterprise","gvs","next - gen"]:
                segment = "Enterprise"
            if icp_account['segment'].lower() in ["mes"]:
                segment = "MES"
            if icp_account['segment'].lower() in ["service provider"] and diary['execution_type'].upper() in ['SUGGESTED FITMENT']:
                segment = "SP -Telco"
            elif icp_account['segment'].lower() in ["service provider"] and diary['execution_type'].upper() in ['RULE BASED FITMENT CALCULATION']:
                segment = "SP- Non Telco"
        return segment

    def get_box_type_value(self, diary, erg_product, icp_rules_score):
        box_val = 0
        sfdeals_stage_info = {}
        sfdc_product_names = []
        try:
            current_date = datetime.today()

            mapped_segment = self.get_segment_to_pick(diary)
            sfdc_product_names = []
            for each in self.product_name_map:
                if each.get(mapped_segment, "") == erg_product['Product']:
                    sfdc_product_names.append(each["SFDC Product Name"])

            sfdc_product_names = list(set(sfdc_product_names))
            response_dict = {i["key"]:i["value"] for i in diary["response"][erg_product['Product']]}
            first_intent = True if response_dict["engagment_on_tcl_website"] == "yes" else False
            third_intent = True if response_dict["engagment_on_other websites/journals/review portals"] == "yes" else False
            if sfdc_product_names and icp_rules_score:
                deals_insights_dict = {}
                deals_data = json.loads(self.gm_client.submit_job('mongo_reader', json.dumps({
                    "operation":"getSFDealsProductsData",
                    "sfdc_product_names": sfdc_product_names,
                    "sfdc_id": diary["sfdc_id"],
                    }),background=False).result)

                for each in deals_data:
                    valid_stage_names = ["all", "closed_won", "closed_dropped", "closed_duplicate", "opportunities_in_pipelines"]
                    for st in valid_stage_names:
                        sfdeals_stage_info.setdefault(st,[])

                    sfdeals_stage_info["all"].append(each["opportunity_id"])
                    stg_name = self.opportunity_obj.get_updated_stage(each["stage_name"])
                    if stg_name in valid_stage_names:
                        sfdeals_stage_info[stg_name].append(each["opportunity_id"])

                    each["last_modified_date"] = datetime.strptime(each["last_modified_date"].split("T")[0], "%Y-%m-%d")
                    updated_stage_name = self.opportunity_obj.get_updated_stage(each["stage_name"]) if each["stage_name"] != "Closed Lost" else "closed_lost"
                    deals_insights_dict.setdefault(updated_stage_name, []).append(each)

                sfdeals_stage_info = {k:list(set(v)) for k,v in sfdeals_stage_info.items()}
                deals_insights_dict = dict(filter(lambda x:x[1],deals_insights_dict.items()))

                if not set(["closed_won","opportunities_in_pipelines", "closed_lost"]).intersection(set(deals_insights_dict.keys())) and (first_intent or third_intent):
                    box_val = 1

                if not box_val and set(["closed_lost", "closed_dropped"]).intersection(set(deals_insights_dict.keys())) and (first_intent or third_intent):
                    filtered_deals = sorted(sum([v for k,v in deals_insights_dict.items() if k in ["closed_lost", "closed_dropped"]],[]), key=lambda x:x["last_modified_date"], reverse=True)
                    last_failed_date = filtered_deals[0]["last_modified_date"]
                    if ((current_date - relativedelta(months=12)) >= last_failed_date):
                        box_val = 2

                if not box_val and set(["closed_won"]).intersection(set(deals_insights_dict.keys())) and (first_intent or third_intent):
                    filtered_deals = deals_insights_dict["closed_won"]
                    termination_deals = list(filter(lambda x:x["opportunity_type"] == "Termination" and ((current_date - relativedelta(months=18)) <= x["last_modified_date"]), filtered_deals))
                    if not termination_deals:
                        box_val = 3
        except Exception as e:
            print("Error in get_box_type_value:\n", traceback.format_exc(),e)
        return box_val, sfdeals_stage_info, sfdc_product_names

    def blended_intent_operation(self,diary,erg_product):
        bi = {}
        selected_bi,category_priority = self.select_blended_intent(diary,erg_product)
        bi = self.order_blended_intent(selected_bi,category_priority)
        diary["selected_bi"] = selected_bi
        return bi

    def order_blended_intent(self,selected_bi,category_raw):
        bi = {}
        try:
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
            re_priority_category = []
            for x in category_raw:
                if x.keys() and x.keys()[0] not in re_priority_category:
                    re_priority_category.append(x.keys()[0])
            re_priority_category.reverse()
            selected_bi = sorted(selected_bi,key=lambda x: x["Weekly_Category"],reverse =True)
            priorities_bi = sorted(selected_bi,key=lambda x: (re_priority_intent.index(x["final_category"]), re_priority_category.index(x["intent_category"])), reverse=True)
            if priorities_bi:
                bi = priorities_bi[0]
        except Exception:
            print traceback.format_exc()
        return bi

    def select_blended_intent(self,diary,erg_product):
        product_name = erg_product["Product"]
        product_name = product_name.upper()
        segment = diary.get('icp_prediction',{}).get('icp_data',{}).get('segment','')
        product_list = diary["icp_prediction"]["blended_intent"]["intent_data"]
        category_prior_list = []
        final_list = []
        try:
            if segment.upper() in ["ENTERPRISE","SP","SERVICE PROVIDER","NEXT - GEN","GVS"]:
                if product_name in ["GSIP","IOT CONNECT","SIM CONNECT","MOVE"]:
                    list_1,category_prior_list = self.blendedProductHelper(product_list,str(product_name)+" PR1",category_prior_list,segment)
                    list_2,category_prior_list = self.blendedProductHelper(product_list,str(product_name)+" PR2",category_prior_list,segment)
                    final_list = list_1+list_2
                else:
                    final_list,category_prior_list = self.blendedProductHelper(product_list,str(product_name),category_prior_list,segment)
            elif segment.upper() in ["MES"]:
                final_list,category_prior_list = self.blendedProductHelper(product_list,str(product_name),category_prior_list,segment)
            else:
                print "No Segment Found!!"
        except Exception:
            print traceback.format_exc()
        return final_list,category_prior_list

    def blendedProductFilter(self,product_list,final_list,category,product_mapping_dict,category_prior_list,all_topic_flag,topic_num):
        topic = product_mapping_dict[topic_num]
        final_list = [d for d in product_list if str(d['intent_category']).lower()==str(category).lower()]
        if not all_topic_flag:
            final_list = [ d for d in final_list if str(d['intent_topic']).lower()==str(topic).lower()]
        category_prior_list.append({category:topic})

        return final_list,category_prior_list

    def blendedProductHelper(self,product_list,product_name,category_prior_list,segment):
        product_mapping_dict = self.blended_intent_map.get(product_name,{})
        all_topic_flag  = False
        final_list = []
        try:
            if product_mapping_dict:
                category = product_mapping_dict["Intent_Category"]

                if product_mapping_dict["Topic1"]=='':
                   topic_num = "Topic1"
                   all_topic_flag = True
                   final_list,category_prior_list = self.blendedProductFilter(product_list,final_list,category,product_mapping_dict,category_prior_list,all_topic_flag,topic_num)

                if not final_list and product_mapping_dict["Topic1"]!='':
                    topic_num = "Topic1"
                    final_list,category_prior_list = self.blendedProductFilter(product_list,final_list,category,product_mapping_dict,category_prior_list,all_topic_flag,topic_num)

                if not final_list and "Topic2" in product_mapping_dict:
                    topic_num = "Topic2"
                    final_list,category_prior_list = self.blendedProductFilter(product_list,final_list,category,product_mapping_dict,category_prior_list,all_topic_flag,topic_num)

                if not final_list and "Topic3" in product_mapping_dict:
                    topic_num = "Topic3"
                    final_list,category_prior_list = self.blendedProductFilter(product_list,final_list,category,product_mapping_dict,category_prior_list,all_topic_flag,topic_num)
            elif segment.upper()=="MES":
                category = "Media"
                list_topic = ['broadcast','content delivery network (cdn)','high definition (hd)','live streaming',
                              'managed video delivery','quad high definition (qhd)','rich media','television','television production',
                              'ultra high definition (uhd)']
                map(lambda d: d.update({'intent_category' : d['intent_category'].title()}),product_list)
                category_list = [d for d in product_list if str(d['intent_category'])==str(category)]
                category_prior_list.append({category:list_topic})
                final_list = [d for d in category_list if str(d["intent_topic"]).lower() in list_topic]
                final_list = sorted(final_list, key=lambda k: k['intent_topic'])

        except Exception:
            print traceback.format_exc()
        return final_list,category_prior_list

    def engagment_on_tcl_website(self,diary,blended_intent_data,status):
        engagment = "no"
        try:
            if blended_intent_data and "website_intent_count" in blended_intent_data:
                if float(str(blended_intent_data["website_intent_count"]) or 0):
                    engagment = "yes"
        except Exception:
            print traceback.format_exc()
        return engagment

    def engagment_on_other_website(self,diary,blended_intent_data,status):
        engagment = "no"
        try:
            if blended_intent_data and "b2b_intent_count" in blended_intent_data:
                if float(str(blended_intent_data["b2b_intent_count"]) or 0):
                    engagment = "yes"
        except Exception:
            print traceback.format_exc()
        return engagment

    def engagment_rating(self,icp_basic):
        value = 0
        icp_basic = dict(map(lambda x: (x["key"],x["value"]),icp_basic))
        # ORDER ::: account_engaging_above_threshold ==> degree_of_account's_focus ==> related_qualified_lead?
        engagement_mapping = {
            "No_Researching_No": 1,
            "No_Unestablished_Yes": 1,
            "No_Qualifying_No": 1,
            "Yes_Researching_No": 1,
            "Yes_Qualifying_No": 2,
            "No_Qualifying_Yes": 2,
            "Yes_Researching_Yes": 2,
            "No_Engaging_No": 2,
            "No_Focusing_No": 2,
            "No_Researching_Yes": 2,
            "Yes_Unestablished_Yes": 2,
            "Yes_Qualifying_Yes": 3,
            "No_Engaging_Yes": 3,
            "No_Focusing_Yes": 3,
            "Yes_Engaging_No": 3,
            "Yes_Focusing_No": 3,
            "Yes_Engaging_Yes": 3,
            "Yes_Focusing_Yes": 3
            }

        threshold_val = icp_basic["account_engaging_above_threshold"]
        lead_val = icp_basic["related_qualified_lead?"]

        intent_val = icp_basic["degree_of_account's_focus"].split(":")[0]
        if not intent_val: intent_val = "Unestablished"

        check_key = "_".join(map(lambda x:x.title(), [threshold_val, intent_val, lead_val]))
        value = engagement_mapping.get(check_key,0)
        return str(value)

    def return_icp_score(self,product_name, rulebase_score):
        score = 0
        icp_rules_score = {}
        #print erg_product
        try:
            k = rulebase_score.keys()
            k.sort()
            for ek in k:
                icp_rules_score.update(
                    dict(
                        map(
                            lambda (p,v):
                                (p,int(v)),
                            rulebase_score[ek].items()
                        )
                    )
                )
                ik = rulebase_score[ek].keys()
                # if "HQ" in ik and "Industry" in ik: print " Priority >> ",ek
                if ek == "1" and "HQ" in ik and "Industry" in ik and product_name not in ["GSIP"]:
                    rulebase_score[ek].pop("HQ")
                score += sum(map(lambda a: int(a or 0) ,rulebase_score[ek].values()))
        except Exception:
            print traceback.format_exc()
        return score,icp_rules_score

    def return_icp_star(self,erg_product,score):
        icp_fitment_value = "0"
        score = float(score)
        try:
            if score:
                if "icp_fitment" in erg_product:
                    for key,each in erg_product["icp_fitment"].items():
                        list_ = each.split('-')
                        if len(list_)==1 and '+' in list_[0]:
                            value = float(list_[0].split('+')[0])
                            if float(score)>=value:
                                icp_fitment_value = key
                        else:
                            value_1 = float(list_[0])
                            value_2 = float(list_[1])
                            if score>=value_1 and score<value_2:
                                icp_fitment_value = key
        except Exception:
            print traceback.format_exc()
        return icp_fitment_value

    def update_priority_weight(self,key,erg_product,rulebase_score):
        try:
            if erg_product[key]["weight"] in ['NA',"#NA"]:
                erg_product[key]["weight"] = ""
            if erg_product[key]["priority"] in ['NA',"#NA"]:
                erg_product[key]["priority"] = ""
            weight = int(erg_product[key]["weight"] or 0 )
            priority = str(int(erg_product[key]["priority"] or 0))
            rulebase_score.setdefault(priority,{})[key] = weight
        except Exception:
            print traceback.format_exc()

    def modify_blended_intent(self, diary, data_to_send):
        blended_intent = []
        try:
            intent_data = deepcopy(diary['icp_prediction']['blended_intent'])
            flat_intent_list = sum(sum([i.values() for i in intent_data["intent_data"].values()], []),[])
            for d in flat_intent_list:
                try:
                    if set(['Intent_Topic', 'Account_Name',  'Intent_Category', 'Final_Category']).issubset(set(d.keys())):
                        blended_intent.append({
                            'intent_topic': d["Intent_Topic"],
                            'account_name': d["Account_Name"],
                            'intent_category': d["Intent_Category"],
                            'final_category': d["Final_Category"],
                            'Weekly_Status' : d.get('Weekly_Status',{}),
                            'Weekly_Category' : int(bool(set(map(lambda s : s.strip().upper(), d.get('Weekly_Status',{}).values())).intersection(set(["Q","E"]))))
                        })
                except Exception as e:
                    print traceback.format_exc(), e

            diary['icp_prediction']['blended_intent']['intent_data'] = blended_intent
            if intent_data:
                data_to_send["blended_intent"] = intent_data
        except Exception as e:
            print "Error in modify_blended_intent:\n", traceback.format_exc(),e

    def generate_insights(self, diary, data_to_send):
        asmi_statements = []
        intent_insight = ""
        try:
            vendor_lob_mapping = {
                "Cloud & MHS":"Cloud and DC",
                "NWS":"Network Services",
                "Security":"MSS",
                "UCC":"UCC"
                }
            intent_cat_order = ["Engaging", "Focusing", "Qualifying", "Researching", "Unestablished"]
            segment = diary["icp_prediction"]["icp_data"].get("segment","").upper()
            icp_data = diary["icp_prediction"]["icp_data"]
            if segment in ["SERVICE PROVIDER"] and icp_data.get("suggested_products",{}) and icp_data.get("tier_sp","").upper() == "OTHERS":
                asmi_statements.append("In case the account is not an MNO, MOVE, MMX and Mobile Core are not recommended")
            if diary.get("response",{}) and data_to_send.get("propensity_grid_matrix",{}):
                threshold_value = str(1 if data_to_send["propensity_grid_matrix"]["y"] == 1 else 3)
                propensity_grid_data = deepcopy(diary.get("response",{}))
                for product_name, info in propensity_grid_data.items():
                    modified_info = {i['key']:i["value"] for i in info}
                    propensity_grid_data[product_name] = modified_info
                high_icp_products = dict(filter(lambda x:x[1].get("icp_fitment") == threshold_value, propensity_grid_data.items()))
                if high_icp_products:
                    valid_product = sorted(high_icp_products.items(), key=lambda x:int(x[1]['Engagment_rating']), reverse=True)[0]
                    valid_product_name, valid_product_dict = valid_product[0], valid_product[1]
                    product_lob = self.leads_lob_mapping.get(valid_product_name.strip().lower(),"")
                    intent_exists_products = dict(filter(lambda x:x[1].get("degree_of_account's_focus",""), high_icp_products.items()))
                    if intent_exists_products:
                        valid_product = sorted(intent_exists_products.items(), key=lambda x:(int(x[1]['Engagment_rating']), - intent_cat_order.index(x[1]["degree_of_account's_focus"].split(":")[0])), reverse=True)[0]
                        valid_product_name, valid_product_dict = valid_product[0], valid_product[1]
                        desc = " ".join(valid_product_dict["degree_of_account's_focus"].split(":")[1:]).strip().lower()
                        intent_insight = "{company_name} is a good candidate for {product_name} and the {intent_desc}".format(company_name=diary["sfdc_name"], product_name=str(valid_product_name), intent_desc=desc)
                        asmi_statements.append(intent_insight)

                    if valid_product_dict.get("related_qualified_lead?","") == "yes":
                        if intent_insight:
                            leads_insights = "We also see that there is a Marketing Qualified Lead interested in this product type."
                            asmi_statements.append(leads_insights)
                        elif product_lob:
                            leads_insights = "We see that there is a Marketing Qualified Lead interested in " + product_lob
                            asmi_statements.append(leads_insights)

                    vendor_lob = vendor_lob_mapping.get(product_lob, "")
                    if vendor_lob and diary.get("icp_prediction",{}).get("vendor_data",{}).get("vendor_data",{}).get(vendor_lob,{}):
                        accounts_data = diary["icp_prediction"]["vendor_data"]["vendor_data"][vendor_lob]
                        vendor_products = list(set(sum(map(lambda x:map(lambda y:y["product_name"], x["products_list"]), accounts_data['accounts_info']),[])))
                        vendor_insight = "{company_name} is currently using {product_names}.".format(company_name=diary["sfdc_name"], product_names=", ".join(vendor_products))
                        asmi_statements.append(vendor_insight)
        except Exception as e:
            print "Error in generate_insights:\n", traceback.format_exc(), e
        return asmi_statements

    def get_mql_data(self, diary, data_to_send):
        mql_data = {}
        valid_vars = ["Marketing Qualified Lead","Qualified"]
        salesforce_url = "https://eu9.salesforce.com/{id}"
        try:
            leads_data = diary["icp_prediction"]["leads"]
            qualified_leads = filter(lambda x:x.get("Status","") in valid_vars and x["Solution_Interested_In__c"], leads_data)
            for each in qualified_leads:
                solutions_list = each["Solution_Interested_In__c"].split(";")
                for lob_name in solutions_list:
                    person_dict = {
                        "name": each["Name"],
                        "link": salesforce_url.format(id=each["Id"][:-3])
                        }
                    mql_data.setdefault(lob_name,[]).append(person_dict)
        except Exception as e:
            print "Error in get_mql_data:\n", traceback.format_exc(), e
        return mql_data

    def add_overview_header(self, diary, data_to_send):
        overview_header = {}
        try:
            ordered_keys = ["description","website","industry","tier","employees","hq_country","hq_region","client_sites","global_footprint","geographic_presence","turnover_(mn)"]
            ignore_keys = ["class", "industry_type", "account_rtm", "summarized_description", "geographic_presence", "subsidiary", "duns", "cuid", "headquarter", "address"]
            icp_backend_keys = ["hq_region", "employees", "hq_country"]
            if diary['icp_prediction'].get('overview',{}):
                ordered_keys.extend([i for i in diary['icp_prediction']['overview'].keys() if i not in ordered_keys])
                overview_header = dict(filter(lambda x:x[0] not in ignore_keys, diary['icp_prediction']['overview'].items()))
                overview_header["turnover_(mn)"] = diary.get("icp_prediction", {}).get("icp_data",{}).get("turnover_mn","")
                for icp_key in icp_backend_keys:
                    if diary.get("icp_prediction", {}).get("icp_data",{}).get(icp_key,""):
                        overview_header[icp_key] = diary["icp_prediction"]["icp_data"][icp_key]

            overview_header = OrderedDict((k, overview_header.get(k)) for k in ordered_keys)
            overview_header = OrderedDict(filter(lambda x:x[1], overview_header.items()))
        except Exception as e:
            print "Error in add_overview_header:\n", traceback.format_exc(),e
        return overview_header

    def modify_data(self, data, matrix):
        modified_data = {}
        try:
            mapping = {
                "icp_fitment": "ICP Fit",
                "engagment_on_tcl_website": "Engagement on Tata Communications website",
                "engagment_on_other websites/journals/review portals": "Engagement on other Websites/ Journals/ Review portals",
                "degree_of_account's_focus":"Degree of Account's focus",
                "account_engaging_above_threshold": "Account engaging above relative threshold?",
                "related_qualified_lead?": "Related Qualified Lead?"
                }
            for product_name, info in data.items():
                modified_data[product_name] = {}
                tooltip_data = filter(lambda x:x['key'] not in ["icp_fitment","Engagment_rating","box_type"], info)
                tooltip_data = map(lambda x: dict(map(lambda y:(y[0],mapping.get(y[1],y[1])),x.items())),tooltip_data)
                tooltip_data = filter(lambda x:x.get("value",""), tooltip_data)
                icp_product_dict = {i["key"]:i["value"] for i in info}
                # icp_fit = filter(lambda x:x['key'] == "icp_fitment", info)[0]["value"]
                icp_fit = icp_product_dict["icp_fitment"]
                for i in tooltip_data:
                    if i.get("key","") != "Degree of Account's focus" and i.get("value","") and (isinstance(i["value"], str) or isinstance(i["value"], unicode)):
                        i["value"] = i["value"].title()
                modified_data[product_name]["tooltip_data"] = tooltip_data
                if matrix.get("y","") == 1:
                    modified_data[product_name]["icp_rating"] = "1"
                    modified_data[product_name]["color"] = "green" if icp_fit == "1" else "red"
                else:
                    modified_data[product_name]["icp_rating"] = icp_fit
                    modified_data[product_name]["box_type"] = icp_product_dict.get("box_type",0)

                # modified_data[product_name]["engagment_rating"] = filter(lambda x:x['key'] == "Engagment_rating", info)[0]["value"]
                modified_data[product_name]["engagment_rating"] = icp_product_dict["Engagment_rating"]
        except Exception as e:
            print "Error in modify_data:\n", traceback.format_exc(), e
        return modified_data

    def gen_response(self,diary,erg_product,star, score,icp_rules_score,applicable_rules):
        try:
            blended_category = {}
            sfdeals_stage_info = {}
            sfdc_product_names = []
            if diary["ASMI_FLOW_CALL"] or diary["MARKETING_VIEW_PAGE"]:
                blended_intent_data = self.blended_intent_operation(diary,erg_product)
                blended_category = self.blended_category_operation(blended_intent_data)
                diary["response"][erg_product["Product"]] = [
                    { "key":"icp_fitment", "value" : star},
                    { "key":"engagment_on_tcl_website","value" : blended_category["engagment_on_tcl_website"]},
                    { "key":"engagment_on_other websites/journals/review portals","value" : blended_category["engagment_on_other websites/journals/review portals"]},
                    { "key":"degree_of_account's_focus", "value" : re.sub(r'\(.*?\)','', blended_category["final_category"]).strip() + (": " + blended_category["description"] if blended_category["description"] else "")},
                    { "key":"account_engaging_above_threshold", "value": self.get_relative_threshold(diary, erg_product)},
                    { "key":"related_qualified_lead?", "value": self.related_qualified_opportunity_lead(diary, erg_product)},
                    { "key":"Product related content?", "value": self.get_product_content({},diary,{},[erg_product["Product"]]), "perform_operation" : "pop_up"},
                ]

                box_type_vals, sfdeals_stage_info, sfdc_product_names = self.get_box_type_value(diary, erg_product, icp_rules_score)
                diary["response"][erg_product["Product"]].extend([
                    {"key": "box_type", "value": box_type_vals},
                    {"key":"Engagment_rating","value": self.engagment_rating(diary["response"][erg_product["Product"]])}
                ])
                if blended_intent_data and blended_intent_data.get('Weekly_Status') and blended_category["engagment_on_tcl_website"].lower() != "yes":
                    week_status = map(lambda s : s.strip().upper(), blended_intent_data['Weekly_Status'].values())
                    diary["response"][erg_product["Product"]] = map(lambda d :
                        { "key": d["key"], "value" : "yes"}
                        if d["key"] == 'engagment_on_tcl_website' and bool("Q" in week_status or "E" in week_status)
                        else d,
                    diary["response"][erg_product["Product"]])
            if "No. Of users" in icp_rules_score:
                icp_rules_score["Employees"] = icp_rules_score["No. Of users"]
                del icp_rules_score["No. Of users"]
            diary["score_sheet"][erg_product["Product"]] = {
                "star" : star,
                "score" : score,
                "icp_rules_score" : icp_rules_score,
                "applicable_rule" : applicable_rules,
                "intent_status"  : blended_category.get("final_category","Unestablished"),
                "deals_info": sfdeals_stage_info,
                "sfdc_product_names": sfdc_product_names
            }
        except Exception:
            print traceback.format_exc()

    def missing_values(self,diary):
        if not diary["icp_prediction"]["icp_data"].get("turnover_mn"):
            diary["blank_accounts"].append("REVENUE")
        if not diary["icp_prediction"]["icp_data"]["employees"]:
            diary["blank_accounts"].append("EMPLOYEES")
        if not diary["icp_prediction"]["icp_data"].get("hq_region"):
            diary["blank_accounts"].append("HQ REGION")
        if not diary["icp_prediction"]["icp_data"].get("hq_country"):
            diary["blank_accounts"].append("HQ COUNTRY")
        if not float(diary["icp_prediction"]["icp_data"]["no_of_countries"] or 0):
            diary["blank_accounts"].append("GEO-LOCATIONS")
        if not diary["icp_prediction"]["icp_data"]["industry"]:
            diary["blank_accounts"].append("INDUSTRY")

    def get_data_requests(self, instant, data_to_send):
        print "\tCall sent to get data requests"
        try:
            data_to_send_ = json.loads(self.gm_client.submit_job('mongo_reader', json.dumps({
                "operation":"getPropensityDataRequests",
                "account_id": instant["sfdc_id"],
                "email_id": instant["email_id"],
                "user_type": instant.get("user_type","analyst"),
                "data_dict": data_to_send,
                }),background=False).result, object_pairs_hook=OrderedDict)
            if data_to_send_:
                # done to maintain the order of keys in data_to_send[product_content]
                if "product_content" in data_to_send:
                    temp = data_to_send['product_content']
                    data_to_send = data_to_send_
                    data_to_send['product_content'] = temp
                else:
                    data_to_send = data_to_send_
        except Exception:
            print traceback.format_exc()
        return data_to_send

    def storeInMongo(self,diary,data_to_send):
        if diary["ASMI_FLOW_CALL"] and not diary["icp_prediction"].get("icp_data",{}).get("default_structure",False):
            collection_name =  ["icp_fitment","icp_fitment_backend"]
        elif diary["ASMI_FLOW_CALL"]:
            collection_name = ["icp_fitment"]
        else:
            collection_name =  ["icp_fitment_backend_inprogress"]
        try:
            data_to_mongo = {
                "operation" : "storeIcpData",
                "collection_name" : collection_name,
                "sfdc_name" :  diary["sfdc_name"],
                "sfdc_id" : diary["sfdc_id"],
                "response" : data_to_send,
                "score_sheet" : diary["score_sheet"],
                "execution_type" : diary["execution_type"],
                "icp_data" : diary["icp_prediction"]["icp_data"],
                "region" : diary["icp_prediction"]["icp_data"]["hq_region"],
                "segment" : diary["icp_prediction"]["icp_data"].get("segment",""),
                "raw_data" : {
                    "blended_intent" : diary['icp_prediction'].get('blended_intent',{"intent_data" : {}})
                },
                "crawl_timestamp" : int(time.time()*1000)
            }
            stored_data = json.loads(self.gm_client.submit_job('mongo_writer', json.dumps(data_to_mongo),background = False).result)
            if not stored_data:
                print ("FAILED TO SAVE IN MONGO")
        except Exception:
            print traceback.format_exc()

    def save_blank_icp_fitment_account(self,diary):
        try:
            collection_name = ["icp_fitment_not_calculated_account"]
            data_to_mongo = {
                "operation" : "storeIcpData",
                "collection_name" : collection_name,
                "sfdc_id" : diary["sfdc_id"],
                "sfdc_name": diary["sfdc_name"],
                "icp_prediction" : diary["icp_prediction"],
                "execution_type" : diary["execution_type"],
                "crawl_timestamp" : int(time.time()*1000)
            }
            stored_data = json.loads(self.gm_client.submit_job('mongo_writer', json.dumps(data_to_mongo),background = False).result)
            if not stored_data:
                print ("FAILED TO SAVE IN MONGO")
        except Exception:
            exception_import_pdb(diary,"save_blank_icp_fitment_account")

    def storeAsmiDataInMongo(self,diary,sources):
        exclude=["blended_intent","vendor_data"]
        try:
            if diary["icp_prediction"]["icp_data"]["account_id"]:
                data_to_mongo = {
                    "operation" : "storeIcpData",
                    "collection_name" : "icp_asmi_data",
                    "sfdc_name" :  diary["sfdc_name"],
                    "sfdc_id" : diary["sfdc_id"],
                    "account_id" : diary["icp_prediction"]["icp_data"]["account_id"],
                    "crawl_timestamp" : int(time.time()*1000),
                    "asmi_data":{k:diary.get('icp_prediction',{}).get(k,{}) for k in sources if k not in exclude}
                }
                stored_data = json.loads(self.gm_client.submit_job('mongo_writer', json.dumps(data_to_mongo),background = False).result)
                if not stored_data:
                    print ("FAILED TO SAVE IN MONGO")
            else:
                print ("ACCOUNT ID MISSING : NOT SAVED ASMI DATA IN MONGO")

        except Exception:
            print traceback.format_exc()

    def add_grid_insight(self, diary):
        grid_insight = []
        try:
            segment = diary["icp_prediction"]["icp_data"].get("segment","").upper()
            icp_data = diary["icp_prediction"]["icp_data"]
            if segment in ["SERVICE PROVIDER"] and not icp_data.get("given_rule",{}) and icp_data.get("tier_sp","").upper() == "OTHERS":
                grid_insight.append("In case the account is not an MNO, MOVE, MMX and Mobile Core are not recommended")
        except Exception as e:
            print "Error in add_grid_insight:\n", traceback.format_exc(), e
        return grid_insight

    def coverage_task(self,instant,diary):
        try:
            coverage_data = {
                'query': instant.get('query', instant["sfdc_name"]),
                'company_id': instant["company_id"],
                "company_name": instant["company_name"],
                'tab': 'icp_fitment',
                'data_status': True,  #need to replace it with actual check
                'channel': "icp_prediction",
                'source_file_name': "",
                'sfdc_id': instant["sfdc_id"],
                'sfdc_name': instant["sfdc_name"],
                'user_id': instant['user_id'],
                'email_id': instant['email_id'],
                'coverage_unique_id': instant['coverage_unique_id']
                }
            # print json.dumps(coverage_data,indent=4)
            self.gm_client.submit_job('tata_coverage_mongo_operations', json.dumps(coverage_data), background=True)
        except Exception:
            print traceback.format_exc()

    def get_product_content(self ,instant,diary ,data_to_send,values_to_search):
        """Output format:
         data_to_send[product_content] = { data : [{ ASMI:'',
                                                    Product categories:'',
                                                    Official Spots:'',
                                                    Access Links:'',
                                                    Customer Ready Mailers: ''
                                                    }],
                                            filter: { ASMI:[],
                                                    Product categories:[],
                                                    Official Spots:[]
                                                    }
                                            }
        """
        # both data anf filter are OrderedDict

        status = "No"
        data_to_send["product_content"] = {}
        call_type = diary.get("icp_product_content_grid","")
        product_name = instant.get("product_name","")
        if call_type == "product content grid": values_to_search = [product_name]
        values_to_send = [self.product_content_map[each] for each in values_to_search if each in self.product_content_map]
        if values_to_send:
            filter_dict = OrderedDict()
            mongo_data = json.loads(self.gm_client.submit_job('mongo_reader', json.dumps({
                "operation":"getFilteredProducts",
                "ASMI": list(set(instant.get("filters",{}).get("Product",[]))),
                "Product Categories": list(set(instant.get("filters",{}).get("Product Category",[]))),
                "Official spots": list(set(instant.get("filters",{}).get("Official Spot",[]))),
                "values_to_search": values_to_send
            }),background=False).result)

            filter_dict["Product"] =  mongo_data["filter"]["asmi"]
            filter_dict["Product Category"] = mongo_data["filter"]["prod_category"]
            filter_dict["Official Spot"] = mongo_data["filter"]["spots"]
            if call_type == "product content grid" : filter_dict = {}
            data_to_send["product_content"]["filter"] = filter_dict
            if mongo_data["data"]:
                temp_list = []
                for each in mongo_data["data"]:
                    temp = OrderedDict()
                    temp["Product"] = each["ASMI"]
                    temp["Product Category"] = each["Product Categories"]
                    temp["Official Spot"] = each["Official spots"]
                    temp["Access Link"] = each["Access links"]
                    temp["Customer Ready Mailer"] = each["Customer Ready Mailers"]
                    temp_list.append(temp)
                data_to_send["product_content"]["data"] = temp_list
            if mongo_data["status"] : status = "Yes"
            if "widget" in diary  and mongo_data["data"]: diary["widget"].extend(["product_content"])
        return status

    def get_research_ppt_data(self,diary):
        response = json.loads(self.io_requests.requestHandlerGET("tata_reserach", "https://tataresearchstag.lightinfosys.com/asmi/get_requests", params={"account_id" : diary["sfdc_id"], "requester_email": diary['email_id']})[-1])
        if response and response["status"] == 200:
            return  {"data" : response["data"]}
        return {"data":[]}

class ICP_RULES_HELPER(object):
    def __init__(self):
        super(ICP_RULES_HELPER, self).__init__()
        with open('geographic/tata_region_mapping.json') as file:
            self.regionMapping = json.loads(file.read())

    def is_sp_teleco_account(self,diary):
        if diary["icp_prediction"]["icp_data"]["industry"] and not self.industry_match_status(diary,{"Industry":{"condition" : ["Telecom"]}}):
            return False
        return True

    def is_location_blank(self,location):
        return not bool(float(location.replace("+","") or 0))

    def mergeGeoData(self, diary):
        try:
            if diary["icp_prediction"].get("geography"):
                comp_dict = deepcopy(diary["icp_prediction"]["icp_data"])
                comp_dict['no_of_countries'] = str(diary["icp_prediction"]["geography"].get('total_countries_count',0))
                comp_dict['total_no_of_offices'] = str(diary["icp_prediction"]["geography"].get('total_offices_count',0))
                mecca = nordics = north_america = south_america = rest_of_apac = rest_of_europe = 0

                for key,values in diary["icp_prediction"]["geography"].get('region_count_dict',{}).items():
                    key = str(key).lower()
                    if key != 'other':
                        if key in ['africa', 'mecca']:
                            mecca += values
                        elif key == "india":
                            comp_dict['no_of_offices_in_india'] = str(values)
                        else: comp_dict[key+'_region_presence_no_of_offices'] = str(values)

                for keys, value in diary["icp_prediction"]["geography"].get('country_count_dict',{}).items():
                    keys = str(keys).lower()
                    if(keys == 'australia' or keys == 'france' or keys == 'germany' or keys == 'hong kong' or keys == 'japan' or keys == 'singapore'):
                        if keys == 'hong kong' : keys = "hongkong" ##IMPORTANT
                        comp_dict['no_of_offices_in_'+keys.replace(' ', '')] = str(value)
                    if keys == "united kingdom":
                        comp_dict['no_of_offices_in_uk'] = str(value)
                    if keys in ["sweden", "norway", "finland", "denmark", "iceland"]:
                        nordics += value
                    if keys in ["canada", "united states"]:
                        north_america += value
                    if keys in self.regionMapping['americas'] and keys not in ["canada", "united states"]:
                        south_america += value
                    if keys in self.regionMapping['apac'] and keys not in ["australia", "hong kong","hongkong", "india", "japan", "singapore"]:
                        rest_of_apac += value
                    if keys in self.regionMapping['europe'] and keys not in ["france", "germany", "united kingdom", "sweden", "norway", "finland", "denmark", "iceland"]:
                        rest_of_europe += value

                if mecca > 0:
                    comp_dict['no_of_offices_in_mecaa_region'] = str(mecca)
                if nordics > 0:
                    comp_dict['no_of_offices_in_nordics'] = str(nordics)
                if north_america > 0:
                    comp_dict['no_of_offices_in_north_america'] = str(north_america)
                if south_america > 0:
                    comp_dict['no_of_offices_in_south_america'] = str(south_america)
                if rest_of_europe > 0:
                    comp_dict['no_of_offices_in_rest_of_europe'] = str(rest_of_europe)
                if rest_of_apac > 0:
                    comp_dict['no_of_offices_in_rest_of_apac'] = str(rest_of_apac)

                diary["icp_prediction"]["icp_data"] = comp_dict
        except Exception:
            print "MISSED TO MERGE GEO DATA"
            print traceback.format_exc()

    def modify_icp_data(self,diary):
        if not diary["icp_prediction"]["icp_data"]["turnover_mn"] and diary["icp_prediction"].get("finance",{}).get("value"):
            diary["icp_prediction"]["icp_data"]["turnover_mn"] = diary["icp_prediction"]["finance"]["value"]
            print "UPDATED REVENUE"
        if not diary["icp_prediction"]["icp_data"]["employees"] and diary["icp_prediction"].get("overview",{}).get("employees"):
            employees = str(diary["icp_prediction"]["overview"]["employees"])
            try:
                if isinstance(employees,unicode):
                    employees = employees.encode('ascii', 'ignore').decode('ascii')
                else:
                    employees = str(employees)
                employees = re.sub(r'(\[|{|\().*?(\]|}|\))','',employees)
                employees = re.sub(r'[^\d\.\+\-]','',employees)
            except Exception:
                print traceback.format_exc()
            diary["icp_prediction"]["icp_data"]["employees"] = employees
            print "UPDATED EMPLOYEES"
        if not diary["icp_prediction"]["icp_data"]["hq_region"] and diary["icp_prediction"].get("overview",{}).get("hq_region"):
            diary["icp_prediction"]["icp_data"]["hq_region"] = str(diary["icp_prediction"]["overview"]["hq_region"])
            print "UPDATED HQ REGION"
        if not diary["icp_prediction"]["icp_data"]["hq_country"] and diary["icp_prediction"].get("overview",{}).get("hq_country"):
            diary["icp_prediction"]["icp_data"]["hq_country"] = str(diary["icp_prediction"]["overview"]["hq_country"])
            print "UPDATED HQ COUNTRY"
        if self.is_location_blank(diary["icp_prediction"]["icp_data"]["total_no_of_offices"]) and self.is_location_blank(diary["icp_prediction"]["icp_data"]["no_of_countries"]):
            self.mergeGeoData(diary)
            print "UPDATED GEO-LOCATIONS"
        if not diary["icp_prediction"]["icp_data"]["industry"] and diary["icp_prediction"].get("overview",{}).get("industry"):
            diary["icp_prediction"]["icp_data"]["industry"] = str(diary["icp_prediction"]["overview"]["industry"])
            print "UPDATED INDUSTRY"
        if diary["icp_prediction"]["icp_data"].get("default_structure") and diary["icp_prediction"]["icp_data"]["industry"] and not self.industry_match_status(diary,{"Industry":{"condition" : ["Telecom"]}}):
            diary["icp_prediction"]["icp_data"]["segment"] = "Enterprise"   #IF Account not in ICP Sheet and its Industry not a Telecom then apply Enterprise rule on It
            print "LETS CONSIDER IT IS AS ENTERPRISE"
        for k,v in diary["icp_prediction"]["icp_data"].items():
            try:
                if k not in ["account_id",'account_name','suggested_products'] and not any([isinstance(v,list),isinstance(v,dict),isinstance(v,int),isinstance(v,float)]):
                    if re.match(r'^-$', v.strip(), flags=re.I):
                        diary["icp_prediction"]["icp_data"][k] = re.sub(r'^-$', '', v.strip(), flags=re.I)
                    if re.match(r'^N\/?A$', v.strip(), flags=re.I):
                        diary["icp_prediction"]["icp_data"][k] = re.sub(r'^N\/?A$', '', v.strip(), flags=re.I)
            except Exception:
                exception_import_pdb(diary,"MODIFY_ICP_DATA")
        #VERY IMPOTANT
        self.generate_location_wise_count(diary)

    def rulesExtractor(self,erg_product):
        rules_to_check = []
        blank_conditions = []
        key_map_dict ={
            'Estate':'Estate',
            'Global footprint':'Global_footprint',
            'Industry':'Industry',
            'HQ':'HQ',
            'No. Of users':'Employees',
            'Ideal sites network':'Ideal_sites_network',
            'Enterprise Type':'Enterprise_type',
            'Revenue': 'Revenue'
        }
        try:
            for key,values in erg_product.items():
                if isinstance(values,dict) and key not in ["icp_fitment","No. of seats"]:# and key in ['Estate']:
                    if "condition" in values and not values["condition"] and "applicable" in values and values["applicable"]:
                         blank_conditions.append(key_map_dict[key])
                    if "condition" in values and values["condition"] and "applicable" in values and values["applicable"]:
                        rules_to_check.append(key_map_dict[key])

        except Exception as e:
            print traceback.format_exc(),e
        return rules_to_check,blank_conditions

    def get_columns_values(self,diary,columns,parent_key):
        '''parent_key may be
        icp_data,region_wise_count,
        region_wise_percentages etc'''
        return map(lambda c: diary["icp_prediction"][parent_key][c],columns)

    def addition_on_location(self,diary,columns,parent_key):
        added_value = "0"
        columns_values = self.get_columns_values(diary,columns,parent_key)
        columns_values_with_plus_sum = sum(map(lambda c: int(float(c.replace("+","") or 0)), filter(lambda c: c.endswith("+"), columns_values)))
        columns_values_without_plus_sum = sum(map(lambda c: int(float(c or 0)), filter(lambda c: not c.endswith("+"), columns_values)))
        added_value = str(columns_values_without_plus_sum + columns_values_with_plus_sum)
        if columns_values_with_plus_sum and added_value: added_value += "+"
        # print (added_value, " : SUM OF :", columns_values)
        return added_value

    def percentage_calculation(self,numerature,denominator):
        numerature = float(numerature.replace("+","") or 0.0)
        denominator = float(denominator.replace("+","") or 0.0)
        if denominator:
            return str((numerature/denominator)* 100)
        return str(0.0)

    def compare_or_increase_total_no_off(self,off_sum,total_off,update_total_offices,operation):
        response = ""
        total_off_num = int(float(total_off.replace("+","") or 0))
        off_sum_num = int(float(off_sum.replace("+","") or 0))
        total_off_plus = total_off.endswith("+")
        off_sum_plus = off_sum.endswith("+")
        if update_total_offices:
            response = "0"
            if total_off_num<off_sum_num and total_off_plus:
                print ("SHEET ERROR BUT HANDLING BY INCREASING TOTAL NUMBER OF OFFICES EXPLICITY BEACAUSE TOTAL NUMBER OF OFFICES CONTAIN +")
                response = str(off_sum_num)
            elif total_off_num<off_sum_num and not total_off_plus:
                print ("SHEET ERROR BUT HANDLING BY INCREASING TOTAL NUMBER OF OFFICES EXPLICITY BEACAUSE TOTAL NUMBER OF OFFICES SHOULD BE GREATER THAN SUM OF ALL OFFICES")
                response = str(off_sum_num)
            else:
                response = str(total_off_num)
            if total_off_plus and response != "0":
                response += "+"
        else:
            response = False
            if operation == "==":
                rule_1 = bool(off_sum_num == total_off_num)
                rule_2 = bool(total_off_plus and off_sum_plus)
                rule_3 = bool(off_sum_num > total_off_num and total_off_plus)
                rule_4 = bool(off_sum_num < total_off_num and off_sum_plus)
                if  rule_1 or rule_2 or rule_3 or rule_4:
                    response = True
            elif operation == ">=" or operation == ">":
                rule_1 = bool(off_sum_num >= total_off_num) if operation == ">=" else bool(off_sum_num > total_off_num)
                rule_2 = bool(off_sum_plus and total_off_plus)
                rule_3 = bool(off_sum_plus and not total_off_plus)
                if rule_1 or rule_2 or rule_3:
                    response = True
            elif operation == "<=" or operation == "<":
                rule_1 = bool(off_sum_num <= total_off_num) if operation == "<=" else bool(off_sum_num < total_off_num)
                rule_2 = bool(off_sum_plus and total_off_plus)
                rule_3 = bool(not off_sum_plus and total_off_plus)
                if rule_1 or rule_2 or rule_3:
                    response = True
            # print (off_sum,operation, total_off," :::: ",response)
        return response

    def generate_location_wise_count(self,diary):
        diary["icp_prediction"]["country_wise_count"] = {
            "usa"          : self.addition_on_location(diary,['no_of_offices_in_north_america'],"icp_data"),
            "uk"           : self.addition_on_location(diary,['no_of_offices_in_uk'],"icp_data"),
            "germany"      : self.addition_on_location(diary,['no_of_offices_in_germany'],"icp_data"),
            "japan"        : self.addition_on_location(diary,['no_of_offices_in_japan'],"icp_data"),
            "france"       : self.addition_on_location(diary,['no_of_offices_in_france'],"icp_data"),
            "india"        : self.addition_on_location(diary,['no_of_offices_in_india'],"icp_data"),
            "hong kong"    : self.addition_on_location(diary,['no_of_offices_in_hongkong'],"icp_data"),
            "australia"    : self.addition_on_location(diary,['no_of_offices_in_australia'],"icp_data"),
            "singapore"    : self.addition_on_location(diary,['no_of_offices_in_singapore'],"icp_data"),
            "rest_americas": self.addition_on_location(diary,['no_of_offices_in_south_america'],"icp_data"),
            "rest_apac"    : self.addition_on_location(diary,['no_of_offices_in_rest_of_apac'],"icp_data"),
            "rest_europe"  : self.addition_on_location(diary,['no_of_offices_in_rest_of_europe'],"icp_data"),
            "rest_mecca"   : self.addition_on_location(diary,['no_of_offices_in_mecaa_region'],"icp_data"),
            "north america": self.addition_on_location(diary,['no_of_offices_in_north_america'],"icp_data"),
            # "us"           : addition_on_location(diary,['no_of_offices_in_north_america'],"icp_data"),
            # "hongkong"     : addition_on_location(diary,['no_of_offices_in_hongkong'],"icp_data") ,
            "south america": self.addition_on_location(diary,['no_of_offices_in_south_america'],"icp_data"),
        }
        diary["icp_prediction"]["region_wise_count"] = {
            "apac"    : self.addition_on_location(diary,['no_of_offices_in_singapore','no_of_offices_in_hongkong',
                            'no_of_offices_in_australia','no_of_offices_in_japan',
                            'no_of_offices_in_rest_of_apac'],"icp_data"),
            "europe"  : self.addition_on_location(diary,['no_of_offices_in_france','no_of_offices_in_uk',
                            'no_of_offices_in_germany','no_of_offices_in_nordics',
                            'no_of_offices_in_rest_of_europe'],"icp_data"),
            "americas": self.addition_on_location(diary,['no_of_offices_in_south_america',
                            'no_of_offices_in_north_america'],"icp_data"),
            "mecca"   : self.addition_on_location(diary,['no_of_offices_in_mecaa_region'],"icp_data"),
            "india"   : self.addition_on_location(diary,['no_of_offices_in_india'],"icp_data")
        }
        #IMPORTANT
        total_offices_ = diary["icp_prediction"]["icp_data"]["total_no_of_offices"]
        off_sum        = self.addition_on_location(diary,['india','apac','americas','europe','mecca'],"region_wise_count")
        total_offices  = self.compare_or_increase_total_no_off(off_sum,total_offices_,True,"")
        diary["icp_prediction"]["updated_total_offices"] = total_offices
        diary["icp_prediction"]["region_wise_offices_sum"] = off_sum

        diary["icp_prediction"]["region_wise_percentage"] = {
            "apac"    :  self.percentage_calculation(diary["icp_prediction"]["region_wise_count"]["apac"],total_offices),
            "europe"  :  self.percentage_calculation(diary["icp_prediction"]["region_wise_count"]["europe"],total_offices),
            "americas":  self.percentage_calculation(diary["icp_prediction"]["region_wise_count"]["americas"],total_offices),
            "mecca"   :  self.percentage_calculation(diary["icp_prediction"]["region_wise_count"]["mecca"],total_offices),
            "india"   :  self.percentage_calculation(diary["icp_prediction"]["region_wise_count"]["india"],total_offices)
        }
        diary["icp_prediction"]["country_wise_percentage"] = {
            "uk"            :  self.percentage_calculation(diary["icp_prediction"]["icp_data"]["no_of_offices_in_uk"],total_offices),
            "germany"       :  self.percentage_calculation(diary["icp_prediction"]["icp_data"]["no_of_offices_in_germany"],total_offices),
            "japan"         :  self.percentage_calculation(diary["icp_prediction"]["icp_data"]["no_of_offices_in_japan"],total_offices),
            "france"        :  self.percentage_calculation(diary["icp_prediction"]["icp_data"]["no_of_offices_in_france"],total_offices),
            "india"         :  self.percentage_calculation(diary["icp_prediction"]["icp_data"]["no_of_offices_in_india"],total_offices),
            "hong kong"     :  self.percentage_calculation(diary["icp_prediction"]["icp_data"]["no_of_offices_in_hongkong"],total_offices),
            "australia"     :  self.percentage_calculation(diary["icp_prediction"]["icp_data"]["no_of_offices_in_australia"],total_offices),
            "singapore"     :  self.percentage_calculation(diary["icp_prediction"]["icp_data"]["no_of_offices_in_singapore"],total_offices),
            "north america":  self.percentage_calculation(diary["icp_prediction"]["icp_data"]["no_of_offices_in_north_america"],total_offices),
            "rest_americas" :  self.percentage_calculation(diary["icp_prediction"]["icp_data"]["no_of_offices_in_south_america"],total_offices),
            "rest_apac"     :  self.percentage_calculation(diary["icp_prediction"]["icp_data"]["no_of_offices_in_rest_of_apac"],total_offices),
            "rest_europe"   :  self.percentage_calculation(diary["icp_prediction"]["icp_data"]["no_of_offices_in_rest_of_europe"],total_offices),
            "rest_mecca"    :  self.percentage_calculation(diary["icp_prediction"]["icp_data"]["no_of_offices_in_mecaa_region"],total_offices)
        }
        # print json.dumps({
        #     "country_wise_count": diary["icp_prediction"]["country_wise_count"],
        #     "countries_count":diary["icp_prediction"]["icp_data"]["no_of_countries"],
        #     "offices_count":diary["icp_prediction"]["icp_data"]["total_no_of_offices"],
        #     "region_wise_count":diary["icp_prediction"]["region_wise_count"],
        #     "updated_total_offices":diary["icp_prediction"]["updated_total_offices"],
        #     "region_wise_offices_sum":diary["icp_prediction"]["region_wise_offices_sum"],
        #     "region_wise_percentage":diary["icp_prediction"]["region_wise_percentage"],
        #     "country_wise_percentage":diary["icp_prediction"]["country_wise_percentage"]
        # },indent = 3)

    def revenueConverter(self,first_value,first_format):
        try:
            if first_format=="B":
                if '.' in first_value:
                    f_ =  first_value.split('.')[0]
                    s_ =  first_value.split('.')[1]
                    if int(f_)== 0 and first_format=="B" and int(s_)<=9:
                        first_value = int(s_)*100
                        first_format = "M"
                    else:
                         first_value = int(1000*float(first_value))
                         first_format = "M"
                else:
                    first_value = int(1000*int(first_value))
                    first_format = "M"
        except Exception:
            print (traceback.format_exc())
        return int(float(first_value or 0)),first_format

    def revenueHelper(self,dict_from_list,dict_to_check):
        revenue_matched = False
        try:
            re_revenue_pattern = "(\$\s?((\d+)\.?(\d+)?)\s?(b|m)\s?\+?)\-?(\$?\s?(\d+)\s?(b|m)\s?\+?)?"
            value = dict_from_list['value']
            format_extracted = dict_to_check['format']
            value_extracted = dict_to_check['value']
            if '<' in value:
                re_pattern = '\s?(\d+)\.?(\d+)?\s?(b|m)'
                match = re.search(re_pattern,value,re.IGNORECASE)
                if match:
                    min_format = match.group(3).upper()
                    min_value,min_format = self.revenueConverter(match.group(1),min_format)
                    if (format_extracted==min_format):
                        if int(value_extracted)<=int(min_value):
                            revenue_matched = True

            elif '-' in value:
                match = re.search(re_revenue_pattern,value,re.IGNORECASE)
                if match:
                        first_format = str(match.group(5)).upper()
                        second_format = str(match.group(8)).upper()
                        first_value,first_format = self.revenueConverter(match.group(2),first_format)
                        second_value,second_format = self.revenueConverter(match.group(7),second_format)
                        if (format_extracted==second_format==first_format):
                            if '+' in value:
                                if (int(value_extracted)>second_value):
                                     if (int(value_extracted)>=first_value):
                                        revenue_matched = True
                                elif (first_value<=int(value_extracted) and int(value_extracted)<=second_value):
                                         revenue_matched = True
                            else:
                                if (first_value<=int(value_extracted) and int(value_extracted)<=second_value):
                                        revenue_matched = True
            elif '+' in value:
                match = re.search(re_revenue_pattern,value,re.IGNORECASE)
                if match:
                        min_format = match.group(5).upper()
                        min_value,min_format = self.revenueConverter(match.group(3),min_format)
                        if(format_extracted==min_format):
                                if int(value_extracted)>=int(min_value):
                                        revenue_matched = True
        except Exception:
            print (traceback.format_exc())

        return revenue_matched

    def get_range(self,number_list,operator,min_limit,max_limit):
        range_list = []
        if operator == ">":
            range_list = list(range(int(min(number_list)),max_limit))
        elif operator == "<":
            range_list = list(range(min_limit,int(max(number_list))+1))
        else:
            for index,e_number in enumerate(number_list):
                if str(e_number).strip().endswith("+"):
                    number_list[index] = int(re.findall(r"(\d+)",e_number)[0])
                    number_list.append(max_limit)
                else:
                    number_list[index] = int(e_number)
            if len(number_list)>1:
                range_list = list(range(min(number_list),max(number_list)+1))
            else:
                range_list = list(number_list)
        return range_list

    def getTierType(self, refDict):
        tierType = ''
        try:
            globalFlag = etFlag = False
            if refDict['global_250'] and refDict['global_250'].strip().lower() != 'no': globalFlag = True
            if refDict['et500_yes_no'] and refDict['et500_yes_no'].strip().lower() != 'no': etFlag = True
            if (globalFlag | etFlag):
                tierType = 'Tier 1'
            else:
                tierType = 'Tier 2/3'
        except Exception:
            exception_import_pdb(diary,"TIER MATCH")
        return tierType

    def regularExp(self, pattern, keyword, ops = None):
        try:
            operand = ''
            operator = '='
            region = ''
            try:
                m = re.search(pattern, keyword, flags=re.I)
                result = list(m.groups())
            except Exception:
                result  = []
            if(ops == 'ideal_sites'):
                return [int(x or 0) for x in result] if result else []
            elif(ops == 'enterprise_rule'):
                return result
            else:
                if len(result) == 2:
                    if result[0] != None:
                        operand = result[0]
                    if result[1]:
                        region = result[1]
                elif len(result) > 2:
                    if result[0] != None:
                        operand = result[0]
                    if result[1] != None:
                        operator = '>'
                    if result[2]:
                        region = result[2]
        except Exception:
            print (traceback.format_exc())
        return int(operand or 0), operator, region

    def hq_interface(self,diary,erg_product,rulebase_score):
        erg_product["HQ"]["condition"] = filter(lambda x: x not in ["","NA","N/A",None], erg_product["HQ"]["condition"])
        if self.hq_match_status(diary,erg_product):
            self.update_priority_weight("HQ",erg_product,rulebase_score)

    def industry_interface(self,diary,erg_product,rulebase_score):
        erg_product["Industry"]["condition"] = filter(lambda x: x not in ["","NA","N/A"], erg_product["Industry"]["condition"])
        if self.industry_match_status(diary,erg_product):
            self.update_priority_weight("Industry",erg_product,rulebase_score)

    def gf_interface(self,diary,erg_product,rulebase_score):
        erg_product["Global footprint"]["condition"] = filter(lambda x: x not in ["","NA","N/A"], erg_product["Global footprint"]["condition"])
        if self.global_footprint_match_status(diary,erg_product):
            self.update_priority_weight("Global footprint",erg_product,rulebase_score)

    def estate_interface(self,diary,erg_product,rulebase_score):
        if self.estate_match_status(diary,erg_product):
            self.update_priority_weight("Estate",erg_product,rulebase_score)

    def isn_interface(self,diary,erg_product,rulebase_score):
        erg_product["Ideal sites network"]["condition"] = filter(lambda x: x not in ["","NA","N/A"], erg_product["Ideal sites network"]["condition"])
        if self.ideal_sites_network_match_status(diary,erg_product):
            self.update_priority_weight("Ideal sites network",erg_product,rulebase_score)

    def employees_interface(self,diary,erg_product,rulebase_score):
        if diary["icp_prediction"]["icp_data"]["employees"] and self.no_of_users_match_status(diary,erg_product):
            self.update_priority_weight("No. Of users",erg_product,rulebase_score)

    def revenue_interface(self,diary,erg_product,rulebase_score):
        erg_product["Revenue"]["condition"] = filter(lambda x: x not in ["","NA","N/A"], erg_product["Revenue"]["condition"])
        if diary["icp_prediction"]["icp_data"]["turnover_mn"] and self.revenue_match_status(diary,erg_product):
            self.update_priority_weight("Revenue",erg_product,rulebase_score)

    def et_interface(self,diary,erg_product,rulebase_score):
        erg_product["Enterprise Type"]["condition"] = filter(lambda x: x not in ["","NA","N/A"], erg_product["Enterprise Type"]["condition"])
        if self.enterprise_type_match_status(diary,erg_product):
            self.update_priority_weight("Enterprise Type",erg_product,rulebase_score)

class ICP_RULES(object):
    def __init__(self):
        super(ICP_RULES, self).__init__()
        with open('propensity/data/country_code_mapped.json') as c_code:
            self.country_codes = json.load(c_code)
        self.mapping_industry = {
            "Information Technology": ["IT", "it consultant", "it/ites/telecom", "computer software","information technology/telecom"],
            "IT Enabled Services (ITES)": ["ITES", "ITes", "IT Enabled Services", "IT Enabled Services (ITeS)", "it/ites/telecom", "it services"],
            "Manufacturing": ["Mfg", "mfg", "manufacturing - non-durables", "manufacturing - durables","hi-tech manufacturing"],
            "Government": ["Govt/PSU", "Govt", "PSU"],
            "Media and Entertainment": ["Media & Entertainment", "Media", "Entertainment", "media and entertainment services", "mes"],
            "Construction, Infrastructure & Real Estate": ["Infrastructure and Real Estate", "Infrastructure & Real Estate", "Infrastructure", "Real Estate", "Construction"],
            "Telecom": ["Telco", "Telcos", "communications", "telecommunications", "it/ites/telecom", "telecom / communication services","information technology/telecom"],
            "Education": ["edu"],
            "Financial": ["Finance", "financial services", "banking", "insurance", "banking & financial services","bfsi"],
            "Trade Reatail & Logistics": ["Trade Retail & Logistics", "T&L", "Trade Retail and Logistics", "trade, retail, logistics"],
            "Utility": ["Utilities", "engineering company / utility", "engineering", "energy / utilities"],
            "Hospitality & Travel": ["Hospitality and Travel", "Hospitality & Travel", "Hospitality", "Travel"],
            "Oil & Gas": ["Oil and Gas", "Oil", "Gas"],
            "Healthcare & Pharma": ["Healthcare", "Healthcare and Pharma", "Pharma", "Healthcare & Pharma", "Healthcare Pharma", "Healthcare companies",
                                                            "pharmaceuticals", "health insurance", "hospitals / health care", "medical devices"],
            "Mfg Automation": ["Mfg Automation", "Manufacturing Automation", "Automation"],
            "Professional": ["Professional Services", "Professional"],
            "E-commerce": ["E-commerce", "e-commerce", "e commerce", "ecommerce"],
            "Associations, Clubs & Membership": ["Associations, Clubs and Membership", "Associations", "Clubs and Membership", "Clubs & Membership", "Clubs",
                                                                                        "Membership", "Associations,Clubs and Membership"],
            "Conglomerates": ["Conglomerate", "Conglomerates"],
            "Logistics": ["Logistics", "Trade Retail and Logistics", "Trade Retail & Logistics"],
            "Design at Offshore locations": ["Design", "Design at Offshore locations"],
            "Construction, Infrastructure & Real Sites": ["Construction", "Construction Infrastructure & Real Sites", "Infrastructure", "Real Sites",
                                                                                                        "Infrastructure & Real Sites", "Infrastructure and Real Sites", "Infrastructure", "Real Sites", "construction / engineering"],
            "Service": ["Services","si"],
            "Transportation & Logistics": ["transportation and logistics", "logistics / transportation", "Logistics", "Transportation", "transport and logistics"]
        }
        self.segment_map_dict = {
            "ent":"Enterprise",
            "sp":"Service Provider",
            "sps":"Service Provider",
            "csps":"CSPs",
            "ott/ota providers":"OTT/OTA providers",
        }
        print ("LOADED ICP_RULES")

    def right_to_play_match_status(self,diary,instant):
        pass

    def region_match_status(self,diary,erg_product):
        matched_region =  False
        try:
            region_rec = erg_product["Region"]
            region_check = diary["icp_prediction"]["icp_data"]["hq_region"]
            if region_rec .lower() == region_check.lower():
                matched_region = True
            elif region_rec.lower() =="mecca" and region_check.lower() =="mecaa":
                diary["icp_prediction"]["icp_data"]["hq_region"] = "MECCA"
                matched_region = True

        except Exception:
            exception_import_pdb(diary,"REGION MATCH")
        return matched_region

    def industry_match_status(self,diary,erg_product):
        result = False
        # print "--->Industry "
        try:
            icp_ind = diary["icp_prediction"]["icp_data"]["industry"]
            rule_ind = erg_product["Industry"]["condition"]
            icp_ind = icp_ind.lower()
            rule_ind = [ind.lower() for ind in rule_ind]
            if icp_ind in rule_ind:
                result = True
            else:
                for key,values in self.mapping_industry.items():
                    values = [ind.lower() for ind in values]
                    if (icp_ind == key.lower() or icp_ind in values) and (key.lower() in rule_ind or set(rule_ind).intersection(set(values)) ):
                        result = True
                        break
        except Exception:
            exception_import_pdb(diary,"INDUSTRY MATCH")
        return result

    def hq_match_status(self,diary,erg_product):
        matched = False
        # print "--->HQ"
        try:
            HQ_list = erg_product["HQ"]["condition"]
            country_code = ''
            country_name = diary["icp_prediction"]["icp_data"]["hq_country"]
            country_name = country_name.title()
            DACH = ["CH","DE","AT"]
            Nordics = ["SE","NO","FI","DK","IS"]
            if 'DACH' in HQ_list:
                 for each in DACH:
                     HQ_list.append(each)

            if 'Nordics' in HQ_list:
                for each in Nordics:
                   HQ_list.append(each)

            if 'USA' in HQ_list:
                HQ_list[HQ_list.index('USA')]='US'

            if country_name in self.country_codes['country_code']:
                country_code = self.country_codes['country_code'][country_name]

            if country_code and (country_code.upper() in HQ_list):
                matched = True
        except Exception:
            exception_import_pdb(diary,"HQ MATCH")
        return matched

    def enterprise_type_match_status(self,diary,productRules):
        # print "--->Enterprise"
        EnterpriseRule = []
        try:
            refDict = dict(diary["icp_prediction"]["icp_data"])
            tierType = self.getTierType(refDict)
            EnterpriseRule = productRules['Enterprise Type']["condition"]
            if len(EnterpriseRule) == 1:
                if re.match(r'^-$', EnterpriseRule[0].strip(), flags=re.I): EnterpriseRule[0] = re.sub(r'^-$', '', EnterpriseRule[0].strip(), flags=re.I)
                if re.match(r'^N\/?A$', EnterpriseRule[0].strip(), flags=re.I): EnterpriseRule[0] = re.sub(r'^N\/?A$', '', EnterpriseRule[0].strip(), flags=re.I)
        except Exception:
            print traceback.format_exc()
        try:
            finalResult = []
            for rule in EnterpriseRule:
                rule = rule.strip()
                matched = False
                if(re.findall('^Tier\s?(\d{1})\/(\d{1})\/(\d{1})$', rule, flags=re.I)):
                    # print("Tier 1/2/3")
                    result = self.regularExp('(\d{1})\/(\d{1})\/(\d{1})', rule, 'enterprise_rule')
                    if tierType == 'Tier 2/3' or tierType == 'Tier '+str(result[0]):
                        matched = True
                elif(re.findall('^Tier\s?(\d{1})\s?&?\s?(\d{1}\/?\d{,1})$', rule, flags=re.I)):
                    # print("Tier 1 & 2/3") # "Tier 1 & 2/3", "Tier 1 & 2"
                    result = self.regularExp('(\d{1})\s?&?\s?(\d{1}\/?\d{,1})', rule, 'enterprise_rule')
                    if tierType == 'Tier '+str(result[0]) or tierType == 'Tier '+str(result[1]):
                        matched = True
                elif(re.findall('Tier\s?(\d{1}\/?\d{,1})\s?&?(and)?\s?(Tier)\s?(\d{,1}\/?\d{,1})\s?(.*)', rule, flags=re.I)):
                    # print("Both Tier 1 and Tier 2/3") # "Both Tier 1 and Tier 2/3", "Both Tier 1 and Tier 2/3 Global"
                    result = self.regularExp('(\d{1}\/?\d{,1})\s?&?(?:and)?\s?Tier\s?(\d{,1}\/?\d{,1})\s?(.*)', rule, 'enterprise_rule')
                    if tierType == 'Tier '+str(result[0]) or tierType == 'Tier '+str(result[1]):
                        if result[2]:
                            matched = bool(self.compare_or_increase_total_no_off(refDict['no_of_countries'],"1",False,">"))
                        else: matched = True
                elif(re.findall('^Tier\s?(\d{,1}\/?\d{,1}\/?\d{,1})\s?(?:with)(?:out)?\s?(?:non)?\s?(.+)$', rule, flags=re.I)):
                    # print("Tier 2/3 with non TopX SI") # "Tier 2/3 with non TopX SI"
                    result = self.regularExp('(\d{,1}\/?\d{,1}\/?\d{,1})\s?(?:with)(out)?\s?(non)?\s?(.+)', rule, 'enterprise_rule')
                    accountFlag = False
                    if result[1] or result[2]:
                        if 'Top X' != refDict['account_rtm'].strip(): accountFlag = True
                    elif 'Top X' == refDict['account_rtm'].strip(): accountFlag = True
                    if tierType == 'Tier '+str(result[0]) and accountFlag:
                        matched = True
                elif(re.findall('^Tier\s?(\d{,1}\/?\d{,1}\/?\d{,1})\s?(.+)$', rule, flags=re.I)):
                    # "Tier 2/3 Multi National Company", "Tier 2/3 enterprises", "Tier 1 Global companies", "Tier 2/3 regional players"
                    # print("Tier 2/3 Multi National Company")
                    if rule == "Tier 2/3":
                        # print "Tier 2/3"
                        if tierType == 'Tier 2/3':
                            matched = True
                    else:
                        result = self.regularExp('(\d{1}\/?\d{,1}\/?\d{,1})\s?(.+)', rule, 'enterprise_rule',)
                        result[1] = result[1].lower()
                        if result[1].startswith('enterprise'):
                            matched = True
                        elif result[1].startswith('multi national') or result[1].startswith('global'):
                            if tierType == 'Tier '+str(result[0]) and bool(self.compare_or_increase_total_no_off(refDict['no_of_countries'],"1",False,">")):
                                matched = True
                        # elif result[1].startswith('regional'):
                        #     regionCount = int(refDict['americas_region_presence_no_of_offices'] or 0) + int(refDict['apac_region_presence_no_of_offices'] or 0) + int(refDict['europe_region_presence_no_of_offices'] or 0)
                        #     if tierType == 'Tier '+str(result[0]) and regionCount > 0:
                        #         matched = True
                elif(re.findall('Tier\s?(\d{,1}\/?\d{,1})', rule, flags=re.I)):
                    # print("Asset Tracking (Tier 2/3)") # "Asset Tracking (Tier 2/3)"
                    result = self.regularExp('(\d{1}\/?\d{,1}\/?\d{,1})', rule, 'enterprise_rule')
                    if tierType == 'Tier 2/3':
                        matched = True
                elif(re.search(r'MNC', rule, flags=re.I)):
                    # print("MNCs")
                    result = self.regularExp(r'(MNC)', rule, 'enterprise_rule')
                    if bool(self.compare_or_increase_total_no_off(refDict['no_of_countries'],"1",False,">")):
                        matched = True
                elif (re.search(r'Direct', rule, flags=re.I)) and refDict['account_rtm'].strip() == 'Direct':
                    matched = True
                # if not matched and str(rule) not in ["2-IOT Sol's Providers targeting the above sector", "3-SI targeting IOT solutions in above sectors", "Start with smaller companies in Fleet Management", "Transport", "Automotive", "Asset Tracking", "NA"]:
                #     print "R :",rule," :TP : ",tierType," :NO-C : ",refDict['no_of_countries']," :ID: ",diary["icp_prediction"]["icp_data"]["account_id"]
                finalResult.append(matched)
        except Exception as e:
            exception_import_pdb(diary,"ENTERPRISE MATCH")
        # print "Enterprise Status : ",   (any(finalResult))
        return any(finalResult)

    def global_footprint_match_status(self,diary,erg_product):
        matched = []
        '''[
            ">10 countries ",
            ">5 countries ",
            ">10 countries (ideally spread across North America, EU and AP) (Not applicable for IT/ITeS)",
            "Multi geography deployment preferred (US, EU, APAC) ",
            ">5 countries",
            "International",
            "<10 countries",
            "",
            "Sell- thru Telco partners offering services to their customers Regional MNC Enterprises with >10 countries incl US and EU ",
            "Domestic or International",
            ">10 countries (ideally spread across North America, EU and AP)",
            ">10 countries",
            ">2 regions",
            ">10 countries",
            ">5 countries",
            "Domestic & International",
            "Domestic",
            ">2 countries ",
            ">4 countries",
            "<10 countries",
            ">3 countries",
            ">2 regions"
        ]'''
        total_countries = diary["icp_prediction"]["icp_data"]['no_of_countries']
        if not self.is_location_blank(total_countries):
            for keyword in erg_product["Global footprint"]["condition"]:
                status = False
                try:
                    keyword = keyword.strip().lower()
                    operator = "<" if "<" in keyword else ">" if ">" in keyword else ""
                    number = ""
                    if keyword and re.compile(r"\s?\d+\s?").search(keyword):
                        number = str(re.compile(r"\s?\d+\s?").search(keyword).group())
                    dom_int = re.findall(r"\bdomestic\b|\binternational\b|\bmulti national\b|\bmulti geography\b",keyword,re.MULTILINE | re.IGNORECASE)
                    count_region = re.findall(r"\d*\bcountries\b|\bregion?s?\b",keyword,re.MULTILINE | re.IGNORECASE)
                    # countries = re.findall(r"(\beu\b|\bap\b|\bnorth america\b|\bus\b|\bapac\b)",keyword,re.MULTILINE | re.IGNORECASE)
                    if count_region and operator and number:
                        if ">" == operator:  operator = ">="
                        if "<" == operator:  operator = "<="
                        status = bool(self.compare_or_increase_total_no_off(total_countries,number,False,operator))
                    elif dom_int:
                        if "multi geography" in dom_int:
                           '''Check if there are offices in more than one India,
                           APAC, Europe, Americas and MECAA are regions.
                           Map the countries according to these regions
                           and then check if the company has offices in
                           more than one region'''
                           status = bool(len(filter(lambda c: not self.is_location_blank(diary["icp_prediction"]["region_wise_count"][c]), ["india","americas","europe","mecca","apac"])) > 1)
                        elif "domestic" in dom_int and len(dom_int)>1:
                           status = True
                        elif "domestic" in dom_int:
                            status = bool(self.compare_or_increase_total_no_off(total_countries,"1",False,"=="))
                        else:  #related to internation & multi national condition
                            status = bool(self.compare_or_increase_total_no_off(total_countries,"1",False,">"))
                    matched.append(status)
                except Exception:
                    exception_import_pdb(diary,"GLOBAL FOOTPRINT MATCH")
                # print "CONDITION : ", keyword ,"----> ",status, "----> ",total_countries
        return any(matched)

    def ideal_sites_network_match_status(self,diary,productRules):
        '''[
            "30-500",
            "EUROPRE -> India(+ other regions)",
            "India(Mumbai)",
            "30 - 300",
            "North America & APAC",
            "Singapore",
            "ME PoPs Europe(Marsellie)",
            "Asia and India sites",
            "Regional multi-country",
            "30+ sites",
            "5-100",
            "10+",
            "MECCA -> INDIA",
            "30+",
            "Europe & APAC",
            "MECCA -> EUROPE",
            "-10+",
            "APAC -> India(+ other regions)",
            "30-300",
            "Americas -> India(+ other regions)",
            "10-200",
            "5+"
        ]'''
        try:
            result = []
            u_total_offices = diary["icp_prediction"]["updated_total_offices"]
            no_of_countries = diary["icp_prediction"]["icp_data"]["no_of_countries"]
            for keyword in productRules["Ideal sites network"]["condition"]:
                status = False
                keyword = keyword.strip().lower()
                limit_less = True if "+" in keyword else False
                parameters = re.findall(r"\s?\d+\s?",keyword)
                dom_int = re.findall(r"\bdomestic\b|\binternational\b|\bmulti national\b|\bmulti-country\b",keyword,re.MULTILINE | re.IGNORECASE)
                specific_to_location = re.findall(r"\beurope\b|\bindia\b|\bmecca\b|\bapac\b|\bamericas\b|\bnorth america\b|\bsingapore\b",keyword, re.MULTILINE | re.IGNORECASE)
                region_to_remove = re.findall(r"\b(europe|mecca|apac|americas)\s+->",keyword, re.MULTILINE | re.IGNORECASE)
                if region_to_remove:
                    specific_to_location = list(set(specific_to_location) -set(region_to_remove))
                if specific_to_location:
                    for e_loc in specific_to_location:
                        if e_loc in diary["icp_prediction"]["country_wise_count"]:
                            status = not self.is_location_blank(diary["icp_prediction"]["country_wise_count"][e_loc])
                        elif e_loc in diary["icp_prediction"]["region_wise_count"]:
                            status = not self.is_location_blank(diary["icp_prediction"]["region_wise_count"][e_loc])
                        # else:
                        #     print "LOOKED ON THIS : LOCATION IS MISSING : ",e_loc
                        if status: break
                elif parameters:
                    if len(parameters) ==1 :
                        if limit_less:
                            parameters[0] += "+"
                            status = bool(self.compare_or_increase_total_no_off(u_total_offices,parameters[0],False,">="))
                        else:
                            status = bool(self.compare_or_increase_total_no_off(u_total_offices,parameters[0],False,"=="))
                    elif len(parameters) ==2 and not self.is_location_blank(u_total_offices) :
                        status =  bool(self.compare_or_increase_total_no_off(parameters[0], u_total_offices,False,"<=")) and bool(self.compare_or_increase_total_no_off(u_total_offices,parameters[1],False,"<="))
                elif dom_int and not self.is_location_blank(no_of_countries):
                    # status = bool(len(filter(lambda c:
                    #     not self.is_location_blank(diary["icp_prediction"]["country_wise_count"][c]),
                    #     ["india","singapore","north america","uk","germany","japan","france","hong kong","australia","south america","rest_americas","rest_apac","rest_europe","rest_mecca"])
                    #     ) > 1)
                    status = bool(self.compare_or_increase_total_no_off(no_of_countries,"1",False,">"))
                result.append(status)
                # print "CONDITION : ", keyword ,"----> ",status, "----> ",u_total_offices
        except Exception:
            exception_import_pdb(diary,"IDEAL SITE MATCH")
        return any(result)

    def estate_match_status(self,diary,erg_product):
        '''
        [
            "<40% in any one region",
            "<40% in one region",
            "<40% in any 1 country",
            "<40% estate",
            "<40% in any 1 major country (US, UK, DE, JP or FR)",
            "<40% in any 1 major country",
            ">60% India",
            "-<40% in any 1 country"
        ]'''
        response = []
        icp_data = dict(diary["icp_prediction"]["icp_data"])
        estates = erg_product["Estate"]["condition"]
        region = erg_product["Region"].lower()
        hq_country = icp_data["hq_country"].lower().strip()
        hq_region = icp_data["hq_region"].lower().strip()
        u_total_offices = diary["icp_prediction"]["updated_total_offices"]
        if not self.is_location_blank(u_total_offices):
            try:
                for estate in estates:
                    result = False
                    number = ""
                    number = str(re.compile(r"\d+").search((re.compile(r"\s?\d+\s?[%]").search(estate).group())).group())
                    operator = "<" if "<" in estate else ">"
                    estate = estate.lower()
                    is_any_one_count = bool("any 1 country" in estate or "any 1 major country" in estate)
                    is_any_one_region = bool("one region" in estate)
                    is_india = bool("india" in estate)
                    is_estate = bool("estate" in estate)
                    if number:
                        if is_any_one_count:
                            if hq_country == "canada" or hq_country == "usa" or hq_country == "us":   #assuming for calulations
                                hq_country = "north america"
                            if hq_country == "united kingdom":   #assuming for calulations
                                hq_country = "uk"
                            if hq_country not in diary["icp_prediction"]["country_wise_count"]:
                                # print hq_country, " : hq_country changed to :","rest_"+hq_region
                                hq_country = "rest_"+hq_region
                            result = all([ bool(eval(value +operator+ number)) for key ,value in diary["icp_prediction"]["country_wise_percentage"].items() if float(value)])
                            if result:
                                countries_list = [key for key ,value in diary["icp_prediction"]["country_wise_percentage"].items() if float(value)]
                                if hq_country in countries_list:
                                    result = True
                                else:
                                    result = bool(self.compare_or_increase_total_no_off(diary["icp_prediction"]["region_wise_offices_sum"],u_total_offices,False,"=="))
                        elif is_any_one_region:
                            result = all([ bool(eval(value +operator+ number)) for key ,value in diary["icp_prediction"]["region_wise_percentage"].items() if float(value)])
                            if result:
                                region_list = [key for key ,value in diary["icp_prediction"]["region_wise_percentage"].items() if float(value)]
                                if str(hq_region) in region_list:
                                    result = True
                                else:
                                    result = bool(self.compare_or_increase_total_no_off(diary["icp_prediction"]["region_wise_offices_sum"],u_total_offices,False,"=="))
                        elif is_india and not self.is_location_blank(diary["icp_prediction"]["region_wise_percentage"]["india"]):
                           result = bool(self.compare_or_increase_total_no_off(diary["icp_prediction"]["region_wise_percentage"]["india"],number,False,operator))
                        elif is_estate and (not self.is_location_blank(diary["icp_prediction"]["region_wise_percentage"][region]) or bool(self.compare_or_increase_total_no_off(diary["icp_prediction"]["region_wise_offices_sum"],u_total_offices,False,"=="))):
                           result = bool(self.compare_or_increase_total_no_off(diary["icp_prediction"]["region_wise_percentage"][region],number,False,operator))
                    response.append(result)
            except Exception:
                exception_import_pdb(diary,"ESTATE MATCH")
        return any(response)

    def revenue_match_status(self,diary,erg_product):
        # print "---->Revenue"
        result = False
        list_dict = []
        '''
        ['$500M+', '1B+ for Startups'],
        ['$100M+ for ent', '$50M+ for SP'],
        ['$100M-$3B for Regional entities', '$3B-$10B+ for  Global Companies'],
        ['20M-1B for CSPs & OTT/ OTA providers',
         '10B-80B for BFSI',
         '10B+ for E-Commerce and CSPs'],
        ['$5B-$12B for SI', '$500M-$3B for Manufacturing & ITES', '$3B-$8B for BFSI'],
        ['$5B-$12B for SI', '$2B-$5B for SPs and CSPs', '3B-10B for BFSI'],
        ['$5B-$12B for SI', '$500M-$2B for BPOs', '5B-15B for BFSI'],
        ['$5B-$20B for Hi-Tech Manufacturing',
         '$10B-$80B for BFSI',
         '$3B-$8B for ITES'],
        ['$5B-$12B for SI',
         '$500M-$3B for ITES',
         '$3B-$8B for BFSI',
         '$40B-$70B for Oil & Gas'],
        ['$5B-$12B for SI', '$3B-$8B for ITES', '$3B-$10B for BFSI'],
        ['$5B-$12B for SI', '$3B-$8B for IT,ITES', '$5B-$15B for BFSI']'''
        try:
            if diary["icp_prediction"]["icp_data"]["turnover_mn"]:
                revenue_list = erg_product["Revenue"]["condition"]
                industry_extracted =  diary["icp_prediction"]["icp_data"]["industry"]
                segment_extracted = diary["icp_prediction"]["icp_data"]["segment"]
                # country_count = diary["icp_prediction"]["icp_data"]["no_of_countries"]
                revenue_dict = {
                    "value" : float(diary["icp_prediction"]["icp_data"]["turnover_mn"] or 0),
                    "industry" : diary["icp_prediction"]["icp_data"]["industry"].title(),
                    "format" : "M"
                }
                if len(revenue_list)==1:
                    dict_rev = {}
                    dict_rev['value'] = revenue_list[0]
                    dict_rev['industry'] = ''
                    result = self.revenueHelper(dict_rev,revenue_dict)
                else:
                    for each_value in revenue_list:
                        l = each_value.split('for')
                        value = l[0].strip()
                        industry = l[1].strip().title() if len(l)>1 and l[1] else ''
                        if not industry:
                            dict_rev = {}
                            dict_rev['industry'] = ''
                            dict_rev['value'] = value
                            list_dict.append(dict_rev)
                        else:
                            if '&' in industry:
                                industry = industry.replace('&','and')
                            #multiple indutries
                            if ',' in industry:
                                l_ = industry.split(',')
                            elif 'and' in industry:
                                l_ = industry.split('and')
                            else:
                                l_ = [industry]
                            for industries in l_:
                                dict_rev = {}
                                if industries.lower() in ["ent","sp","ott/ota providers","sps","csps"]:
                                    industries =  self.segment_map_dict[industries.lower()]
                                dict_rev['industry'] = industries
                                dict_rev['value'] = value
                                list_dict.append(dict_rev)
                    if list_dict and industry_extracted:
                        industry_list = []
                        expectedResult = []
                        industries_list = [d['industry'].lower() for d in list_dict]
                        #match on industry and industry map match
                        expectedResult = [d for d in list_dict if self.industry_match_status(diary,{"Industry":{"condition":[d['industry'].strip().lower()]}})]
                        #segment match
                        if not expectedResult:
                            expectedResult = [d for d in list_dict if str(d['industry'].strip().lower())==str(segment_extracted.lower())]
                        #values without industry
                        if not expectedResult:
                            expectedResult = filter(lambda a: not a["industry"] , list_dict)
                        if not expectedResult:
                            if 'regional entities' in industries_list and 'global companies' in industries_list:
                                for dicts in list_dict:
                                    result = self.revenueHelper(dicts,revenue_dict)
                                    if result: break
                        if expectedResult:
                            dict_rev = expectedResult[0]
                            result = self.revenueHelper(dict_rev,revenue_dict)
                        # else:
                        #     print "No Match Found For Industry"
        except Exception:
            exception_import_pdb(diary,"REVENUE MATCH")
        return result

    def no_of_users_match_status(self,diary,erg_product):
        #
        # print "---> No of Employees"
        # [
        #     "750-50,000",
        #     ">500",
        #     "750-10,000",
        #     "750-5,000"
        # ]
        try:
            result = []
            employees = str(diary["icp_prediction"]["icp_data"]["employees"])
            employees_list = re.findall(r"(\d+\+?)",employees)
            max_limit = 1000000
            min_limit = 1
            if employees_list and erg_product["No. Of users"]["condition"]:
               for keyword in erg_product["No. Of users"]["condition"]:
                    status = False
                    keyword_list = re.findall(r"(\d+\+?)",keyword)
                    operator_k = ">" if ">" in keyword else "<" if "<" in keyword else ""
                    keyword_range = self.get_range(keyword_list,operator_k,min_limit,max_limit)
                    operator_e = ">" if ">" in employees else "<" if "<" in employees else ""
                    employees_range = self.get_range(employees_list,operator_e,min_limit,max_limit)
                    if set(employees_range).intersection(set(keyword_range)):
                        status = True
                    result.append(status)
        except Exception:
            exception_import_pdb(diary,"NUMBER OF USERs MATCH")
        return any(result)

class ICP_Predict(ICP_RULES,ICP_DATA,ICP_RULES_HELPER):
    def __init__(self):
        super(ICP_Predict, self).__init__()
        with open('propensity/data/ICP_Consolidated_V12.json') as c_cld:
            self.icp_consolidated = json.load(c_cld)
        self.gm_client = GearmanClient(["localhost:4730"])
        self.gm_worker = GearmanWorker(["localhost:4730"])
        self.gm_worker.register_task("icp_prediction_sender", self.main)
        self.applicable_rules_map = {
            "HQ": self.hq_interface,
            "Industry" : self.industry_interface,
            "Global_footprint" : self.gf_interface,
            "Estate" : self.estate_interface,
            "Ideal_sites_network" : self.isn_interface,
            "Employees" : self.employees_interface,
            "Revenue" : self.revenue_interface,
            "Enterprise_type" : self.et_interface
        }
        print ("LOADED ICP_SENDER")

    def icp_fitment(self,diary,data_to_send):
        segment = diary["icp_prediction"]["icp_data"].get("segment","")
        sheet_name = diary["icp_prediction"]["icp_data"].get("sheet_name","")
        icp_data = diary["icp_prediction"]["icp_data"]
        try:
            FOUND = []
            if segment in ["Enterprise","GVS","Next - Gen"] or (segment in ["Service Provider"] and ((sheet_name and sheet_name in ["SP-Non Telco"]) or (not sheet_name and not self.is_sp_teleco_account(diary)))):
                diary["execution_type"] = "RULE BASED FITMENT CALCULATION"
                for erg_product in list(self.icp_consolidated):
                    if self.region_match_status(diary,erg_product):
                        rulebase_score = {}
                        # print erg_product["Product"],"---",erg_product["Region"]
                        applicable_rules,rules_blank_cond= self.rulesExtractor(erg_product)
                        for each_applicable in applicable_rules:
                            self.applicable_rules_map[each_applicable](diary,dict(erg_product),rulebase_score)
                        score,rulebase_score = self.return_icp_score(erg_product["Product"], rulebase_score)
                        star = self.return_icp_star(erg_product,score)
                        if str(star) != "0": self.gen_response(diary,erg_product,star, score,rulebase_score,applicable_rules)
                        if float(score) and float(star): FOUND.append(True)
            elif segment in ["MES","Service Provider"]:
                diary["execution_type"] = "SUGGESTED FITMENT"
                for p_name,p_bool in diary["icp_prediction"]["icp_data"].get('suggested_products',{}).items():
                    erg_product = {"Product" : p_name}
                    star = "1" if p_bool else "0"
                    if float(star):FOUND.append(True)
                    self.gen_response(diary,erg_product,star, 0,{},[])
            if not FOUND: self.save_blank_icp_fitment_account(diary)
        except Exception:
            print traceback.format_exc()

    def clerk(self,diary,data_to_send):
        try:
            if diary["execution_type"] == "RULE BASED FITMENT CALCULATION":
                data_to_send["propensity_grid_matrix"] = {
                    "x": 3,
                    "y": 3
                }
            elif diary["execution_type"] == "SUGGESTED FITMENT":
                data_to_send["propensity_grid_matrix"] = {
                    "x": 3,
                    "y": 1
                }
            if diary["ASMI_FLOW_CALL"] or diary["MARKETING_VIEW_PAGE"]:
                if diary["endmost"]:
                    data_to_send["insights"] = self.generate_insights(diary, data_to_send)
                    data_to_send["product_propensity_grid"] = self.modify_data(diary["response"], data_to_send["propensity_grid_matrix"])
                    if data_to_send["propensity_grid_matrix"].get("y","") != 1:
                        data_to_send["all_product_names"] = list(set(map(lambda x:x['Product'], self.icp_consolidated)) - set(data_to_send["product_propensity_grid"].keys()))
                    data_to_send["propensity_grid_insights"] = self.add_grid_insight(diary)
                data_to_send["mql_data"] = self.get_mql_data(diary, data_to_send)
                data_to_send["overview_header"] = self.add_overview_header(diary, data_to_send)
                if diary["icp_prediction"].get("vendor_data"):
                    data_to_send.update(diary["icp_prediction"]["vendor_data"])
        except Exception:
            print traceback.format_exc()

    def interface(self,instant):
        diary = {
            "ASMI_FLOW_CALL": bool(instant.get("ASMI_FLOW_CALL",True)),
            "MARKETING_VIEW_PAGE" : bool(instant.get("MARKETING_VIEW_PAGE" ,False)),
            "sfdc_name" :  instant["sfdc_name"],
            "sfdc_id" : instant["sfdc_id"],
            "icp_prediction" :dict(instant["icp_prediction"]),
            "response" : {},
            "score_sheet" : {},
            "execution_type" : "",
            "endmost": bool(instant.get("accumulator_endmost",False) or instant.get("icp_backend_job",False)) ,
            "skip_emit" : instant.get("skip_emit",False),
            "widget" : instant.get("widget",["product_propensity_grid","overview_header","mql_data","contracts_info","blended_intent", "vendor_data", "logo_path"]),
            "icp_product_content_grid" : instant.get("type","")
        }
        data_to_send = {
            'product_propensity_grid': {},
            'mql_data': {},
            'blended_intent': {"intent_data" : {}},
            'all_product_names': [],
            'propensity_grid_insights': [],
            'propensity_grid_matrix' : {},
            'insights' : [],
            'overview_header': {}
        }
        if diary["ASMI_FLOW_CALL"]:
            print json.dumps({
                "info" : "FROM MONGO"
                            if diary["icp_prediction"].get("calculated_icp") else "NO ICP ACCOUNT"
                                if diary["icp_prediction"].get("icp_data",{}).get("default_structure",False)
                                else "ICP ACCOUNT",
                "skip_emit" : diary["skip_emit"],
                "sfdc_name" :  instant["sfdc_name"],
                "sfdc_id" : instant["sfdc_id"],
                # "widget" : diary["widget"]
            },indent=4)
        else:
            print json.dumps({
                "info" : "BECKEND_DATA_GENERATION",
                "sfdc_name" :  instant["sfdc_name"],
                "sfdc_id" : instant["sfdc_id"],
            },indent=4)

        if diary["icp_prediction"].get("calculated_icp") : # or instant.get("ui_operation") == "icp_product_content_ui":
            data_to_send = diary["icp_prediction"].get("calculated_icp")
            diary["score_sheet"] = diary["icp_prediction"].get("score_sheet",{})
        elif diary["endmost"]:
            if diary["ASMI_FLOW_CALL"]: self.storeAsmiDataInMongo(diary,instant.get('sources',[]))
            if diary["MARKETING_VIEW_PAGE"] or diary["ASMI_FLOW_CALL"]: self.modify_blended_intent(diary, data_to_send)
            self.modify_icp_data(diary)
            self.icp_fitment(diary,data_to_send)
            self.clerk(diary,data_to_send)
            self.storeInMongo(diary,data_to_send)
        else:
            self.modify_blended_intent(diary, data_to_send)
            self.clerk(diary,data_to_send)
        try:
            if instant["coverage_task"]:
                if diary["endmost"] or diary["icp_prediction"].get("calculated_icp"):
                    self.coverage_task(instant,diary)
                    print "ACCOUNT ENRICHEMENT CALL CONSIDERD"
                else:
                    print "ACCOUNT ENRICHEMENT CALL IGNORED"

            elif instant.get("asmi_v3",False):
                print "ASMI v3 CALL "
                # asmi_v3_data = data_to_send["blended_intent"] if instant["asmi_v3_job"]["widget_name"] == "intent" else {
                #         "product_propensity_grid" : data_to_send["product_propensity_grid"],
                #         "propensity_grid_matrix" : data_to_send["propensity_grid_matrix"],
                #         "propensity_grid_insights" : data_to_send["propensity_grid_insights"]
                #         }
                # asmi_v3_status = bool(data_to_send["blended_intent"]) if instant["asmi_v3_job"]["widget_name"] == "intent" else bool(data_to_send["product_propensity_grid"])
                if instant["asmi_v3_job"]["job_id"] == "intent_report":
                    asmi_v3_data = data_to_send["blended_intent"] 
                    asmi_v3_status = bool(data_to_send["blended_intent"].get("intent_data",{}))
                elif instant["asmi_v3_job"]["job_id"] == "product_affinity_matrix":
                    asmi_v3_data ={
                        "product_propensity_grid": data_to_send["product_propensity_grid"],
                        "propensity_grid_matrix": data_to_send["propensity_grid_matrix"],
                        "propensity_grid_insights": data_to_send["propensity_grid_insights"]
                        }
                    asmi_v3_status = bool(data_to_send["product_propensity_grid"])
                elif instant["asmi_v3_job"]["job_id"] == "product_fitment":
                    asmi_v3_data = list(data_to_send["product_propensity_grid"].keys())
                    asmi_v3_status = bool(asmi_v3_data)
                elif instant["asmi_v3_job"]["job_id"] == "qualified_lead_from_marketing":
                    asmi_v3_data = data_to_send["mql_data"]
                    asmi_v3_status = bool(asmi_v3_data)
                else:
                    asmi_v3_data = {}
                    asmi_v3_status = bool(asmi_v3_data)
                self.gm_client.submit_job("asmi_v3_accumulator", json.dumps({
                    "account_id": diary["sfdc_id"],
                    "asmi_v3_unique_id": instant["asmi_v3_unique_id"],
                    "socket_id": instant["socket_id"],
                    "asmi_v3_data": {"v3_data": asmi_v3_data, "v3_data_status": asmi_v3_status},
                    "asmi_v3_job": instant["asmi_v3_job"]
                    }), background=True)
                print "ASMI v3 data sent"

            elif diary["ASMI_FLOW_CALL"] and not diary["skip_emit"]:
                self.get_product_content(instant,diary,data_to_send ,diary["score_sheet"].keys())
                if "product_propensity_grid" in diary["widget"]:
                    diary["widget"].extend(["all_product_names","propensity_grid_insights","insights","propensity_grid_matrix"])
                for key in list(data_to_send.keys()):
                    if key not in diary["widget"]: del data_to_send[key]

                if instant.get("ui_operation") == "icp_product_content_ui" and instant.get("type") == "product content" or instant.get("type") == "product content grid":
                    data_to_send["account_id"] = instant["sfdc_id"]
                    data_to_send["sId"] = instant["socket_id"]
                    socketIO.emit('icp_product_content_data', data_to_send)

                elif instant.get("ui_operation") == "icp_product_content_ui":
                    data_to_send["account_id"] = instant["sfdc_id"]
                    data_to_send["sId"] = instant["socket_id"]
                    socketIO.emit('icp_product_content_ui_data', data_to_send)

                else:
                    for user_data in [instant] if "response_to" not in instant else instant["response_to"]:
                        data_to_send["account_id"] = user_data["sfdc_id"]
                        data_to_send = self.get_data_requests(user_data, data_to_send)
                        data_to_send["sId"] = user_data["socket_id"]
                        data_to_send["research_ppt"] = self.get_research_ppt_data(user_data)
                        socketIO.emit('propensity_grid_data', data_to_send)
                print "Emitted to UI..!!", data_to_send["sId"]
        except Exception:
            print traceback.format_exc()

    def main(self,_,gd):
        try:
            print "CALL RECEIVED"
            instant = json.loads(gd.data)
            self.interface(instant)
        except Exception:
            print traceback.format_exc()
        print "DONE WITH THE JOB"
        return json.dumps({})

if __name__ == '__main__':
    ICP_Predict().gm_worker.work()
