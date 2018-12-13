import re
import json
import traceback
import time
from copy import deepcopy
from gearman import GearmanClient,GearmanWorker
from tqdm import tqdm
from socketIO_client import SocketIO
ASMI_FLOW_CALL = True
if ASMI_FLOW_CALL:
    socketIO = SocketIO('localhost', 9054, transports=['websocket'])

def exception_import_pdb():
    try:
        print traceback.format_exc()
        if not ASMI_FLOW_CALL:
            import pdb; pdb.set_trace()
    except Exception:
        print traceback.format_exc()


class ICP_DATA(object):
    def __init__(self):
        super(ICP_DATA, self).__init__()
        with open ('propensity/data/Product_Name_SFDC_mapping.json') as p:
            self.product_name_map =json.load(p)
        with open('propensity/data/intent_mapping.json') as mapp:
            self.blended_category_map = json.load(mapp)
        with open('propensity/data/blended_product_mapping.json') as c:
            self.blended_intent_map = json.load(c)
        print ("LOADED ICP_DATA_FUNCT")

    def blended_category_operation(self,blended_intent_data):
        category = ""
        try:
            response_dict = {
                "supporting_action": "",
                "description": "",
                "primary_action": "",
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
        maroon_data = {}
        current_score = 0
        threshold_score = 0
        try:
            erg_product_name = erg_product["Product"].strip().lower()
            for product_info in diary['icp_prediction'].get('maroon_data',[]):
                quest_product = self.get_quest_product(product_info["product_name"])
                if quest_product and quest_product == erg_product_name:
                    maroon_data = deepcopy(product_info)
                    break
            for statement in maroon_data.get("activity",[]):
                if re.search(r'Current Activty Score :(.+?)$',statement, flags=re.I):
                    current_score = float(statement.split(":")[-1].strip())
                if re.search(r'Ripe Opportunity Threshold :(.+?)$',statement, flags=re.I):
                    threshold_score = float(statement.split(":")[-1].strip())
            if current_score and threshold_score and current_score >= threshold_score:
                above_threshold = "yes"
        except Exception as e:
            print "Error in get_relative_threshold:\n", traceback.format_exc(), e
        return above_threshold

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
            priorities_bi = sorted(selected_bi,key=lambda x: (re_priority_intent.index(x["final_category"]), re_priority_category.index(x["intent_category"])), reverse=True)
            if priorities_bi:
                bi = priorities_bi[0]
        except Exception:
            print traceback.format_exc()
        return bi

    # def select_blended_intent(self,diary,erg_product):
    #     product_name = erg_product["Product"]
    #     product_name = product_name.upper()
    #     try:
    #         category_prior_list = []
    #         final_list = []
    #         product_list = diary["icp_prediction"]["blended_intent"]["intent_data"]
    #         if product_name in ["GSIP","IOT CONNECT","SIM CONNECT"]:
    #             list_1,category_prior_list = self.blendedProductHelper(product_list,str(product_name)+" PR1",category_prior_list)
    #             list_2,category_prior_list = self.blendedProductHelper(product_list,str(product_name)+" PR2",category_prior_list)
    #             final_list = list_1+list_2
    #         else:
    #             final_list,category_prior_list = self.blendedProductHelper(product_list,str(product_name),category_prior_list)
    #     except Exception:
    #         print traceback.format_exc()
    #     return final_list,category_prior_list
    #
    # def blendedProductHelper(self,product_list,product_name,category_prior_list):
    #     product_mapping_dict = self.blended_intent_map.get(product_name,{})
    #     final_list = []
    #     try:
    #         if product_mapping_dict:
    #             category = product_mapping_dict["Intent_Category"]
    #             if "Topic1" in product_mapping_dict and product_mapping_dict["Topic1"]=='':
    #                final_list = [d for d in product_list if str(d['intent_category']).lower()==str(category).lower()]
    #                category_prior_list.append({category:''})
    #             if not final_list and product_mapping_dict["Topic1"]!='':
    #                     topic = product_mapping_dict["Topic1"]
    #                     final_list = [d for d in product_list if str(d['intent_category']).lower()==str(category).lower()]
    #                     final_list = [ d for d in final_list if str(d['intent_topic']).lower()==str(topic).lower()]
    #                     category_prior_list.append({category:topic})
    #             if not final_list and "Topic2" in product_mapping_dict:
    #                     topic = product_mapping_dict["Topic2"]
    #                     final_list = [d for d in product_list if str(d['intent_category']).lower()==str(category).lower()]
    #                     final_list = [ d for d in final_list if str(d['intent_topic']).lower()==str(topic).lower()]
    #                     category_prior_list.append({category:topic})
    #         else :
    #             print "Maping Fail:", product_name
    #     except Exception:
    #         print traceback.format_exc()
    #     return final_list,category_prior_list
    def select_blended_intent(self,diary,erg_product):
        product_name = erg_product["Product"]
        product_name = product_name.upper()
        segment = diary.get('icp_prediction',{}).get('icp_data',{}).get('segment','')
        product_list = diary["icp_prediction"]["blended_intent"]["intent_data"]
        category_prior_list = []
        final_list = []
        try:
            if segment.upper() in ["ENTERPRISE","SP","Service Provider"]:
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
                category = "media"
                list_topic = ['broadcast','content delivery network (cdn)','high definition (hd)','live streaming',
                              'managed video delivery','quad high definition (qhd)','rich media','television','television production',
                              'ultra high definition (uhd)']
                category_list = [d for d in product_list if str(d['intent_category']).lower()==str(category)]
                category_prior_list.append({category:list_topic})
                final_list = [d for d in category_list if str(d["intent_topic"]).lower() in list_topic]
                final_list = sorted(final_list, key=lambda k: k['intent_topic'])

        except Exception:
            print traceback.format_exc()
        return final_list,category_prior_list

    def get_quest_product(self, sfdc_product_name):
        quest_name = ""
        if sfdc_product_name:
            quest_name = self.product_name_map.get(sfdc_product_name,"")
            if quest_name.lower() == 'internet':
                quest_name = "internet services"
        quest_name = quest_name.strip().lower()
        return quest_name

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
        icp_basic = dict(map(lambda x : (x["key"],x["value"]),icp_basic))
        # if icp_basic["icp_fitment"] == "yes":
        #     value += 1
        if icp_basic["engagment_on_tcl_website"] == "yes" == icp_basic["engagment_on_other websites/journals/review portals"]:
            value += 1
        elif icp_basic["engagment_on_tcl_website"] == "yes" or  icp_basic["engagment_on_other websites/journals/review portals"] == "yes":
            value += 0.5
        if icp_basic["degree_of_account's_focus"].startswith(("Focusing","Engaging")):
            value += 1
        elif icp_basic["degree_of_account's_focus"].startswith(("Qualifying","Researching")):
            value += 0.5
        if icp_basic["account_engaging_above_threshold"] == "yes":
            value += 1
        value = int(round(value))
        return str(value)

    def return_icp_score(self,rulebase_score):
        score = 0
        # star = ""
        category_score_priority = {}
        try:
            k = rulebase_score.keys()
            k.sort()
            for ek in k:
                category_score_priority.update(
                    dict(
                        map(
                            lambda (p,v):
                                (p,int(v)),
                            rulebase_score[ek].items()
                        )
                    )
                )
                ik = rulebase_score[ek].keys()
                if ["HQ","Industry"] in ik:
                    rulebase_score.pop("HQ")
                if ek == "1":
                    score += sum(map(lambda a: int(a or 0) ,rulebase_score[ek].values())) #int(max(rulebase_score[ek].values()) or 0)
                else:
                    score += sum(map(lambda a: int(a or 0) ,rulebase_score[ek].values()))

        except Exception:
            print traceback.format_exc()
        #
        #
        # if score >= 70:
        #     star = "3"
        # elif 50 <= score <= 69:
        #     star = "2"
        # elif 20 <= score <= 49:
        #     star = "1"
        # return star, score, category_score_priority
        return score,category_score_priority

    def return_icp_star(self,erg_product,score):
        icp_fitment_value = "0"
        score = float(score)
        try:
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
                if isinstance(values,dict) and key not in ["icp_fitment","No. of seats"]:
                    if "condition" in values and not values["condition"] and "applicable" in values and values["applicable"]:
                         blank_conditions.append(key_map_dict[key])
                    if "condition" in values and values["condition"] and "applicable" in values and values["applicable"]:
                        rules_to_check.append(key_map_dict[key])

        except Exception as e:
            print traceback.format_exc(),e
        return rules_to_check,blank_conditions

    def modify_blended_intent(self, diary, data_to_send):
        blended_intent = []
        try:
            intent_data = deepcopy(diary['icp_prediction']['blended_intent']['intent_data'])
            flat_intent_list = sum(sum([i.values() for i in intent_data.values()], []),[])
            # ['Project_ID', 'end_date', 'Website_Intent_Locations', 'Intent_Topic', 'Response', 'B2B_Intent_Locations', 'B2B Intent', 'Account_Name', 'Website Intent', 'Weekly_Status', 'Intent_Category', 'start_date', 'Final_Category']
            for d in flat_intent_list:
                try:
                    if set(['Intent_Topic', 'B2B Intent', 'Account_Name', 'Website Intent', 'Intent_Category', 'Final_Category']).issubset(set(d.keys())):
                        blended_intent.append({
                            'intent_topic': d["Intent_Topic"],
                            'b2b_intent_count': d["B2B Intent"].get('Month',0),
                            'account_name': d["Account_Name"],
                            'website_intent_count': d["Website Intent"].get('Month',0),
                            'intent_category': d["Intent_Category"],
                            'final_category': d["Final_Category"],
                            })
                except Exception as e:
                    print traceback.format_exc(), e

            diary['icp_prediction']['blended_intent']['intent_data'] = blended_intent
            if intent_data:
                data_to_send["blended_intent"] = {"intent_data": intent_data}
        except Exception as e:
            print "Error in modify_blended_intent:\n", traceback.format_exc(),e

    def generate_insights(self, diary, data_to_send):
        asmi_statements = []
        try:
            intent_cat_order = ["Engaging", "Qualifying", "Focusing", "Researching", "Unestablished"]
            if diary.get("response",{}) and data_to_send.get("propensity_grid_matrix",{}):
                threshold_value = str(1 if data_to_send["propensity_grid_matrix"]["y"] == 1 else 3)
                propensity_grid_data = deepcopy(diary.get("response",{}))
                for product_name, info in propensity_grid_data.items():
                    modified_info = {i['key']:i["value"] for i in info}
                    propensity_grid_data[product_name] = modified_info
                high_icp_products = dict(filter(lambda x:x[1].get("icp_fitment") == threshold_value and x[1].get("degree_of_account's_focus",""), propensity_grid_data.items()))
                if high_icp_products:
                    valid_product = sorted(high_icp_products.items(), key=lambda x:(int(x[1]['Engagment_rating']), - intent_cat_order.index(x[1]["degree_of_account's_focus"].split(":")[0])), reverse=True)[0]
                    desc = " ".join(valid_product[1]["degree_of_account's_focus"].split(":")[1:]).strip().lower()
                    intent_insight = "{company_name} is a good candidate for {product_name} and the {intent_desc}".format(company_name=diary["sfdc_name"], product_name=str(valid_product[0]), intent_desc=desc)
                    asmi_statements.append(intent_insight)
        except Exception as e:
            print "Error in generate_insights:\n", traceback.format_exc(), e
        return asmi_statements

    def modify_data(self, data, matrix):
        modified_data = {}
        try:
            mapping = {
                "icp_fitment": "ICP Fit",
                "engagment_on_tcl_website": "Engagment on TCL website",
                "engagment_on_other websites/journals/review portals": "Engagment on other Websites/ Journals/ Review portals",
                "degree_of_account's_focus":"Degree of Account's focus",
                "account_engaging_above_threshold": "Account engaging above relative threshold?"
                # "":"Related open Opportunity/Lead?"
                }
            for product_name, info in data.items():
                modified_data[product_name] = {}
                tooltip_data = filter(lambda x:x['key'] not in ["icp_fitment","Engagment_rating"], info)
                tooltip_data = map(lambda x: dict(map(lambda y:(y[0],mapping.get(y[1],y[1])),x.items())),tooltip_data)
                tooltip_data = filter(lambda x:x.get("value",""), tooltip_data)
                icp_fit = filter(lambda x:x['key'] == "icp_fitment", info)[0]["value"]
                modified_data[product_name]["tooltip_data"] = tooltip_data
                if matrix.get("y","") == 1:
                    modified_data[product_name]["icp_rating"] = "1"
                    modified_data[product_name]["color"] = "green" if icp_fit == "1" else "red"
                else:
                    modified_data[product_name]["icp_rating"] = icp_fit
                modified_data[product_name]["engagment_rating"] = filter(lambda x:x['key'] == "Engagment_rating", info)[0]["value"]
        except Exception as e:
            print "Error in modify_data:\n", traceback.format_exc(), e
        return modified_data

    def gen_response(self,diary,erg_product,star, score,category_score_priority):
        try:
            if ASMI_FLOW_CALL:
                blended_intent_data = self.blended_intent_operation(diary,erg_product)
                blended_category = self.blended_category_operation(blended_intent_data)
                diary["response"][erg_product["Product"]] = [
                    {
                        "key":"icp_fitment",
                        "value" : star
                    },
                    {
                        "key":"engagment_on_tcl_website",
                        "value" : blended_category["engagment_on_tcl_website"]
                    },
                    {
                        "key":"engagment_on_other websites/journals/review portals",
                        "value" : blended_category["engagment_on_other websites/journals/review portals"]
                    },
                    {
                        "key":"degree_of_account's_focus",
                        "value" : re.sub(r'\(.*?\)','', blended_category["final_category"]).strip() + (": " + blended_category["description"] if blended_category["description"] else "")
                    },
                    # {
                    #     "key":"description",
                    #     "value" : blended_category["description"]
                    # },
                    # {
                    #     "key":"primary_action",
                    #     "value" : blended_category["primary_action"]
                    # },
                    # {
                    #     "key":"supporting_action",
                    #     "value" : blended_category["supporting_action"]
                    # },

                    {
                     "key":"account_engaging_above_threshold",
                     "value": self.get_relative_threshold(diary, erg_product)
                    },
                    # {
                    #  "key":"related_open_opportunity/lead?",
                    #  "value" : self.related_open_opportunity_lead(diary)
                    # }
                ]
                diary["response"][erg_product["Product"]].append(
                    {
                     "key":"Engagment_rating",
                     "value" : self.engagment_rating(diary["response"][erg_product["Product"]])
                    }
                )
            else:
                category_score_priority.update({
                    "star" : star,
                    "total_score" : score,
                })
                diary["response"][erg_product["Product"]] = category_score_priority
        except Exception:
            print traceback.format_exc()

    def modify_icp_data(self,diary):
        if not diary["icp_prediction"]["icp_data"].get("turnover_mn") and diary["icp_prediction"].get("finance",{}).get("value"):
            diary["icp_prediction"]["icp_data"]["turnover_mn"] = diary["icp_prediction"]["finance"]["value"]
        if not diary["icp_prediction"]["icp_data"]["employees"] and diary["icp_prediction"].get("overview",{}).get("employees"):
            diary["icp_prediction"]["icp_data"]["employees"] = str(diary["icp_prediction"]["overview"]["employees"])

    def storeInMongo(self,diary,data_to_send = {}):
        try:
            data_to_mongo = {
                "operation" : "storeIcpData",
                "collection_name" : "predicted_icp" if ASMI_FLOW_CALL else "icp_data_collection_dump" ,
                "sfdc_name" :  diary["sfdc_name"],
                "sfdc_id" : diary["sfdc_id"],
                "response" : data_to_send if ASMI_FLOW_CALL else diary["response"] ,
                "region" : diary["icp_prediction"]["icp_data"]["hq_region"],
                "crawl_timestamp" : int(time.time()*1000)
            }
            stored_data = json.loads(self.gm_client.submit_job('mongo_writer', json.dumps(data_to_mongo),background = False).result)
            if not stored_data:
                print ("FAILED TO SAVE IN MONGO")
        except Exception:
            print traceback.format_exc()

class ICP_RULES(object):
    def __init__(self):
        super(ICP_RULES, self).__init__()
        with open('propensity/data/country_code_mapped.json') as c_code:
            self.country_codes = json.load(c_code)
        self.mapping_industry = {
            "Information Technology":["IT"],
            "IT Enabled Services (ITES)": ["ITES","ITes","IT Enabled Services","IT Enabled Services (ITeS)"],
            "Manufacturing":["Mfg","mfg"],
            "Government":["Govt/PSU","Govt","PSU"],
            "Media and Entertainment":["Media & Entertainment","Media","Entertainment"],
            "Construction, Infrastructure & Real Estate":["Infrastructure and Real Estate","Infrastructure & Real Estate","Infrastructure","Real Estate","Construction"],
            "Telecom":["Telco","Telcos"],
            "Education":["edu"],
            "Financial":["Finance"],
            "Trade Reatail & Logistics":["Trade Retail & Logistics","T&L","Trade Retail and Logistics"],
            "Utility":["Utilities"],
            "Hospitality & Travel":["Hospitality and Travel","Hospitality & Travel","Hospitality","Travel"],
            "Oil & Gas":["Oil and Gas","Oil","Gas"],
            "Healthcare & Pharma":["Healthcare","Healthcare and Pharma","Pharma","Healthcare & Pharma","Healthcare Pharma","Healthcare companies"],
            "Mfg Automation":["Mfg Automation","Manufacturing Automation","Automation"],
            "Professional":["Professional Services","Professional"],
            "E-commerce":["E-commerce","e-commerce","e commerce"],
            "Associations, Clubs & Membership":["Associations, Clubs and Membership","Associations","Clubs and Membership","Clubs & Membership","Clubs","Membership","Associations,Clubs and Membership"],
            "Conglomerates":["Conglomerate","Conglomerates"],
            "Logistics":["Logistics","Trade Retail and Logistics","Trade Retail & Logistics"],
            "Design at Offshore locations":["Design","Design at Offshore locations"],
            "Construction, Infrastructure & Real Sites":["Construction","Construction Infrastructure & Real Sites","Infrastructure","Real Sites","Infrastructure & Real Sites","Infrastructure and Real Sites","Infrastructure","Real Sites"],
            "Service":["Services"]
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
            # if region_rec.lower() =="mecca" and region_check.lower() =="mena":
            #     matched_region = True
        except Exception:
            exception_import_pdb()
        return matched_region

    def industry_match_status(self,diary,erg_product):
        result = False
        # print "--->Industry"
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
            exception_import_pdb()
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
            exception_import_pdb()
        return matched

    def enterprise_type_match_status(self,diary,productRules):
        # print "--->Enterprise"
        EnterpriseRule = []
        try:
            refDict = dict(diary["icp_prediction"]["icp_data"])
            for key, value in refDict.items():
                if re.match(r'^-$', value.strip(), flags=re.I): refDict[key] = re.sub(r'^-$', '', value.strip(), flags=re.I)
                if re.match(r'^N\/?A$', value.strip(), flags=re.I): refDict[key] = re.sub(r'^N\/?A$', '', value.strip(), flags=re.I)
            tierType = self.getTierType(refDict)
            EnterpriseRule = productRules['Enterprise Type']["condition"]
            if len(EnterpriseRule) == 1:
                if re.match(r'^-$', EnterpriseRule[0].strip(), flags=re.I): EnterpriseRule[0] = re.sub(r'^-$', '', EnterpriseRule[0].strip(), flags=re.I)
                if re.match(r'^N\/?A$', EnterpriseRule[0].strip(), flags=re.I): EnterpriseRule[0] = re.sub(r'^N\/?A$', '', EnterpriseRule[0].strip(), flags=re.I)
        except Exception:
            exception_import_pdb()

        try:
            finalResult = []
            for rule in EnterpriseRule:
                matched = False
                if(re.findall('^Tier\s?(\d{1})\/(\d{1})\/(\d{1})$', rule, flags=re.I)):
                    # print("Tier 1/2/3")
                    result = self.regularExp('(\d{1})\/(\d{1})\/(\d{1})', rule, 'enterprise_rule')
                    if tierType == 'Tier 2/3':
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
                            if int(refDict['no_of_countries'] or 0) > 1:
                                matched = True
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
                    result = self.regularExp('(\d{1}\/?\d{,1}\/?\d{,1})\s?(.+)', rule, 'enterprise_rule',)
                    result[1] = result[1].lower()
                    if result[1].startswith('multi national') or result[1].startswith('enterprise') or result[1].startswith('global'):
                        if tierType == 'Tier '+str(result[0]) and int(refDict['no_of_countries'] or 0) > 1:
                            matched = True
                    elif result[1].startswith('regional'):
                        regionCount = int(refDict['americas_region_presence_no_of_offices'] or 0) + int(refDict['apac_region_presence_no_of_offices'] or 0) + int(refDict['europe_region_presence_no_of_offices'] or 0)
                        if tierType == 'Tier '+str(result[0]) and regionCount > 0:
                            matched = True
                elif(re.findall('Tier\s?(\d{,1}\/?\d{,1})', rule, flags=re.I)):
                    # print("Asset Tracking (Tier 2/3)") # "Asset Tracking (Tier 2/3)"
                    result = self.regularExp('(\d{1}\/?\d{,1}\/?\d{,1})', rule, 'enterprise_rule')
                    if tierType == 'Tier '+str(result[0]):
                        matched = True
                elif(re.search(r'MNC', rule, flags=re.I)):
                    # print("MNCs")
                    result = self.regularExp(r'(MNC)', rule, 'enterprise_rule')
                    if int(refDict['no_of_countries'] or 0) > 1:
                        matched = True
                elif refDict['account_rtm'].strip() == 'Direct':
                    matched = True

                finalResult.append(matched)

        except Exception as e:
            print(traceback.format_exc())
        # print "Enterprise Status : ",   (any(finalResult))
        return any(finalResult)

    def getTierType(self, refDict):
        # globalFlag = etFlag = False
        # if refDict['global_250'] and refDict['global_250'].strip().lower() == 'no': globalFlag = True
        # if refDict['et500_yes_no'] and refDict['et500_yes_no'].strip().lower() == 'no': etFlag = True
        #
        # tierType = ''
        # if (globalFlag & etFlag): tierType = 'Tier 2/3'
        # elif (globalFlag | etFlag): tierType = 'Tier 1'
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
            exception_import_pdb()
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
            exception_import_pdb()
        return int(operand or 0), operator, region

    def global_footprint_match_status(self,diary,erg_product):
        matched = False
        # print "--->Global Footprint"
        try:
            keyword = erg_product["Global footprint"]["condition"]
            if keyword and isinstance(keyword,list):
                keyword = keyword[0]
            elif isinstance(keyword,list):
                keyword = ""
            keyword = keyword.strip().lower()
            refDict = dict(diary["icp_prediction"]["icp_data"])
            for key, value in refDict.items():
                if re.match(r'^-$', value.strip(), flags=re.I): refDict[key] = re.sub(r'^-$', '', value.strip(), flags=re.I)
                if re.match(r'^N\/?A$', value.strip(), flags=re.I): refDict[key] = re.sub(r'^N\/?A$', '', value.strip(), flags=re.I)
            if keyword.startswith("more than"):
                pattern = '(\d{1,})\s*(countries|regions)*'
                operand, operator, region = self.regularExp (pattern, keyword)
                if(region == 'countries' or region == ''):
                    if int(refDict['no_of_countries'] or 0) > operand:
                        matched = True
                elif(region == 'regions'):
                    regionCount = int(refDict['americas_region_presence_no_of_offices'] or 0) + int(refDict['apac_region_presence_no_of_offices'] or 0) + int(refDict['europe_region_presence_no_of_offices'] or 0)
                    if regionCount > operand:
                        matched = True
            elif keyword.startswith("less than"):
                pattern = '(\d{1,})\s*(countries|regions)*'
                operand, operator, region = self.regularExp(pattern, keyword)
                if(region == 'countries' or region == ''):
                    if int(refDict['no_of_countries'] or 0) < operand:
                        matched = True
                elif(region == 'regions'):
                    regionCount = int(refDict['americas_region_presence_no_of_offices'] or 0) + int(refDict['apac_region_presence_no_of_offices'] or 0) + int(refDict['europe_region_presence_no_of_offices'] or 0)
                    if regionCount < operand:
                        matched = True
            elif keyword == 'domestic':
                if int(refDict['no_of_offices_in_india'] or 0) > 0:
                   matched = True
            elif keyword == 'international':
                if (int(refDict['no_of_offices_in_north_america'] or 0) or int(refDict['no_of_offices_in_north_america'] or 0) or int(refDict['americas_region_presence_no_of_offices'] or 0) or int(refDict['no_of_offices_in_south_america'] or 0) or int(refDict['europe_region_presence_no_of_offices'] or 0) or int(refDict['no_of_offices_in_uk'] or 0) or int(refDict['no_of_offices_in_france'] or 0) or int(refDict['no_of_offices_in_germany'] or 0) or int(refDict['no_of_offices_in_rest_of_europe'] or 0) or int(refDict['no_of_offices_in_mecaa_region'] or 0) or int(refDict['apac_region_presence_no_of_offices'] or 0) or int(refDict['no_of_offices_in_australia'] or 0) or int(refDict['no_of_offices_in_singapore'] or 0) or int(refDict['no_of_offices_in_japan'] or 0) or int(refDict['no_of_offices_in_hongkong'] or 0) or int(refDict['no_of_offices_in_rest_of_apac'] or 0)):
                    matched = True
            elif keyword == 'domestic or international':
                if (int(refDict['no_of_offices_in_india'] or 0) or int(refDict['no_of_offices_in_north_america'] or 0) or int(refDict['americas_region_presence_no_of_offices'] or 0) or refDict['no_of_offices_in_south_america'] or int(refDict['europe_region_presence_no_of_offices'] or 0) or int(refDict['no_of_offices_in_uk'] or 0) or int(refDict['no_of_offices_in_france'] or 0) or int(refDict['no_of_offices_in_germany'] or 0) or int(refDict['no_of_offices_in_rest_of_europe'] or 0) or int(refDict['no_of_offices_in_mecaa_region'] or 0) or int(refDict['apac_region_presence_no_of_offices'] or 0) or int(refDict['no_of_offices_in_australia'] or 0) or int(refDict['no_of_offices_in_singapore'] or 0) or int(refDict['no_of_offices_in_japan'] or 0) or int(refDict['no_of_offices_in_hongkong'] or 0) or int(refDict['no_of_offices_in_rest_of_apac'] or 0)):
                    matched = True
            elif keyword == 'domestic & international' or keyword == "domestic & multi national":
                if (int(refDict['no_of_offices_in_india'] or 0) or (int(refDict['no_of_offices_in_north_america'] or 0) or int(refDict['americas_region_presence_no_of_offices'] or 0) or int(refDict['no_of_offices_in_south_america'] or 0) or int(refDict['europe_region_presence_no_of_offices'] or 0) or int(refDict['no_of_offices_in_uk'] or 0) or int(refDict['no_of_offices_in_france'] or 0) or int(refDict['no_of_offices_in_germany'] or 0) or int(refDict['no_of_offices_in_rest_of_europe'] or 0) or int(refDict['no_of_offices_in_mecaa_region'] or 0) or int(refDict['apac_region_presence_no_of_offices'] or 0) or int(refDict['no_of_offices_in_australia'] or 0) or int(refDict['no_of_offices_in_singapore'] or 0) or int(refDict['no_of_offices_in_japan'] or 0) or int(refDict['no_of_offices_in_hongkong'] or 0) or int(refDict['no_of_offices_in_rest_of_apac'] or 0))):
                    matched = True
            elif keyword.endswith("countries (ideally spread across north america, eu and ap)"):
                pattern = '(\d{1,})\s?(\+*)'
                operand, operator, region = self.regularExp(pattern, keyword)
                if (int(refDict['no_of_offices_in_north_america'] or 0) + int(refDict['americas_region_presence_no_of_offices'] or 0) + int(refDict['europe_region_presence_no_of_offices'] or 0) + int(refDict['no_of_offices_in_uk'] or 0) + int(refDict['no_of_offices_in_france'] or 0) + int(refDict['no_of_offices_in_germany'] or 0) + int(refDict['no_of_offices_in_rest_of_europe'] or 0) + int(refDict['apac_region_presence_no_of_offices'] or 0) + int(refDict['no_of_offices_in_australia'] or 0) + int(refDict['no_of_offices_in_singapore'] or 0) + int(refDict['no_of_offices_in_japan'] or 0) + int(refDict['no_of_offices_in_hongkong'] or 0) + int(refDict['no_of_offices_in_rest_of_apac'] or 0)) > operand:
                    matched = True
            elif keyword.startswith("operations in"):
                pattern = '(\d{1,})\s?(\+*)'
                operand, operator, region = self.regularExp(pattern, keyword)
                regionCount = int(refDict['americas_region_presence_no_of_offices'] or 0) + int(refDict['apac_region_presence_no_of_offices'] or 0) + int(refDict['europe_region_presence_no_of_offices'] or 0) + int(refDict['no_of_offices_in_india'] or 0) + int(refDict['no_of_offices_in_mecaa_region'] or 0)
                if regionCount > operand:
                    matched = True
            elif keyword.startswith("sell- thru telco partners"):
                pattern = '(\d{1,})\s?(\+*)'
                operand, operator, region = self.regularExp(pattern, keyword)
                if (int(refDict['no_of_offices_in_north_america'] or 0) + int(refDict['americas_region_presence_no_of_offices'] or 0) + int(refDict['europe_region_presence_no_of_offices'] or 0) + int(refDict['no_of_offices_in_uk'] or 0) + int(refDict['no_of_offices_in_france'] or 0) + int(refDict['no_of_offices_in_germany'] or 0) + int(refDict['no_of_offices_in_rest_of_europe'] or 0)) > operand:
                    matched = True
            elif keyword == "multi geography deployment preferred (us, eu, apac)":
                if ((int(refDict['no_of_offices_in_north_america'] or 0) or int(refDict['americas_region_presence_no_of_offices'] or 0)) or (int(refDict['europe_region_presence_no_of_offices'] or 0) or int(refDict['no_of_offices_in_uk'] or 0) or int(refDict['no_of_offices_in_france'] or 0) or int(refDict['no_of_offices_in_germany'] or 0) or int(refDict['no_of_offices_in_rest_of_europe'] or 0)) or (int(refDict['apac_region_presence_no_of_offices'] or 0) or int(refDict['no_of_offices_in_australia'] or 0) or int(refDict['no_of_offices_in_singapore'] or 0) or int(refDict['no_of_offices_in_japan'] or 0) or int(refDict['no_of_offices_in_hongkong'] or 0) or int(refDict['no_of_offices_in_rest_of_apac'] or 0))):
                    matched = True
            else:
                pattern = '(\d{1,})\s?(\+*)\s*(countries|regions)*'
                operand, operator, region = self.regularExp(pattern, keyword)
                if(region == 'countries' or region == ''):
                    matched = eval(refDict['no_of_countries']+str(operator)+str(operand))
                elif(region == 'regions'):
                    regionCount = int(refDict['americas_region_presence_no_of_offices'] or 0) + int(refDict['apac_region_presence_no_of_offices'] or 0) + int(refDict['europe_region_presence_no_of_offices'] or 0)
                    if regionCount > operand:
                        matched = True
        except Exception:
            exception_import_pdb()
        return matched

    def ideal_sites_network_match_status(self,diary,productRules):
        # print "--->Ideal Site"
        result = False
        try:
            result_ = []
            keyword_list = productRules["Ideal sites network"]["condition"]
            for keyword in keyword_list:
                matched = False
                refDict = dict(diary["icp_prediction"]["icp_data"])
                keyword = keyword.strip().lower()
                for key, value in refDict.items():
                    if value:
                        if re.match(r'^-$', value.strip(), flags=re.I): refDict[key] = re.sub(r'^-$', '', value.strip(), flags=re.I)
                        if re.match(r'^N\/?A$', value.strip(), flags=re.I): refDict[key] = re.sub(r'^N\/?A$', '', value.strip(), flags=re.I)
                if(re.findall('(\d{1,})\s?-\s?(\d{1,})', keyword, re.I)):
                    result = self.regularExp('(\d{1,})\s?-\s?(\d{1,})', keyword, 'ideal_sites')
                    officeCount = int(refDict['total_no_of_offices'] or 0)
                    if(officeCount >= result[0] and officeCount <= result[1]):
                        matched = True
                elif(re.findall('(\d{1,})\s?\+', keyword, re.I)):
                    result = self.regularExp('(\d{1,})\s?\+', keyword, 'ideal_sites')
                    if(int(refDict['total_no_of_offices'] or 0) > result[0]):
                        matched = True
                elif(re.findall('(\d{1,})\s?site', keyword, re.I)):
                    result = self.regularExp('(\d{1,})', keyword, 'ideal_sites')
                    if(int(refDict['total_no_of_offices'] or 0) >= result[0]):
                        matched = True
                elif(re.findall('minimum\s?(\d{1,})\s?location', keyword, re.I)):
                    result = self.regularExp('(\d{1,})', keyword, 'ideal_sites')
                    regionCount = 0
                    if(productRules['Region'].lower() == 'americas') or (productRules['Region'].lower() == 'america'):
                        regionCount = int(refDict['no_of_offices_in_north_america'] or 0) + int(refDict['no_of_offices_in_south_america'] or 0) + int(refDict['americas_region_presence_no_of_offices'] or 0)
                    elif(productRules['Region'].lower() == 'apac'):
                        regionCount = int(refDict['no_of_offices_in_singapore'] or 0) + int(refDict['no_of_offices_in_japan'] or 0) + int(refDict['no_of_offices_in_hongkong'] or 0) + int(refDict['no_of_offices_in_rest_of_apac'] or 0) + int(refDict['no_of_offices_in_india'] or 0) + int(refDict['apac_region_presence_no_of_offices'] or 0)
                    elif(productRules['Region'].lower() == 'europe'):
                        regionCount = int(refDict['europe_region_presence_no_of_offices'] or 0) + int(refDict['no_of_offices_in_uk'] or 0) + int(refDict['no_of_offices_in_france'] or 0) + int(refDict['no_of_offices_in_germany'] or 0) + int(refDict['no_of_offices_in_rest_of_europe'] or 0)
                    elif(productRules['Region'].lower() == 'mecca' or productRules['Region'].lower() == 'mecaa'):
                        regionCount = int(refDict['no_of_offices_in_mecaa_region'] or 0)
                    if(regionCount >= result[0]):
                        matched = True
                elif(keyword == 'regional multi-country'):
                    regionCount = 0
                    if(productRules['Region'].lower() == 'americas') or (productRules['Region'].lower() == 'america'):
                        regionCount = int(refDict['no_of_offices_in_north_america'] or 0) + int(refDict['no_of_offices_in_south_america'] or 0) + int(refDict['americas_region_presence_no_of_offices'] or 0)
                    elif(productRules['Region'].lower() == 'apac'):
                        regionCount = int(refDict['no_of_offices_in_singapore'] or 0) + int(refDict['no_of_offices_in_japan'] or 0) + int(refDict['no_of_offices_in_hongkong'] or 0) + int(refDict['no_of_offices_in_rest_of_apac'] or 0) + int(refDict['no_of_offices_in_india'] or 0) + int(refDict['apac_region_presence_no_of_offices'] or 0)
                    elif(productRules['Region'].lower() == 'europe'):
                        regionCount = int(refDict['europe_region_presence_no_of_offices'] or 0) + int(refDict['no_of_offices_in_uk'] or 0) + int(refDict['no_of_offices_in_france'] or 0) + int(refDict['no_of_offices_in_germany'] or 0) + int(refDict['no_of_offices_in_rest_of_europe'] or 0)
                    elif(productRules['Region'].lower() == 'mecca' or productRules['Region'].lower() == 'mecaa'):
                        regionCount = int(refDict['no_of_offices_in_mecaa_region'] or 0)
                    if regionCount > 1:
                        matched = True
                elif(keyword == 'north america & apac'):
                    if((int(refDict['no_of_offices_in_north_america'] or 0) or int(refDict['no_of_offices_in_south_america'] or 0) or int(refDict['americas_region_presence_no_of_offices'] or 0) or int(refDict['apac_region_presence_no_of_offices'] or 0) or int(refDict['no_of_offices_in_singapore'] or 0) or int(refDict['no_of_offices_in_japan'] or 0) or int(refDict['no_of_offices_in_hongkong'] or 0) or int(refDict['no_of_offices_in_rest_of_apac'] or 0) or int(refDict['no_of_offices_in_india'] or 0))):
                        matched = True
                elif(keyword == 'asia and india sites'):
                    if(int(refDict['apac_region_presence_no_of_offices'] or 0) or int(refDict['no_of_offices_in_singapore'] or 0) or int(refDict['no_of_offices_in_japan'] or 0) or int(refDict['no_of_offices_in_hongkong'] or 0) or int(refDict['no_of_offices_in_rest_of_apac'] or 0) or int(refDict['no_of_offices_in_mecaa_region'] or 0) or int(refDict['no_of_offices_in_india'] or 0)):
                        matched = True
                elif(keyword == 'europe & apac'):
                    if((int(refDict['europe_region_presence_no_of_offices'] or 0) or int(refDict['no_of_offices_in_uk'] or 0) or int(refDict['no_of_offices_in_france'] or 0) or int(refDict['no_of_offices_in_germany'] or 0) or int(refDict['no_of_offices_in_rest_of_europe'] or 0) or int(refDict['apac_region_presence_no_of_offices'] or 0) or int(refDict['no_of_offices_in_singapore'] or 0) or int(refDict['no_of_offices_in_japan'] or 0) or int(refDict['no_of_offices_in_hongkong'] or 0) or int(refDict['no_of_offices_in_rest_of_apac'] or 0) or int(refDict['no_of_offices_in_india'] or 0))):
                        matched = True
                elif(re.findall('americas\s?->\s?india', keyword, re.I)):
                    if(int(refDict['no_of_offices_in_india'] or 0)):
                        matched = True
                elif(re.findall('apac\s?->\s?india', keyword, re.I)):
                    if(int(refDict['no_of_offices_in_india'] or 0)):
                        matched = True
                elif(re.findall('europe+\s?->\s?india', keyword, re.I)):
                    if(int(refDict['no_of_offices_in_india'] or 0)):
                        matched = True
                elif(re.findall('mecca\s?->\s?india', keyword, re.I)):
                    if(int(refDict['no_of_offices_in_india'] or 0)):
                        matched = True
                elif(re.findall('mecca\s?->\s?europe', keyword, re.I)):
                    if(int(refDict['europe_region_presence_no_of_offices'] or 0) or int(refDict['no_of_offices_in_uk'] or 0) or int(refDict['no_of_offices_in_france'] or 0) or int(refDict['no_of_offices_in_germany'] or 0) or int(refDict['no_of_offices_in_rest_of_europe'] or 0)):
                        matched = True
                elif(re.findall('europe\s?->\s?mecca', keyword, re.I)):
                    if(int(refDict['no_of_offices_in_mecaa_region'] or 0)):
                        matched = True
                elif(re.findall('india\s?->', keyword, re.I)):
                    if(int(refDict['no_of_offices_in_india'] or 0) > 0):
                        matched = True
                elif(re.findall('(?:on-net)|(?:off-net)', keyword, re.I)):
                    if(int(refDict['no_of_offices_in_india'] or 0) > 0):
                        matched = True
                elif(re.findall('europe\(?', keyword, re.I)):
                    if(int(refDict['europe_region_presence_no_of_offices'] or 0) or int(refDict['no_of_offices_in_uk'] or 0) or int(refDict['no_of_offices_in_france'] or 0) or int(refDict['no_of_offices_in_germany'] or 0) or int(refDict['no_of_offices_in_rest_of_europe'] or 0)):
                        matched = True
                elif(re.findall('india\(?', keyword, re.I)):
                    if(int(refDict['no_of_offices_in_india'] or 0) > 0):
                        matched = True
                elif(re.findall('singapore', keyword, re.I)):
                    if(int(refDict['no_of_offices_in_singapore'] or 0) > 0):
                        matched = True
                result_.append(matched)
        except Exception:
            exception_import_pdb()
        if any(result_):
            result = True
        return result

    def estate_match_status(self,diary,erg_product):
        #
        # print "--->Estate"
        sample_dict = dict(diary["icp_prediction"]["icp_data"])
        estates = erg_product["Estate"]["condition"]
        region = erg_product["Region"].lower()
        response = []
        for key,values in sample_dict.items():
            try:
                if sample_dict[key] == "":
                    sample_dict[key] = 0
                    continue
                elif re.compile(r"[\D+]").search(values):
                    continue
                else:
                    sample_dict[key] = int(sample_dict[key])
            except Exception:
                exception_import_pdb()
        total_offices = sample_dict["total_no_of_offices"]
        if total_offices != 0:
                     # "usa": sample_dict[""]
            try:
                estate_major_countries_dict = {
                    "uk": (sample_dict["no_of_offices_in_uk"] / float(total_offices)) * 100,
                    "germany": (sample_dict["no_of_offices_in_germany"] / float(total_offices)) * 100,
                    "japan": (sample_dict["no_of_offices_in_japan"] / float(total_offices)) * 100,
                    "france": (sample_dict["no_of_offices_in_france"] / float(total_offices)) * 100
                }
                estate_countries_dict = {
                    "india": (sample_dict["no_of_offices_in_india"] / float(total_offices)) * 100,
                    "hongkong" : (sample_dict["no_of_offices_in_hongkong"] / float(total_offices)) * 100,
                    "australia" : (sample_dict["no_of_offices_in_australia"] / float(total_offices)) * 100,
                    "singapore" : (sample_dict["no_of_offices_in_singapore"] / float(total_offices)) * 100,
                    "rest_of_apac" : (sample_dict["no_of_offices_in_rest_of_apac"] / float(total_offices)) * 100,
                    "south_america" : (sample_dict["no_of_offices_in_south_america"] / float(total_offices)) * 100,
                    "nordics": (sample_dict["no_of_offices_in_nordics"] / float(total_offices)) * 100,
                    "rest_of_europe" : (sample_dict["no_of_offices_in_rest_of_europe"] / float(total_offices)) * 100,
                    "north_america" : (sample_dict["no_of_offices_in_north_america"] / float(total_offices)) * 100
                }
                estate_region_dict = {
                    "americas_region" : (sample_dict["americas_region_presence_no_of_offices"] / float(total_offices)) * 100,
                    "europe_region" :  (sample_dict["europe_region_presence_no_of_offices"] / float(total_offices)) * 100,
                    "mecca_region" : (sample_dict["no_of_offices_in_mecaa_region"] / float(total_offices)) * 100,
                    "apac_region" : (sample_dict["apac_region_presence_no_of_offices"] / float(total_offices)) * 100,
                    "india_region" : (sample_dict["no_of_offices_in_india"] / float(total_offices)) * 100
                }

                for estate in estates:
                    result = False
                    if re.compile(r"<\d*%").search(estate):
                        if re.compile(r"40").search(estate) and re.compile(r" any 1|one major country").search(estate):
                            #US, UK, DE(Germany), JP or FR
                            for key ,value in estate_major_countries_dict.items():
                                if value < 40.0:
                                    result = True
                                    break

                        elif re.compile(r"40").search(estate) and re.compile(r"any 1|one country").search(estate):
                            estate_countries_dict = estate_countries_dict.update(estate_major_countries_dict)
                            for key ,value in estate_countries_dict.items():
                                if value < 40.0:
                                    result = True
                                    break

                        elif re.compile(r"40").search(estate) and re.compile(r"in any 1|one country").search(estate):
                            estate_countries_dict = estate_countries_dict.update(estate_major_countries_dict)
                            for key ,value in estate_countries_dict.items():
                                if value < 40.0:
                                    result = True
                                    break

                        elif re.compile(r"40").search(estate) and re.compile(r"any 1|one region").search(estate):
                            for key ,value in estate_region_dict.items():
                                if value < 40.0:
                                    result = True
                                    break

                        elif re.compile(r"40").search(estate) and re.compile(r"1|one region").search(estate):
                            for key ,value in estate_region_dict.items():
                                if value < 40.0:
                                    result = True
                                    break
                        elif re.compile(r"40").search(estate) and re.compile(r"estate").search(estate):
                            if region == "americas" and  estate_region_dict["americas_region"] < 40.0:
                                result = True
                            elif region == "apac" and  estate_region_dict["apac_region"] < 40.0:
                                result = True
                            elif region == "europe" and  estate_region_dict["europe_region"] < 40.0:
                                result = True
                            elif region == "mecca" and  estate_region_dict["mecca_region"] < 40.0:
                                result = True
                            elif region == "india" and  estate_region_dict["india_region"] < 40.0:
                                result = True

                    elif re.compile(r">\d*%").search(estate):
                        if re.compile(r"60").search(estate) and re.compile(r"India").search(estate):
                            if estate_countries_dict["india"] > 60.0 or estate_region_dict["india_region"] > 60.0:
                                result = True

                        elif re.compile(r"40").search(estate) and re.compile(r"India").search(estate):
                            if estate_countries_dict["india"] > 40.0 or estate_region_dict["india_region"] > 40.0:
                                result = True
                    response.append(result)
            except Exception:
                exception_import_pdb()
        return any(response)

    def revenue_match_status(self,diary,erg_product):
        # print "---->Revenue"
        result = False
        list_dict = []
        country_check_flag = False
        try:
            if diary["icp_prediction"]["icp_data"]["turnover_mn"]:
                revenue_list = erg_product["Revenue"]["condition"]
                industry_extracted =  diary["icp_prediction"]["icp_data"]["industry"]
                segment_extracted = diary["icp_prediction"]["icp_data"]["segment"]
                country_count = diary["icp_prediction"]["icp_data"]["no_of_countries"]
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
                        value = l[0].strip() if l[0] else ''
                        industry = l[1].strip().title() if len(l)>1 and l[1] else ''
                        if '&' in industry:industry.replace('&','and')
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
                    if "regional entities" and "global companies" in industries_list:
                        country_check_flag = True
                    #direct match on industry
                    expectedResult = [d for d in list_dict if str(d['industry'].lower())==str(industry_extracted.lower())]
                    #industry map match
                    if not expectedResult:
                        industry_list = [ind.lower() for ind in self.mapping_industry[industry_extracted]] if industry_extracted in self.mapping_industry else []
                        if industry_list:
                            expectedResult = [d for d in list_dict if str(d['industry'].lower()) in industry_list]

                    #segment match
                    if not expectedResult:
                        expectedResult = [d for d in list_dict if str(d['industry'].lower())==str(segment_extracted.lower())]
                    #keyword map for global companies and regional entities
                    if not expectedResult and country_check_flag:
                        if int(country_count)>1:
                            expectedResult = [d for d in list_dict if str(d['industry'].lower())=="global companies"]
                        else:
                            expectedResult = [d for d in list_dict if str(d['industry'].lower())=="regional entities"]

                    #values without industry
                    if not expectedResult:
                        expectedResult = filter(lambda a: not a["industry"] , list_dict)

                    if expectedResult:
                        dict_rev = expectedResult[0]
                        result = self.revenueHelper(dict_rev,revenue_dict)
            else : print "Blank Revenue .."
        except Exception:
            exception_import_pdb()
        return result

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
            exception_import_pdb()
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
            exception_import_pdb()

        return revenue_matched

    def no_of_users_match_status(self,diary,erg_product):
        #
        result = False
        # print "---> No of Employees"
        try:
            users = erg_product["No. Of users"]["condition"]
            if users: users = users[0]
            if isinstance(users,list):
                users = ""
            employees = str(diary["icp_prediction"]["icp_data"]["employees"])
            if employees:
                pattern = re.compile(r"-|\s*\d+\s*\+")
                if pattern.search(employees):
                    employees = list(map(int,re.sub(r"[^0-9\s]","",re.sub(r"-\s*"," ",employees)).split()))
                    if len(employees) == 1:
                        employees[0] = employees[0] + 1
                    elif len(employees) == 2:
                        employees[1] = employees[1] + 1
                else:
                    employees = list(map(int,re.sub(r"[^0-9\s]","",re.sub(r"-\s*"," ",employees)).split()))
                if ">" in users:
                    # print "Users : ",users
                    # print "Employees : ",employees
                    users = int(re.sub(">\s*","",users))
                    if len(employees) == 1:
                        if employees[0] > users:
                            result = True
                    elif len(employees) == 2:
                        emp_lower = employees[0]
                        emp_upper = employees[1]
                        if emp_upper > users and emp_lower > users:
                            result = True
                else:
                    users = list(map(int,re.sub(r"[^0-9\s]","",re.sub(r"-\s*"," ",users)).split()))
                    if len(employees) == 1 and len(users) == 2:
                        if employees[0] >= users[0] and employees[0] <= users[1]:
                            result = True
                    elif len(employees) == 2 and len(users) == 2:
                        emp_lower = employees[0]
                        emp_upper = employees[1]
                        if (emp_lower >= users[0] and emp_lower <= users[1]) and (emp_upper >= users[0] and emp_upper <= users[1]):
                            result = True
                    elif len(employees) == 1 and len(users) == 1:
                        if employees[0] <= users[0] :
                            result = True
                    elif len(employees) == 2 and len(users) == 1:
                        emp_lower = employees[0]
                        emp_upper = employees[1]
                        if emp_lower <= users[0] and emp_upper <= users[0]:
                            result = True
            # else : print "Zero Employees ..","--**---"*7

        except Exception:
            exception_import_pdb()
        return result

    def hq_interface(self,diary,erg_product,rulebase_score):
        erg_product["HQ"]["condition"] = filter(lambda x: x not in ["","NA","N/A",None], erg_product["HQ"]["condition"])
        if self.hq_match_status(diary,erg_product):
            self.update_priority_weight("HQ",erg_product,rulebase_score)
        #     print "--HQ---", True
        # else:
        #     print "--HQ---", False

    def industry_interface(self,diary,erg_product,rulebase_score):
        erg_product["Industry"]["condition"] = filter(lambda x: x not in ["","NA","N/A"], erg_product["Industry"]["condition"])
        if self.industry_match_status(diary,erg_product):
            self.update_priority_weight("Industry",erg_product,rulebase_score)
        #     print "--Ind---", True
        # else:
        #     print "--Ind---", False

    def gf_interface(self,diary,erg_product,rulebase_score):
        erg_product["Global footprint"]["condition"] = filter(lambda x: x not in ["","NA","N/A"], erg_product["Global footprint"]["condition"])
        if self.global_footprint_match_status(diary,erg_product):
            self.update_priority_weight("Global footprint",erg_product,rulebase_score)
        #     print "--G---", True
        # else:
        #     print "--G---", False

    def estate_interface(self,diary,erg_product,rulebase_score):
        if self.estate_match_status(diary,erg_product):
            self.update_priority_weight("Estate",erg_product,rulebase_score)
        #     print "--Est---", True
        # else:
        #     print "--Est---", False

    def isn_interface(self,diary,erg_product,rulebase_score):
        erg_product["Ideal sites network"]["condition"] = filter(lambda x: x not in ["","NA","N/A"], erg_product["Ideal sites network"]["condition"])
        # if diary["icp_prediction"]["icp_data"]["total_no_of_offices"]:
        if self.ideal_sites_network_match_status(diary,erg_product):
            self.update_priority_weight("Ideal sites network",erg_product,rulebase_score)
        #     print "--Isn---", True
        # else:
        #     print "--Isn---", False

    def employees_interface(self,diary,erg_product,rulebase_score):
        if self.no_of_users_match_status(diary,erg_product):
            self.update_priority_weight("No. Of users",erg_product,rulebase_score)
        #     print "--U---", True
        # else:
        #     print "--U---", False

    def revenue_interface(self,diary,erg_product,rulebase_score):
        erg_product["Revenue"]["condition"] = filter(lambda x: x not in ["","NA","N/A"], erg_product["Revenue"]["condition"])
        if diary["icp_prediction"]["icp_data"]["turnover_mn"]:
            if self.revenue_match_status(diary,erg_product):
                self.update_priority_weight("Revenue",erg_product,rulebase_score)
            #     print "--Fin---", True
            # else:
            #     print "--Fin---", False

    def et_interface(self,diary,erg_product,rulebase_score):
        erg_product["Enterprise Type"]["condition"] = filter(lambda x: x not in ["","NA","N/A"], erg_product["Enterprise Type"]["condition"])
        if self.enterprise_type_match_status(diary,erg_product):
            self.update_priority_weight("Enterprise Type",erg_product,rulebase_score)
        #     print "--Ent---", True
        # else:
        #     print "--Ent---", False


class ICP_Predict(ICP_RULES,ICP_DATA):
    def __init__(self):
        super(ICP_Predict, self).__init__()
        with open('propensity/data/ICP_Consolidated_V12.json') as c_cld:
            self.icp_consolidated = json.load(c_cld)
        self.gm_client = GearmanClient(["localhost:4730"])
        self.gm_worker = GearmanWorker(["localhost:4730"])
        self.gm_worker.register_task("icp_prediction_sender", self.interface)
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

    def interface(self,_,gd):
        print "CALL RECEIVED ... "
        instant = json.loads(gd.data)
        diary = {
            "sfdc_name" :  instant["sfdc_name"],
            "sfdc_id" : instant["sfdc_id"],
            "icp_prediction" :dict(instant["icp_prediction"]),
            "response" : {}
        }
        data_to_send = {}
        print json.dumps({
            "icp_data" : True if any(diary["icp_prediction"].get("icp_data",{}).values()) else False,
            "mongo_call" : True if diary["icp_prediction"].get("calculated_icp") else False,
            "sfdc_name" :  instant["sfdc_name"],
            "sfdc_id" : instant["sfdc_id"]
        },indent=4)

        if diary["icp_prediction"].get("calculated_icp"):
            data_to_send = diary["icp_prediction"].get("calculated_icp")
        else:
            self.modify_blended_intent(diary, data_to_send)
            self.modify_icp_data(diary)
            self.icp_fitment(diary,data_to_send)
            # data_to_send["product_propensity_grid"] = self.modify_data(diary["response"])
            ######## Un commnet it #############################################
            self.storeInMongo(diary,data_to_send)
        try:
            print "==matrix==>", json.dumps(data_to_send.get("propensity_grid_matrix",{}), indent =2)
            if "response_to" not in instant:
                data_to_send["sId"] = instant["socket_id"]
                socketIO.emit('propensity_grid_data', data_to_send)
                print "Emitted to UI..!!", instant["socket_id"]
            else:
                for user_data in instant["response_to"]:
                    data_to_send["sId"] = user_data["socket_id"]
                    socketIO.emit('propensity_grid_data', data_to_send)
                    print "Emitted to UI..!!", user_data["socket_id"]
        except Exception:
            print traceback.format_exc()
        print "DONE WITH THE JOB"
        return json.dumps({})

    def icp_fitment(self,diary,data_to_send):
        data_to_send["propensity_grid_matrix"] = {}
        data_to_send["product_propensity_grid"] = {}
        try:
            if diary["icp_prediction"]["icp_data"].get("segment","") in ["Enterprise"]:
                for erg_product in list(self.icp_consolidated):
                    if self.region_match_status(diary,erg_product):
                        rulebase_score = {}
                        applicable_rules,rules_blank_cond= self.rulesExtractor(erg_product)
                        # print "--P---",erg_product["Product"], " -->>-- ",erg_product["Region"]
                        # print "--++---"*7
                        for each_applicable in applicable_rules:
                            self.applicable_rules_map[each_applicable](diary,dict(erg_product),rulebase_score)
                        score,rulebase_score_ = self.return_icp_score(rulebase_score)
                        star = self.return_icp_star(erg_product,score)
                        # print json.dumps(rulebase_score, indent =2)
                        if star != "0":
                            self.gen_response(diary,erg_product,star, score,rulebase_score_)
                        # print "--**---"*7
                data_to_send["propensity_grid_matrix"] = {
                    "x": 3,
                    "y": 3
                }
            elif diary["icp_prediction"]["icp_data"].get("segment","") in ["MES","Service Provider"]:
                for p_name,p_bool in diary["icp_prediction"]["icp_data"].get('suggested_products',{}).items():
                    erg_product = {"Product" : p_name}
                    star = "1" if p_bool else "0"
                    self.gen_response(diary,erg_product,star, 0,{})
                data_to_send["propensity_grid_matrix"] = {
                    "x": 3,
                    "y": 1
                }
            data_to_send["insights"] = self.generate_insights(diary, data_to_send)
        except Exception:
            print traceback.format_exc()
        try:
            if ASMI_FLOW_CALL:
                data_to_send["product_propensity_grid"] = self.modify_data(diary["response"], data_to_send.get("propensity_grid_matrix",{}))
            print json.dumps({
                "product_propensity_grid" : data_to_send["product_propensity_grid"],
                "propensity_grid_matrix" : data_to_send["propensity_grid_matrix"]
                }, indent =2)
        except Exception:
            print traceback.format_exc()

    def loopOnMongoIcpAccount(self):
        mongo_data = []
        if False:
            try:
                mongo_data = json.loads(self.gm_client.submit_job('mongo_reader', json.dumps({
                    "operation":"getICPALLData",
                    }),background = False).result)
            except Exception:
                print traceback.format_exc()
        if False:
            mongo_data = [
                {
                    "no_of_offices_in_france" : "0", "global_250" : "No", "total_no_of_offices" : "130","hq_country" : "USA", "no_of_offices_in_india" : "1","no_of_offices_in_nordics" : "0",
                    "account_name" : "Qualys Security Techservices Private Limited", "salesgroup" : "","apac_region_presence_no_of_offices" : "0", "no_of_offices_in_mecaa_region" : "0",
                    "turnover_mn" : "197.9", "no_of_offices_in_north_america" : "0","no_of_countries" : "130", "no_of_offices_in_hongkong" : "0","account_id" : "00120000018QKW0",
                    "no_of_offices_in_australia" : "0", "no_of_offices_in_singapore" : "0", "no_of_offices_in_uk" : "0", "no_of_offices_in_japan" : "0", "americas_region_presence_no_of_offices" : "0",
                    "no_of_offices_in_rest_of_apac" : "0", "no_of_offices_in_south_america" : "0", "no_of_offices_in_rest_of_europe" : "0","remarks" : "",
                    "segment" : "Enterprise", "account_owner_region" : "India","account_rtm" : "Partner", "europe_region_presence_no_of_offices" : "0","ict_spending__mn" : "",
                    "employees" : "1001", "et500_yes_no" : "No","industry" : "Information Technology", "no_of_offices_in_germany" : "0", "hq_region" : "India"
                }
            ]
        if mongo_data:
            for instant in tqdm(mongo_data,total=len(mongo_data)):
                diary = {
                    "icp_prediction" : {
                        "icp_data" : instant
                    },
                    "response" : {},
                    "sfdc_name" :  instant["account_name"],
                    "sfdc_id" : instant["account_id"],
                }
                try:
                    self.icp_work_flow(diary,{})
                    self.storeInMongo(diary)
                except Exception:
                    exception_import_pdb()

if __name__ == '__main__':
    if ASMI_FLOW_CALL:
        ICP_Predict().gm_worker.work()
    else:
        ICP_Predict().loopOnMongoIcpAccount()
