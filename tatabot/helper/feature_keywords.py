import json

def getBlacklist(only_features=False):
    """To get all blacklisted words includinf feature kerwords."""
    all_blacklisted_words = []
    swot_keys = readFile("tatabot/helper/swotKeys.json")
    finance_keys = readFile("tatabot/helper/financeKeys.json")
    ict_keys_main = readFile("tatabot/helper/ict_syn_main.json")
    ict_keys = readFile("tatabot/helper/ict_syn.json")
    overview_keys = readFile("tatabot/helper/overviewKeys.json")
    recent_dev_keys = readFile('tatabot/helper/recentDevKeys.json')
    research_keys = readFile('tatabot/helper/researchKeys.json')
    desg_keys = readFile("tatabot/helper/designation_syn.json")
    heatmap_keys = readFile("tatabot/helper/heatmapKeys.json")
    pre_classifier_keys = readFile("tatabot/helper/pre_classifier_keys.json")
    linkedin_syn_keys = readFile("tatabot/helper/linked_in_syn.json")
    keyppl_req_data = readFile("tatabot/helper/key_people_requirements.json")
    all_data_keys = [swot_keys,finance_keys,ict_keys_main,ict_keys,overview_keys,recent_dev_keys,research_keys,desg_keys,heatmap_keys,pre_classifier_keys,linkedin_syn_keys]
    for each_data in all_data_keys:
        all_blacklisted_words.extend(each_data.keys())
        all_blacklisted_words.extend(sum(each_data.values(),[]))

    for k,v in keyppl_req_data.items():
        if isinstance(v,list):
            all_blacklisted_words.extend(v)
        elif isinstance(v,dict):
            all_blacklisted_words.extend(v.keys())
            all_blacklisted_words.extend(sum(v.values(),[]))

    if not only_features:
        region_mapping_keys = readFile('geographic/tata_region_mapping.json')
        blacklist_keywords = readFile("tatabot/helper/blacklist_keywords.json")
        mannual_blacklist_vals = readFile('tatabot/helper/mannual_blacklist.json')
        country_names_values = readFile('geographic/country_db.json')["country"].keys()
        for each_data in [region_mapping_keys, blacklist_keywords]:
            all_blacklisted_words.extend(each_data.keys())
            all_blacklisted_words.extend(sum(each_data.values(),[]))
        all_blacklisted_words.extend(country_names_values)
        all_blacklisted_words.extend(mannual_blacklist_vals)

    all_blacklisted_words = filter(None,map(lambda x:str(x.strip().lower()),all_blacklisted_words))
    all_blacklisted_words = list(set(all_blacklisted_words))
    all_blacklisted_words = sorted(all_blacklisted_words, key=lambda x:(len(x.split()),len(x)),reverse=True)
    return all_blacklisted_words

def readFile(path):
    """To read json file."""
    with open(path) as f:
        filedata = json.load(f)
    return filedata
