import numpy as np
import json
import copy
import sys
import pycountry
from difflib import SequenceMatcher
reload(sys)
sys.setdefaultencoding('utf-8')

def checker(dictionary, flag = "both"):
    if flag == "both":
        return dictionary["ticker"].strip() and dictionary["company_url"].strip()
    else:
        return dictionary[flag].strip()

def filtered_result(dicts_with_url):
    tmp_dicts_with_url = sorted(map(lambda x:dict(filter(lambda x:x[1],x.items())), dicts_with_url),key = lambda y:len(filter(lambda x:x,y.values())),reverse = True)
    if tmp_dicts_with_url:
        dicts_with_url = tmp_dicts_with_url
    else:
        dicts_with_url = tmp_dicts_with_url
    return dicts_with_url

def filtration(dict_list):
    return_dict_list = []
    dicts_with_url1 = []
    # dict_list = list(np.unique(np.array(dict_list)))
    tmp_dict_list = filter(lambda x:checker(x),dict_list)
    # print "ticker and url", json.dumps(tmp_dict_list,indent = 3)
    if tmp_dict_list:
        dicts_with_url1 = filtered_result(tmp_dict_list)
        # print "filtered result ", json.dumps(dicts_with_url1,indent = 3)
    dicts_with_url = filter(lambda x:checker(x,"company_url"),dict_list)
    if dicts_with_url:
        dicts_with_url1.extend(filtered_result(dicts_with_url))
    dicts_with_url1 = list(np.unique(np.array(dicts_with_url1)))
    return_dict_list = dicts_with_url1
    return_dict_list.sort(key=lambda x: -len(x))
    return return_dict_list

def specialMerger(sample):
    iv_data = sample["iv"]
    disco_data = sample["discover"]
    print json.dumps(iv_data)
    print json.dumps(disco_data)

def mergeCaller(sample):
    list1 = []
    final_result = {}
    for keys in sample:
        final_result[str(keys)] = filtration(sample[keys])
    return final_result

def inSpecialCase(query):
    with open("helper/companies_dict.json","r") as company_dict:
        starting_alpha = map(lambda x:x[0], query.split())
        limit_company_dict = dict(map(lambda key: (key, company_dict.get(key, None)), starting_alpha))
        limit_company_list = sum(limit_company_dict.values(),[])
        for each_company_name in limit_company_list:
            if each_company_name in query:
                return each_company_name
    return False


def merger(input_list):
    kable_iv = []
    removed_kable_index = []
    new_kable_values_index = []
    removed_iv_index = []
    new_removed_iv_index = []
    for dicts in range(len(input_list["kable"])):
        if "ticker" in input_list["kable"][dicts]:
            for each in range(len(input_list["iv"])):
                if "ticker" in input_list["iv"][each]:
                    if  str(input_list["iv"][each]["ticker"]).lower().strip() in map(lambda x:x.strip(),str(input_list["kable"][dicts]["ticker"].encode("utf-8")).lower().split(",")):
                        removed_kable_index.append(dicts)
                        removed_iv_index.append(each)
                        tmp = copy.deepcopy(input_list["kable"][dicts])
                        tmp["site_link"] = dict(kable = input_list["kable"][dicts]["site_link"], iv = input_list["iv"][each]["site_link"])
                        kable_iv.append(tmp)

    ###################################################################
    for each in range(len(removed_kable_index)):
        input_list["kable"].pop(removed_kable_index[each]-each)
    for each in range(len(removed_iv_index)):
        input_list["iv"].pop(removed_iv_index[each]-each)
    ####################################################################
    remove_kable_index_second = []
    for dicts in range(len(input_list["kable"])):
        # print json.dumps(input_list["kable"][dicts],indent = 4)
        for each in range(len(input_list["iv"])):
            # print "\t",json.dumps(input_list["iv"][each],indent = 4)
            if "stripped_country" in input_list["kable"][dicts] and "stripped_country" in input_list["iv"][each] and "stripped_url" in input_list["kable"][dicts] and "stripped_url" in input_list["iv"][each]:
                if str(input_list["kable"][dicts]["stripped_url"].encode("utf-8")).lower() == str(input_list["iv"][each]["stripped_url"].encode("utf-8")).lower() and str(input_list["kable"][dicts]["stripped_country"].encode("utf-8")).lower() == str(input_list["iv"][each]["stripped_country"].encode("utf-8")).lower():
                    new_dict = copy.deepcopy(input_list["kable"][dicts])
                    if not isinstance(input_list["kable"][dicts]["site_link"], dict):
                        input_list["kable"][dicts]["site_link"] = dict(kable = input_list["kable"][dicts]["site_link"], iv = input_list["iv"][each]["site_link"])
                        new_dict = copy.deepcopy(input_list["kable"][dicts])
                    else:
                        new_dict["company_name"] = input_list["iv"][each]["company_name"]
                        new_dict["site_link"]["iv"] = input_list["iv"][each]["site_link"]
                    kable_iv.append(new_dict)
                    if dicts not in remove_kable_index_second:
                        remove_kable_index_second.append(dicts)
    for each in range(len(remove_kable_index_second)):
        input_list["kable"].pop(remove_kable_index_second[each]-each)
    if input_list["kable"]:
        for each in range(len(input_list["kable"])):
            tmp = input_list["kable"][each]["site_link"]
            input_list["kable"][each]["site_link"] = {}
            input_list["kable"][each]["site_link"]["kable"] = tmp
        kable_iv.extend(input_list["kable"])
    if input_list["iv"]:
        kable_iv.extend(input_list["iv"])
    # print "LAST OUTPUT" , kable_iv
    return kable_iv, input_list

