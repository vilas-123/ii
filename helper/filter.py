import numpy as np
import json
import copy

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

def mergeCaller(sample):
    list1 = []
    final_result = {}
    for keys in sample:
        final_result[str(keys)] = filtration(sample[keys])
    return final_result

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
                    if input_list["kable"][dicts]["ticker"] == input_list["iv"][each]["ticker"]:
                        removed_kable_index.append(dicts)
                        removed_iv_index.append(each)
                        tmp = copy.deepcopy(input_list["kable"][dicts])
                        tmp["site_link"] = dict(kable = input_list["kable"][dicts]["site_link"], iv = input_list["iv"][each]["site_link"])
                        kable_iv.append(tmp)
    print "removed_kable_index", removed_kable_index
    print "removed_iv_index", removed_iv_index
    raw_input("========--------==========")
    ###################################################################
    for each in range(len(removed_kable_index)):
        input_list["kable"].pop(removed_kable_index[each]-each)
    for each in range(len(removed_iv_index)):
        input_list["iv"].pop(removed_iv_index[each]-each)
    ####################################################################
    for dicts in range(len(input_list["kable"])):
        for each in range(len(input_list["iv"])):
            if str(input_list["kable"][dicts]["company_url"].encode("utf-8")) == str(input_list["iv"][each]["company_url"].encode("utf-8")) and str(input_list["kable"][dicts]["city"].encode("utf-8")) == str(input_list["iv"][each]["city"].encode("utf-8")):
                print "*"*20
                print input_list["iv"][each]
                print "*"*20
                if not isinstance(input_list["kable"][dicts]["site_link"], dict):
                    input_list["kable"][dicts]["site_link"] = dict(kable = input_list["kable"][dicts]["site_link"], iv = [input_list["iv"][each]["site_link"]])
                else:
                    input_list["kable"][dicts]["company_name"] = input_list["iv"][each]["company_name"]
                    input_list["kable"][dicts]["site_link"]["iv"].append(input_list["iv"][each]["site_link"])
                kable_iv.append(input_list["kable"][dicts])
    if not kable_iv:
        kable_iv = input_list["kable"]
    return kable_iv

if __name__ == '__main__':
    sample = json.loads(str(open("../test.json","r").read()))
    print merger( mergeCaller(sample))
        