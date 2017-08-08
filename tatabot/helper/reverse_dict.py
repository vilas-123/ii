import json
with open("tata_n_abbr_comp.json") as abbr_dict:
    abbr_json = json.load(abbr_dict)
    p = dict(zip(abbr_json.values(),abbr_json.keys()))
print len(abbr_json.keys())
print len(p.keys())
with open("reverse_abbr.json","w") as reverse_dict:
    json.dump(p, reverse_dict, indent = 4)