def getAddress(address_dict):
    address,town,country_name = "", "", ""
    if isinstance(address_dict, dict):
        line = address_dict.get("line1","").lower()
        town = address_dict.get("town","").lower()
        state = address_dict.get("state","").lower()
        country_name = getCountryName(address_dict.get("country","").upper())
        address = ",".join(filter(lambda add:add,[line,town,state,country_name]))
    elif isinstance(address_dict, str) or isinstance(address_dict, unicode):
        address = address_dict
    return address,town,country_name

def getCountryName(country_code):
    alpha_num,company_details,country_name = len(str(country_code)),"",""
    try:
        if alpha_num == 2 :company_details = pycountry.countries.get(alpha_2 =country_code)
        elif alpha_num == 3 :company_details = pycountry.countries.get(alpha_3 =country_code)
    except Exception as e:
        print "Country Not Found ::",e
    country_name = company_details.name if company_details else ""
    return country_name.lower()

def assignDuns(selected_dict,temp_dict):
    company_name = selected_dict.get("company_name","").lower()
    country = selected_dict.get("country","").lower()
    city = selected_dict.get("city","").lower()
    address = selected_dict.get("address","").lower()
    temp_address,temp_town,temp_country_name = getAddress(temp_dict.get("address",{}))
    temp_company_name = temp_dict.get("name","").lower()
    temp_duns = temp_dict.get("duns","")
    bool_comp_match, exact_bool = fuzzyRatio(company_name,temp_company_name, fuzzy_type = "company")
    bool_town_match = fuzzyRatio(city,temp_town)
    bool_country_match = fuzzyRatio(country,temp_country_name)
    # print exact_bool, bool_comp_match, bool_town_match, bool_country_match, company_name
    return exact_bool or (bool_comp_match and (bool_town_match or bool_country_match))

def fuzzyRatio(from_stored,from_pivort, fuzzy_type = ""):
        classifier_ratio = 0.9
        comp_ratio = SequenceMatcher(None, from_stored, from_pivort).ratio()
        opinion =  True if (comp_ratio >= classifier_ratio) else False
        # if .debug : print "->>-",from_stored,"->>-",from_pivort,"->>-",comp_ratio,"-<<-",opinion
        if fuzzy_type == "company":
            return opinion, comp_ratio == 1.0
        else:
            return opinion

def vascodafrog(kable_iv, disco_list, type_value = "discover"):
    if "discover" in disco_list:
        disco_list = disco_list["discover"]
    copy_disco_list = []
    copy_disco_list_index_remove = []
    disco_index = 0
    for each in disco_list:
        for index in range(len(kable_iv)):
            bool_condition = False
            bool_condition_match = False
            pivotal_bool_condition_match = False
            if type_value == "discover":
                bool_condition = "stripped_country" in each and "stripped_country" in kable_iv[index] and "stripped_url" in each and "stripped_url" in kable_iv[index]
                bool_condition_match = str(each["stripped_url"]) == str(kable_iv[index]["stripped_url"]) and str(each["stripped_country"]) == str(kable_iv[index]["stripped_country"])
            if type_value == "pivotal":
                pivotal_bool_condition_match = assignDuns(kable_iv[index], each)
            if type_value == "pivotal" or bool_condition:
                if bool_condition_match or pivotal_bool_condition_match:
                    if "discover" not in kable_iv[index]["site_link"] and type_value == "discover":
                        kable_iv[index]["site_link"][type_value] = each["site_link"]
                        discover_company_match = each["company_name"]
                        copy_disco_list_index_remove.append(disco_index)
                    elif type_value == "pivotal":
                        kable_iv[index]["duns"] = each["duns"]
                        kable_iv[index]["site_link"]["pivotal"] = "pivotal"
                        copy_disco_list_index_remove.append(disco_index)
                    else:
                        new_discover_company_match = each["company_name"]
                        if replaceSite_Link(new_discover_company_match,discover_company_match, kable_iv[index]["company_name"] ):
                            kable_iv[index]["site_link"]["discover"] = each["site_link"]
                            copy_disco_list_index_remove.append(disco_index)
        disco_index += 1
    for index in range(len(disco_list)):
        if index not in copy_disco_list_index_remove:
            copy_disco_list.append(disco_list[index])
    if copy_disco_list:
        for index in range(len(copy_disco_list)):
            if type_value == "discover":
                tmp = copy_disco_list[index]["site_link"]
                copy_disco_list[index]["site_link"] = {}
                copy_disco_list[index]["site_link"]["discover"] = tmp
            elif type_value == "pivotal":
                if "address" in copy_disco_list[index] and isinstance(copy_disco_list[index]["address"],dict):
                    temp_address,temp_town,temp_country_name = getAddress(copy_disco_list[index].get("address",{}))
                    copy_disco_list[index]["address"] = temp_address
                copy_disco_list[index]["site_link"] = {}
                copy_disco_list[index]["site_link"]["pivotal"] = "pivotal"
        kable_iv.extend(copy_disco_list)
    kable_iv = sorted(kable_iv,key = lambda x:len(x["site_link"].keys()), reverse = True)
    return kable_iv

def replaceSite_Link(new_data, old_data, company_data):
    from helper.cleaner import Cleaner
    from fuzzywuzzy import fuzz
    cln_obj = Cleaner()
    type1 = cln_obj.synonymsMatch(company_data,True)
    type2 = cln_obj.synonymsMatch(old_data,True)
    type3 = cln_obj.synonymsMatch(new_data,True)
    return fuzz.ratio(type1, type2) < fuzz.ratio(type1, type3)

if __name__ == '__main__':
    sample = json.loads(str(open("test.json","r").read()))
    kable_iv, input_list = merger( mergeCaller(sample))
    result = vascodafrog(kable_iv, input_list["discover"])
    print json.dumps(result, indent = 4)
