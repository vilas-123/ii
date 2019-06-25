import re
import json
import traceback

class DataAnalyzer(object):

    def __init__(self):
        self.func_on_key ={
            "source_link" : self.str_list,
            "data" : self.dic_list
        }

    def blank_field(self,source_name,source_crawled_status, miss_keys):
        
        if isinstance(miss_keys,str) or isinstance(miss_keys,unicode):
            miss_keys = [miss_keys]

        if source_name not in source_crawled_status:
            source_crawled_status[source_name] = list(miss_keys)
        else:
            source_crawled_status[source_name].extend(miss_keys)

    def overviewAnalyzer(self, stored_data_list, current_data_dict):
        data_changed = []
        source_crawled_status = {}
        try:
            for past_data_dict in stored_data_list:
                past_data = past_data_dict["company_data"]
                source_name = past_data_dict.get("source_name", "")
                if source_name and source_name in current_data_dict and current_data_dict[source_name]:
                    current_data = current_data_dict[source_name]
                    element_changed = []
                    crawled_source_key = set(map(lambda k : re.sub(r"@#@upvote.*$", "", k),current_data))
                    stored_source_key = set(map(lambda k : re.sub(r"@#@upvote.*$", "", k),past_data))

                    if stored_source_key.difference(crawled_source_key):
                        self.blank_field(source_name, source_crawled_status, stored_source_key.difference(crawled_source_key))

                    for pkey, pval in past_data.get("overview", {}).items():
                        temp_pkey = re.sub(r"@#@upvote.*$", "", pkey)
                        for ckey, cval in current_data.get("overview", {}).items():
                            temp_ckey = re.sub(r"@#@upvote.*$", "", ckey)
                            if temp_pkey == temp_ckey:
                                if not cval:
                                    self.blank_field(source_name, source_crawled_status, temp_ckey)
                                    del current_data_dict[source_name]["overview"][ckey]
                                    current_data_dict[source_name]["overview"][pkey] = pval
                                elif cval != pval:
                                    data_changed.append(True)
                                    element_changed.append(True)
                    if current_data and not any(element_changed):
                        current_data_dict[source_name]["source_link"] = past_data.get("source_link", [])
            if not stored_data_list:
                data_changed.append(True)

        except Exception as e:
            print traceback.format_exc()
        return current_data_dict, source_crawled_status,data_changed

    def recentDevAnalyzer(self, stored_data_list, current_data_list, ctype):
        update_flag = False
        data_changed = []
        stored_data_links = []
        if stored_data_list:
            stored_data_list = stored_data_list["company_data"]["data"]
            for past_data_dict in stored_data_list:
                stored_data_links.append(past_data_dict["link"])
            for new_data_dict in current_data_list:
                if new_data_dict["link"] not in stored_data_links:
                    data_changed.append(True)
        if not stored_data_list:
            data_changed.append(True)
        if any(data_changed):
            update_flag = True
        return update_flag

    def recentGeoAnalyzer(self, stored_data, current_data_dict, ctype):
        data_changed = {}
        for crawler,data in current_data_dict.items():
            if stored_data.get(crawler,{}) :
                data_changed[crawler] = False
                new_country_codes = []        
                crawler_stored_data = stored_data.get(crawler,{})
                crawler_current_data = current_data_dict.get(crawler,{})
                
                cwcc,ccwc = {},{}
                cwcc_stored_data = crawler_stored_data.get("location_info",{}).get("countryWiseCityCount",{})
                cwcc_current_data = crawler_current_data.get("location_info",{}).get("countryWiseCityCount",{})
                if cwcc_stored_data and cwcc_current_data:
                    for code,city_list in cwcc_current_data.items():
                        if code not in cwcc_stored_data:
                            cwcc[code] = city_list
                            new_country_codes.append(code)
                        else:
                            stored_cities = cwcc_stored_data.get(code,[])
                            city_list = [each.lower() for each in city_list if each.lower() not in [x.lower() for x in stored_cities]]
                            if city_list:
                                city_list.extend(stored_cities)
                                cwcc[code] = city_list
                                                     
                if cwcc :
                    data_changed[crawler] = True
                    print 'stored_data :::::::::',json.dumps(cwcc_stored_data)
                    print 'crawled_data :::::::::',json.dumps(cwcc)
                    cwcc_stored_data.update(cwcc)
                    cwcc = cwcc_stored_data
                    ccwc = {key: len(value) for (key, value) in cwcc.items() if len(value) > 0}
                    
                    source_link = [each for each in crawler_current_data.get("source_link",[]) if each not in crawler_stored_data.get("source_link",[])]
                    if source_link :
                        source_link.extend(crawler_stored_data.get("source_link",[]))
                    else : source_link =  crawler_stored_data.get("source_link",[])
                    
                    current_data_dict[crawler]= {
                        'location_info' : {'CountryCodeWiseCount': ccwc,'countryWiseCityCount':cwcc},
                        'country_list' : crawler_stored_data.get('country_list',[]),
                        'new_country_list' : new_country_codes,
                        'source_link' : source_link
                    }
  
            else :data_changed[crawler] = True  
        return current_data_dict, data_changed
    
    def recentGeoAnalyzer_old(self, stored_data_list, current_data_dict, ctype):
        data_changed = []
        for past_data_dict in stored_data_list:
            past_data = past_data_dict["company_data"]
            source_name = past_data_dict.get("source_name", "")
            source_link = past_data_dict.get("source_link", [])

            if source_name and source_name in current_data_dict:
                current_data = current_data_dict[source_name]
                if ctype == "geographic":
                    current_data = current_data_dict[source_name]["country_list"]

                element_changed = []
                for pkey, pval in past_data.items():
                    if pkey in current_data:
                        temp_elem_dct = {}
                        new_list = []
                        for past_elem in pval:
                            temp_elem_dct[re.sub(r"@#@upvote.*$", "", past_elem)] = past_elem

                        for current_elem in current_data[pkey]:
                            temp_current_elem = re.sub(r"@#@upvote.*$", "", current_elem)
                            if temp_current_elem not in temp_elem_dct:
                                new_list.append(current_elem)
                                data_changed.append(True)
                                element_changed.append(True)
                            else:
                                new_list.append(temp_elem_dct[temp_current_elem])

                        current_data_dict[source_name][pkey] = new_list

                if ctype == "geographic" and current_data and not any(element_changed):
                    current_data_dict[source_name]["source_link"] = source_link

        #MakeShiftJugaad, works tho! Beacuse previous code
        if "craft" in current_data_dict.keys() and (len(stored_data_list) == 4 or len(stored_data_list) == 3):
            data_changed.append(True)

        if not stored_data_list:
            data_changed.append(True)

        return current_data_dict, data_changed

    def is_diffIct(self,stored_key_list,target_key_list):
        diff = False
        if len(stored_key_list) == len(target_key_list):
            for target_dic in target_key_list:
                    got_data = False
                    for stored_dic in stored_key_list:
                        if isinstance(stored_dic, dict) and isinstance(target_dic, dict) and all( True if key in stored_dic and stored_dic[key] == target_dic[key] else False for key in target_dic):
                            got_data = True
                            break
                        if isinstance(stored_dic, str) and isinstance(target_dic, str) and stored_dic == target_dic:
                            got_data = True
                            break
                    if not got_data:
                        diff = True
                        break
        else: diff = True
        return diff

    def ictAnalyzer(self, stored_list, target_dict):
        # impo
        data_diff = True if not stored_list else False
        # data_diff = False
        target_key_map = {}

        for key in target_dict.keys():
            target_key_map[re.sub(r'^ict.*_',"",key)] = key

        for stored_dict in stored_list:
            source_name = stored_dict.get("source_name","")
            company_data = stored_dict.get("company_data",{})
            data_key = filter(lambda key : re.sub(r'^ict.*_',"",key) == source_name,company_data.keys())
            if data_key:
                data_key = data_key[0]
                source_stored_data = company_data[data_key]
                if source_name and source_name in target_key_map and target_key_map[source_name] in target_dict:
                    source_crawled_data = target_dict[target_key_map[source_name]]
                    diff_keys = (list(set(source_stored_data.keys()).difference(set(source_crawled_data.keys()))))
                    if diff_keys:data_diff = True
                    else:
                        for key in source_crawled_data:
                            if key in source_stored_data:
                                if isinstance(source_crawled_data[key],list) and self.is_diffIct(source_stored_data[key],source_crawled_data[key]):
                                    data_diff =True
                                    break

                                elif isinstance(source_crawled_data[key],dict) and (list(set(source_stored_data[key].keys()).difference(set(source_crawled_data[key].keys())))):
                                    data_diff =True
                                    break

                                elif isinstance(source_crawled_data[key],dict):
                                    for segment in source_crawled_data[key]:
                                        if segment not in source_stored_data[key]:
                                            data_diff = True
                                            break
                                        elif ("subSegment" in source_crawled_data[key][segment] and "subSegment" in source_stored_data[key][segment]) and self.is_diff(source_stored_data[key][segment]["subSegment"],source_crawled_data[key][segment]["subSegment"]):
                                            data_diff = True
                                            break

                            else : diff = True
                else:
                    target_dict[data_key] = source_stored_data
                    data_diff = True

        print data_diff,target_dict
        return  target_dict, [data_diff]


    def swotdic_analyzer(self,swot_stored_dic,swot_target_dic,is_diff):
        is_diff_data = is_diff
        for swot_stored_key in swot_stored_dic:
            temp_ss_key = re.sub(r"@#@upvote.*$", "", swot_stored_key)
            got_data = False
            for swot_target_key in swot_target_dic:
                temp_st_key = re.sub(r"@#@upvote.*$", "", swot_target_key)
                if temp_st_key == temp_ss_key:
                    if (len(swot_target_dic[swot_target_key]) != len(swot_stored_dic[swot_stored_key])):
                        is_diff_data = True
                    break
            if not got_data:
                swot_target_dic[swot_stored_key] = swot_stored_dic[swot_stored_key]
        return is_diff_data,swot_target_dic


    def swotAnalyzer(self,stored_list,target_dict):
        is_diff = True if not stored_list else False

        for stored_dic in stored_list:
            stored_data = stored_dic["company_data"]
            source_name = stored_dic.get("source_name", "")
            if source_name and source_name in target_dict:
                target_data = target_dict[source_name]
                for source_data_key in stored_data:
                    temp_skey = re.sub(r"@#@upvote.*$", "", source_data_key)
                    got_data = False
                    for target_data_key in target_data:
                        temp_tkey = re.sub(r"@#@upvote.*$", "", target_data_key)
                        if temp_tkey == temp_skey:
                            got_data = True
                            source_key_value = stored_data[source_data_key]
                            target_key_value = target_data[target_data_key]
                            if isinstance(source_key_value,str) and isinstance(target_key_value,str) and (source_key_value != target_key_value):
                                is_diff = True
                            elif isinstance(source_key_value,list) and isinstance(target_key_value,list) and (list(set(source_key_value).difference(set(target_key_value)))):
                                target_dict[source_name][target_data_key].extend((list(set(source_key_value).difference(set(target_key_value)))))
                                is_diff = True
                                print "+++++++", is_diff
                            elif isinstance(source_key_value,dict) and isinstance(target_key_value,dict):
                                print "____----____"
                                is_diff, target_dict[source_name][target_data_key] = self.swotdic_analyzer(source_key_value,target_key_value,is_diff)
                            break

                    if not got_data:
                        target_data[source_data_key] = stored_data[source_data_key]
                        is_diff = True
            elif stored_data and source_name:
                target_dict[source_name] = stored_data
                is_diff = True

        return target_dict, [is_diff]

    def strategyAnalyzer(self,stored_data,crawled_data):
        is_diff = True if not stored_data else False
        for stored_dict in stored_data:
            source_name = stored_dict["source_name"]
            source_data = stored_dict["company_data"]
            if source_name in crawled_data and crawled_data[source_name]:
                for stored_key , stored_value in source_data.items():
                    if stored_key and stored_key in crawled_data[source_name] and stored_value and crawled_data[source_name][stored_key]:
                        crawled_data[source_name][stored_key],is_diff = self.func_on_key[stored_key](stored_value,crawled_data[source_name][stored_key],is_diff)
                    elif stored_value:
                        crawled_data[source_name][stored_value] = stored_value
                        is_diff = True

            elif source_data:
                crawled_data[source_name] = source_data
                is_diff = True
        return crawled_data,is_diff
        # return is_diff


    def str_list(self,stored_list,crawled_list,is_diff):
        return_value = []
        is_diff = True if (list(set(stored_list).difference(set(crawled_list)))) or (list(set(crawled_list).difference(set(stored_list)))) else is_diff
        return_value = (list(set(sum([stored_list,crawled_list],[]))))
        return return_value,is_diff

    def dic_list(self,stored_list,crawled_list,is_diff):
        is_diff = is_diff
        for each_stored in stored_list:
            if "text" in each_stored and each_stored["text"]:
                has_key = False
                for index,each_crawled in enumerate(crawled_list):
                    if "text" in each_crawled and re.sub(r"@#@upvote.*$", "", each_stored["text"]) == re.sub(r"@#@upvote.*$", "",each_crawled["text"]):
                        has_key = True
                        if "subtext" in each_stored and each_stored["subtext"] and "subtext" in each_crawled and each_crawled["subtext"]:
                            each_sub_stored = each_stored["subtext"]   #parallel to text
                            each_sub_crawler = each_crawled["subtext"]
                            ##data : subtext >>sub_heading and subtext
                            if "subtext" in each_sub_stored and each_sub_stored["subtext"] and "subtext" in each_sub_crawler and each_sub_crawler["subtext"]:
                                for each_sub_text_stored in each_sub_stored["subtext"]: #list data:subtext:subtext
                                    has_sub_key = False # index subtext subheading
                                    for sub_index , each_sub_text_crawler in enumerate(each_sub_crawler["subtext"]):
                                        if "heading" in each_sub_text_stored and "heading" in each_sub_text_crawler and each_sub_text_crawler["heading"] == each_sub_text_stored["heading"]:
                                            has_sub_key = True
                                            crawled_list[index]["subtext"]["subtext"][sub_index]["subtext"],is_diff = self.str_list(each_sub_text_stored["subtext"],each_sub_text_crawler["subtext"],is_diff)
                                    if not has_sub_key:
                                        is_diff = True
                                        crawled_list[index]["subtext"]["subtext"].append(each_sub_text_stored)
                                        sub_heading = str(each_sub_text_stored["heading"])
                                        crawled_list[index]["subtext"]["sub_heading"] = each_sub_crawler["sub_heading"]+" and "+ sub_heading if "sub_heading" in each_sub_crawler and each_sub_crawler["sub_heading"] else sub_heading
                            elif "subtext" in each_sub_stored and each_sub_stored["subtext"]:
                                is_diff = True
                                crawled_list[index]["subtext"] = each_stored["subtext"]
                            break

                        elif "subtext" in each_sub_stored and each_sub_stored["subtext"]:
                            is_diff = True
                            crawled_list[index] = each_stored
                    # elif "subtext" in each_stored and each_stored["subtext"]:
                    #     each_crawled.append(each_stored)

                if not has_key:
                    is_diff = True
                    crawled_list.append(each_stored)
        return crawled_list,is_diff
