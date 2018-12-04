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
        with open ('propensity/data/Product_Name_SFDC_mapping.json') as p:
            self.product_name_map =json.load(p)
        with open('propensity/data/intent_mapping.json') as mapp:
            self.blended_category_map = json.load(mapp)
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
            region_check = diary["icp_prediction"]["icp_data"]["hq_region"]
            if region_rec .lower() == region_check.lower():
                matched_region = True
            # if region_rec.lower() =="mecca" and region_check.lower() =="mena":
            #     matched_region = True
        except Exception:
            print traceback.format_exc()
        return matched_region

    def industry_match_status(self,diary,ind_list):
        result = False
        print "--->Industry"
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
        print "--->HQ"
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

    def enterprise_type_match_status(self,diary,productRules):
        print "--->Enterprise"
        EnterpriseRule = []
        try:
            refDict = dict(diary["icp_prediction"]["icp_data"])
            for key, value in refDict.items():
                if re.match(r'^-$', value.strip(), flags=re.I): refDict[key] = re.sub(r'^-$', '', value.strip(), flags=re.I)
                if re.match(r'^N\/?A$', value.strip(), flags=re.I): refDict[key] = re.sub(r'^N\/?A$', '', value.strip(), flags=re.I)
            tierType = self.getTierType(refDict)
            EnterpriseRule = productRules['Enterprise Type']
            if len(EnterpriseRule) == 1:
                if re.match(r'^-$', EnterpriseRule[0].strip(), flags=re.I): EnterpriseRule[0] = re.sub(r'^-$', '', EnterpriseRule[0].strip(), flags=re.I)
                if re.match(r'^N\/?A$', EnterpriseRule[0].strip(), flags=re.I): EnterpriseRule[0] = re.sub(r'^N\/?A$', '', EnterpriseRule[0].strip(), flags=re.I)
        except Exception:
            print traceback.format_exc()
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
            print traceback.format_exc()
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
            print traceback.format_exc()
        return int(operand or 0), operator, region

    def global_footprint_match_status(self,diary,keyword):
        matched = False
        print "--->Global Footprint"
        try:
            if keyword:
                keyword = keyword[0]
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
                if (int(refDict['no_of_offices_in_india'] or 0) and (int(refDict['no_of_offices_in_north_america'] or 0) or int(refDict['americas_region_presence_no_of_offices'] or 0) or int(refDict['no_of_offices_in_south_america'] or 0) or int(refDict['europe_region_presence_no_of_offices'] or 0) or int(refDict['no_of_offices_in_uk'] or 0) or int(refDict['no_of_offices_in_france'] or 0) or int(refDict['no_of_offices_in_germany'] or 0) or int(refDict['no_of_offices_in_rest_of_europe'] or 0) or int(refDict['no_of_offices_in_mecaa_region'] or 0) or int(refDict['apac_region_presence_no_of_offices'] or 0) or int(refDict['no_of_offices_in_australia'] or 0) or int(refDict['no_of_offices_in_singapore'] or 0) or int(refDict['no_of_offices_in_japan'] or 0) or int(refDict['no_of_offices_in_hongkong'] or 0) or int(refDict['no_of_offices_in_rest_of_apac'] or 0))):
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
                if ((int(refDict['no_of_offices_in_north_america'] or 0) or int(refDict['americas_region_presence_no_of_offices'] or 0)) and (int(refDict['europe_region_presence_no_of_offices'] or 0) or int(refDict['no_of_offices_in_uk'] or 0) or int(refDict['no_of_offices_in_france'] or 0) or int(refDict['no_of_offices_in_germany'] or 0) or int(refDict['no_of_offices_in_rest_of_europe'] or 0)) and (int(refDict['apac_region_presence_no_of_offices'] or 0) or int(refDict['no_of_offices_in_australia'] or 0) or int(refDict['no_of_offices_in_singapore'] or 0) or int(refDict['no_of_offices_in_japan'] or 0) or int(refDict['no_of_offices_in_hongkong'] or 0) or int(refDict['no_of_offices_in_rest_of_apac'] or 0))):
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
            print traceback.format_exc()
        return matched

    def ideal_sites_network_match_status(self,diary,keyword_list):
        print "--->Ideal Site"
        result = False
        try:
            result_ = []
            keyword_list = filter(lambda x: x not in ["","NA","N/A"], keyword_list)
            if keyword_list:
                for keyword in keyword_list:
                    matched = False
                    refDict = dict(diary["icp_prediction"]["icp_data"])
                    keyword = keyword.strip().lower()
                    for key, value in refDict.items():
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
                    elif(re.findall('Minimum\s?(\d{1,})\s?location', keyword, re.I)):
                        result = self.regularExp('(\d{1,})', keyword, 'ideal_sites')
                        if(int(refDict['total_no_of_offices'] or 0) >= result[0]):
                            matched = True
                    elif(re.findall('(\d{1,})\s?site', keyword, re.I)):
                        result = self.regularExp('(\d{1,})', keyword, 'ideal_sites')
                        if(int(refDict['total_no_of_offices'] or 0) >= result[0]):
                            matched = True
                    elif(keyword == 'regional multi-country'):
                        regionCount = int(refDict['americas_region_presence_no_of_offices'] or 0) + int(refDict['apac_region_presence_no_of_offices'] or 0) + int(refDict['europe_region_presence_no_of_offices'] or 0) 
                        if regionCount > 0:
                            matched = True
                    elif(keyword == 'north america & apac'):
                        if((int(refDict['no_of_offices_in_north_america'] or 0) or int(refDict['no_of_offices_in_north_america'] or 0) or int(refDict['americas_region_presence_no_of_offices'] or 0)) and (int(refDict['apac_region_presence_no_of_offices'] or 0) or int(refDict['no_of_offices_in_australia'] or 0) or int(refDict['no_of_offices_in_singapore'] or 0) or int(refDict['no_of_offices_in_japan'] or 0) or int(refDict['no_of_offices_in_hongkong'] or 0) or int(refDict['no_of_offices_in_rest_of_apac'] or 0) or int(refDict['no_of_offices_in_india'] or 0))):
                            matched = True
                    elif(keyword == 'asia and india sites'):
                        if((int(refDict['apac_region_presence_no_of_offices'] or 0) or int(refDict['no_of_offices_in_australia'] or 0) or int(refDict['no_of_offices_in_singapore'] or 0) or int(refDict['no_of_offices_in_japan'] or 0) or int(refDict['no_of_offices_in_hongkong'] or 0) or int(refDict['no_of_offices_in_rest_of_apac'] or 0) or int(refDict['no_of_offices_in_mecaa_region'] or 0)) and int(refDict['no_of_offices_in_india'] or 0)):
                            matched = True
                    elif(keyword == 'europe & apac'):
                        if((int(refDict['europe_region_presence_no_of_offices'] or 0) or int(refDict['no_of_offices_in_uk'] or 0) or int(refDict['no_of_offices_in_france'] or 0) or int(refDict['no_of_offices_in_germany'] or 0) or int(refDict['no_of_offices_in_rest_of_europe'] or 0)) and (int(refDict['apac_region_presence_no_of_offices'] or 0) or int(refDict['no_of_offices_in_australia'] or 0) or int(refDict['no_of_offices_in_singapore'] or 0) or int(refDict['no_of_offices_in_japan'] or 0) or int(refDict['no_of_offices_in_hongkong'] or 0) or int(refDict['no_of_offices_in_rest_of_apac'] or 0) or int(refDict['no_of_offices_in_india'] or 0))):
                            matched = True
                    else : matched = True
                    result_.append(matched)
            else:
                result = True
        except Exception:
            print traceback.format_exc()
        if any(result_):
            result = True
        return result

    def estate_match_status(self,diary,erg_product):
        # import pdb; pdb.set_trace()
        print "--->Estate"
        sample_dict = dict(diary["icp_prediction"]["icp_data"])
        estate = erg_product["Estate"]
        region = erg_product["Region"].lower()
        result = False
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
                print traceback.format_exc()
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
            except Exception:
                print traceback.format_exc()
        return result

    def revenue_match_status(self,diary,revenue_list):
        print "--->Revenue"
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
        # import pdb; pdb.set_trace()
        result = False
        print "--->Employees"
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

    # def degree_of_account(self,diary,blended_intent_data,status):
    #     engagment = ""
    #     try:
    #         if blended_intent_data and "final_category" in blended_intent_data:
    #             engagment = re.sub(r'\(.*?\)','', blended_intent_data["final_category"]).strip()
    #     except Exception:
    #         print traceback.format_exc()
    #     return engagment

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
        blended_category = self.blended_category_operation(blended_intent_data)
        diary["response"][erg_product["Product"]] = [
            {
                "key":"icp_fitment",
                "value" : "yes" if status else "no"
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
                "value" : re.sub(r'\(.*?\)','', blended_category["final_category"]).strip()
            },
            {
                "key":"description",
                "value" : blended_category["description"]
            },
            {
                "key":"primary_action",
                "value" : blended_category["primary_action"]
            },
            {
                "key":"supporting_action",
                "value" : blended_category["supporting_action"]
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
            print json.dumps(
                {
                    "blended_intent_data" : True if diary["icp_prediction"]["blended_intent"].get("intent_data") else False,
                    "icp_data" : True if any(diary["icp_prediction"]["icp_data"].values()) else False,
                    "maroon_data" : True if diary["icp_prediction"]["maroon_data"] else False,
                    "sfdeals_data" : True if diary["icp_prediction"]["sfdeals_data"] else False
                },indent=4)
            selected_products = self.selected_products(diary)
            self.modify_blended_intent(diary, data_to_send)
            for erg_product in selected_products:
                status = True
                if not (self.region_match_status(diary,erg_product["Region"])):
                    status = False
                print "--P---",erg_product["Product"], erg_product["Region"], "  : --R---", status
                if status:
                    print "--++---"*7
                    erg_product["Industry"] = filter(lambda x: x not in ["","NA","N/A"], erg_product["Industry"])
                    if erg_product["Industry"]:
                        if status and not self.industry_match_status(diary,erg_product["Industry"]):
                            status = False
                        print "--I---", status
                    erg_product["Global footprint"] = filter(lambda x: x not in ["","NA","N/A"], erg_product["Global footprint"])
                    if erg_product["Global footprint"]:
                        if status and not self.global_footprint_match_status(diary,erg_product["Global footprint"]):
                            status = False
                        print "--G---", status
                    erg_product["HQ"] = filter(None,erg_product["HQ"])
                    if erg_product["HQ"]:
                        if status and not self.hq_match_status(diary,erg_product["HQ"]):
                            status = False
                        print "--H---", status
                    if "No. Of users" in erg_product and erg_product["No. Of users"]:
                        if not diary["icp_prediction"]["icp_data"]["employees"] and "employees" in diary["icp_prediction"]["overview"] and diary["icp_prediction"]["overview"]["employees"]:
                            diary["icp_prediction"]["icp_data"]["employees"] = diary["icp_prediction"]["overview"]["employees"]
                            # print "No. Of users : " ,erg_product.get("No. Of users")
                            # print "ICP No. Of users: " , diary["icp_prediction"]["icp_data"]["employees"]
                        if diary["icp_prediction"]["icp_data"]["employees"] and status and not self.no_of_users_match_status(diary,erg_product["No. Of users"]):
                            status = False
                        print "--U---", status
                    if "Estate" in erg_product and erg_product["Estate"]:
                        if status and not self.estate_match_status(diary,erg_product):
                            status = False
                        print "--E---",status
                    erg_product["Revenue"] = filter(lambda x: x not in ["","NA","N/A"], erg_product["Revenue"])
                    # import pdb; pdb.set_trace()
                    if not diary["icp_prediction"]["icp_data"]["turnover_mn"] and diary["icp_prediction"].get("finance",{}).get("value"):
                        diary["icp_prediction"]["icp_data"]["turnover_mn"] = diary["icp_prediction"].get("finance",{}).get("value")
                    if diary["icp_prediction"]["icp_data"]["turnover_mn"] and "Revenue" in erg_product and erg_product["Revenue"]:
                        if status and not self.revenue_match_status(diary,erg_product["Revenue"]):
                            status = False
                        print "--F---",status
                    if diary["icp_prediction"]["icp_data"]["total_no_of_offices"] and "Ideal sites network" in erg_product and erg_product["Ideal sites network"]:
                        if status and not self.ideal_sites_network_match_status(diary,erg_product["Ideal sites network"]):
                            status = False
                        print "--S---",status        
                    erg_product["Enterprise Type"] = filter(lambda x: x not in ["","NA","N/A"], erg_product["Enterprise Type"])
                    if "Enterprise Type" in erg_product and erg_product["Enterprise Type"]:
                        if status and not self.enterprise_type_match_status(diary,erg_product):
                            status = False
                        print "--Ent---",status
                    print "--Final---",status
                    print "--**---"*7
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
