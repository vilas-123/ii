import json
import re
import traceback
from nltk import pos_tag
import time
from datetime import datetime
from copy import deepcopy
from fuzzywuzzy.fuzz import ratio
from gearman import GearmanClient, GearmanWorker
import sys
reload(sys)
sys.setdefaultencoding('utf-8')
from tatabot.helper.strategy_feature_extractor import StrategyFeatureExtractor

with open("tatabot/config.json","r") as config_file:
    config = json.load(config_file)

with open("tatabot/worker_name.config","r") as config_file:
    worker_name_config = json.load(config_file)    

gm_client = GearmanClient([ str(config["gearmanip"]) + ":" + str(config["gearmanport"]) ])

with open("tatabot/helper/country_db.json","r") as country:
    country_db = json.load(country)["country"]

def generate_html(input_dict, heading):

    string = "<b>" + input_dict["Title"] + "</b><br>" + input_dict["Description"]
    return string

def openSwotKeyFile():
    with open ("tatabot/helper/swotKeys.json",'r')as file:
        data = json.load(file)
        return data
    
def callAlice(query, topic = "unknown"):
        result = "0"
        query = re.sub("\!", "", query)
        user_data = {'query':query, 'topic':topic}
        job_request = gm_client.submit_job(str(config["alice"]), json.dumps(user_data))
        if job_request and job_request.complete:
            result = job_request.result
        return result
    
def geographyFeature(geography_json, query, comp_data):
    company_name = comp_data[0]['company_name'].title()
    country_list = []
    count_dict = {}
    
    final_answer = ""
    for continent in geography_json:
        for country_code in geography_json[continent]:
            for country in country_db:
                if country_code in country_db[country]:
                    count_dict[country] = country_code
                    country_list.append(country)
    
    if country_list:
        country_list = list(set(country_list))
        
        final_answer = company_name + " is located in: <br>"
        for c in country_list:
            btn_htm = ""
            if c in count_dict:
                cc = count_dict[c]
                btn_htm = """<div class="like-btn"><a href="" class="up-btn" data-value="geographic" data-toggle="modal" data-target="#feedback_modal" data-key='"""+cc+"""' data-type='"""+cc+"""'><i class="fa fa-thumbs-up fa-lg" title="Like"><img style = "height:20px;width:20px" src='images/upvote.png'/ styel></i></a><a href="" class="down-btn" data-value="geographic" data-toggle="modal" data-target="#feedback_modal" data-key='"""+cc+"""' data-type='"""+cc+"""'><i class="fa fa-thumbs-down fa-lg" title="Unlike"><img style = "height:20px;width:20px" src='images/downvote.png'/></i></a></div>"""
            final_answer += c +" &nbsp;&nbsp;" +btn_htm +" <br>"
    return final_answer, {}, country_list
    
def swotFeature(swot_json, user_query, comp_data):
    all_keys = []
    result = []
    catched_keywords = []
    found_keys = []
    outer_keys = ["swot"]
    all_keys.extend(outer_keys)
    synonyms = openSwotKeyFile()
    ptrn_dict = {}
    
    try:
        for key in outer_keys:
            all_keys.extend(swot_json[key].keys())
        all_keys = list(set(all_keys))

        for keyword in all_keys:
            if bool(re.search(r'\b' + str(keyword.lower()) + r'\b', user_query.lower())):
                found_keys.append(keyword)
            elif keyword in synonyms:
                for keys in synonyms[keyword]:
                    if bool(re.search(r'\b' + str(keys.lower()) + r'\b', user_query.lower())):
                            found_keys.append(keyword)

        found_outer_keys = list(set(outer_keys)&set(found_keys))
        found_inner_keys = list(set(found_keys)-set(outer_keys))

        
        if len(found_outer_keys)>0:
            
                    
            if "swot" in swot_json:
                catched_keywords.append("swot")
                for heading in ["strengths", "weaknesses", "opportunities", "threats"]:
                    catched_keywords.append(heading)
                    output = list(map(lambda x: generate_html(x, heading), swot_json["swot"][heading]))
                    button_htm = """<div class="like-btn"><a href="" class="up-btn" data-value="swot" data-toggle="modal" data-target="#feedback_modal" data-key='"""+heading+"""' data-type='"""+heading+"""'><i class="fa fa-thumbs-up fa-lg" title="Like"><img style = "height:20px;width:20px" src='images/upvote.png'/ styel></i></a><a href="" class="down-btn" data-value="swot" data-toggle="modal" data-target="#feedback_modal" data-key='"""+heading+"""' data-type='"""+heading+"""'><i class="fa fa-thumbs-down fa-lg" title="Unlike"><img style = "height:20px;width:20px" src='images/downvote.png'/></i></a></div>"""
                    init_string = "<b>" + heading.capitalize() +"&nbsp;"+ button_htm  +"</b><br>" 
                    output.insert(0,init_string)
                    result.extend(output)
                return "<br>".join(result), {}, catched_keywords
            else:
                catched_keywords.append("summary")
                init_string = "<b>" + "SWOT SUMMARY" +"</b><br>"
                button_htm = """<div class="like-btn"><a href="" class="up-btn" data-value="swot" data-toggle="modal" data-target="#feedback_modal" data-key='summary' data-type='summary'><i class="fa fa-thumbs-up fa-lg" title="Like"><img style = "height:20px;width:20px" src='images/upvote.png'/ styel></i></a><a href="" class="down-btn" data-value="swot" data-toggle="modal" data-target="#feedback_modal" data-key='summary' data-type='summary'><i class="fa fa-thumbs-down fa-lg" title="Unlike"><img style = "height:20px;width:20px" src='images/downvote.png'/></i></a></div>"""
        
                output=[init_string,swot_json["summary"], button_htm]
                return "<br>".join(output), {}, catched_keywords

        elif len(found_inner_keys)>0:
            catched_keywords.append("swot")
            for heading in found_inner_keys:
                catched_keywords.append(heading)
                output = list(map(lambda x: generate_html(x, heading), swot_json["swot"][heading]))
                button_htm = """<div class="like-btn"><a href="" class="up-btn" data-value="swot" data-toggle="modal" data-target="#feedback_modal" data-key='"""+heading+"""' data-type='"""+heading+"""'><i class="fa fa-thumbs-up fa-lg" title="Like"><img style = "height:20px;width:20px" src='images/upvote.png'/ styel></i></a><a href="" class="down-btn" data-value="swot" data-toggle="modal" data-target="#feedback_modal" data-key='"""+heading+"""' data-type='"""+heading+"""'><i class="fa fa-thumbs-down fa-lg" title="Unlike"><img style = "height:20px;width:20px" src='images/downvote.png'/></i></a></div>"""
                init_string = "<b>" + heading +"&nbsp;&nbsp;&nbsp;"+ button_htm  +"</b><br>"
                output.insert(0,init_string)
                result.extend(output)
            return "<br>".join(result), {}, catched_keywords


    except Exception as e:
        print "Exception in swot get feature: ", e
        print traceback.format_exc()

def openFinanceKeyFile():
    with open ("tatabot/helper/financeKeys.json",'r')as file:
        data = json.load(file)
        return data

# added above


