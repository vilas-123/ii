import re
import json
import traceback
from copy import deepcopy
from gearman import GearmanClient, GearmanWorker
from socketIO_client import SocketIO
socketIO = SocketIO('localhost', 9054, transports=['websocket'])
# ['category',
#  'enterprise_type',
#  'region',
#  'hq',
#  'global_footprint',
#  'ideal_sites_network',
#  'product',
#  'estate',
#  'revenue',
#  'right_to_play',
#  'industry']
class ICP_Predict(object):
    def __init__(self):
        with open('propensity/data/country_code_mapped.json') as c_code:
            self.country_codes = json.load(c_code)
        with open('propensity/data/ICP_Consolidated_V12.json') as c_cld:
            self.icp_consolidated = json.load(c_cld)
        with open('propensity/data/Product_Name_SFDC_mapping.json') as p:
            self.product_name_map = json.load(p)
        with open('propensity/data/blended_product_mapping.json') as c:
            self.blended_intent_map = json.load(c)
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
            "Trade Reatail & Logistics":["Trade","Trade Retail","Retail","Trade Retail & Logistics","T&L"],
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
            "Design at Offshore locations":["Design","Design at Offshore locations"]
        }
        self.gm_client = GearmanClient(["localhost:4730"])
        self.gm_worker = GearmanWorker(["localhost:4730"])
        self.gm_worker.register_task("icp_prediction_sender", self.interface)
        print ("ready to receive ...")

    def right_to_play_match_status(self,diary,instant):
        pass

    def region_match_status(self,diary,region_rec):
        matched_region =  False
        try:
            region_check = diary["icp_prediction"]["icp_data"]["account_owner_region"]
            if region_rec.lower() == region_check.lower():
                matched_region = True
            if region_rec.lower() =="mecca" and region_check.lower() =="mena":
                matched_region = True
        except Exception:
            print traceback.format_exc()
        return matched_region

    def industry_match_status(self,diary,ind_list):
        result = False
        try:
            ind_type =  diary["icp_prediction"]["icp_data"]["industry"]
            ind_type = ind_type.lower()
            ind_list = [ind.lower() for ind in ind_list]
            if ind_type in ind_list:
                result = True
            else:
                for key,values in self.mapping_industry.items():
                    values = [value.lower() for value in values]
                    if ind_type == key.lower():
                        for value in values:
                            if value.lower() in ind_list:
                                result = True
                    elif ind_type in values:
                        for value in values:
                            if value.lower() in ind_list:
                                result = True
        except Exception:
            print traceback.format_exc()
        return result

    def hq_match_status(self,diary,HQ_list):
        matched = False
        try:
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
            print traceback.format_exc()
        return matched

    def enterprise_type_match_status(self,diary,instant):
        pass

    def regularExp(self, pattern, keyword):
        try:
            operand = ''
            operator = '='
            region = ''
            m = re.search(pattern, keyword)
            result = list(m.groups())
            if len(result) == 2:
                if result[0] != None:
                    operand	= result[0]
                if result[1]:
                    region = result[1]
            elif len(result) > 2:
                if result[0] != None:
                    operand	= result[0]
                if result[1] != None:
                    operator = '>'
                if result[2]:
                    region = result[2]
        except Exception:
            print traceback.format_exc()
        return int(operand or 0), operator, region

    def global_footprint_match_status(self,diary,keyword):
        refDict = diary["icp_prediction"]["icp_data"]
        matched = False
        try:
            if keyword:
                keyword = keyword[0]
            keyword = keyword.strip()
            if keyword.startswith("More than"):
                pattern = '(\d{1,})\s*(countries|regions)*'
                operand, operator, region = self.regularExp	(pattern, keyword)
                if int(refDict['no_of_countries'] or 0) > operand:
                    matched = True
            elif keyword.startswith("Less than"):
                pattern = '(\d{1,})\s*(countries|regions)*'
                operand, operator, region = self.regularExp(pattern, keyword)
                if int(refDict['no_of_countries'] or 0) < operand:
                    matched = True
            elif keyword == 'Domestic':
                if int(refDict['no_of_offices_in_india'] or 0) > 0:
                   matched = True
            elif keyword == 'International':
                if (int(refDict['no_of_offices_in_north_america'] or 0) or int(refDict['no_of_offices_in_north_america'] or 0) or int(refDict['americas_region_presence_no_of_offices'] or 0) or int(refDict['no_of_offices_in_south_america'] or 0) or int(refDict['europe_region_presence_no_of_offices'] or 0) or int(refDict['no_of_offices_in_uk'] or 0) or int(refDict['no_of_offices_in_france'] or 0) or int(refDict['no_of_offices_in_germany'] or 0) or int(refDict['no_of_offices_in_rest_of_europe'] or 0) or int(refDict['no_of_offices_in_mecaa_region'] or 0) or int(refDict['apac_region_presence_no_of_offices'] or 0) or int(refDict['no_of_offices_in_australia'] or 0) or int(refDict['no_of_offices_in_singapore'] or 0) or int(refDict['no_of_offices_in_japan'] or 0) or int(refDict['no_of_offices_in_hongkong'] or 0) or int(refDict['no_of_offices_in_rest_of_apac'] or 0)):
                    matched = True
            elif keyword == 'Domestic or International':
                if (int(refDict['no_of_offices_in_india'] or 0) or int(refDict['no_of_offices_in_north_america'] or 0) or int(refDict['americas_region_presence_no_of_offices'] or 0) or refDict['no_of_offices_in_south_america'] or int(refDict['europe_region_presence_no_of_offices'] or 0) or int(refDict['no_of_offices_in_uk'] or 0) or int(refDict['no_of_offices_in_france'] or 0) or int(refDict['no_of_offices_in_germany'] or 0) or int(refDict['no_of_offices_in_rest_of_europe'] or 0) or int(refDict['no_of_offices_in_mecaa_region'] or 0) or int(refDict['apac_region_presence_no_of_offices'] or 0) or int(refDict['no_of_offices_in_australia'] or 0) or int(refDict['no_of_offices_in_singapore'] or 0) or int(refDict['no_of_offices_in_japan'] or 0) or int(refDict['no_of_offices_in_hongkong'] or 0) or int(refDict['no_of_offices_in_rest_of_apac'] or 0)):
                    matched = True
            elif keyword == 'Domestic & International' or keyword == "Domestic & Multi National":
                if (int(refDict['no_of_offices_in_india'] or 0) and (int(refDict['no_of_offices_in_north_america'] or 0) or int(refDict['americas_region_presence_no_of_offices'] or 0) or int(refDict['no_of_offices_in_south_america'] or 0) or int(refDict['europe_region_presence_no_of_offices'] or 0) or int(refDict['no_of_offices_in_uk'] or 0) or int(refDict['no_of_offices_in_france'] or 0) or int(refDict['no_of_offices_in_germany'] or 0) or int(refDict['no_of_offices_in_rest_of_europe'] or 0) or int(refDict['no_of_offices_in_mecaa_region'] or 0) or int(refDict['apac_region_presence_no_of_offices'] or 0) or int(refDict['no_of_offices_in_australia'] or 0) or int(refDict['no_of_offices_in_singapore'] or 0) or int(refDict['no_of_offices_in_japan'] or 0) or int(refDict['no_of_offices_in_hongkong'] or 0) or int(refDict['no_of_offices_in_rest_of_apac'] or 0))):
                    matched = True
            elif keyword.endswith("countries (ideally spread across North America, EU and AP)"):
                pattern = '(\d{1,})(\+*)'
                operand, operator, region = self.regularExp(pattern, keyword)
                if (int(refDict['no_of_offices_in_north_america'] or 0) + int(refDict['americas_region_presence_no_of_offices'] or 0) + int(refDict['europe_region_presence_no_of_offices'] or 0) + int(refDict['no_of_offices_in_uk'] or 0) + int(refDict['no_of_offices_in_france'] or 0) + int(refDict['no_of_offices_in_germany'] or 0) + int(refDict['no_of_offices_in_rest_of_europe'] or 0) + int(refDict['apac_region_presence_no_of_offices'] or 0) + int(refDict['no_of_offices_in_australia'] or 0) + int(refDict['no_of_offices_in_singapore'] or 0) + int(refDict['no_of_offices_in_japan'] or 0) + int(refDict['no_of_offices_in_hongkong'] or 0) + int(refDict['no_of_offices_in_rest_of_apac'] or 0)) > operand:
                    matched = True
            elif keyword.startswith("Operations in"):
                pattern = '(\d{1,})(\+*)'
                operand, operator, region = self.regularExp(pattern, keyword)
                regionCount = int(refDict['americas_region_presence_no_of_offices'] or 0) + int(refDict['apac_region_presence_no_of_offices'] or 0) + int(refDict['europe_region_presence_no_of_offices'] or 0) + int(refDict['no_of_offices_in_india'] or 0) + int(refDict['no_of_offices_in_mecaa_region'] or 0)
                if regionCount > operand:
                    matched = True
            elif keyword.startswith("Sell- thru Telco partners"):
                pattern = '(\d{1,})(\+*)'
                operand, operator, region = self.regularExp(pattern, keyword)
                if (int(refDict['no_of_offices_in_north_america'] or 0) + int(refDict['americas_region_presence_no_of_offices'] or 0) + int(refDict['europe_region_presence_no_of_offices'] or 0) + int(refDict['no_of_offices_in_uk'] or 0) + int(refDict['no_of_offices_in_france'] or 0) + int(refDict['no_of_offices_in_germany'] or 0) + int(refDict['no_of_offices_in_rest_of_europe'] or 0)) > operand:
                    matched = True
            elif keyword == "Multi geography deployment preferred (US, EU, APAC)":
                if ((int(refDict['no_of_offices_in_north_america'] or 0) or int(refDict['americas_region_presence_no_of_offices'] or 0)) and (int(refDict['europe_region_presence_no_of_offices'] or 0) or int(refDict['no_of_offices_in_uk'] or 0) or int(refDict['no_of_offices_in_france'] or 0) or int(refDict['no_of_offices_in_germany'] or 0) or int(refDict['no_of_offices_in_rest_of_europe'] or 0)) and (int(refDict['apac_region_presence_no_of_offices'] or 0) or int(refDict['no_of_offices_in_australia'] or 0) or int(refDict['no_of_offices_in_singapore'] or 0) or int(refDict['no_of_offices_in_japan'] or 0) or int(refDict['no_of_offices_in_hongkong'] or 0) or int(refDict['no_of_offices_in_rest_of_apac'] or 0))):
                    matched = True
            else:
                pattern = '(\d{1,})(\+*)\s*(countries|regions)*'
                operand, operator, region = self.regularExp(pattern, keyword)
                if(region == 'countries' or region == 'regions' or region == ''):
                    matched = eval(refDict['no_of_countries']+str(operator)+str(operand))
        except Exception:
            print traceback.format_exc()
        return matched

    def ideal_sites_network_match_status(self,diary,instant):
        pass

    def estate_match_status(self,diary,estate):
        sample_dict = dict(diary["icp_prediction"]["icp_data"])
        result = False
        try:
            for key,values in sample_dict.items():
                if sample_dict[key] == "":
                    sample_dict[key] = 0
                    continue
                elif re.compile(r"[\D+]").search(values):
                    continue
                else:
                    sample_dict[key] = int(sample_dict[key])
            total_offices = sample_dict["total_no_of_offices"]
            if total_offices != 0:
                         # "usa": sample_dict[""]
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

                elif re.compile(r">\d*%").search(estate):
                    if re.compile(r"60").search(estate) and re.compile(r"India").search(estate):
                        if estate_countries_dict["india"] > 60.0 or estate_region_dict["india_region"] > 60.0:
                            result = True

                    elif re.compile(r"40").search(estate) and re.compile(r"India").search(estate):
                        if estate_countries_dict["india"] > 40.0 or estate_region_dict["india_region"] > 40.0:
                            result = True
        except Exception:
            print traceback.format_exc()

    def revenue_match_status(self,diary,revenue_list):
        result = False
        dict_rev = {}
        list_dict = []
        try:
            industry_extracted =  diary["icp_prediction"]["icp_data"]["industry"].title()
            revenue_dict = {
                "value" : float(diary["icp_prediction"]["icp_data"]["turnover_mn"] or 0),
                "industry" : diary["icp_prediction"]["icp_data"]["industry"].title(),
                "format" : "M"
            }
            if int(revenue_dict["value"] or 0 )>999 and revenue_dict["format"]=="M":
                revenue_dict["value"] = int(int(revenue_dict["value"] or 0 )/1000)
                revenue_dict["format"] = "B"
            if len(revenue_list)==1:
                dict_rev = {}
                dict_rev['value'] = revenue_list[0]
                dict_rev['name'] = ''
                result = self.revenueHelper(dict_rev,revenue_dict)
            else:
                for each_value in revenue_list:
                        dict_rev = {}
                        l = each_value.split('for')
                        dict_rev['value'] = l[0].strip()
                        dict_rev['industry'] = l[1].strip().title()
                        list_dict.append(dict_rev)


            if list_dict and industry_extracted:
                expectedResult = [d for d in list_dict if str(d['industry'])==str(industry_extracted)]
                if expectedResult:
                    dict_rev = expectedResult[0]
                    result = self.revenueHelper(dict_rev,revenue_dict)
        except Exception:
            print traceback.format_exc()
        return result

    def revenueHelper(self,dict_from_list,dict_to_check):
        re_revenue_pattern = "(\$\s?((\d+)\.?(\d+)?)\s?(b|m)\s?\+?)\-?(\$?\s?(\d+)\s?(b|m)\s?\+?)?"
        value = dict_from_list['value']
        format_extracted = dict_to_check['format']
        value_extracted = dict_to_check['value']
        revenue_matched = False
        try:
            if '<' in value:
                re_pattern = '\s?(\d+)\.?(\d+)?\s?(b|m)'
                match = re.search(re_pattern,value,re.IGNORECASE)
                if match:
                    min_value = int(match.group(1))
                    min_format = match.group(3).upper()
                    if (format_extracted=='M' and min_format =='B'):
                        revenue_matched = True
                    elif (format_extracted==min_format):
                        if int(value_extracted)<=int(min_value):
                            revenue_matched = True


            elif '-' in value:
                match = re.search(re_revenue_pattern,value,re.IGNORECASE)
                if match:
                        first_value = int(match.group(2))
                        second_value = int(match.group(7))
                        first_format = str(match.group(5)).upper()
                        second_format = str(match.group(8)).upper()
                        if (format_extracted =="M" and second_format=="B"):
                                if first_format=="M":
                                        if int(value_extracted)>=int(first_value):
                                                revenue_matched = True
                        elif ((format_extracted=="M" and second_format=="M") or (format_extracted =="B" and second_format=="B")):
                                if '+' in value:
                                        if (int(value_extracted)>=int(second_value)) or (int(value_extracted)<=int(second_value)):
                                                revenue_matched = True
                                else:
                                        if int(first_value)<=int(value_extracted) and int(value_extracted)<=int(second_value):
                                                revenue_matched = True
            elif '+' in value:
                match = re.search(re_revenue_pattern,value,re.IGNORECASE)
                if match:
                        min_value = int(match.group(3))
                        min_format = match.group(5).upper()
                        if (format_extracted=="M" and min_format=="B"):
                                revenue_matched = True
                        elif(format_extracted==min_format):
                                if int(value_extracted)>=int(min_value):
                                        revenue_matched = True
        except Exception:
            print traceback.format_exc()
        return revenue_matched

    def no_of_users_match_status(self,diary,users):
        result = False
        try:
            if users: users = users[0]
            employees = str(diary["icp_prediction"]["icp_data"]["employees"])
            pattern = re.compile(r"-|\s*\d+\s*\+")
            if pattern.search(employees):
                employees = list(map(int,re.sub(r"[^0-9\s]","",re.sub(r"-\s*"," ",employees)).split()))
                if len(employees) == 1:
                    employees[0] = employees[0] + 1
                elif len(employees) == 2:
                    employees[1] = employees[1] + 1
            else:
                employees = list(map(int,re.sub(r"[^0-9\s]","",re.sub(r"-\s*"," ",employees)).split()))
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
        except Exception:
            print traceback.format_exc()
        return result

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

    def blended_intent_operation(self,diary,erg_product,status):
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

    def select_blended_intent(self,diary,erg_product):
        product_name = erg_product["Product"]
        product_name = product_name.upper()
        try:
            category_prior_list = []
            final_list = []
            product_list = diary["icp_prediction"]["blended_intent"]["intent_data"]
            if product_name in ["GSIP","IOT CONNECT","SIM CONNECT"]:
                list_1,category_prior_list = self.blendedProductHelper(product_list,str(product_name)+" PR1",category_prior_list)
                list_2,category_prior_list = self.blendedProductHelper(product_list,str(product_name)+" PR2",category_prior_list)
                final_list = list_1+list_2
            else:
                final_list,category_prior_list = self.blendedProductHelper(product_list,str(product_name),category_prior_list)
        except Exception:
            print traceback.format_exc()

        return final_list,category_prior_list

    def blendedProductHelper(self,product_list,product_name,category_prior_list):
        product_mapping_dict = self.blended_intent_map.get(product_name,{})
        final_list = []
        try:
            if product_mapping_dict:
                category = product_mapping_dict["Intent_Category"]
                if "Topic1" in product_mapping_dict and product_mapping_dict["Topic1"]=='':
                   final_list = [d for d in product_list if str(d['intent_category']).lower()==str(category).lower()]
                   category_prior_list.append({category:''})
                if not final_list and product_mapping_dict["Topic1"]!='':
                        topic = product_mapping_dict["Topic1"]
                        final_list = [d for d in product_list if str(d['intent_category']).lower()==str(category).lower()]
                        final_list = [ d for d in final_list if str(d['intent_topic']).lower()==str(topic).lower()]
                        category_prior_list.append({category:topic})
                if not final_list and "Topic2" in product_mapping_dict:
                        topic = product_mapping_dict["Topic2"]
                        final_list = [d for d in product_list if str(d['intent_category']).lower()==str(category).lower()]
                        final_list = [ d for d in final_list if str(d['intent_topic']).lower()==str(topic).lower()]
                        category_prior_list.append({category:topic})
            else :
                print "Maping Fail:", product_name
        except Exception:
            print traceback.format_exc()
        return final_list,category_prior_list

    def selected_products(self,diary):
        product_list = []
        product_list_ = diary["icp_prediction"]["sfdeals_data"]
        worked = []
        for each_category in product_list_:
            product_name = self.get_quest_product(each_category)
            if product_name and product_name not in worked:
                worked.append(product_name)
                # print product_name
                consolidated_list_ = [d for d in self.icp_consolidated if product_name in str(d["Product"].lower())]
                if consolidated_list_ :
                    product_list.extend(consolidated_list_)
        print "mapped_products : ", worked
        return product_list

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

    def degree_of_account(self,diary,blended_intent_data,status):
        engagment = ""
        try:
            if blended_intent_data and "final_category" in blended_intent_data:
                engagment = re.sub(r'\(.*?\)','', blended_intent_data["final_category"]).strip()
        except Exception:
            print traceback.format_exc()
        return engagment

    def engagment_rating(self,icp_basic):
        value = 0
        icp_basic = dict(map(lambda x : (x["key"],x["value"]),icp_basic))
        if icp_basic["icp_fitment"] == "yes":
            value += 1

        if icp_basic["engagment_on_tcl_website"] == "yes" == icp_basic["engagment_on_other websites/journals/review portals"]:
            value += 1
        elif icp_basic["engagment_on_tcl_website"] == "yes" or  icp_basic["engagment_on_other websites/journals/review portals"] == "yes":
            value += 0.5

        if icp_basic["degree_of_account's_focus"] in ["Focusing","Engaging"]:
            value += 1
        elif icp_basic["degree_of_account's_focus"] in ["Qualifying","Researching"]:
            value += 0.5

        if icp_basic["account_engaging_above_threshold"] == "yes":
            value += 1

        value = 3*(float(value)/4)
        return str(value)

    def gen_response(self,diary,erg_product,status):
        blended_intent_data = self.blended_intent_operation(diary,erg_product,status)
        diary["response"][erg_product["Product"]] = [
            {
             "key":"icp_fitment",
             "value" : "yes" if status else "no"
            },
            {
             "key":"engagment_on_tcl_website",
             "value" : self.engagment_on_tcl_website(diary,blended_intent_data,status)
            },
            {
             "key":"engagment_on_other websites/journals/review portals",
             "value" : self.engagment_on_other_website(diary,blended_intent_data,status)
            },
            {
             "key":"degree_of_account's_focus",
             "value" : self.degree_of_account(diary,blended_intent_data,status)
            },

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

    def interface(self,_,gd):
        print "inside interface"
        instant = json.loads(gd.data)
        diary = {}
        diary["icp_prediction"] = dict(instant["icp_prediction"])
        diary["response"] = {}
        data_to_send = {}
        try:
            # print json.dumps(diary["icp_prediction"],indent=4)
            selected_products = self.selected_products(diary)
            self.modify_blended_intent(diary, data_to_send)
            for erg_product in selected_products:
                status = True
                print "--P---",erg_product["Product"], erg_product["Region"]
                if not (self.region_match_status(diary,erg_product["Region"])):
                    status = False
                print "--R---", status
                if status:
                    erg_product["Industry"] = filter(lambda x: x not in ["","NA","N/A"], erg_product["Industry"])
                    if erg_product["Industry"]:
                        if status and not self.industry_match_status(diary,erg_product["Industry"]):
                            status = False
                    erg_product["Global footprint"] = filter(lambda x: x not in ["","NA","N/A"], erg_product["Global footprint"])
                    # print "--I---", status
                    if erg_product["Global footprint"]:
                        if status and not self.global_footprint_match_status(diary,erg_product["Global footprint"]):
                            status = False
                    erg_product["HQ"] = filter(None,erg_product["HQ"])
                    # print "--G---", status
                    if erg_product["HQ"]:
                        if status and not self.hq_match_status(diary,erg_product["HQ"]):
                            status = False
                    # print "--H---", status
                    if "No. Of users" in erg_product and erg_product["No. Of users"] and diary["icp_prediction"]["icp_data"]["employees"]:
                        if status and not self.no_of_users_match_status(diary,erg_product["No. Of users"]):
                            status = False
                    if "Estate" in erg_product and erg_product["Estate"]:
                        if status and not self.estate_match_status(diary,erg_product["Estate"]):
                            status = False
                    erg_product["Revenue"] = filter(lambda x: x not in ["","NA","N/A"], erg_product["Revenue"])
                    # import pdb; pdb.set_trace()
                    if not diary["icp_prediction"]["icp_data"]["turnover_mn"] and diary["icp_prediction"].get("finance",{}).get("value"):
                        diary["icp_prediction"]["icp_data"]["turnover_mn"] = diary["icp_prediction"].get("finance",{}).get("value")
                    if diary["icp_prediction"]["icp_data"]["turnover_mn"] and "Revenue" in erg_product and erg_product["Revenue"]:
                        status = True
                        if status and not self.revenue_match_status(diary,erg_product["Revenue"]):
                            status = False

                    # print "No. Of users : " ,erg_product.get("No. Of users")
                    # print "ICP No. Of users: " , diary["icp_prediction"]["icp_data"]["employees"]
                    print "--F---",status
                    self.gen_response(diary,erg_product,status)
        except Exception:
            print traceback.format_exc()
        try:
            data_to_send["product_propensity_grid"] = self.modify_data(diary["response"])
            for user_data in instant["response_to"]:
                data_to_send["sId"] = user_data["socket_id"]
                socketIO.emit('propensity_grid_data', data_to_send)
                print "Emitted to UI..!!", user_data["socket_id"]
        except Exception:
            print traceback.format_exc()
        return json.dumps({})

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

    def modify_data(self, data):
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
                tooltip_data = filter(lambda x:x['key'] != "Engagment_rating", info)
                tooltip_data = map(lambda x: dict(map(lambda y:(y[0],mapping.get(y[1],y[1])),x.items())),tooltip_data)
                tooltip_data = filter(lambda x:x.get("value",""), tooltip_data)
                modified_data[product_name]["tooltip_data"] = tooltip_data
                modified_data[product_name]["engagment_rating"] = filter(lambda x:x['key'] == "Engagment_rating", info)[0]["value"]
        except Exception as e:
            print "Error in modify_data:\n", traceback.format_exc(), e
        return modified_data

if __name__ == '__main__':
    ICP_Predict().gm_worker.work()
