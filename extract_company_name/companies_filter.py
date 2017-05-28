import json
with open("tata_n_abbr_comp.json") as company_json:
    company_dict = json.load(company_json)

with open("tata_n_abbr_comp2.json") as company_json:
    company_dict2 = json.load(company_json)
# with open("company_names_remove.json","r") as exist_json:
#     exist_json1 = json.load(exist_json)
# 
# with open("company_names_remove2.json","r") as exist_json:
#     exist_json2 = json.load(exist_json)
# try:
#     exist_json_true = exist_json["y"]
#     exist_json_false = exist_json["n"]
#     company_keys = company_dict.keys()
#     company_keys.sort()
#     new_file = []
#     for each in company_keys:
#         if len(each.split())<2 and each not in exist_json["y"] and each not in exist_json["n"]:
#             print each
#             y = raw_input("===-=-=Enter y-=-=-=-=-=")
#             if y.strip().lower() == "y":
#                 exist_json_true.append(each)
#             else:
#                 exist_json_false.append(each)
# except KeyboardInterrupt:
#     with open("company_names_remove.json","w") as writefile:
#         json.dump(dict(y = exist_json_true, n = exist_json_false), writefile,indent = 4)

# key_list = exist_json1["y"] + exist_json2["y"]
# new_company_dict = {}
# key_list = list(set(key_list))
# for key in company_dict:
#     if key not in key_list:
#         new_company_dict[key] = company_dict[key]
# with open("tata_n_abbr_comp2.json","w") as writefile:
#     json.dump(new_company_dict, writefile,indent = 4)

print json.dumps(list(set(company_dict.keys()) - set(company_dict2.keys())), indent = 4)