def quarterYearExtractor(query):
    now = datetime.now()
    query = query.strip().lower()
    quarter = []
    year = ""
    # query = "show me information of third quarter  and second quarter of 2016"
    # r"\b((one\s+?fourth)|(\s(of a year|quarter|qtr|qrtr|of year)))\b" , r"(1/4 *(?:th)\s(?:of a year|of year|qtr|qrtr|quarter))"
    match = re.search('\d{4}', query)
    if match:
        year = match.group(0)
    else:
        if re.findall(r"((this)|(current))\s+(year)" , query):
            year = str(now.year)
        elif re.findall(r"((last)|(previous|past))\s+(year)" , query):
            year = str(int(now.year) - 1)
    regex_dct = {
            "Q1" : [r"(?:1\w{2}?|first) ?(qrtr|qtr|quarterl?y?) ?"  ],
            "Q2" : ["(?:2\w{2}?|second) ?(qrtr|qtr|quarterl?y?) ?"],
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
        quarter_str, quarter_int = getCurrentQuareter()
        quarter.append(quarter_str)
        year = str(now.year)
    if re.findall(r"(past|previous|last)\s+(quarter|qtr|qrtr)" , query):
        quarter_str, quarter_int = getCurrentQuareter()
        if quarter == 1:
            quarter.append("Q4")
            if not year:
                year = str(now.year - 1)
        else:
            quarter.append("Q"+str(quarter_int-1))
            if not year:
                year = str(now.year)
    return quarter, year

def getCurrentQuareter():
    month = int(time.strftime("%m")) - 1
    quarter = month / 3 + 1
    quarter_str = "Q" + str(quarter)
    
    return quarter_str, quarter

def financeFeature(finance_json, user_query, comp_data):
    
    response_text = ""
    company_name = ""
    # print finance_json
    found_outer_keys = []
    found_inner_keys = []
    ptrn_dct = {}
    catched_keywords = []
    
    if finance_json:
        crncy = finance_json.get("currency", "")
        if crncy.startswith("STATEMENT") :
            crncy = ""
        company_name = comp_data[0].get("company_name", "") if comp_data and comp_data[0] else ""
        all_keys,found_keys,outer_keys,return_val = [],[],["yearly", "quarterly"],""
        all_keys.extend(outer_keys)
        # added
        synonyms,patterns,response_text = openFinanceKeyFile(),[],""
        quarter_list, year = quarterYearExtractor(user_query)
        try:
            all_keys.extend(list(set(sum(map(lambda x : finance_json[x].keys(),list(set(outer_keys).intersection(finance_json.keys()))),[]))))
            for keyword in all_keys:
                if bool(re.search(r'\b' + str(keyword.lower()) + r'\b', user_query.lower())):
                    found_keys.append(keyword)
                # added
                elif keyword in synonyms:
                    for keys in synonyms[keyword]:
                        if bool(re.search(r'\b' + str(keys.lower()) + r'\b', user_query.lower())):
                                found_keys.append(keyword)
    
            found_outer_keys = list(set(outer_keys)&set(found_keys))
            found_inner_keys = list(set(found_keys)-set(outer_keys))
            
            # print found_inner_keys, found_outer_keys
    
            if len(found_outer_keys)>0:
                pattern = ""
                for inner_k in found_inner_keys:
                    if inner_k in finance_json[found_outer_keys[0]]:
                        pattern +=  found_outer_keys[0].upper()
                        inner_dict_list = finance_json[found_outer_keys[0]][inner_k]
                        if year:
                            
                            for list_dict in inner_dict_list:
                                if quarter_list:
                                    for qrtr in  quarter_list:
                                        qyear = str(qrtr)+ "'" + str(year)
                                        if qyear in list_dict:
                                            return_val += "For " + "".join(list_dict.keys()) +" it is "+ " ".join(list_dict.values()) + " "
                                            pattern += " " + qrtr.upper() + " " + str(crncy) +" ".join(list_dict.values())
                                            quarter_list.remove(qrtr)
                                    if not quarter_list:
                                        pattern += " COMPANY " + company_name + " " + re.sub(' +', '', inner_k.upper()) + " YEAR " + str(year)
                                        patterns.append(pattern)
                                        ptrn_dct["quarterly_"+inner_k] = pattern
                                        break
                                else:
                                    if year in list_dict:
                                        return_val += "For " + "".join(list_dict.keys()) +" it is "+ " ".join(list_dict.values()) + " "
                                        pattern += " " + str(year) + " COMPANY " + company_name + " " + re.sub(' +', '', inner_k.upper()) + " " + str(crncy) + " ".join(list_dict.values())
                                        ptrn_dct["yearly_"+inner_k] = pattern
                                        patterns.append(pattern)
                                        break

                            if not return_val:
                                # print "==", pattern
                                for qdict_list in inner_dict_list:
                                    if year in "".join(qdict_list.keys()):
                                        return_val += "For " + "".join(qdict_list.keys()) +" it is "+ str(crncy)  + ", ".join(qdict_list.values()) + " "
                                        qrtr_key = "".join(qdict_list.keys()).replace("'"+year, "")
                                        pattern += " " + qrtr_key.upper() + " " + " ".join(qdict_list.values())
                                pattern += " COMPANY " + company_name + " " + re.sub(' +', '', inner_k.upper()) + " YEAR " + str(year)
                                ptrn_dct["quarterly_"+inner_k] = pattern
                                patterns.append(pattern)
                                break
                            if not return_val:
                                # check this part
                                for qdict_list in inner_dict_list:
                                    # print "".join(qdict_list.keys())
                                    if year in "".join(qdict_list.keys()):
                                        return_val += "For " + "".join(qdict_list.keys()) +" it is "+ str(crncy)  + ", ".join(qdict_list.values()) + " "
                                        pattern += " " + str(year) + " COMPANY " + company_name + " " + re.sub(' +', '', inner_k.upper()) + " " + str(crncy)  + " ".join(qdict_list.values())
                                        ptrn_dct["quarterly_"+inner_k] = pattern
                                        patterns.append(pattern)
                                        break
                        break
    
            else:
                out_k = "yearly"
                inner_dict = {}
                if out_k in finance_json:
                    found_outer_keys.append(out_k)
                    inner_dict =  finance_json[out_k]
                # elif "quarterly" in finance_json:
                #     out_k = "quarterly"
                #     inner_dict =  finance_json[out_k]
                if len(found_keys) > 0:
                    # print "=>>="
                    for inner_k in found_keys:
                        pattern = ""
                        if inner_k in inner_dict and year:
                            pattern += out_k.upper() + " " + year
                            pattern +=  " Company" +" " + company_name + " " + re.sub(' +', '', inner_k.upper())
                            
                            for ydct in inner_dict[inner_k]:
                                if year in ydct:
                                    return_val += ydct[year]
                                    pattern += " " + str(crncy) + ydct[year]
                                    ptrn_dct["yearly_"+inner_k] = pattern
                                    patterns.append(pattern)
                                    found_inner_keys.append(inner_k)
                                    break
                            if return_val:
                                break
                        elif inner_k in inner_dict and len(inner_dict[inner_k]) > 4:
                            
                            return_val = "It is " + str(crncy) + " ".join(inner_dict[inner_k][4].values())
                            pattern += out_k.upper() + " " + " ".join(inner_dict[inner_k][4].keys())
                            pattern +=  " COMPANY" +" " + company_name + " " + re.sub(' +', '', inner_k.upper()) + " " + str(crncy) + " ".join(inner_dict[inner_k][4].values())
                            ptrn_dct["yearly_"+inner_k] = pattern
                            patterns.append(pattern)
                            found_inner_keys.append(inner_k)
                            break
                else:
                    priority = ["Total Revenue", "Net Income","Operating Income", "Cost of Revenue", "Income After Tax", "Income Before Tax", "Gross Profit"]
                    type_of_period = ["yearly", "quarterly"]
                    
                    for period in type_of_period:
                        if period in finance_json and finance_json[period]:
                            for finance_key in priority:
                                if finance_key in finance_json[period]:
                                    for dct in finance_json[period][finance_key]:
                                        if "text" in dct:
                                            
                                            data_k = period+"_"+finance_key
                                            button_htm = """
                                            <div class="like-btn"><a href="" class="up-btn" data-value="finance" data-toggle="modal" data-target="#feedback_modal" data-key='""" +data_k+"""' data-type='""" +data_k+"""'><i class="fa fa-thumbs-up fa-lg" title="Like"><img style = "height:20px;width:20px" src='images/upvote.png'/ styel></i></a><a href="" class="down-btn" data-value="finance" data-toggle="modal" data-target="#feedback_modal" data-key='""" +data_k+"""' data-type='""" +data_k+"""'><i class="fa fa-thumbs-down fa-lg" title="Unlike"><img style = "height:20px;width:20px" src='images/downvote.png'/></i></a></div>
                                            """
                                            
                                            response_text = dct["text"] + "&nbsp;&nbsp;" + button_htm
                                            found_outer_keys.append(period)
                                            found_inner_keys.append(finance_key)
                                            break
                                if response_text:
                                    break
                            if response_text:
                                    break
                    
            # print "patterns\n ",json.dumps( patterns , indent = 4)
        except Exception as e:
            print "Exception in finace get feature: ", e
            print traceback.format_exc()
        
        
        for pkey, p in ptrn_dct.items():
            alice_res = callAlice(p, topic = "FINANCE")
            button_htm = """<div class="like-btn"><a href="" class="up-btn" data-value="finance" data-toggle="modal" data-target="#feedback_modal" data-key='""" +pkey+"""' data-type='""" +pkey+"""'><i class="fa fa-thumbs-up fa-lg" title="Like"><img style = "height:20px;width:20px" src='images/upvote.png'/ styel></i></a><a href="" class="down-btn" data-value="finance" data-toggle="modal" data-target="#feedback_modal" data-key='""" +pkey+"""' data-type='""" +pkey+"""'><i class="fa fa-thumbs-down fa-lg" title="Unlike"><img style = "height:20px;width:20px" src='images/downvote.png'/></i></a></div>"""
            if alice_res not in  ["0", 0] and "unknown" not in response_text:
                response_text += alice_res +"&nbsp;"+button_htm +"<br>"
        
        if response_text:
            if crncy.lower() not in response_text.lower():
                float_val = re.findall("\d+\.\d+", response_text)
                if float_val:
                    response_text = response_text.replace(float_val[0], str(crncy)+str(float_val[0]) )
    # else : response_text = "Sorry, we don't have data for "+ str(company_name if company_name else "this company")
    
    attributes = {
        "json_type": "finance",
        "attributes_data": {
            "outer_keys": list(set(found_outer_keys)),
            "inner_keys": list(set(found_inner_keys))
        }
    }
    catched_keywords.extend(list(set(found_outer_keys))+ list(set(found_inner_keys)) )
    return response_text, attributes, catched_keywords


def ictFeatureValue(each_dic,key,return_value,all_names):
    if each_dic["name"] not in all_names:
        all_names.append(each_dic["name"])
        value = "<b>" + each_dic["name"] + "</b> is "+each_dic[key] + " million dollars"
        if value not in return_value: return_value.append(value)
        # print all_names,"-----------------------------------------"
    return return_value

def ictFeature(ict_json, query, comp_data):
    response_text = ""
    company_name = ""
    catched_keywords = []
    ict_json,company_name = ict_json if isinstance(ict_json,dict) else ict_json[0]["company_data"] , comp_data[0].get("company_name", "") if comp_data and comp_data[0] else ""
    query,selected_main,outer_keys_match ,all_names,response_text ,return_value = query.lower(),"",[],[],[],[]
    selected_middle_keys = []
    #response_text = "Please rephrase your query"
    channels,segments,subsegments = [],[],[]
    if ict_json:
        try:
            priorities = ["bySegment","byFunction","byChannel"]
            with open("tatabot/helper/ict_syn_main.json") as ict_syn_main_file:
                ict_syn_main = json.load(ict_syn_main_file)
                outer_keys_match = list(set(list(set(sum(ict_syn_main.values(),[])))).intersection(query.split()))
                if outer_keys_match : outer_keys_match = sorted(list(set(filter(lambda x : list(set(outer_keys_match).intersection(ict_syn_main[x])), ict_syn_main.keys())).intersection(ict_json.keys())), key = priorities.index)
                if outer_keys_match : selected_main  = outer_keys_match[0]
            with open("tatabot/helper/ict_syn.json") as ict_syn_file:
                ict_syn = json.load(ict_syn_file)
                inner_keys_match = sorted(filter(lambda x: x in query, sorted(list(set(sum(ict_syn.values(),[]))), key = len)[-1::-1]) , key = len)[-1::-1]
                selected_inner_keys = filter(lambda x : list(set(inner_keys_match).intersection(ict_syn[x])), ict_syn.keys())
            selected_middle_keys = list(set(selected_inner_keys).intersection(ict_json["bySegment"].keys() if "bySegment" in ict_json else []))
            if  ("bySegment" in selected_main or selected_inner_keys or selected_middle_keys) and ("bySegment" in ict_json):    
                if selected_middle_keys:
                    for selected_middle in selected_middle_keys:
                        for each_dic in filter(lambda x:x["name"] in selected_inner_keys, ict_json["bySegment"][selected_middle]["subSegment"]):
                            return_value = ictFeatureValue(each_dic,"value",return_value,all_names)
                            if return_value:
                                channels.append("bySegment")
                                segments.append(selected_middle)
                    if (not return_value):
                        if selected_main and ("bySegment" not in selected_main):
                            for each_dic in filter(lambda x:x["name"] in selected_inner_keys, ict_json[selected_main]):
                                return_value = ictFeatureValue(each_dic,"y",return_value,all_names)
                                if return_value:    
                                    channels.append(selected_main)
                        else:
                            for selected_middle in selected_middle_keys:
                                for each_dic in filter(lambda x:x["name"], ict_json["bySegment"][selected_middle]["subSegment"]):
                                    return_value = ictFeatureValue(each_dic,"value",return_value,all_names)
                                    if return_value:
                                        segments.append(selected_middle)
                                        channels.append("bySegment")
                if selected_inner_keys and (not return_value):
                    for selected_middle in ict_json["bySegment"].keys():
                        for each_dic in filter(lambda x:x["name"] in selected_inner_keys, ict_json["bySegment"][selected_middle]["subSegment"]):
                            return_value = ictFeatureValue(each_dic,"value",return_value,all_names)
                            if return_value:
                                channels.append(selected_main)
                                segments.append(selected_middle)
            if (selected_inner_keys or selected_main) and (not return_value):
                if selected_main and ("bySegment" not in selected_main):
                    for each_dic in filter(lambda x:x["name"] in selected_inner_keys, ict_json[selected_main]):
                        return_value = ictFeatureValue(each_dic,"y",return_value,all_names)
                        if return_value:
                            channels.append(selected_main)
                            subsegments.append(selected_inner_keys)
                    if (not return_value):
                        for each_dic in filter(lambda x:x["name"], ict_json[selected_main]):
                            return_value = ictFeatureValue(each_dic,"y",return_value,all_names)
                            if return_value:channels.append(selected_main)
                else :
                    for selected_main in filter(lambda x: x in ["byFunction","byChannel"], ict_json.keys()):
                        for each_dic in filter(lambda x:x["name"] in selected_inner_keys, ict_json[selected_main]):
                            return_value = ictFeatureValue(each_dic,"y",return_value,all_names)
                            if return_value:channels.append(selected_main)
            if (not return_value) and "bySegment" in outer_keys_match:
                for selected_middle in ict_json["bySegment"].keys():
                    for each_dic in filter(lambda x:x["name"], ict_json["bySegment"][selected_middle]["subSegment"]):
                        return_value = ictFeatureValue(each_dic,"value",return_value,all_names)
                        if return_value:
                            channels.append("bySegment")
                            segments.append(selected_middle)
            if  (not return_value):
                selected_inner_keys = ["Total ICT Expenditure"]
                for selected_main in filter(lambda x: x in ["byFunction","byChannel"], ict_json.keys()):
                    for each_dic in filter(lambda x:x["name"] in selected_inner_keys, ict_json[selected_main]):
                        return_value = ictFeatureValue(each_dic,"y",return_value,all_names)
                        if return_value:
                            subsegments.append(each_dic["name"])
                            channels.append(selected_main)
            # print "****************",channels,list(set(segments)),subsegments
        except Exception:
            print "ict feature extraction exception occurred"
            print traceback.format_exc()
            
        button_htm = """<div class="like-btn"><a href="" class="up-btn" data-value="ict" data-toggle="modal" data-target="#feedback_modal" data-key='ict' data-type='ict'><i class="fa fa-thumbs-up fa-lg" title="Like"><img style = "height:20px;width:20px" src='images/upvote.png'/ styel></i></a><a href="" class="down-btn" data-value="ict" data-toggle="modal" data-target="#feedback_modal" data-key='ict' data-type='ict'><i class="fa fa-thumbs-down fa-lg" title="Unlike"><img style = "height:20px;width:20px" src='images/downvote.png'/></i></a></div>"""
        if return_value:
            if len(return_value) > 1:
                return_value = list(set(return_value))
                last_value = str(return_value[-1])
                return_value = return_value[0:len(return_value)-1]
                response_text = "The Expenditure on : "+button_htm+"<br/>" + ", <br/>".join(return_value) + " and " + last_value + "."
            else:
                return_value = list(set(return_value))
                # Total ICT Expenditure
                text_val = "".join(return_value)
                response_text = "The Expenditure on "+button_htm + text_val + "."
                if "Total ICT" in text_val:
                    response_text = text_val + ". &nbsp;&nbsp;" +button_htm
                    
                
    # else : response_text = "Sorry, we don't have data for "+ str(company_name if company_name else "this company")
    
    attributes = {
        "json_type": "ict",
        "attributes_data": {
            "outer_keys": list(set(channels)),
            "inner_keys": list(set(segments))
        }
    }
    
    
    catched_keywords.extend(list(set(channels)) + list(set(segments)))
    
    return response_text, attributes, catched_keywords

def peopleFeature(people_json, user_query, comp_data, person_name_in_query = ""):
    with open("tatabot/helper/syn2.json", "r") as fr:
        desg_syn = json.load(fr)
    conj_list = ["&","and",","]
    returnvalue = {}
    finalize_designation_list = []
    desg_key = ""
    match = re.findall(r'('+'|'.join(desg_syn.keys())+')', user_query)
    check_designations = []
    if match:
        desg_key = match[0]
        check_designations = desg_syn[desg_key]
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
            if each_valz and re.findall(r'\b('+each_valz+r')\b', cleaned_user_query):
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
    if person_name_in_query:
        print "person_name_in_query"
        for each in people_json:
            if not list(set(person_name_in_query.lower().split()) - set(each["fullName"].lower().split())):
                return each
    # for each in people_json:
    #     if filter(lambda x:x in user_query.lower() and len(x)>2, str(each["fullName"].encode("utf-8")).lower().split()):
    #         return each
    return returnvalue

        # designation_dict[each["title"]] =

def handle_element(elem, output):
    
    for each in elem:
        
            if "title" in each and each["title"]:
                button_htm = """<div class="like-btn"><a href="" class="up-btn" data-value="people" data-toggle="modal" data-target="#feedback_modal" data-key='"""+each["id"]+"""' data-type='"""+each["id"]+"""'><i class="fa fa-thumbs-up fa-lg" title="Like"><img style = "height:20px;width:20px" src='images/upvote.png'/ styel></i></a><a href=""class="down-btn" data-value="people" data-toggle="modal" data-target="#feedback_modal" data-key='"""+each["id"]+"""' data-type='"""+each["id"]+"""'><i class="fa fa-thumbs-down fa-lg" title="Unlike"><img style = "height:20px;width:20px" src='images/downvote.png'/></i></a></div>"""
                
                output.append(dict(title = each["title"],fullName = each["fullName"],email = each["email"],
                                   people_id=each["id"], button_html = button_htm, geography = each["geography"],
                                   contact =each["contact"]))
            if "children" in each:
                msg = each["children"]
                output = handle_element(msg, output)
    return output


def overviewFeature(overview_json, user_query, comp_data):
    response_text = ""
    print "call to overview feature :::"
    company_name = comp_data[0].get("company_name", "")
    catched_keys = []
    extracted_data = []
    patterns = []
    ptrn_dct = {}
    overview_data = overview_json.get("overview", {})
    synonyms = {
                     "founded" : ["founded", "created", "opened", "arrived", "foundation year", "foundation date"],
                     "headquarter" : ["head quarter", "headquarter", "head office", "headoffice", "base office", "main office", "root branch", "main branch", "head branch", "located", "location", "hq"],
                     "description" : ["description", "specification", "overview", "specs", "statement", "information", "info", "summary","tell me about","brief","about"],
                     "address" : ["address", "location", "physical address", "located", "situated"],
                     "website" : ["web portal", "site portal", "site address", "url", "net address", "website", "site", "internet site", "portal site"],
                     "employees" : ["employees", "employee", "no of employee", "no of employees", "total employees", "total employee", "all worker", "worker", "professionals"]
                }
    try:
        for word, word_syn in synonyms.items():
            for synonym in word_syn:
                if bool(re.search(r'\b' + str(synonym.lower()) + r'\b', user_query.lower())):
                    if word in overview_data:
                        data_string = str(overview_data[word])

                        if word.upper() in ["DESCRIPTION"]:
                            data_string = "DESCRIPTIONREPLACEPATTERN"

                        ptrn = "COMPANY " + company_name.title() + " " + word.upper() + " " + data_string
                        patterns.append(ptrn)
                        ptrn_dct[word] = ptrn
                        extracted_data.append(word +" : "+str(overview_data[word]))
                        break
    except:
        print traceback.format_exc()

    if not extracted_data:
        # extracted_data.append(overview_data.get("description",""))
        ptrn = "COMPANY " + company_name.title() + " " + "DESCRIPTION" + " " + "DESCRIPTIONREPLACEPATTERN"
        ptrn_dct["description"] = ptrn
        patterns.append(ptrn)
        
    response_text = ""
    
    
                    
    for pkey, p in ptrn_dct.items():
        button_htm = """<div class="like-btn"><a href="" class="up-btn" data-value="overview" data-toggle="modal" data-target="#feedback_modal" data-key='"""+pkey+"""' data-type='"""+pkey+"""'><i class="fa fa-thumbs-up fa-lg" title="Like"><img style = "height:20px;width:20px" src='images/upvote.png'/ styel></i></a><a href=""class="down-btn" data-value="overview" data-toggle="modal" data-target="#feedback_modal" data-key='"""+pkey+"""' data-type='"""+pkey+"""'><i class="fa fa-thumbs-down fa-lg" title="Unlike"><img style = "height:20px;width:20px" src='images/downvote.png'/></i></a></div>"""

        alice_res = callAlice(p, topic = "OVERVIEW")
        
        if "DESCRIPTIONREPLACEPATTERN" in alice_res:
            alice_res = alice_res.replace("DESCRIPTIONREPLACEPATTERN", str(overview_data.get("description","")))
            if not str(overview_data.get("description","")):
                alice_res = "0"
            else: 
                alice_res += "&nbsp;"+button_htm
               
        else:
            alice_res += "&nbsp;"+button_htm
            
        if alice_res not in  ["0", 0, ""] and "unknown" not in response_text and "unknown" not in alice_res:
            response_text +=  alice_res + "<br>"
    
    
    try:
        catched_keys = ptrn_dct.keys()
    except Exception as e:
        pass

    return response_text, {}, catched_keys

# def strategyFeature(strategy_list = [], query = "" , comp_data):
def strategyFeature(strategy_data, query , comp_data):
    response_text = ""
    
    catched_keywords = []
    try:
        strategy_list = strategy_data.get("data", [])
        strategy_obj = StrategyFeatureExtractor()
        response_text, catched_keywords  = strategy_obj.fetch_feature(strategy_list, query)
        if response_text:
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
            response_text = callAlice(pattern_to_ask, topic = "STRATEGY") + strategy_response
        # else:
        #     response_text = "Sorry we don't have information for strategy"
    except Exception as e:
        print traceback.format_exc()
    return response_text, {}, catched_keywords

def appendlimitedData(data_to_append):
    return_value = []
    return_value = data_to_append[:5] if len(data_to_append) >= 5 else data_to_append
    return return_value

def modifyRecentDevKey(recent_dev_json):
    for to_be_change in filter(lambda x: not x.isdigit(), recent_dev_json.keys()):recent_dev_json[str(datetime.now().year)] = recent_dev_json.pop(to_be_change)
    return recent_dev_json

def recentDevFeatures(recent_dev_json, user_query, comp_data):
     
    original_json = deepcopy(recent_dev_json)
    returnvalue = ""
    response_text = ""
    print "in recentDevFeatures"
    try:
        returnvalue,data_not_found,company_name = [],[],comp_data[0].get("company_name", "") if comp_data and comp_data[0] and ("company_name" in comp_data[0]) else ""
        
        if recent_dev_json and recent_dev_json.keys():
            recent_dev_json = modifyRecentDevKey(recent_dev_json)
            suggestion,month_json,user_query,this_month,modified_recent_dev = False,openMonthSyn(),re.sub('\s+',' ',user_query.strip()),datetime.now().month,modifyRecDevJson(recent_dev_json)
            general_keys,year_keys = generalKeys(user_query), whichYear(user_query)
            month_keys,acquisition_keys,merger_keys,partner_keys,award_keys = methodCaller(user_query)
            if this_month in [1,01]: year_keys.append(str(datetime.now().year-1))
            keys_list = [acquisition_keys,merger_keys,partner_keys,award_keys]
            if year_keys and (any([x in modified_recent_dev for x in year_keys])): year = list(set(year_keys).intersection(modified_recent_dev.keys()))[0]
            else:
                year_list = map(int, modified_recent_dev.keys())
                year_list.sort(reverse=True)
                if year_keys : data_not_found.extend(["Sorry, we don't have data for requested year."])
                if year_keys : suggestion,month_keys,acquisition_keys,merger_keys,partner_keys,award_keys = True, [],[],[],[],[]
                year = str(year_list[0]) if year_list else ""
            if year:
                for key in keys_list:
                    if key and month_keys and year:
                        key_value,month_value = [],[]
                        if key[0] in modified_recent_dev[year] and modified_recent_dev[year][key[0]]:key_value.append(appendlimitedData(modified_recent_dev[year][key[0]]))
                        for month in month_keys:
                            if month in modified_recent_dev[year] and modified_recent_dev[year][month]:month_value.append(appendlimitedData(modified_recent_dev[year][month]))
                        if key_value and month_value:
                            key_value,month_value =  set(sum(key_value,[])),set(sum(month_value,[]))
                            returnvalue.append(appendlimitedData(list(key_value & month_value)))
                        else:data_not_found.extend(["Sorry, we don't have data for that matches your requirement."])
                    elif key and year:
                        if key[0] in modified_recent_dev[year] and modified_recent_dev[year][key[0]]: returnvalue.append(appendlimitedData(modified_recent_dev[year][key[0]]))
                        else:data_not_found.extend(["Sorry, we don't have data for {0} in {1}.".format(key[0].title(),year)])
                if not returnvalue:
                    if (month_keys and year) or generalKeys:
                        for month in month_keys:
                            if month in modified_recent_dev[year] and modified_recent_dev[year][month]:returnvalue.append(appendlimitedData(modified_recent_dev[year][month]))
                            else : data_not_found.extend(["Sorry, we don't have data for that matches your requirement."])
                    if (year and (not returnvalue)):
                        if year in recent_dev_json : returnvalue.append(appendlimitedData(recent_dev_json[year]))
                        else : data_not_found.extend(["Sorry, we don't have data for that matches your requirement."])
        if returnvalue:
            # returnvalue = handleSourceLink(list(set(sum(returnvalue, []))))
            returnvalue = list(set(sum(returnvalue, [])))
            returnvalue.insert(0,"The recent developments of " + company_name + " are as follows :")
             
            for year , news_list in original_json.items():
                for news in news_list:
                    if news in returnvalue:
                        index_val = news_list.index(news)
                        recent_id = year+"_"+str(index_val)
                        button_htm = """<div class="like-btn"><a href="" class="up-btn" data-value="recent_development" data-toggle="modal" data-target="#feedback_modal" data-key='"""+recent_id+"""' data-type='"""+recent_id+"""''><i class="fa fa-thumbs-up fa-lg" title="Like"><img style = "height:20px;width:20px" src='images/upvote.png'/ ></i></a><a href="" class="down-btn" data-value="recent_development" data-toggle="modal" data-target="#feedback_modal" data-key='"""+recent_id+"""' data-type='"""+recent_id+"""'><i class="fa fa-thumbs-down fa-lg" title="Unlike"><img style = "height:20px;width:20px" src='images/downvote.png'/></i></a></div>"""
                        news = handleSourceLink(news)
                        response_text = response_text + "<br>"+ news+ "&nbsp; "+ button_htm
             
            # returnvalue = " \n <br> ".join(returnvalue)
        # if data_not_found or (not response_text):
        #     response_text = data_not_found[0] if data_not_found and isinstance(returnvalue,list) else str(data_not_found[0]) + "\n <br>" + str(returnvalue) if returnvalue else "Sorry, we don't have data for "+ company_name if company_name else "this company"
            
    except Exception, e:
        print "Exception : : ", e
        print traceback.format_exc()
    return response_text, {}, returnvalue

def handleSourceLink(data):
    try:
        data_list = []
        if "Source :" in data:data_list = data.split("Source :")
        elif "source :" in data:data_list = data.split("Source :")
        if data_list and len(data_list)>1: data_list[-1] = str(data_list[-1]).strip().replace(" ","%20")
        if data_list : data = " Source : ".join(data_list)
    except Exception as e:
        print "Exception in handleSourceLink", e
    return data

def whichYear(user_query):
    year = ""
    found_keys = []
    query = re.sub(r'[^A-Za-z0-9 ]',' ',user_query)
    match = re.search('\d{4}', query)
    if match:
        year = match.group(0)
        found_keys.append(year)
    if bool(re.search(r"(?:this|current|present|recent)\s?(?:years?|yr)" , query)):
        year = str(datetime.now().year)
        found_keys.append(year)
    if bool(re.search(r"(?:last|previous|past)\s?(?:years?|yr)" , query)):
        year = str(int(datetime.now().year) - 1)
        found_keys.append(year)
    if found_keys:
        found_keys = list(set(found_keys))
    return found_keys

def whichMonth(user_query):

    found_keys = []
    month_json = openMonthSyn()
    user_query1 = re.sub(r'[^A-Za-z0-9 ]',' ',user_query)
    all_keys = sum(month_json.values(), [])
    for keyword in all_keys:
        if bool(re.search(r'\b' + str(keyword.lower()) + r'\b', user_query1.lower())):
            found_keys.append(keyword)
    modified_syn_json = modifyJson(found_keys, month_json)
    found_keys = [key for key,value in modified_syn_json.items() if value]
    return found_keys

def acquisitionKeys(user_query):
    acquisition_keys = []
    query = re.sub(r'[^A-Za-z0-9 ]',' ',user_query)
    if bool(re.search(r"(?:acquisitions?)" , query)):
        acquisition_keys.append('acquisition')
    return acquisition_keys

def mergerKeys(user_query):
    merger_keys = []
    query = re.sub(r'[^A-Za-z0-9 ]',' ',user_query)
    if bool(re.search(r"(?:mergers?)" , query)):
        merger_keys.append('merger')
    return merger_keys

def partnerKeys(user_query):
    partner_keys = []
    query = re.sub(r'[^A-Za-z0-9 ]',' ',user_query)
    if bool(re.search(r"(?:partnerships?|partnere?d?s?|collaborate?d?s?|associations?|associate?d?)" , query)):
        partner_keys.append('partner')
    return partner_keys

def awardKeys(user_query):
    award_keys = []
    query = re.sub(r'[^A-Za-z0-9 ]',' ',user_query)
    if bool(re.search(r"(?:awards?|prizes?|recognitions?|recognized as|achievements?|achieved?|won|winner)" , query)):
        award_keys.append('award')
    return award_keys

def generalKeys(user_query):
    general_keys = []
    query = re.sub(r'[^A-Za-z0-9 ]',' ',user_query)
    if bool(re.search(r"(?:major|important|latest|recent|hot|)\s?(?:about|in|)\s?(?:company|)\s?(?:new information|new info|headlines?|news|occurances?|developments|development|devs?|happenings?trending|trends?|happened|recentl?y?)" , query)):
        general_keys.append('general')
    return general_keys
        
def modifyJson(json_value_list, to_be_json):
    try:
        modified_json = {}
        for key,value in to_be_json.items():
            modified_json[key] = []
        for value in json_value_list:
            value = value.strip()
            value1 = re.sub(r'[^A-Za-z0-9 ]','',value)
            for key , value_list in to_be_json.items():
                modified_json[key].extend([value for val in value_list if bool(re.search(r'\b' + str(val.lower()) + r'\b', value1.lower()))])
    except Exception, e:
        print "Exception : : ", e
        print traceback.format_exc()
    return modified_json

def methodCaller(value):
    month_keys = whichMonth(value)
    acquisition_keys = acquisitionKeys(value)
    merger_keys = mergerKeys(value)
    partner_keys = partnerKeys(value)
    award_keys = awardKeys(value)
    return month_keys,acquisition_keys,merger_keys,partner_keys,award_keys

def modifyRecDevJson(rec_dev_json):
    return_value = {}
    with open('tatabot/helper/recent_dev_keys.json','r') as f:
        keys_json_format = json.load(f)
    for key in rec_dev_json:
        keys_json = deepcopy(keys_json_format)
        values_list = rec_dev_json[key]
        if isinstance(values_list,list):
            for value in values_list:
                keys_json = modifyRecDevJsonInsideList(value,keys_json)
        return_value[key] = keys_json
    return return_value

def modifyRecDevJsonInsideList(value,keys_json):
    month_keys,acquisition_keys,merger_keys,partner_keys,award_keys = methodCaller(value)
    if month_keys:
        for key in month_keys:
            keys_json[key].extend([value])
    if acquisition_keys:
        for key in acquisition_keys:
            keys_json[key].extend([value])
    if merger_keys:
        for key in merger_keys:
            keys_json[key].extend([value])
    if partner_keys:
        for key in partner_keys:
            keys_json[key].extend([value])
    if award_keys:
        for key in award_keys:
            keys_json[key].extend([value])
    keys_json["general"].extend([value])
    return keys_json
                    
def openMonthSyn():
    with open('tatabot/helper/month_syn.json','r') as f:
        month_json = json.load(f)
    last_month_syn_list = ['last month','past month','previous month','last mon','past mon','previous mon']
    this_month_syn_list = ['this month','recent month','present month','current month','this mon','recent mon','present mon','current mon','now']
    this_month = datetime.now().month
    month_json[str(this_month)].extend(this_month_syn_list)
    if this_month != 1:
        last_month = this_month - 1
        month_json[str(last_month)].extend(last_month_syn_list)
    return month_json

def getFlattenDict(result_json):
    new_people_json = []
    dept_wise_people_json = {}
    for dept,emp in result_json.items():
        dept_emp = result_json[dept]
        if isinstance(dept_emp, dict):
            dept_emp = [dept_emp]
        each_dept_res = handle_element(dept_emp, [])
        new_people_json.extend(each_dept_res)
        dept_wise_people_json[dept] = each_dept_res
    return new_people_json, dept_wise_people_json


def personQueries(result_json, redis_data, user_query, session_id):
    response_text = ""
    try:
        checked_keywords = []
        person_name = redis_data["person_name"]
        company_name = redis_data["company_name"]
        comp_data = redis_data["company_dict"][0]
        people_json = result_json
        new_people_json , dept_wise_people_json = getFlattenDict(result_json)
        
        # for dept,emp in result_json.items():
        #     dept_emp = result_json[dept]
        #     if isinstance(dept_emp, dict):
        #         dept_emp = [dept_emp]
        #     each_dept_res = handle_element(dept_emp, [])
        #     new_people_json.extend(each_dept_res)
        #     dept_wise_people_json[dept] = each_dept_res
        redis_data["fetched_data"]["key_people_dict"] = dept_wise_people_json
        key_people_queries = ["key people","key peoples","key executive","key executives","main people","main peoples","main person", "main persons","important persons","important people","imp people","top management","executives","top people","high ranking individuals","top level executives","significant people","key persons"]
        contact_list_wise = ["contact list", "mobile number", "phone number", "phone no", "phone no.", "contacts"]
        region_list_wise = ["region wise", "location wise", "regional", "location", "geography"]

        if dept_wise_people_json and filter(lambda x:x in user_query.lower(), key_people_queries ):
            # checked_keywords.append("key executive")
            if filter(lambda x:x in user_query.lower(), region_list_wise ):
                checked_keywords.append("region")
                new_dct = {}
                for emp_dct in new_people_json:
                    if emp_dct["geography"] not in new_dct:
                        new_dct[emp_dct["geography"]] = []
                    new_dct[emp_dct["geography"]].append(emp_dct)

                for region, each_list in new_dct.items():
                    response_text += "<b>"+region+"</b><br><br>"
                    for each in each_list[:10]:
                        
                        name_html = "Name : "+ each["fullName"]
                        title_html = "Title : "+each["title"]
                        btn_html = "&nbsp;"+ each["button_html"]
                        break_html = "<br>"
                        response_text += name_html+break_html+title_html+ btn_html+ break_html
            else:
                dept_order_list = ["c-suite","information_technology", "engineering_and_research","operations_and_administration","finance", "tedd", "marketing", "sales", "human_resources", "people"]
                
                contact_list_flag = False
                if filter(lambda x:x in user_query.lower(), contact_list_wise ):
                    contact_list_flag = True
                    
                    
                for dept in dept_order_list:
                    if dept in dept_wise_people_json:
                        emp_list = dept_wise_people_json[dept]
                        dept_show = ""
                        if dept != "people": dept_show = "<b>" + str(dept).replace("_"," ").title() +":</b>"
                    
                        if not contact_list_flag: response_text += dept_show+"<br><br>"
                        for each in emp_list[:10]:
                            name_html = "Name : "+ each["fullName"]
                            title_html = "Title : "+each["title"]
                            btn_html = "&nbsp;"+ each["button_html"]
                            contact_html = "Contact : "+str(each["contact"])
                            break_html = "<br>"

                            if contact_list_flag:
                                if "contact" not in checked_keywords: checked_keywords.append("contact")
                                if each["contact"]:
                                    response_text += name_html + break_html + title_html + break_html+ contact_html + btn_html + break_html
                            else:
                                if "department" not in checked_keywords: checked_keywords.append("department")
                                response_text +=  name_html+break_html+title_html+ btn_html+ break_html      

        elif checkWho(user_query):
            checked_keywords.append("who")
            to_remove_company = re.sub('[^A-Za-z0-9 ]', "",company_name)
            modified_query = re.sub('[^A-Za-z0-9 ]', "",user_query)
            desgn_query = " ".join([ i for i in modified_query.lower().split() if i not in to_remove_company.lower().split() ])
            if redis_data['person_name']:
                desgn_query = re.sub(r'\b(' + redis_data['person_name'].split()[0] + r')\b', redis_data['person_name'], desgn_query)
            result_value = peopleFeature(new_people_json, desgn_query, comp_data, person_name)
            if result_value:
                response_text = result_value["fullName"] + " is the " + result_value["title"] + ' of ' + comp_data['company_name'] + "&nbsp;&nbsp;&nbsp;" + result_value["button_html"]
                if redis_data['person_name'].strip().lower() != result_value['fullName'].strip().lower() and result_value['fullName'].strip().lower() in [ each['fullName'].strip().lower() for each in new_people_json]:
                    redis_data['person_name'] = result_value['fullName'].strip().lower()
            elif person_name and company_name and session_id:
                response_text = callProfileFinderActive(redis_data, user_query, session_id)
            # else:
            #     response_text = "Sorry I couldnt find the information you wanted."
    except Exception as e:
        print "Error in personQueries: \n", traceback.format_exc()
    return response_text, redis_data, checked_keywords

def checkWho(query):
    return_flag = False
    query = query.lower()
    query = re.sub(r'\s+', ' ', query)
    query = query.strip()
    who_list = [ 'can you tell me who', 'tell me who', 'tell who', 'can you tell who']
    if (query.startswith('who') or re.search(r''+'|'.join(who_list), query)):
        return_flag = True
    return return_flag


def callProfileFinderActive(redis_data, user_query, session_id):
    print "inside callProfileFinderActive"
    response_text = ""
    try:
        person_name = redis_data["person_name"]
        company_name = redis_data["company_name"]
        data_to_send = {
            "name": person_name,
            "company": company_name,
            "query": redis_data["query_details"],
            "session_id" : session_id,
            "start_crawling": False,
            "redis_data": redis_data,
            "company_id" : redis_data["company_dict"][0].get("id",""),
            "channel": "SFB"
        }
        person_info = redis_data["fetched_data"]["person_profile"]
        if not person_info:
            print "\tsearching in db..."
            person_info = gm_client.submit_job( str(worker_name_config["person_2"] ),json.dumps( data_to_send ), background = False)
            person_info = json.loads(person_info.result)
        # print json.dumps(person_info, indent=4)
        if not person_info:
            print "\tstarts crawling..."
            data_to_send["start_crawling"] = True
            gm_client.submit_job( str(worker_name_config["person_2"] ),json.dumps( data_to_send ), background = True)
            response_text = "Search ongoing for " + person_name.title() + " of " + company_name.title() + ". <br>Please wait for sometime."
        elif person_info:
            redis_data["fetched_data"]["person_profile"] = person_info
            data_to_send = {
                "query": user_query,
                "person_info": person_info,
                "session_id": session_id,
                "redis_data" : redis_data
            }
            print "calling get_peopledata.py"
            gm_client.submit_job( str(worker_name_config["person_features"] ),json.dumps( data_to_send ), background = True)
            response_text = "DONT_SEND_RESPONSE"
        # else:
        #     response_text= "Sorry couldnt find the information you were looking for"
    except Exception as e:
        print "Error in callProfileFinderActive:\n", traceback.format_exc()
    return response_text



if __name__ == '__main__':
    
    
    
    
    finance_data = {u'yearly': {u'Income After Tax': [{u'2015': u'9938000'}, {u'2016': u'8901000'}, {u'2017': u'9335000'}, {u'text': u'Total income after tax was 9335000 in 2017'}], u'Total Revenue': [{u'2015': u'38226000'}, {u'2016': u'37047000'}, {u'2017': u'37728000'}, {u'text': u'Total Revenue 2017 was 37728000'}], u'Income Before Tax': [{u'2015': u'12834000'}, {u'2016': u'11442000'}, {u'2017': u'11517000'}, {u'text': u'Income before tax in 2017 was 11517000'}], u'Cost of Revenue': [{u'2015': u'7532000'}, {u'2016': u'7479000'}, {u'2017': u'7469000'}, {u'text': u'Cost of Revenue in 2017 was 7469000'}], u'Gross Profit': [{u'2015': u'30694000'}, {u'2016': u'29568000'}, {u'2017': u'30259000'}, {u'text': u'Gross Profit has increased by 691000 from 2016 to 2017'}], u'Net Income': [{u'2015': u'9938000'}, {u'2016': u'8901000'}, {u'2017': u'9335000'}, {u'text': u'Net Income was 9335000 in 2017'}], u'Operating Income': [{u'2015': u'13871000'}, {u'2016': u'12604000'}, {u'2017': u'12710000'}, {u'text': u'Operating Income for 2017 was 12710000'}]}, u'source_name': [u'yahoo'], u'format': u'THOUSANDS', u'source_link': [u'https://in.finance.yahoo.com/quote/orcl/financials?p=orcl'], u'company_id': u'b3JhY2xlIGNvcnBvcmF0aW9uX3JlZHdvb2QgY2l0eV91bml0ZWQgc3RhdGVzIG9mIGFtZXJpY2E=', u'currency': u'', u'company_name': u'oracle corporation', u'quarterly': {u'Income After Tax': [{u"Q3'2016": u'1832000.0'}, {u"Q4'2016": u'2032000.0'}, {u"Q1'2017": u'2239000.0'}, {u"Q2'2017": u'3232000.0'}, {u'text': u"Income After Tax for the company for the Q2'2017 quarter was 3232000.0 ."}], u'Total Revenue': [{u"Q3'2016": u'8595000'}, {u"Q4'2016": u'9035000'}, {u"Q1'2017": u'9205000'}, {u"Q2'2017": u'10893000'}, {u'text': u"Total Revenue for the Q2'2017 quarter was 10893000 ."}], u'Income Before Tax': [{u"Q3'2016": u'2373000'}, {u"Q4'2016": u'2685000'}, {u"Q1'2017": u'2698000'}, {u"Q2'2017": u'3761000'}, {u'text': u"Income Before Tax for the company for the Q2'2017 quarter was 3761000 ."}], u'Cost of Revenue': [{u"Q3'2016": u'1776000'}, {u"Q4'2016": u'1797000'}, {u"Q1'2017": u'1893000'}, {u"Q2'2017": u'2003000'}, {u'text': u"Cost of Revenue for the Q2'2017 and Q1'2017 quarter was increased by 110000"}], u'Gross Profit': [{u"Q3'2016": u'6819000'}, {u"Q4'2016": u'7238000'}, {u"Q1'2017": u'7312000'}, {u"Q2'2017": u'8890000'}, {u'text': u"Gross Profit is 8890000 for Q2'2017."}], u'Net Income': [{u"Q3'2016": u'1832000'}, {u"Q4'2016": u'2032000'}, {u"Q1'2017": u'2239000'}, {u"Q2'2017": u'3232000'}, {u'text': u"Net Income for the company for the Q2'2017 quarter was 3232000 ."}], u'Operating Income': [{u"Q3'2016": u'2641000'}, {u"Q4'2016": u'3037000'}, {u"Q1'2017": u'2958000'}, {u"Q2'2017": u'4074000'}, {u'text': u"Operating Income for the Q2'2017 and Q1'2017 quarter was increased by 1116000"}]}, u'crawled_timestamp': 1503738667913, u'insights': {u'insights': [u"Selling general and administrative for the Q1'2017 and Q2'2017 quarter was decreased by 386000 thousands.", u'Minority interest was 386000 thousands in year 2017', u'Non-recurring has increased by 66000 thousands from 2016 to 2017', u"Income tax expense for the Q1'2017 quarter was 459000 thousands.", u"Research development for the Q1'2017 quarter was 1521000 thousands.", u'Net income applicable to common shares 2017 was 9335000 thousands', u"Minority interest for the Q1'2017 quarter was 408000 thousands.", u'Earnings before interest and taxes 2017 was 13315000 thousands', u'Research development in 2017 was 6159000 thousands', u"Non-recurring for the company for the Q1'2017 quarter was 191000 thousands."]}}
    print financeFeature(finance_data,"total revenue of last year",[])
    
    
    
    
    
        
    ict_json =  {
                    "company_data" : {
                        "byFunction" : [ 
                            {
                                "y" : "12.04",
                                "name" : "Communications"
                            }, 
                            {
                                "y" : "18.07",
                                "name" : "Data centre"
                            }, 
                            {
                                "y" : "14.18",
                                "name" : "Applications"
                            }, 
                            {
                                "y" : "0.8",
                                "name" : "Total ICT Expenditure"
                            }, 
                            {
                                "y" : "11.93",
                                "name" : "Management"
                            }, 
                            {
                                "y" : "15.13",
                                "name" : "Network"
                            }, 
                            {
                                "y" : "13.88",
                                "name" : "End-user computing"
                            }, 
                            {
                                "y" : "14.77",
                                "name" : "Service desk"
                            }
                        ],
                        "bySegment" : {
                            "Consulting" : {
                                "subSegment" : [ 
                                    {
                                        "name" : "Systems planning & design consulting",
                                        "value" : "0.03"
                                    }, 
                                    {
                                        "name" : "Disaster recovery & business continuity planning",
                                        "value" : "0.03"
                                    }, 
                                    {
                                        "name" : "Training, education, and other consulting",
                                        "value" : "0.03"
                                    }
                                ],
                                "value" : "0.09"
                            },
                            "Hardware" : {
                                "subSegment" : [ 
                                    {
                                        "name" : "Infrastructure as a service",
                                        "value" : "0.01"
                                    }, 
                                    {
                                        "name" : "Security",
                                        "value" : "0.02"
                                    }, 
                                    {
                                        "name" : "Peripherals",
                                        "value" : "0.01"
                                    }, 
                                    {
                                        "name" : "Network & communications",
                                        "value" : "0.02"
                                    }, 
                                    {
                                        "name" : "Desktops/laptops/thin clients",
                                        "value" : "0.02"
                                    }, 
                                    {
                                        "name" : "Servers",
                                        "value" : "0.02"
                                    }, 
                                    {
                                        "name" : "Mobile devices",
                                        "value" : "0.02"
                                    }, 
                                    {
                                        "name" : "Storage",
                                        "value" : "0.01"
                                    }
                                ],
                                "value" : "0.14"
                            },
                            "IT services" : {
                                "subSegment" : [ 
                                    {
                                        "name" : "Desktop services & user support",
                                        "value" : "0.02"
                                    }, 
                                    {
                                        "name" : "Storage services",
                                        "value" : "0.02"
                                    }, 
                                    {
                                        "name" : "Systems integration",
                                        "value" : "0.01"
                                    }, 
                                    {
                                        "name" : "Other",
                                        "value" : "0.01"
                                    }, 
                                    {
                                        "name" : "Hosting & data centre services",
                                        "value" : "0.02"
                                    }, 
                                    {
                                        "name" : "Application services",
                                        "value" : "0.02"
                                    }, 
                                    {
                                        "name" : "Security & privacy services",
                                        "value" : "0.02"
                                    }
                                ],
                                "value" : "0.12"
                            },
                            "Other" : {
                                "subSegment" : [],
                                "value" : "0.06"
                            },
                            "Communications services" : {
                                "subSegment" : [ 
                                    {
                                        "name" : "Broadband",
                                        "value" : "0.02"
                                    }, 
                                    {
                                        "name" : "Other",
                                        "value" : "0.003461"
                                    }, 
                                    {
                                        "name" : "Network services",
                                        "value" : "0.02"
                                    }, 
                                    {
                                        "name" : "Mobile data",
                                        "value" : "0.01"
                                    }, 
                                    {
                                        "name" : "Fixed voice",
                                        "value" : "0.01"
                                    }, 
                                    {
                                        "name" : "Conferencing services",
                                        "value" : "0.02"
                                    }, 
                                    {
                                        "name" : "SD-WAN",
                                        "value" : "0.01"
                                    }, 
                                    {
                                        "name" : "Mobile voice",
                                        "value" : "0.01"
                                    }, 
                                    {
                                        "name" : "Managed & hosted IP PBX",
                                        "value" : "0.01"
                                    }
                                ],
                                "value" : "0.11"
                            },
                            "Software" : {
                                "subSegment" : [ 
                                    {
                                        "name" : "Software infrastructure",
                                        "value" : "0.02"
                                    }, 
                                    {
                                        "name" : "Other",
                                        "value" : "0.01"
                                    }, 
                                    {
                                        "name" : "IT Management software",
                                        "value" : "0.02"
                                    }, 
                                    {
                                        "name" : "Enterprise applications",
                                        "value" : "0.03"
                                    }, 
                                    {
                                        "name" : "Information management",
                                        "value" : "0.02"
                                    }, 
                                    {
                                        "name" : "Security",
                                        "value" : "0.02"
                                    }
                                ],
                                "value" : "0.13"
                            }
                        },
                        "source" : "https://technology.globaldata.com/ict-client-prospector/#/prospectorDetails?q=intex recreation corp.&n=1912469"
                    },
                    "company_name" : "intex recreation"
                }
    # 
    # recent_json = {
    #    
    #     "company_data" : {
    #         "2017" : [ 
    #             "In February, Citrix Cloud, a cloud-based workspace services management platform of Citrix Systems, got selected by InTown Suites to safely manage apps and data. Source : https://technology.globaldata.com/ict-client-prospector/#/prospectorDetails?q=citrix systems, inc.&n=329",
    #              "In june, Citrix Cloud won Best Bot making award",
    #              "in november , Citrix cloud , had a patternship with nuclear software.",
    #              "in april , real tech became its partner."
    #              
    #             
    #         ],
    #         "2015" : [ 
    #             "In nov, Citrix Cloud, playing zoozoo. Source : https://technology.globaldata.com/ict-client-prospector/#/prospectorDetails?q=citrix systems, inc.&n=329", 
    #             
    #         ],
    #         "2003" : [ 
    #             "In March, Citrix Cloud, making chat bot. Source : https://technology.globaldata.com/ict-client-prospector/#/prospectorDetails?q=citrix systems, inc.&n=329", 
    #             "In February, Citrix Systems merged and announced a spin-off of its GoTo family of service offerings to LogMeIn. Source : https://technology.globaldata.com/ict-client-prospector/#/prospectorDetails?q=citrix systems, inc.&n=329", 
    #             
    #         ],
    #         
    #         "2010" : [ 
    #             "In september, Citrix Cloud, a cloud-based workspace services management platform of Citrix Systems, got selected by InTown Suites to safely manage apps and data. Source : https://technology.globaldata.com/ict-client-prospector/#/prospectorDetails?q=citrix systems, inc.&n=329",
    #              "In january, Citrix Cloud won Best Bot making award",
    #              "In august, Citrix Cloud, a cloud-based workspace services management platform of Citrix Systems, got selected by InTown Suites to safely manage apps and data. Source : https://technology.globaldata.com/ict-client-prospector/#/prospectorDetails?q=citrix systems, inc.&n=329",
    #              "In december, Citrix Cloud won Best Bot making award"
    #             
    #         ],
    #       
    #     },
    #     "company_name" : "citrix systems"
    # }
    # 
    # while(True):
    #     query = raw_input("---query----")
    #     print ictFeature(ict_json["company_data"],query,{})
        # print recentDevFeatures(recent_json["company_data"] , query,[{"company_name":"citrix systems"}])
