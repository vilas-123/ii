import json
import re
import traceback
from nltk.corpus import stopwords
from nltk.stem import RegexpStemmer,WordNetLemmatizer
from common.platform_redis import PlatfromCacheDb
from heatmap.heatmap_tab_sender import HeatmapSender
from tatabot.helper.feature_response import FeatureResponse
from tatabot.helper.get_peopledata import getPersonFeatures
from tatabot.helper.strategy_feature_extractor import StrategyFeatureExtractor
from tatabot.worker import newsletter_store
from titlecase import titlecase
import time
from datetime import datetime
from copy import deepcopy
from gearman import GearmanClient
import sys
import random
import itertools
import requests
reload(sys)
sys.setdefaultencoding('utf-8')

class GetFeature(object):

    def __init__(self):
        self.testing_no_data_flag = 1
        self.cache_obj = PlatfromCacheDb()
        self.strategy_obj = StrategyFeatureExtractor()
        self.heatmap_obj = HeatmapSender()
        self.response_obj = FeatureResponse()
        self.person_feature_obj = getPersonFeatures()
        self.wn_lemmatizer = WordNetLemmatizer()
        self.research_key_mapper = {
            "expansion": {"annualreport":"expansion_data"},
            "finance": {"moneycontrol":"financial_results_table","smc":"financial_results", "annualreport":"financial_results"},
            "locations": {"moneycontrol":"plant_locations_list","annualreport":"plant_locations"},
            "product": {"moneycontrol":"product","smc":"product"},
            "shareholding": {"moneycontrol":"shareholding_pattern_table_heading","smc":"shareholding_pattern_table","annualreport":"shareholding_pattern"},
            "technology": {"annualreport":"technology_data"}
        }
        self.config = self.readFile("./web/config.json")
        self.worker_name_config = self.readFile("tatabot/worker_name.config")
        self.country_db = self.readFile("tatabot/helper/country_db.json")["country"]
        self.country_code_data = self.readFile("helper/country_data.json")
        self.regions_mapping = self.readFile("geographic/tata_region_mapping.json")

        self.swot_keys = self.readFile("tatabot/helper/swotKeys.json")
        self.finance_keys = self.readFile("tatabot/helper/financeKeys.json")
        self.ict_syn_main = self.readFile("tatabot/helper/ict_syn_main.json")
        self.ict_syn = self.readFile("tatabot/helper/ict_syn.json")
        self.keyppl_req_data = self.readFile("tatabot/helper/key_people_requirements.json")
        self.desg_syn = self.readFile("tatabot/helper/designation_syn.json")
        self.recent_dev_keys = self.readFile("tatabot/helper/recentDevKeys.json")
        self.overview_keys = self.readFile("tatabot/helper/overviewKeys.json")
        self.heatmap_keys = self.readFile("tatabot/helper/heatmapKeys.json")
        self.gm_client = GearmanClient([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.feedback_btn = """<div class="like-btn"><a href="" class="up-btn" data-value="{tab_name}" data-toggle="modal" data-target="#feedback_modal" data-key='{data_key}' data-type='{data_type}'><i class="fa fa-thumbs-up fa-lg" title="Like"></i></a><a href=""class="down-btn" data-value="overview" data-toggle="modal" data-target="#feedback_modal" data-key='{data_key}' data-type='{data_type}'><i class="fa fa-thumbs-down fa-lg" title="Unlike"></i></a></div>"""

    def readFile(self,path):
        with open(path,"r") as f:
            filedata = json.load(f)
        return filedata

    def generate_html(self,input_dict, heading):
        string = ""
        if input_dict.get("Title"):
            string += "<b>" + input_dict["Title"] + "</b>"
        if input_dict.get("Description"):
            string += "<br>" + input_dict["Description"]
        string = re.sub(r'^(?:\<br\/?\>){1,}|(?:\<br\/?\>){1,}$','',string.strip())
        return string

    def geographyFeature(self, geography_json, query, comp_data,addition_needs,proactive_flag=False):
        regexstem = RegexpStemmer('(?<=ia|ca)ns?$|(?<=e)ans?$')
        channel = addition_needs["channel"]
        company_name = comp_data[0]['company_name'].title() if comp_data else ""
        catched_keywords = []
        country_list = []
        count_dict = {}
        nltk_stopwords = stopwords.words("english")
        country_names = [cn for cn in itertools.chain.from_iterable(self.country_db.values()) if cn.lower() not in nltk_stopwords and len(cn)>1]
        country_code_data = {each["name"]:each["code"] for each in self.country_code_data}
        attributes = {
            "json_type": "geography",
            "attributes_data": {
                "inner_keys": ["geography"]
            }
        }
        final_answer = ""
        no_specific_answer_flag = False
        country_count_exists = False
        try:
            catched_keywords.append("geographic_all_locations")
            country_list = filter(None,sum(map(lambda (continent,countries): map(lambda cnt: cnt["actual_name"] if "actual_name" in cnt else cnt["name"],countries) if continent not in ["source_link"] else [],geography_json.items()),[]))
            if not country_list: geography_json = {}
            country_names.extend(country_list)
            country_names = list(set(map(lambda x:x.strip().lower(),country_names)))

            continents_mapping = {'africa':['africa'],'afro eurasia':['africa','europe','asia'],'eurasia':['europe','asia'],'antarctica':['antarctica'],'asia':['asia'],'australia oceania':['australia oceania'],'australia':['australia oceania'],'oceania':['australia oceania'],'europe':['europe'],'north america':['north america'],'south america':['south america'],'america':['south america','north america']}
            region_vars = ["region","zone","domain","sector","province","division"]

            stemmed_query = " ".join(map(lambda x:regexstem.stem(x), query.strip().lower().split()))
            stemmed_query = re.sub(r'middle east \w+? central asia','mecca',stemmed_query)
            stemmed_query = re.sub(r'asia pacific','apac',stemmed_query)
            query_continents = re.findall(r'\b'+r'\b|\b'.join(continents_mapping.keys())+r'\b',stemmed_query)
            query_countries = re.findall(r'\b'+r'\b|\b'.join(country_names)+r'\b',query.strip().lower())
            query_regions = re.findall(r'\b'+r'\b|\b'.join(self.regions_mapping.keys())+r'\b',stemmed_query)

            if (set(query_regions)<=set(query_continents) or set(query_regions)<=set(query_countries)) and not re.search(r'\b'+r'\b|\b'.join(region_vars)+r'\b',query,re.I):
                query_regions = []

            if query_regions: catched_keywords.append("geographic_regions")
            if query_continents: catched_keywords.append("geographic_continents")
            if query_countries: catched_keywords.append("geographic_countries")

            if country_list:
                if query_regions:
                    flatten_g = filter(lambda x: isinstance(x,dict),sum(geography_json.values(),[]))
                    geo_regions_json = {y.lower():filter(lambda x: x.get('actual_name',"").lower() in self.regions_mapping.get(y,'') or x.get('name',"").lower() in self.regions_mapping.get(y,''), flatten_g) for y in query_regions}
                    geo_regions_json = dict(filter(lambda x:bool(x[1]), geo_regions_json.items()))
                    empty_regions = list(set(query_regions)- set(map(lambda x:x.lower(),geo_regions_json.keys())))
                    if geo_regions_json:
                        final_answer = "These are the location details in " + self.joinStrList(geo_regions_json.keys()) + " region."
                        geo_regions_json["source_link"] = geography_json["source_link"]
                        geography_json = deepcopy(geo_regions_json)
                    if empty_regions:
                        final_answer += " It does not have geographical presence in " + self.joinStrList(empty_regions) + " region."
                        if not geo_regions_json: no_specific_answer_flag = True

                elif query_continents:
                    query_continents = list(itertools.chain.from_iterable(map(lambda x:continents_mapping[x],query_continents)))
                    geo_continent_json = dict(filter(lambda x:x[0].lower() in query_continents and x[0] not in ["source_link"] and x[1],geography_json.items()))
                    empty_continents = list(set(query_continents) - set(map(lambda x:x.lower(),geo_continent_json.keys())))
                    if geo_continent_json:
                        final_answer = "These are the location details in " + self.joinStrList(geo_continent_json.keys()) + "."
                        geo_continent_json["source_link"] = geography_json["source_link"]
                        geography_json = deepcopy(geo_continent_json)
                    if empty_continents:
                        final_answer += " It does not have geographical presence in " + self.joinStrList(empty_continents) + "."
                        if not geo_continent_json: no_specific_answer_flag = True

                elif query_countries:
                    country_name_var = {i[0] if i else "": i for i in self.country_db.values()}
                    cnt_codes_found = list(set(query_countries).intersection(map(lambda x:x.lower(),country_code_data.values())))
                    if cnt_codes_found:
                        query_countries = list(set(query_countries)-set(cnt_codes_found))
                        query_countries.extend([c_name.lower() for c_name,c_code in country_code_data.items() if c_code.lower() in cnt_codes_found])

                    current_countries = {name.lower(): country_name_var[country_code_data[name]] for name in country_list}
                    [current_countries[name].append(name) for name in current_countries if name not in current_countries[name]]

                    found_countries = []
                    for cnt,var in current_countries.items():
                        common_contries = list(set(map(lambda x:x.lower(), var)).intersection(query_countries))
                        if common_contries:
                            found_countries.append(cnt.lower())
                            query_countries = list(set(query_countries)-set(common_contries))

                    # found_countries = [cnt.lower() for cnt,var in current_countries.items() if set(map(lambda x:x.lower(), var)).intersection(query_countries)]

                    geo_country_json = dict(map(lambda x:(x[0],filter(lambda y:re.search(r'\b'+r'\b|\b'.join(found_countries)+r'\b',y.get('name',''),flags=re.IGNORECASE) if isinstance(y,dict) and found_countries else None,x[1])),geography_json.items()))
                    geo_country_json = dict(filter(lambda x:x[1],geo_country_json.items()))

                    empty_countries = list(set(query_countries) - set(found_countries))
                    if geo_country_json:
                        final_answer = "These are the location details in " + self.joinStrList(found_countries) + "."
                        geo_country_json["source_link"] = geography_json["source_link"]
                        geography_json = deepcopy(geo_country_json)
                    if empty_countries:
                        final_answer += " It does not have geographical presence in " + self.joinStrList(empty_countries) + "."
                        if not geo_country_json: no_specific_answer_flag = True
                elif channel in ["SFB"]:
                    final_answer = "Here is the geographical presence"
                    # attributes["attributes_data"]["inner_keys"].append("geography")
                    # attributes["json_type"] = "geography"
                elif channel not in ["SFB"]:
                    country_list = list(set(country_list))
                    final_answer = company_name + " is located in: <br>"
                    for c in country_list:
                        btn_htm = ""
                        if c in count_dict:
                            cc = count_dict[c]
                            btn_htm = self.feedback_btn.format(tab_name="geographic", data_key=cc, data_type=cc)
                        final_answer += '<div class="answer-div">' + c + btn_htm + "</div>"

            if no_specific_answer_flag and final_answer: final_answer += " But here is the overall presence of the company."
            country_count_exists = any(map(lambda x:x.get('count', False) if isinstance(x,dict) else False,sum(geography_json.values(),[])))
            if final_answer and country_count_exists:
                final_answer += "<br>Click on the country name for more detailed information."
            if not final_answer and not proactive_flag and self.testing_no_data_flag:
                final_answer = random.choice(self.response_obj.no_data_prefix).format("location details" + random.choice([""," of this company"," of "+company_name]))
        except Exception as e:
            print "Exception in geography feature", e, traceback.format_exc()
        final_answer = re.sub(r'^(?:\<br\/?\>){1,}|(?:\<br\/?\>){1,}$','',final_answer.strip())
        final_answer.strip()
        return final_answer, attributes, catched_keywords, geography_json

    def swotFeature(self, swot_json, user_query, comp_data, addition_needs,proactive_flag=False):
        channel = addition_needs["channel"]
        company_name = comp_data[0]["company_name"] if comp_data else ""
        result = []
        catched_keywords = []
        found_inner_keys = []
        found_outer_keys = []
        attributes = {
            "json_type": "swot",
            "attributes_data": {
                "inner_keys": [],
                "outer_keys": []
            }
        }
        resp = ""
        try:
            if bool(re.search(r'\bswot\b', user_query, flags=re.I)):
                catched_keywords.append("swot")
                if "swot" in swot_json and swot_json["swot"] and any(map(lambda x:bool(x[1]),swot_json["swot"].items())):
                    found_outer_keys.append("swot")
                    for heading in ["strengths", "weaknesses", "opportunities", "threats"]:
                        if swot_json["swot"].get(heading):
                            found_inner_keys.append(heading)
                            output = list(map(lambda x: self.generate_html(x, heading), swot_json["swot"][heading]))
                            if output:
                                # button_htm = """<div class="like-btn"><a href="" class="up-btn" data-value="swot" data-toggle="modal" data-target="#feedback_modal" data-key='"""+heading+"""' data-type='"""+heading+"""'><i class="fa fa-thumbs-up fa-lg" title="Like"></i></a><a href="" class="down-btn" data-value="swot" data-toggle="modal" data-target="#feedback_modal" data-key='"""+heading+"""' data-type='"""+heading+"""'><i class="fa fa-thumbs-down fa-lg" title="Unlike"></i></a></div>"""
                                button_htm = self.feedback_btn.format(tab_name="swot", data_key=heading, data_type=heading)
                                init_string = '<div class="answer-div">' + "<b>" + heading.capitalize() + "</b>" + button_htm + "</div>"
                                output.insert(0,init_string)
                                result.extend(output)
                    resp_data = "<br>".join(result)
                    if resp_data and channel in ["SFB"]:
                        resp = "Here is the SWOT information."
                    elif resp_data and channel in ["sfb_online"]:
                        resp = resp_data
                elif "summary" in swot_json and swot_json["summary"]:
                    found_outer_keys.append("summary")
                    init_string = "<b>" + "SWOT SUMMARY" + "</b><br>"
                    button_htm = self.feedback_btn.format(tab_name="swot", data_key='summary', data_type='summary')
                    resp = '<div class="answer-div">' + init_string + swot_json["summary"] + button_htm + "</div>"
            else:
                for heading, keywords in self.swot_keys.items():
                    if re.search(r'\b' + r'\b|\b'.join(keywords) + r'\b',user_query,flags=re.I):
                        catched_keywords.append(heading)
                        if "swot" in swot_json and swot_json["swot"].get(heading):
                            found_inner_keys.append(heading)
                            output = list(map(lambda x: self.generate_html(x, heading), swot_json["swot"][heading]))
                            if output:
                                button_htm = self.feedback_btn.format(tab_name="swot", data_key=heading, data_type=heading)
                                init_string = '<div class="answer-div">' + "<b>" + heading + "</b>" + button_htm + "</div>"
                                output.insert(0,init_string)
                                result.extend(output)
                resp_data = "<br>".join(result)
                if resp_data and channel in ["SFB"]:
                    resp = "Here are the {}.".format(self.joinStrList(found_inner_keys)) if found_inner_keys else ""
                elif resp_data and channel in ["sfb_online"]:
                    resp = resp_data
        except Exception as e:
            print "Exception in swot get feature: ", e
            print traceback.format_exc()
        attributes["attributes_data"]["inner_keys"] = found_inner_keys
        attributes["attributes_data"]["outer_keys"] = found_outer_keys

        no_data_keys = list(set(catched_keywords)-set(found_inner_keys+found_outer_keys))
        if no_data_keys and not proactive_flag and self.testing_no_data_flag:
            if "summary" in found_outer_keys:
                resp = self.response_obj.swotNoDataResp(comp_data[0]["company_name"], no_data_keys) + "<br>But, This is what I found:<br><br>" + resp
            else:
                resp = "<br>".join([resp,self.response_obj.swotNoDataResp(company_name, no_data_keys)])
                resp = re.sub(r'^(?:\<br\/?\>){1,}|(?:\<br\/?\>){1,}$','',resp)
        if "swot" in catched_keywords: catched_keywords.extend(["strengths", "weaknesses", "opportunities", "threats"])
        resp = re.sub(r'^(?:\<br\/?\>){1,}|(?:\<br\/?\>){1,}$','',resp.strip())
        return resp, attributes, catched_keywords

    def quarterYearExtractor(self, query):
        now = datetime.now()
        query = query.strip().lower()
        quarter = []
        year = ""
        # query = "show me information of third quarter  and second quarter of 2016"
        # r"\b((one\s+?fourth)|(\s(of a year|quarter|qtr|qrtr|of year)))\b" , r"(1/4 *(?:th)\s(?:of a year|of year|qtr|qrtr|quarter))"
        match = re.search('\d{4}', query)
        partial_match = re.search(r'\bfy\s*?(\d{2})',query)
        if match:
            year = match.group(0)
        elif partial_match and partial_match.groups():
            yr = partial_match.groups()[0]
            year = '19' + yr if int('20' + yr) > now.year else '20' + yr
        else:
            if re.findall(r"((this)|(current))\s+(year)" , query):
                year = str(now.year)
            elif re.findall(r"((last)|(previous|past))\s+(year)" , query):
                year = str(int(now.year) - 1)
        regex_dct = {
                "Q1" : [r"(?:1\w{2}?|first) ?(qrtr|qtr|quarterl?y?) ?"  ],
                "Q2" : [r"(?:2\w{2}?|second) ?(qrtr|qtr|quarterl?y?) ?"],
                "Q3" : [r"(?:3\w{2}?|third) ?(qrtr|qtr|quarterl?y?) ?"],
                "Q4" : [r"(?:4\w{2}?|fourth) ?(qrtr|qtr|quarterl?y?) ?"]
        }
        for rex_key, rex_patrn in regex_dct.items():
            for pattern in rex_patrn:
                val = ', '.join(re.findall(pattern , query))
                if val:
                    quarter.append(rex_key)
                    break
        current_qtr = re.findall(r"((this)|(current))\s+(quarter|qtr|qrtr)" , query)
        if current_qtr:
            quarter_str, quarter_int = self.getCurrentQuareter()
            quarter.append(quarter_str)
            year = str(now.year)
        if re.findall(r"(past|previous|last)\s+(quarter|qtr|qrtr)" , query):
            quarter_str, quarter_int = self.getCurrentQuareter()
            if quarter == 1:
                quarter.append("Q4")
                if not year:
                    year = str(now.year - 1)
            else:
                quarter.append("Q"+str(quarter_int-1))
                if not year:
                    year = str(now.year)
        return quarter, year

    def getCurrentQuareter(self):
        month = int(time.strftime("%m")) - 1
        quarter = month / 3 + 1
        quarter_str = "Q" + str(quarter)
        return quarter_str, quarter

    def financeFeature(self, finance_json, user_query, comp_data,addition_needs,proactive_flag=False):
        response_text = ""
        company_name = ""
        user_query = user_query.strip().lower()
        # user_query = "country wise finance info"
        #if "insights" in finance_json: del finance_json["insights"]
        found_outer_keys = []
        found_inner_keys = []
        ptrn_dct = {}
        catched_keywords = []
        pre_fix = False
        all_finance_keys = ["Total Revenue", "Net Income","Operating Income", "Cost of Revenue", "Income After Tax", "Income Before Tax", "Gross Profit"]
        try:
            crncy = finance_json.get("currency", "")
            if crncy.startswith("STATEMENT") : crncy = ""
            if finance_json.get("format","") and crncy:
                if str(finance_json["format"]).lower().endswith("s"):
                    finance_json["format"] = str(str(finance_json["format"])[:-1])
                crncy = str("{0} {1}").format(str(finance_json["format"]).lower(),str(crncy))
            company_name = comp_data[0].get("company_name", "") if comp_data and comp_data[0] else ""
            insights_pattern = [
                "<b>Financial Insights for "+company_name+ " are as follows: </b><br><br>",
                "<b>Financial Insights are : </b><br><br>"
                ]

            if re.findall(r"(insights?|outcomes?)" , user_query):
                catched_keywords.append("insights")
                if "insights" in finance_json and "insights" in finance_json["insights"] and isinstance(finance_json["insights"]["insights"], list) and finance_json["insights"]["insights"]:
                    ptrn_dct["insights"] = random.choice(insights_pattern) +"<br>".join(finance_json["insights"]["insights"])
                    pre_fix = True
            elif re.findall(r"(country|region|countrywise|regionwise)" , user_query):
                catched_keywords.append("country_pie_dict")
                if "country_pie_dict" in finance_json and finance_json["country_pie_dict"] and isinstance(finance_json["country_pie_dict"], list):
                    country_pie_dict_format = "million" +" "+ finance_json["currency"] if crncy else ""
                    found_outer_keys.append("country_pie_dict")
                    country_wise_pattern = ""
                    for cntry_dct in finance_json["country_pie_dict"]:
                        value = cntry_dct["revenue"]
                        if value and not (isinstance(value,str) or isinstance(value,unicode)):
                            value =  float(value)/1000000
                            if (str(value).startswith("0.000") or "e" in str(value).lower()): value = float(cntry_dct["revenue"])/1000
                        country_wise_pattern += cntry_dct["country_name"] + " : " + str(value) +" "+country_pie_dict_format + "<br>"
                    ptrn_dct["country_pie_dict"] = country_wise_pattern
            else:
                all_keys,found_keys,outer_keys,return_val = [],[],["yearly", "quarterly"],""
                all_keys.extend(outer_keys)
                # added
                patterns,response_text = [],""
                quarter_list, year = self.quarterYearExtractor(user_query)
                all_keys.extend(list(set(sum(map(lambda x : finance_json[x].keys(),list(set(outer_keys).intersection(finance_json.keys()))),[]))))
                all_keys.extend(all_finance_keys)
                all_keys = list(set(all_keys))
                for keyword in all_keys:
                    if bool(re.search(r'\b' + str(keyword.lower()) + r'\b', user_query.lower())):
                        found_keys.append(keyword)
                    # added
                    elif keyword in self.finance_keys:
                        for keys in self.finance_keys[keyword]:
                            if bool(re.search(r'\b' + str(keys.lower()) + r'\b', user_query.lower())):
                                    found_keys.append(keyword)

                found_outer_keys = list(set(outer_keys)&set(found_keys))
                found_inner_keys = list(set(found_keys)-set(outer_keys))

                # print found_inner_keys, found_outer_keys

                if not found_outer_keys and not proactive_flag: found_outer_keys.append("yearly")
                if not found_inner_keys and not proactive_flag: found_inner_keys.extend(all_finance_keys)
                if not year:
                    now = datetime.now()
                    year = str(now.year)

                for outer_key in found_outer_keys:
                    if outer_key in finance_json and isinstance(finance_json[outer_key], dict):
                        for inner_key in found_inner_keys:
                            if inner_key in finance_json[outer_key] and isinstance(finance_json[outer_key][inner_key], list):
                                if quarter_list:
                                    qrtr_resp = []
                                    if year:
                                        for quarter in quarter_list:
                                            full_key = quarter+"'"+year
                                            for dct in finance_json[outer_key][inner_key]:
                                                if full_key in dct:
                                                    qrtr_resp.append(full_key +" : " + dct[full_key]+" "+str(crncy))

                                        if not qrtr_resp:
                                            for quarter in quarter_list:
                                                for dct in finance_json[outer_key][inner_key]:
                                                    if dct and dct.keys()[0].startswith(quarter):
                                                        qrtr_resp.append(dct.keys()[0] +" : " + dct[dct.keys()[0]]+" "+str(crncy))

                                    if qrtr_resp:
                                        ptrn_dct[outer_key+"_"+inner_key] = inner_key +" in "+ ", ".join(qrtr_resp)
                                        if found_inner_keys != all_finance_keys:
                                            ptrn_dct[outer_key+"_"+inner_key] = "<b>" + inner_key + "</b> in " + ", ".join(qrtr_resp)
                                            pre_fix = True
                                elif year:
                                    for dct in finance_json[outer_key][inner_key]:
                                        if year in dct:
                                            # ptrn_dct[outer_key+"_"+inner_key] = inner_key+ "(Yearly) : "+dct[year] +" "+str(crncy)
                                            ptrn_dct[outer_key+"_"+inner_key] = inner_key + " in " + year + " was " + dct[year] + " " +str(crncy)
                                            if found_inner_keys != all_finance_keys:
                                                ptrn_dct[outer_key+"_"+inner_key] = "<b>" + inner_key + "</b> in " + year + " was " + dct[year] + " " +str(crncy)
                                                pre_fix = True
                                            break
                                    #else:
                                        #if "text" in dct:
                                        if not outer_key+"_"+inner_key in ptrn_dct and "text" in dct:
                                            if crncy.lower() not in dct["text"].lower():
                                                float_val = re.findall("\d+\.\d+", dct["text"])
                                                if float_val:
                                                    dct["text"] = dct["text"].replace(float_val[0], str(float_val[0])+" "+str(crncy) )
                                            ptrn_dct[outer_key+"_"+inner_key] = dct["text"]
                                            # to bold specific sub-category
                                            if found_inner_keys != all_finance_keys:
                                                ptrn_dct[outer_key+"_"+inner_key] = re.sub(r'\b'+inner_key+r'\b','<b>'+inner_key+'</b>',dct["text"])
                                                pre_fix = True

        except Exception as e:
            print "Exception in finace get feature: ", e
            print traceback.format_exc()

        for pkey, p in ptrn_dct.items():
            button_htm = self.feedback_btn.format(tab_name="finance", data_key=pkey, data_type=pkey)
            response_text += '<div class="answer-div">' + p + button_htm + "</div>"

        if response_text:
            response_text = "<b>The Financial Information for " + company_name + ": </b>" + response_text if not pre_fix else response_text

        attributes = {
            "json_type": "finance",
            "attributes_data": {
                "outer_keys": list(set(found_outer_keys)),
                "inner_keys": list(set(found_inner_keys))
            }
        }
        response_text = re.sub(r'^(?:\<br\/?\>){1,}|(?:\<br\/?\>){1,}$','',response_text.strip())
        catched_keywords.extend(list(set(found_outer_keys)) + list(set(found_inner_keys)))
        no_data_keys = list(set(catched_keywords) - set(sum(map(lambda x:x.split("_"),(ptrn_dct.keys())),[])))
        if set(all_finance_keys) <= set(no_data_keys): no_data_keys = ["finance"]
        if no_data_keys and not response_text and not proactive_flag and self.testing_no_data_flag:
            response_text = response_text + self.response_obj.financeNoDataResp(company_name, no_data_keys)
        return response_text, attributes, catched_keywords

    def ictFeatureValue(self, each_dic,key,return_value,all_names):
        if each_dic["name"] not in all_names:
            all_names.append(each_dic["name"])
            value = "<b>" + each_dic["name"] + "</b> : "+ str(each_dic[key]) + " million dollars"
            if value not in return_value: return_value.append(value)
        return return_value

    def ictExtractor(self, ict_json, query, comp_data, ctype, proactive_flag):
        response_text = ""
        company_name = ""
        catched_keywords = []
        ict_json,company_name = ict_json if isinstance(ict_json,dict) else ict_json[0]["company_data"] , comp_data[0].get("company_name", "") if comp_data and comp_data[0] else ""
        query,selected_main,outer_keys_match ,all_names,response_text ,return_value = query.lower(),"",[],[],"",[]
        selected_middle_keys = []
        selected_inner_keys = []
        channels,segments,subsegments = [],[],[]
        if ict_json:
            try:
                priorities = ["bySegment","byFunction","byChannel"]
                outer_keys_match = list(set(list(set(sum(self.ict_syn_main.values(),[])))).intersection(query.split()))
                if outer_keys_match : outer_keys_match = sorted(list(set(filter(lambda x : list(set(outer_keys_match).intersection(self.ict_syn_main[x])), self.ict_syn_main.keys())).intersection(ict_json.keys())), key = priorities.index)
                if outer_keys_match : selected_main  = outer_keys_match[0]

                inner_keys_match = sorted(filter(lambda x: x in query, sorted(list(set(sum(self.ict_syn.values(),[]))), key = len)[-1::-1]) , key = len)[-1::-1]
                selected_inner_keys = filter(lambda x : list(set(inner_keys_match).intersection(self.ict_syn[x])), self.ict_syn.keys())
                selected_middle_keys = list(set(selected_inner_keys).intersection(ict_json["bySegment"].keys() if "bySegment" in ict_json else []))

                if ("bySegment" in selected_main or selected_inner_keys or selected_middle_keys) and ("bySegment" in ict_json):
                    if selected_middle_keys:
                        for selected_middle in selected_middle_keys:
                            for each_dic in filter(lambda x:x["name"] in selected_inner_keys, ict_json["bySegment"][selected_middle]["subSegment"]):
                                return_value = self.ictFeatureValue(each_dic,"value",return_value,all_names)
                                if return_value:
                                    channels.append("bySegment")
                                    segments.append(selected_middle)
                        if (not return_value):
                            if selected_main and ("bySegment" not in selected_main):
                                for each_dic in filter(lambda x:x["name"] in selected_inner_keys, ict_json[selected_main]):
                                    return_value = self.ictFeatureValue(each_dic,"y",return_value,all_names)
                                    if return_value:
                                        channels.append(selected_main)
                            else:
                                for selected_middle in selected_middle_keys:
                                    for each_dic in filter(lambda x:x["name"], ict_json["bySegment"][selected_middle]["subSegment"]):
                                        return_value = self.ictFeatureValue(each_dic,"value",return_value,all_names)
                                        if return_value:
                                            segments.append(selected_middle)
                                            channels.append("bySegment")
                    if selected_inner_keys and (not return_value):
                        for selected_middle in ict_json["bySegment"].keys():
                            for each_dic in filter(lambda x:x["name"] in selected_inner_keys, ict_json["bySegment"][selected_middle]["subSegment"]):
                                return_value = self.ictFeatureValue(each_dic,"value",return_value,all_names)
                                if return_value:
                                    channels.append(selected_main)
                                    segments.append(selected_middle)
                if (selected_inner_keys or selected_main) and (not return_value):
                    if selected_main and ("bySegment" not in selected_main):
                        for each_dic in filter(lambda x:x["name"] in selected_inner_keys, ict_json[selected_main]):
                            return_value = self.ictFeatureValue(each_dic,"y",return_value,all_names)
                            if return_value:
                                channels.append(selected_main)
                                subsegments.append(selected_inner_keys)
                        if (not return_value):
                            for each_dic in filter(lambda x:x["name"], ict_json[selected_main]):
                                return_value = self.ictFeatureValue(each_dic,"y",return_value,all_names)
                                if return_value:channels.append(selected_main)
                    else :
                        for selected_main in filter(lambda x: x in ["byFunction","byChannel"], ict_json.keys()):
                            for each_dic in filter(lambda x:x["name"] in selected_inner_keys, ict_json[selected_main]):
                                return_value = self.ictFeatureValue(each_dic,"y",return_value,all_names)
                                if return_value:channels.append(selected_main)
                if (not return_value) and "bySegment" in outer_keys_match:
                    for selected_middle in ict_json["bySegment"].keys():
                        subSegment_data = filter(lambda x:x["name"], ict_json["bySegment"][selected_middle]["subSegment"])
                        for indx,each_dic in enumerate(subSegment_data):
                            if indx == 0: return_value.append('<b><u>'+selected_middle+':</u></b>')
                            return_value = self.ictFeatureValue(each_dic,"value",return_value,all_names)
                            if return_value:
                                channels.append("bySegment")
                                segments.append(selected_middle)
                            if indx == len(subSegment_data) - 1: return_value.append('<br>')

                if (not return_value) and not proactive_flag:
                    selected_inner_keys = ["Total ICT Expenditure"]
                    for selected_main in filter(lambda x: x in ["byFunction","byChannel"], ict_json.keys()):
                        for each_dic in filter(lambda x:x["name"] in selected_inner_keys, ict_json[selected_main]):
                            return_value = self.ictFeatureValue(each_dic,"y",return_value,all_names)
                            if return_value:
                                subsegments.append(each_dic["name"])
                                channels.append(selected_main)
                # print "****************",channels,list(set(segments)),subsegments
            except Exception:
                print "ict feature extraction exception occurred"
                print traceback.format_exc()
            button_htm = ""
            if ctype:
                button_htm = self.feedback_btn.format(tab_name="ict", data_key="ict", data_type="ict")

            if return_value:
                if len(return_value) > 1:
                    # return_value = list(set(return_value))
                    # last_value = str(return_value[-1])
                    # return_value = return_value[0:len(return_value)-1]
                    # response_text = "The Expenditure on : "+button_htm+"<br/>" + ", <br/>".join(return_value) + " and " + last_value + "."
                    feature_resp = re.sub(r'^(?:\<br\/?\>){1,}|(?:\<br\/?\>){1,}$','',"<br>".join(return_value).strip())
                    response_text = '<div class="answer-div">' + "The Expenditure on: " + "<br>" + feature_resp + button_htm + "</div>"
                    response_text = re.sub(r'(?:<br\/?>){3,}','<br><br>', response_text)
                else:
                    return_value = list(set(return_value))
                    # Total ICT Expenditure
                    text_val = "".join(return_value)
                    response_text = '<div class="answer-div">' + "The Expenditure on " + text_val + "." + button_htm + "</div>"
                    if "Total ICT" in text_val:
                        response_text = '<div class="answer-div">' + text_val + button_htm + "</div>"

        attributes = {
            "json_type": "ict",
            "attributes_data": {
                "outer_keys": list(set(channels)),
                "inner_keys": list(set(segments))
            }
        }
        response_text = re.sub(r'^(?:\<br\/?\>){1,}|(?:\<br\/?\>){1,}$','',response_text.strip())
        catched_keywords.extend(list(set(channels)) + list(set(segments)))
        suffix_keys = list(set(selected_middle_keys + selected_inner_keys))
        if suffix_keys:
            catched_keywords = sum(map(lambda x:map(lambda y:"_".join([x,y]),suffix_keys),catched_keywords),[])
        return response_text, attributes, catched_keywords

    def ictFeature(self, ict_json, query, comp_data,addition_needs, proactive_flag=False):
        catched_keywords = []
        found_keys = []
        company_name = comp_data[0]["company_name"] if comp_data else ""
        if re.findall(r"(country wise|nation wise|region wise)", query):
            catched_keywords.append("country_wise")
            response_text = ""
            attributes = {
                "json_type": "ict",
                "attributes_data": {
                    "outer_keys": [],
                    "inner_keys": []
                }
            }

            if "country_segment_list" in ict_json and isinstance(ict_json["country_segment_list"], list):
                found_keys.append("country_wise")
                for contry_dct in ict_json["country_segment_list"]:
                    temp_response_text, _, _ = self.ictExtractor(contry_dct["company_data"], "by segment total ict spending", comp_data, False, proactive_flag)
                    if temp_response_text and contry_dct["country_name"]:
                        response_text+= "<b>"+contry_dct["country_name"] + "</b> : " +str(temp_response_text)+"<br>"
        else:
            response_text, attributes, catched_keywords = self.ictExtractor(ict_json, query, comp_data, True, proactive_flag)
        if not response_text and not proactive_flag and self.testing_no_data_flag:
            if "country_wise" in catched_keywords:
                response_text = random.choice(self.response_obj.no_data_prefix).format("country wise ICT spending details" + random.choice([""," of this company"," of " + company_name]))
                if any(map(lambda x:bool(ict_json.get(x)),["bySegment","byFunction","byChannel"])):
                    response_text += " But these are the expanditure details."
            else:
                response_text = random.choice(self.response_obj.no_data_prefix).format("ICT spending details" + random.choice([""," of this company"," of " + company_name]))
        return response_text, attributes, catched_keywords

    def peopleFeature(self, people_json, user_query, comp_data, redis_person, current_query_person):
        conj_list = ["&","and",","]
        returnvalue = {}
        finalize_designation_list = []
        desg_key = ""
        match = re.findall(r'('+'|'.join(self.desg_syn.keys())+')', user_query)
        check_designations = []
        if match:
            desg_key = match[0]
            check_designations = self.desg_syn[desg_key]
        for each in people_json:
            designations = re.split(r'|'.join(conj_list), each["title"])
            # for valz in conj_list:
            #     if valz in each["title"]:
            #         designations = each["title"].split(valz)
            #         break
            if not designations:
                designations = [ each["title"] ]

            designations = [ i.strip().lower() for i in designations]
            if bool(set(designations) & set(check_designations)):
                return each

            for each_valz in designations:
                each_valz = re.sub('\s+',' ',re.sub('[^a-z0-9 ]', ' ', each_valz.strip().lower()))
                cleaned_user_query = re.sub('\s+',' ',re.sub('[^a-z0-9 ]', ' ', user_query.strip().lower()))
                if each_valz and re.findall(r'\b('+each_valz+r')\b', cleaned_user_query) and not current_query_person:
                    finalize_designation_list.append([each_valz,each])
                    break
        # print "###################", finalize_designation_list
        if finalize_designation_list:
            finalize_designation_list = sorted(finalize_designation_list,key = lambda x:len(x[0].split()), reverse = True)
            return finalize_designation_list[0][1]
        for each in people_json:
            cleaned_user_query = re.sub(r'\s+',' ',re.sub('[^a-z0-9 ]',' ',user_query.strip().lower()))
            person_name = re.sub(r'\s+',' ',re.sub('[^a-z0-9 ]',' ',str(each["fullName"].encode("utf-8")).strip().lower()))
            if person_name in cleaned_user_query:
                return each
        # for each in people_json:
        #     if str(each["fullName"].encode("utf-8")).lower().split()[0] in user_query.lower():
        #         return each
        if current_query_person:
            print "person_name_in_query"
            for each in people_json:
                if not list(set(redis_person.lower().split()) - set(each["fullName"].lower().split())):
                    return each
        # for each in people_json:
        #     if filter(lambda x:x in user_query.lower() and len(x)>2, str(each["fullName"].encode("utf-8")).lower().split()):
        #         return each
        return returnvalue

    def handle_element(self, elem, output):
        for each in elem:
            if "title" in each and each["title"]:
                # button_htm = """<div class="like-btn"><a href="" class="up-btn" data-value="people" data-toggle="modal" data-target="#feedback_modal" data-key='"""+each["id"]+"""' data-type='"""+each["id"]+"""'><i class="fa fa-thumbs-up fa-lg" title="Like"></i></a><a href=""class="down-btn" data-value="people" data-toggle="modal" data-target="#feedback_modal" data-key='"""+each["id"]+"""' data-type='"""+each["id"]+"""'><i class="fa fa-thumbs-down fa-lg" title="Unlike"></i></a></div>"""
                button_htm = self.feedback_btn.format(tab_name="people", data_key=each["id"], data_type=each["id"])
                output.append(dict(title = each["title"],fullName = each["fullName"],email = each["email"],
                                   people_id=each["id"], button_html = button_htm, geography = each.get("geography",""),
                                   contact =each.get("contact","")))
            if "children" in each:
                msg = each["children"]
                output = self.handle_element(msg, output)
        return output

    def subsidiaryfeature(self, subsidiary,sequence,steps,lenght):
        formating= "&nbsp;&nbsp;&nbsp;&nbsp;"
        try:
            for each_sub in subsidiary:
                lenght -= 1
                sequence += formating*steps + each_sub["name"] + ", " + each_sub["country"] + ",\n"
                # if "children" in each_sub:
                #     steps += 1
                #     lenght = len(each_sub["children"])
                #     sequence = subsidiaryfeature(each_sub["children"],sequence,steps,lenght)
                # elif not lenght: steps-=1
        except Exception as e:
            print "Exception in subsidiary extraction"
        return sequence

    def create_link(self, link_text):
        try:
            link_text = link_text.strip().lower()
            website = ("https://" if self.config["production_server"] else "http://") + link_text if not link_text.startswith("http") and link_text else link_text
            if website:
                resp = requests.get(website,timeout=5)
                if resp.status_code == 200:
                    link_text = str(resp.url).strip("/") if "url" in dir(resp) else website
        except Exception as e:
            print "Handled Error in create_link:\n", e
        return link_text

    def overviewFeature(self, overview_json, user_query, comp_data,addition_needs,proactive_flag= False):

        inner_key = []
        channel = addition_needs["channel"]
        response_text = ""
        # print "call to overview feature :::"
        company_name = comp_data[0].get("company_name", "") if comp_data else ""
        catched_keys = []
        ptrn_dct = {}
        overview_data = overview_json.get("overview", {})

        try:
            for word, word_syn in self.overview_keys.items():
                for synonym in word_syn:
                    if bool(re.search(r'\b' + str(synonym.lower()) + r'\b', user_query.lower())):
                        catched_keys.append(word)
                        if word in overview_data:
                            if word == "subsidiary":
                                data_string = ""
                                if overview_data[word] and "children" in overview_data[word] and isinstance(overview_data[word]["children"], list):
                                    data_string = self.subsidiaryfeature(overview_data[word]["children"], "", 0, len(overview_data[word]["children"]))
                            elif word == "website":
                                data_string = self.create_link(overview_data[word])
                            else:
                                data_string = overview_data[word]
                            if data_string:
                                if isinstance(data_string, int): data_string = str(data_string)
                                ptrn_dct[word] = self.response_obj.overviewResp(company_name, word, data_string)
                                break
            if not catched_keys: catched_keys.append("description")
        except Exception as e:
            print "Error in overviewFeature:\n", traceback.format_exc(),e

        if not ptrn_dct and not proactive_flag:
            data_string = overview_data.get("description","")
            if data_string:
                if isinstance(data_string, int): data_string = str(data_string)
                ptrn_dct["description"] = self.response_obj.overviewResp(company_name, "description", data_string)

        no_data_keys = list(set(catched_keys) - set(ptrn_dct.keys()))
        if 'description' in ptrn_dct.keys(): catched_keys.extend(self.overview_keys.keys())
        if channel in ["SFB"]:
            response_text = ""
            if "description" in ptrn_dct:
                del ptrn_dct["description"]
                inner_key.append("description")
                response_text = "Here is the description."
            elif "subsidiary" in ptrn_dct:
                del ptrn_dct["subsidiary"]
                inner_key.append("subsidiary")
                response_text = "These are the subsidiaries."

        for pkey, p in ptrn_dct.items():
            button_htm = self.feedback_btn.format(tab_name="overview", data_key=pkey, data_type=pkey)
            response_text += '<div class="answer-div">' + p + button_htm + "</div>"

        attributes = {
            "json_type": "overview",
            "attributes_data": {
                "inner_keys": inner_key
            }
        }
        response_text = re.sub(r'^(?:\<br\/?\>){1,}|(?:\<br\/?\>){1,}$','',response_text.strip())
        if no_data_keys and not proactive_flag and self.testing_no_data_flag:
            response_text += " " + self.response_obj.overviewNoDataResp(company_name, no_data_keys)
            response_text.strip()
        return response_text, attributes, catched_keys

    def strategyFeature(self, strategy_data, query, comp_data,addition_needs,proactive_flag=False):
        channel = addition_needs["channel"]
        response_text = ""
        company_name = comp_data[0]["company_name"] if comp_data else ""
        catched_keywords = []
        attributes = {
            "json_type": "strategy",
            "attributes_data": {
                "inner_keys": []
            }
        }
        try:
            strategy_list = strategy_data.get("data", [])
            response_text, catched_keywords = self.strategy_obj.fetch_feature(strategy_list, query)
            if strategy_list and response_text and channel in ["SFB"]:
                response_text = "Here is the Strategy"
                attributes["attributes_data"]["inner_keys"] = catched_keywords
            elif response_text and channel in ["sfb_online"]:
                response_and_query_token = response_text.split(">>>")
                strategy_response = response_and_query_token[0]
                query_token = response_and_query_token[1].split("$$")
                modi_query_token = [data for data in query_token if data != "strategi"]
                if len(modi_query_token)>1:
                    pattern_to_ask = "GENERAL"
                elif "onlystrategy" in modi_query_token:
                    pattern_to_ask = "STRATEGI"
                else:
                    pattern_to_ask = modi_query_token[0].upper()
                response_text = self.response_obj.strategyResp(pattern_to_ask) + strategy_response
            elif not proactive_flag and self.testing_no_data_flag:
                response_text = random.choice(self.response_obj.no_data_prefix).format("strategy" + random.choice([""," of this company"," of " + company_name]))
        except Exception as e:
            print "Error in swotFeature:\n",traceback.format_exc(),e
        response_text = response_text +">" if response_text and response_text[-3:] in ["<br"] else response_text
        return response_text, attributes, catched_keywords

    def getNewsCategories(self, query):
        query = re.sub(r'[^A-Za-z0-9 ]',' ',query)
        found_topics = []
        for topic_name, keywords in self.recent_dev_keys.items():
            if re.search(r'\b'+topic_name+r'\b',query,flags=re.I) or re.search(r'\b('+'|'.join(keywords)+r')\b',query,flags=re.I):
                found_topics.append(topic_name)
        return found_topics

    def recentDevFeatures(self, recent_json, redis_data, user_query, session_id, addition_needs,proactive_flag=False):
        user_query = user_query.strip().lower()
        channel = addition_needs["channel"]
        recent_dev_json = deepcopy(recent_json)
        response_text = ""
        catched_keywords = []
        company_name = redis_data["company_dict"][0]["company_name"] if redis_data.get("company_dict",[]) else ""
        attr_inner_key = []
        try:
            recent_dev_categories = dict(filter(lambda x:(x[0],x[1]), recent_dev_json.get("data",{}).items()))
            if re.findall(r"(trending|popular|mostly|intents?|interests?|trend|searching|focus)", user_query):
                catched_keywords.append("intent_data")
                if "intent_data" in recent_dev_json and filter(lambda x:bool(x),recent_dev_json['intent_data'].values()):
                    response_text = "These are the focus areas of the company"
                    attr_inner_key.append("intent_data")
                    if "data" in recent_dev_json: del recent_dev_json["data"]
            else:
                if "intent_data" in recent_dev_json: del recent_dev_json["intent_data"]
                query_categories = self.getNewsCategories(user_query)
                catched_keywords.extend(query_categories) if query_categories else catched_keywords.append("recent_development")
                if query_categories and recent_dev_categories:
                    specific_recent_dev = dict(filter(lambda x:x[0] in query_categories,recent_dev_categories.items()))
                    attr_inner_key.extend(specific_recent_dev.keys())
                    recent_dev_json['data'] = deepcopy(specific_recent_dev)
                    response_text = ("These are the " + self.joinStrList(specific_recent_dev.keys()) + " details of " + company_name + ".") if specific_recent_dev else ""
                elif recent_dev_categories:
                    attr_inner_key.append("recent_development")
                    response_text = random.choice(["These are the recent developments.","Showing you recent developments."])

                if channel not in ["SFB"]:
                    for category, all_category_news in recent_dev_categories.items():
                        topic_head = "<h4>" + titlecase(category) + "</h4>"
                        news_info = ""
                        ordered_keys = ["headline","snippet","date","link"]
                        for news_dict in all_category_news[:2]:
                            news_info += "<br>".join(map(lambda x:"<b>"+x.title()+":</b> "+ news_dict[x],ordered_keys))
                            news_info += "<br><br>"
                        response_text = response_text + topic_head + re.sub(r'^<br>|<br>$','',news_info) + "<hr>"
        except Exception, e:
            print "Exception : : ", e
            print traceback.format_exc()

        attributes = {
            "json_type": "recent_development",
            "attributes_data": {
                "inner_keys": attr_inner_key
            }
        }
        no_data_keys = list(set(catched_keywords)-set(attr_inner_key))
        if no_data_keys and not proactive_flag:
            response_text += " " + random.choice(self.response_obj.no_data_prefix).format(self.joinStrList(no_data_keys) + random.choice([""," of this company"," of " + company_name]))
        recent_dev_json = dict(filter(lambda x:x[1],recent_dev_json.items()))
        if "intent_data" not in catched_keywords and set(catched_keywords) - set(no_data_keys) and not proactive_flag:
            redis_data, response_text = newsletter_store.askNewsletterSub(redis_data, response_text)
        if "recent_development" in catched_keywords and len(catched_keywords)==1: catched_keywords.extend(self.recent_dev_keys.keys())
        response_text = response_text.strip()
        return response_text, redis_data, catched_keywords, recent_dev_json, attributes

    def getFlattenDict(self, result_json):
        new_people_json = []
        dept_wise_people_json = {}
        for dept,emp in result_json.items():
            dept_emp = result_json[dept]
            if isinstance(dept_emp, dict):
                dept_emp = [dept_emp]
            each_dept_res = self.handle_element(dept_emp, [])
            new_people_json.extend(each_dept_res)
            dept_wise_people_json[dept] = each_dept_res
        return new_people_json, dept_wise_people_json

    def personQueries(self, result_json, redis_data, user_query, session_id,addition_needs, proactive_flag = False):
        result_json["key_people_html_response"] = ""
        channel = addition_needs["channel"]
        # key_people_queries = self.keyppl_req_data['key_people_queries']
        dept_mapping = self.keyppl_req_data['dept_mapping']
        region_mapping = self.keyppl_req_data['region_mapping']
        contact_list_wise = self.keyppl_req_data['contact_query_keywords']
        region_list_wise = self.keyppl_req_data['region_query_keywords']
        all_designations = sum(map(lambda x:list(set(x[1]+[x[0]])),self.desg_syn.items()),[])
        response_text = ""
        html_resp_right = ""
        empty_dept_reg_fields = []
        restricted_key_ppl_json = {}
        checked_keywords = []
        attributes = {
            "json_type": "people",
            "attributes_data": {
                "inner_keys": []
            }
        }
        # key_people_query = False
        contact_list_flag = False
        region_wise_flag = False
        profile_finder_call = False
        current_query_person = False
        try:
            container_html = "<div class='keyPeopleContainer'>"
            person_name = redis_data.get("person_name","") #.get used to get catched_keywords when all other data is absent
            company_name = redis_data.get("company_name","")
            clean_person_name = re.sub("\s+", " ",re.sub("[^A-Za-z0-9&\s]", " ",re.sub("\'s", " ", person_name))).strip()
            current_query_person = bool(re.search(r'\b('+re.escape(clean_person_name)+r')\b', user_query, flags=re.I)) if clean_person_name else False
            comp_data = redis_data["company_dict"][0] if redis_data.get("company_dict",[]) else {}
            new_people_json, dept_wise_people_json = self.getFlattenDict(result_json)
            all_designations.extend(map(lambda x:x.get("title",""),new_people_json))
            all_designations = list(set(filter(None, map(lambda x:x.lower().strip(),all_designations))))
            if redis_data: redis_data["fetched_data"]["key_people_dict"] = dept_wise_people_json
            # dept_order_list = ["c-suite","information_technology", "engineering_and_research","operations_and_administration","finance", "tedd", "marketing", "sales", "human_resources", "people"]
            dept_order_list = ['Engineering and Research', 'Information Technology', 'Human Resources', 'C-suite', 'Marketing', 'People', 'Operations and administration', 'TEDD', 'Finance', 'Sales']
            dept_wise_people_exists = any(map(lambda x: x, dept_wise_people_json.values()))
            query_dept = [dept for dept,variations in dept_mapping.items() if re.search(r'\b'+r'\b|\b'.join(variations)+r'\b',user_query, flags=re.I)]
            if re.search(r'\bIT\b',user_query) or re.search(r'\bit\b\s(dept|department)\b',user_query,flags=re.I):
                query_dept.append("information_technology")
                query_dept = list(set(query_dept))

            query_region = re.findall(r'\b'+r'\b|\b'.join(region_mapping.keys())+r'\b',user_query.strip().lower())
            query_region = list(set(itertools.chain.from_iterable([reg_var_list for region,reg_var_list in region_mapping.items() if region in query_region])))

            query_designation = map(lambda x:x.strip().lower(),re.findall(r'\b('+'|'.join(map(lambda x:re.escape(x),all_designations))+r')\b',user_query,flags=re.I))
            # if filter(lambda x:x in user_query.lower(), key_people_queries):
            #     key_people_query = True
            #     checked_keywords.append("key executive")
            #     if query_dept:checked_keywords.extend(map(lambda x:"keyppl_"+x,query_dept))
            if filter(lambda x:x in user_query.lower(), region_list_wise) or query_region:
                region_wise_flag = True
                checked_keywords.extend(map(lambda x:"keyppl_"+x,query_region)) if query_region else checked_keywords.append("keyppl_region_wise")
            if filter(lambda x:x in user_query.lower(), contact_list_wise):
                contact_list_flag = True
                checked_keywords.append("keyppl_contact")

            if (self.checkWho(user_query) and current_query_person) or query_designation:
                checked_keywords.append("who_type_query")
                checked_keywords.extend(query_designation)
                to_remove_company = re.sub('[^A-Za-z0-9 ]', "",company_name)
                modified_query = re.sub('[^A-Za-z0-9 ]', "",user_query)
                desgn_query = " ".join([ i for i in modified_query.lower().split() if i not in to_remove_company.lower().split() ])
                if redis_data.get('person_name',''):
                    desgn_query = re.sub(r'\b(' + redis_data['person_name'].split()[0] + r')\b', redis_data['person_name'], desgn_query)
                result_value = self.peopleFeature(new_people_json, desgn_query, comp_data, person_name, current_query_person)
                if result_value:
                    response_text = result_value["fullName"] + " is the " + result_value["title"] + ' of ' + comp_data['company_name'] + "&nbsp;&nbsp;&nbsp;" + result_value["button_html"]
                    if redis_data['person_name'].strip().lower() != result_value['fullName'].strip().lower() and result_value['fullName'].strip().lower() in [each['fullName'].strip().lower() for each in new_people_json]:
                        redis_data['person_name'] = result_value['fullName'].strip().lower()
                elif current_query_person and company_name and session_id:
                    attributes["json_type"] = "person_profile"
                    profile_finder_call = True
                    response_text, redis_data["wait_flag"] = self.callProfileFinderActive(redis_data, user_query, session_id,channel)
            else:
                checked_keywords.append("key executive")
                if query_dept:checked_keywords.extend(map(lambda x:"keyppl_"+x,query_dept))
                modified_key_people_json = deepcopy(dept_wise_people_json)

                if region_wise_flag:
                    new_dct = {}
                    for emp_dct in new_people_json:
                        if emp_dct["geography"].strip():
                            if emp_dct["geography"] not in new_dct:
                                new_dct[emp_dct["geography"]] = []
                            new_dct[emp_dct["geography"]].append(emp_dct)
                    html_resp_right += container_html
                    modified_key_people_json = deepcopy(new_dct)


                if contact_list_flag:
                    # filtering emp having contact details
                    modified_key_people_json = {dept_region: [emp for emp in emp_list if emp['contact']] for dept_region,emp_list in modified_key_people_json.items()}
                    modified_key_people_json = dict(filter(lambda x:x[1],modified_key_people_json.items()))

                if query_dept or query_region:
                    decision_fields = query_dept if query_dept else query_region
                    restricted_key_ppl_json = dict(filter(lambda x:x[0].lower() in decision_fields,modified_key_people_json.items()))
                    if restricted_key_ppl_json: modified_key_people_json = deepcopy(restricted_key_ppl_json)
                    empty_dept_reg_fields = list(set(decision_fields)-set(map(lambda x:x.lower(),restricted_key_ppl_json.keys())))

                dept_region_ordered_list = modified_key_people_json.keys() if region_wise_flag else dept_order_list
                for dept_region in dept_region_ordered_list:
                    if dept_region in modified_key_people_json and dept_wise_people_exists:
                        emp_list = modified_key_people_json[dept_region]

                        dept_region_show = ""
                        dept_region_html = ""
                        if dept_region != "people": dept_region_show = "<b>" + str(dept_region).replace("_"," ").title() +":</b>"
                        if dept_region_html != "people": dept_region_show = "<h4>" + str(dept_region).replace("_"," ").title() +":</h4>"

                        response_text += dept_region_show+"<br><br>"
                        html_resp_right += dept_region_show
                        for each in emp_list[:10]:
                            name_html = "Name : "+ each["fullName"]
                            title_html = "Title : "+each["title"]
                            btn_html = "&nbsp;"+ each["button_html"]
                            contact_html = "Contact : "+str(each["contact"])
                            break_html = "<br>"

                            name_html_right = '<div class="keyPeople"><ul><li><h3 class="keyperson">Name : '+ each["fullName"] + "</h3>"
                            title_html_right = '<p class="keyperson_title">Title : '+each["title"] + "</p>"
                            contact_html_right = "<p class='keyContact'>Contact : "+str(each["contact"])+ '<p>'
                            btn_html_right = "<li>"+ each["button_html"] + '</li></ul><div class="clear"></div></div>'

                            if contact_list_flag:
                                if each["contact"]:
                                    response_text += name_html + break_html + title_html + break_html+ contact_html + btn_html + break_html
                                    html_resp_right += name_html_right + title_html_right + contact_html_right + "</li>" +  btn_html_right
                            else:
                                response_text += name_html+break_html+title_html+ btn_html+ break_html
                                html_resp_right += name_html_right + title_html_right + "</li>" + btn_html_right

                html_resp_right += "</div>"
                if response_text and channel in ["SFB"]:
                    resp = ""
                    if restricted_key_ppl_json:
                        resp = "These are the key people in " + self.joinStrList(restricted_key_ppl_json.keys()) + (" department" if query_dept else " region") + ".<br>"
                    elif empty_dept_reg_fields:
                        resp = "We don't find any key executive in " + self.joinStrList(empty_dept_reg_fields) + (" department" if query_dept else " region") + "."
                    if not restricted_key_ppl_json:
                        resp += (" But these" if empty_dept_reg_fields else "These") + " are all " + (" region wise " if region_wise_flag else "") + "key people" + (" with contact details." if contact_list_flag else ".  ")
                    response_text = resp
                    result_json["key_people_html_response"] = html_resp_right

            if not response_text and not proactive_flag and self.testing_no_data_flag:
                if "key executive" in checked_keywords:
                    response_text = random.choice(self.response_obj.no_data_prefix).format(("region wise " if region_wise_flag else "")+ "key people" + random.choice([""," of this company"," of " + company_name]))
                elif "who_type_query" in checked_keywords and query_designation and not profile_finder_call:
                    query_designation = map(lambda x:self.desg_syn[x][0] if self.desg_syn.get(x,[]) else x,query_designation)
                    response_text = random.choice(self.response_obj.no_data_prefix).format(self.joinStrList(query_designation) + random.choice([""," of this company"," of " + company_name]))
        except Exception as e:
            print "Error in personQueries: \n", traceback.format_exc(),e
        if "key executive" in checked_keywords and len(checked_keywords)>1: checked_keywords.remove("key executive")
        return response_text, redis_data, checked_keywords, result_json, attributes

    def checkWho(self,query):
        return_flag = False
        query = query.lower()
        query = re.sub(r'\s+', ' ', query)
        query = query.strip()
        who_list = [ 'can you tell me who', 'tell me who', 'tell who', 'can you tell who']
        if (query.startswith('who') or re.search(r''+'|'.join(who_list), query)):
            return_flag = True
        return return_flag

    def callProfileFinderActive(self, redis_data, user_query, session_id,channel):
        print "inside callProfileFinderActive"
        wait_flag = False
        response_text = ""
        try:
            person_name = redis_data["person_name"]
            company_name = redis_data["company_name"]
            company_id = redis_data["company_dict"][0].get("id","")
            data_to_send = {
                "name": person_name,
                "company": company_name,
                "query": redis_data["query_details"],
                "session_id": session_id,
                "redis_data": redis_data,
                "company_id": company_id,
                "channel": channel
            }
            person_redis_key = company_id + "_person_profile_" + person_name.strip().lower().replace(" ","_")
            person_info = self.cache_obj.redis_obj.get(person_redis_key)
            person_info = json.loads(person_info) if person_info else {}
            if not person_info:
                print "PERSON PROFILE NOT IN REDIS********"
                person_info_job = self.gm_client.submit_job( str(self.worker_name_config["person_2"] ),json.dumps( data_to_send ), background = False)
                person_info_res = json.loads(person_info_job.result)
                if person_info_res.get("start_crawling", False):
                    response_text = random.choice(["Search ongoing for {} of {}. <br>Please wait for sometime.","Sit back and relax while I search for {} of {}."]).format(person_name.title(),company_name.title())
                    wait_flag = True
                elif person_info_res.get("update_profile",False):
                    response_text = "Trying to fetch latest details of " + person_name.title() + "<br>I will give you latest information once I get any updates."
                    # wait_flag = True
                else:
                    response_text = "DONT_SEND_TO_DECIDER"
            else:
                response_text, catched_keywords, attributes, _ = self.person_feature_obj.getResponse(user_query, redis_data, person_info)
        except Exception as e:
            print "Error in callProfileFinderActive:\n", traceback.format_exc(), e
        return response_text, wait_flag

    def feedbackPattern(self, product_list,cat_index,ven_index):
        temp_list =[]
        for prod_index,each_str in enumerate(product_list):
            if each_str:
                pkey = str(cat_index)+"vendorList__"+str(ven_index)+"product_list__"+str(prod_index)
                # button_htm = """<div class="like-btn" style = "display: inline-block;line-height: 20px;"><a href="" class="up-btn" data-value="vendor" data-toggle="modal" data-target="#feedback_modal" data-key='"""+pkey+"""' data-type='"""+pkey+"""'><i class="fa fa-thumbs-up fa-lg" title="Like"></i></a><a href=""class="down-btn" data-value="overview" data-toggle="modal" data-target="#feedback_modal" data-key='"""+pkey+"""' data-type='"""+pkey+"""'><i class="fa fa-thumbs-down fa-lg" title="Unlike"></i></a></div><div>"""
                button_htm = self.feedback_btn.format(tab_name="vendor", data_key=pkey, data_type=pkey)
                temp_list.append(each_str.strip()+button_htm)
        return temp_list

    def vendorPattern(self, vendor, cat_index, asked_attributes):

        # sequence = "<br>&nbsp;&nbsp;".join([ each["vendor_name"] + "<br>&nbsp;&nbsp;&nbsp;&nbsp;" + " <br>&nbsp;&nbsp;&nbsp;&nbsp;".join(self.feedbackPattern(each["product_list"],cat_index,vendor_index)) for vendor_index,each in enumerate(vender) if each["vendor_name"]])
        if asked_attributes == "vendors_name_list":
            sequence = "<br>&nbsp;&nbsp;".join([ each["vendor_name"] for each  in vendor if each["vendor_name"]])
            return sequence
        elif asked_attributes == "product_list":
            sequence = "<br>".join([ "<br>".join(self.feedbackPattern(each["product_list"],cat_index,vendor_index)) for vendor_index,each in enumerate(vendor) if each["vendor_name"]])
            return sequence
        else:
            sequence = "<br>&nbsp;&nbsp;".join([ each["vendor_name"] + "<br>&nbsp;&nbsp;&nbsp;&nbsp;" + " <br>&nbsp;&nbsp;&nbsp;&nbsp;".join(self.feedbackPattern(each["product_list"],cat_index,vendor_index)) for vendor_index,each in enumerate(vendor) if each["vendor_name"]])
            return sequence

    def vendorFeature(self, vendor_data, user_query, comp_data,addition_needs,proactive_flag=False):
        channel = addition_needs["channel"]
        company_name = comp_data[0]["company_name"] if comp_data else ""
        user_query = re.sub(r" +", " ", user_query)
        vendor_json = []
        if "company_data" in vendor_data and vendor_data["company_data"]:
            vendor_json = vendor_data["company_data"]
        print "inside vendorfeature"
        # with open("vendor.json") as fr:
        #     vendor_json = json.load(fr)
        #     vendor_json = vendor_json['company_data']

        # re.findall(r"(country wise|nation wise|region wise)", query)
        asked_attributes = ""
        sequence = ""
        try:

            if re.findall(r"(product name|list of product|list of products|products name)", user_query):
                asked_attributes = "product_list"
                sequence = "<br>".join(map(lambda vendor: "<br>" + self.vendorPattern(vendor[1]["vendorList"],vendor[0], asked_attributes) if "vendorList" in vendor[1] and vendor[1]["vendorList"] else "",enumerate(vendor_json)))
            elif re.findall(r"(vendor name|vendor list|all vendor|vendors name|vendors list|all vendors)", user_query):
                asked_attributes = "vendors_name_list"
                sequence = "<br>".join(map(lambda vendor: "<br>&nbsp;&nbsp;" + self.vendorPattern(vendor[1]["vendorList"],vendor[0], asked_attributes) if "vendorList" in vendor[1] and vendor[1]["vendorList"] else "",enumerate(vendor_json)))
            elif re.findall(r"(category name|categories|list of category|list of categories|type of category|type of product)", user_query):
                sequence = "<br>".join(map(lambda vendor: "<b>" + vendor["category"] + "</b><br>" if "category" in vendor and  vendor["category"] else "", vendor_json))
            else:
                asked_attributes = "all"
                sequence = "<br>".join(map(lambda vendor: "<b>" + vendor[1]["category"] + "</b><br>&nbsp;&nbsp;" + self.vendorPattern(vendor[1]["vendorList"],vendor[0], asked_attributes) if "vendorList" in vendor[1] and vendor[1]["vendorList"] else "",enumerate(vendor_json)))


        except Exception, e:
            print "Error in vendorFeature:\n", traceback.format_exc()

        attributes = {
            "json_type": "vendor_landscape",
            "attributes_data": {
                "inner_keys": []
            }
        }
        if sequence and channel in ["SFB"]:
            if asked_attributes == "product_list":
                sequence = "These are the vendor's product list"
            elif asked_attributes == "vendors_name_list":
                sequence = "These are the vendors details"
            elif asked_attributes == "all":
                sequence = "These are the vendors and products"
        if not sequence and not proactive_flag and self.testing_no_data_flag:
            sequence = random.choice(self.response_obj.no_data_prefix).format("vendor and product details" + random.choice([""," of this company"," of " + company_name]))
        catched_keywords = [asked_attributes]
        if "all" in catched_keywords: catched_keywords.extend(["product_list", "vendors_name_list"])
        return sequence, attributes, catched_keywords

    def researchExpansion(self, data, user_query, comp_data, addition_needs,proactive_flag=False):
        # print "inside researchExpansion"
        channel = addition_needs["channel"]
        company_name = comp_data[0]["company_name"] if comp_data else ""
        if data:
            check_data_key = self.research_key_mapper["expansion"][data["source_name"]]
            data = data[check_data_key]
        catched_keywords = []
        resp = ""
        attributes = {
            "json_type": "research",
            "attributes_data": {
                "inner_keys": []
            }
        }
        if data:
            catched_keywords.append("research_expansion")
            resp = "These are the expansion details of company."
        elif not proactive_flag and self.testing_no_data_flag:
            attributes["json_type"] = ""
            resp = random.choice(self.response_obj.no_data_prefix).format("expansion details" + random.choice([""," of this company"," of " + company_name]))
        return resp, attributes, catched_keywords

    def researchFinance(self, data, user_query, comp_data, addition_needs,proactive_flag=False):
        # print "inside researchExpansion"
        channel = addition_needs["channel"]
        company_name = comp_data[0]["company_name"] if comp_data else ""
        if data:
            check_data_key = self.research_key_mapper["finance"][data["source_name"]]
            data = data[check_data_key]
        catched_keywords = []
        resp = ""
        attributes = {
            "json_type": "research",
            "attributes_data": {
                "inner_keys": []
            }
        }
        if data:
            catched_keywords.append("research_finance")
            resp = "These are the finance details of company"
        elif not proactive_flag and self.testing_no_data_flag:
            attributes["json_type"] = ""
            resp = random.choice(self.response_obj.no_data_prefix).format("finance details" + random.choice([""," of this company"," of " + company_name]))
        return resp, attributes, catched_keywords

    def researchLocations(self, data, user_query, comp_data, addition_needs,proactive_flag=False):
        # print "inside researchLocations"
        channel = addition_needs["channel"]
        company_name = comp_data[0]["company_name"] if comp_data else ""
        if data:
            check_data_key = self.research_key_mapper["locations"][data["source_name"]]
            data = data[check_data_key]
        catched_keywords = []
        resp = ""
        attributes = {
            "json_type": "research",
            "attributes_data": {
                "inner_keys": []
            }
        }
        if data:
            catched_keywords.append("research_locations")
            resp = "These are the plant locations of company"
        elif not proactive_flag and self.testing_no_data_flag:
            attributes["json_type"] = ""
            resp = random.choice(self.response_obj.no_data_prefix).format("plant locations" + random.choice([""," of this company"," of " + company_name]))
        return resp, attributes, catched_keywords

    def researchProduct(self, data, user_query, comp_data, addition_needs,proactive_flag=False):
        # print "inside researchProduct"
        channel = addition_needs["channel"]
        company_name = comp_data[0]["company_name"] if comp_data else ""
        if data:
            check_data_key = self.research_key_mapper["product"][data["source_name"]]
            data = data[check_data_key]
        catched_keywords = []
        resp = ""
        attributes = {
            "json_type": "research",
            "attributes_data": {
                "inner_keys": []
            }
        }
        if data and isinstance(data,dict) and data.get("table_list",[]):
            catched_keywords.append("research_product")
            resp = "These are the product details of company"
        elif not proactive_flag and self.testing_no_data_flag:
            attributes["json_type"] = ""
            resp = random.choice(self.response_obj.no_data_prefix).format("product details" + random.choice([""," of this company"," of " + company_name]))
        return resp, attributes, catched_keywords

    def researchShareholding(self, data, user_query, comp_data, addition_needs,proactive_flag=False):
        # print "inside researchShareholding"
        channel = addition_needs["channel"]
        company_name = comp_data[0]["company_name"] if comp_data else ""
        if data:
            check_data_key = self.research_key_mapper["shareholding"][data["source_name"]]
            data = data[check_data_key]
        catched_keywords = []
        resp = ""
        attributes = {
            "json_type": "research",
            "attributes_data": {
                "inner_keys": []
            }
        }
        if data:
            catched_keywords.append("research_shareholding")
            resp = "These are the shareholding details of company"
        elif not proactive_flag and self.testing_no_data_flag:
            attributes["json_type"] = ""
            resp = random.choice(self.response_obj.no_data_prefix).format("shareholding details" + random.choice([""," of this company"," of " + company_name]))
        return resp, attributes, catched_keywords

    def researchTechnology(self, data, user_query, comp_data, addition_needs,proactive_flag=False):
        # print "inside researchTechnology"
        channel = addition_needs["channel"]
        company_name = comp_data[0]["company_name"] if comp_data else ""
        if data:
            check_data_key = self.research_key_mapper["technology"][data["source_name"]]
            data = data[check_data_key]
        catched_keywords = []
        resp = ""
        attributes = {
            "json_type": "research",
            "attributes_data": {
                "inner_keys": []
            }
        }
        if data:
            catched_keywords.append("research_technology")
            resp = "These are the technologies in which company is working on"
        elif not proactive_flag and self.testing_no_data_flag:
            attributes["json_type"] = ""
            resp = random.choice(self.response_obj.no_data_prefix).format("technology details" + random.choice([""," of this company"," of " + company_name]))
        return resp, attributes, catched_keywords

    def joinStrList(self, str_list):
        plain_str = ""
        if all(map(lambda x:isinstance(x,str) or isinstance(x,unicode),str_list)):
            str_list = map(lambda x:x.capitalize(),str_list)
            if len(str_list)>2:
                plain_str = ", ".join(str_list[:len(str_list)-2]) + ", " + " and ".join(str_list[len(str_list)-2:])
            else:
                plain_str = " and ".join(str_list)
        plain_str = plain_str.replace("_"," ")
        return plain_str.strip()

    def heatmap_icp_products_function(self, data,query,all_icp_products):
        response = ''
        query_products = re.findall(r'\b'+r'\b|\b'.join(all_icp_products),query,flags=re.I)
        if query_products:
            found_products = list(set(query_products).intersection(data.keys()))
            empty_products = list(set(query_products) - set(found_products))
            if found_products:
                response = "You can sell " + self.joinStrList(found_products) + " to this company."
            if empty_products:
                response = response + " You have lower probability of selling " + self.joinStrList(empty_products) + " to this company."
        else:
            response = self.joinStrList(data.keys()) + (" is " if len(data.keys())==1 else " are ") + "the possible product" + ("s" if len(data.keys())>1 else "") + " that you can sell to this company based on the ICP."
        return response

    def heatmap_revenue_dist_function(self, data,query,revenue_keys_dict):
        response = ''
        revenue_keys = revenue_keys_dict.keys()
        matched_key = re.findall(r'\b'+r'\b|\b'.join(revenue_keys_dict.keys())+r'\b',query,flags=re.I)
        if not matched_key: matched_key = revenue_keys
        for key in matched_key:
            response = response +'<br><b>'+revenue_keys_dict[key]+':</b> '+ str(data.get(revenue_keys_dict[key],0))
        if response:
            response = 'Revenue details are as follow:' + response
        return response

    def heatmapFeature(self, data, query, comp_data,addition_needs,proactive_flag=False):
        channel = addition_needs["channel"]
        company_name = comp_data[0]["company_name"] if comp_data else ""
        authorized_user = addition_needs["sfdc_authentication"]
        print "Authozied User: ", authorized_user
        if not authorized_user:
            if "sfdc_analysis" in data: del data["sfdc_analysis"]
            if "sfdc_snapshot" in data: del data["sfdc_snapshot"]

        if data and "key_people" not in data:
            if authorized_user and data["sfdc_key_people"]["key_records"]:
                data["key_people"] = deepcopy(data["sfdc_key_people"])
            else:
                data["key_people"] = deepcopy(data["tab_key_people"])

            if data["key_people"].get("key_records",[]):
                excel_suffix = "_" + ("key_people_sfdc" if authorized_user else "key_people")
                data["key_people"]["excel_path"] = self.heatmap_obj.generateExcel(data["key_people"]["key_records"],comp_data[0]["id"],excel_suffix) if data["key_people"]["key_records"] else ""
                print "excel generated.."
            else:
                data["key_people"] = {}
            del data["sfdc_key_people"]
            del data["tab_key_people"]

        if not data.get("current_intent"):
            recent_dev_cache = self.cache_obj.getTabData("recent_development", comp_data[0].get("id","")) if comp_data else {}
            if recent_dev_cache:
                data['current_intent'] = recent_dev_cache.get('company_data',{}).get('intent_data',{}).get('intent_data_graph',{}).keys()

        catched_keywords = []
        data_key = []
        attributes = {
            "json_type": "heatmap",
            "attributes_data": {
                "inner_keys": []
            }
        }
        response = ""
        nltk_stopwords = stopwords.words("english")
        specific_query = False

        all_icp_products = self.heatmap_keys["all_products"]
        replace_with = {
            "icp": ["ideal customer profile"],
            "network services revenue":["network"],
            "data center services":["data center"],
            "mobility & iot":["mobility","iot","mobility and iot","iot and mobility","iot & mobility"]
            }
        revenue_keys = {
            "total revenue":"Total Revenue",
            "media":"Media",
            "network services":"Network Services",
            "mss":"MSS",
            "data center services":"Data Center Services",
            "ucc":"UCC",
            "mobility & iot":"Mobility & IoT"
            }
        mapping_data = {k:v for k,v in self.heatmap_keys.items() if k not in ["all_products"]}
        for key,value in mapping_data.items():
            mapping_data[key] = [self.wn_lemmatizer.lemmatize(i.lower()) for i in value if i.lower() not in nltk_stopwords]
        mapping_data["revenue_dist"].extend(revenue_keys.keys())

        query = re.sub('\s+',' ',re.sub('[^a-z0-9 ]', ' ', query.strip().lower()))
        original_query = query

        # if data and original_query:
        for key,values in replace_with.items():
            query = re.sub(r'\b'+r'\b|\b'.join(values)+r'\b', key, query)
        query_stemmed_synonyms = [self.wn_lemmatizer.lemmatize(i) for i in query.lower().split() if i not in nltk_stopwords]

        # if query_stemmed_synonyms:
        for key,element_list in mapping_data.items():
            feature_resp = ""
            if re.search(r'\b'+r'\b|\b'.join(element_list)+r'\b',' '.join(query_stemmed_synonyms),flags = re.I):
                specific_query = True
                catched_keywords.append(key)
                if key in data.keys() and data.get(key):
                    if key == 'industry':
                        feature_resp = "Company is associated with " + data.get(key) + "."
                    if key == 'icp_products':
                        feature_resp = self.heatmap_icp_products_function(data.get(key),original_query,all_icp_products)
                    if key == 'revenue_dist':
                        feature_resp = self.heatmap_revenue_dist_function(data.get(key),query,revenue_keys)
                    if key == "global_footprint":
                        feature_resp = "This company has presence in "+str(data.get(key))+(" country." if data.get(key)==1 else " countries.")
                    if key == "client_sites":
                        feature_resp = "This company has total " + str(data.get(key)) + " client sites."
                    if key == "sfdc_analysis":
                        feature_resp = "This is SFDC analysis about this company."
                        attributes["attributes_data"]["inner_keys"].append("sfdc_snapshot") #bcoz we have to show two keys
                    if key == "shared_assets":
                        feature_resp = "These are the shared assets."
                    if key == "current_intent":
                        multiple_points = True if len(data[key])>1 else False
                        feature_resp = self.joinStrList(data[key]) + (" are some " if multiple_points else " is ") + "conversation point" + ("s " if multiple_points else "") + "for this company"

                if feature_resp:
                    response += "<br>" + feature_resp
                    attributes["attributes_data"]["inner_keys"].append(key)
                    data_key.append(key)
                # break
        response = re.sub(r'^<br>|<br>$','',response)
        if not specific_query:
            catched_keywords.append("heatmap")
            if not response and filter(lambda x:x[0] not in ["key_people","news"] and x[1],data.items()):
                data_key.append("heatmap")
                data_key.extend(mapping_data.keys())
                response = "This is the heatmap for this company."

        additional_tab_data = ["ict","recent_development"]
        if not attributes["attributes_data"]["inner_keys"] and comp_data:
            for tab_name in additional_tab_data:
                platform_cache = self.cache_obj.getTabData(tab_name, comp_data[0].get("id","")) if comp_data else {}
                if platform_cache:
                    if tab_name == "recent_development":
                        data['current_intent'] = platform_cache.get('company_data',{}).get('intent_data',{}).get('intent_data_graph',{}).keys()
                        cache_news_data = {"news":platform_cache.get('company_data',{}).get('data',{})}
                        news_info = self.heatmap_obj.addNews(data,cache_news_data)
                        if news_info and news_info.get('news'):
                            data['news'] = news_info['news']
                    else:
                        data[tab_name] = deepcopy(platform_cache)

        no_data_keys = list(set(catched_keywords) - set(data_key))
        if no_data_keys and not proactive_flag and self.testing_no_data_flag:
            if not attributes["attributes_data"]["inner_keys"]: data = {}
            response = response + "<br>" + self.response_obj.heatmapNoDataResp(company_name, no_data_keys)
            response = re.sub(r'^<br>|<br>$','',response)
        if "heatmap" in catched_keywords:catched_keywords.extend(mapping_data.keys())
        return response, attributes, catched_keywords, data
