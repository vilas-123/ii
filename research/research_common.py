def getCounts(key):
    count_dict = {"id" : "","downvote" : "","net_result" : "","upvote" : ""}
    try:
        splitted_val = key.split("@#@")
        count_dict["id"] = splitted_val[4].split(":")[-1]
        count_dict["downvote"] = int(splitted_val[2].split(":")[-1])
        count_dict["net_result"] = int(splitted_val[3].split(":")[-1])
        count_dict["upvote"] = int(splitted_val[1].split(":")[-1])
    except Exception as e:
        print e
    return count_dict

def getPrioritizer(count_json,source_priorities,tab):
    try:
        key_to_send = ""
        net_count_list = count_json.values()
        if len(set(net_count_list)) == 1:
            for each in source_priorities:
                if each in count_json:
                    key_to_send = each + "_"+tab
                    break
        else:
            max_val = max(count_json.values())
            max_keys = [k for k,v in count_json.items() if v == max_val]
            for each in source_priorities:
                if each in max_keys:
                    key_to_send = each + "_" +tab
                    break
    except Exception as e:
        print e
    return key_to_send

def makeResultJsons(key_to_send, tab_json, count_dict,tab,check="@#@upvote"):    
    replica_json, new_tab_json = {}, {}
    try:
        filtered_keyz_list = [ each_key for each_key in tab_json if check in each_key ]
        if len(filtered_keyz_list) == 1:
            filtered_key = filtered_keyz_list[0].split("@#@")[0]
            new_tab_json[filtered_key], replica_json[filtered_key] = {}, {}
            replica_json.update(count_dict)
            replica_json["source_name"] = key_to_send.split("_")[0]
            new_tab_json[filtered_key] = tab_json[filtered_keyz_list[0]]
            new_tab_json["source_name"] = key_to_send.split("_")[0]
            new_tab_json["source_specifier"] = key_to_send.split("_")[0] + "_" +tab           
            replica_json["tab_name"] = "research"
            counts = getCounts(str(filtered_keyz_list[0]))
            replica_json["id"] = counts["id"]
            replica_json["downvote"]= counts["downvote"]
            replica_json["net_result"]= counts["net_result"]
            replica_json["upvote"] = counts["upvote"]
            replica_json["source_link"] = tab_json.get("source_link",[''])[0]

    except Exception as e:
        print e   
    return new_tab_json, replica_json

def getFinalData(data_json,priority,subtab,threshold = -4):

    new_data_json, replica_json = {}, {}
    print "starting merging====>"
    data_to_send = {}
    temp_dict = {}
    count_dict = {}
    for each_source, each_source_data in data_json.items():
        crawler_name = each_source.split("_")[0]
        not_key = crawler_name + "_crawled_timestamp"
        keyz = each_source_data.keys()
        filtered_keyz_list = [ each_key for each_key in keyz if "@#@upvote" in each_key ]
        if len(filtered_keyz_list) == 1:
            data_dict = {}
            if subtab =='products' : data_dict = each_source_data.get(str(filtered_keyz_list[0]),{}).get('table_list',[])
            if subtab in ['shareholdings','finance','plantlocations'] : data_dict = each_source_data.get(str(filtered_keyz_list[0]),[])
            if subtab in ['technology','expansion']: data_dict = each_source_data.get(str(filtered_keyz_list[0]),'')
            if data_dict:
                count_dict[each_source] = getCounts(filtered_keyz_list[0])
                if count_dict[each_source]["net_result"] > threshold:
                    temp_dict[crawler_name] = count_dict[each_source]["net_result"]
    if temp_dict:
        key_to_send = getPrioritizer(temp_dict,priority,subtab)        
        if key_to_send:
            new_data_json, replica_json  = makeResultJsons(key_to_send, data_json[key_to_send], count_dict[key_to_send],'products')

    return new_data_json, replica_json
    
def getCrawledTimestamp(dictionary, crawled_timestamp_dict):
    for source, source_val in dictionary.items():
        if "_crawled_timestamp" in source:
            temp_source = source.split("_crawled_timestamp")[0]
            crawled_timestamp_dict[temp_source] = source_val

    for k, v in dictionary.items():
        if "_crawled_timestamp" in k:
            del dictionary[k]

    return crawled_timestamp_dict, dictionary

def makeFinalJson(input_json, timestamp, replica_json, company_name, socket_id, company_id):
    try:
        input_json["replica"] = {"company_data": replica_json, "company_name" : company_name }
        input_json["company_name"] = company_name
        input_json["crawled_timestamp"] = timestamp
        input_json["sId"] = socket_id
        input_json["company_id"] = company_id
    except Exception as e:
        print "\nError in makeFinalJson", traceback.format_exc(), e
    return input_json