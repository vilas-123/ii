import re
import pycountry
import sys
import json
import base64

class CompMerger(object):

    def __init__(self, ):       
        pass
    
    
    

    def country_website_match(self, source_website, source_country, validate_website, validate_country, source_city, validate_city):
        merge_dct_flag = False
        try:
            if source_website and validate_website:
                source_website_regex = re.compile(r"^(http(s)?\:\/\/)(www\.)?|^(www.)")
                source_website = re.sub(source_website_regex, "", source_website).split(".")[0].strip()
    
                validate_website_regex = re.compile(r"^(http(s)?\:\/\/)(www\.)?|^(www.)")
                validate_website = re.sub(validate_website_regex, "", validate_website).split(".")[0].strip()
    
                if source_website == validate_website:
                    source_city = re.sub(r"[^a-zA-Z0-9& ]", "", source_city).strip().lower()
                    validate_city = re.sub(r"[^a-zA-Z0-9& ]", "", validate_city).strip().lower()
                    if source_city == validate_city:
                        merge_dct_flag = True
                        # print "Merge with website and city"
    
            elif source_country and validate_country:
                if len(validate_country) <=3:
                        return_validate_country = self.get_country_names(validate_country)
                        if return_validate_country:
                            validate_country = return_validate_country
    
                if source_country == validate_country:
                    merge_dct_flag = True
                    # print "Merge with country"
        except Exception as er1:
            print "Exception in country_website_match", er1
        return merge_dct_flag
     

    def merg_dict(self, source_dict, to_be_merged_dct):
        try:
            for key, val in to_be_merged_dct.items():
                if key == "site_link":
                    for site_link in val:
                        if site_link not in source_dict["site_link"]:
                            source_dict["site_link"][site_link] = val[site_link]
                        elif site_link in source_dict["site_link"] and not source_dict["site_link"]:
                            source_dict["site_link"][site_link] = val[site_link]
                            
                elif key not in ["id", "company_name"] and key in source_dict and not val:
                    source_dict[key] = val
    
            generate_id_string = source_dict["company_name"] + "_" + source_dict["city"] + "_" + source_dict["country"]
            source_dict["id"] = base64.b64encode(generate_id_string)
        except Exception as er1:
            print "Exception in merg_dict", er1
            
        return source_dict

    def comp_merger(self, source_comp_name, source_stripped_name, source_website, source_country, to_validate_dct, source_city ):
        
        merge_source = False
        merge_dct_flag = False
        try:
            validate_comp_name = to_validate_dct.get("company_name", "")
            # print "VVV: ", source_comp_name
            
            validate_comp_name = re.sub(r"[^a-zA-Z0-9& ]", "", validate_comp_name).strip().lower()
            
            validate_stripped_name = to_validate_dct.get("stripped_name", "")
            validate_stripped_name = re.sub(r"[^a-zA-Z0-9]", " ", validate_stripped_name).strip().lower()
    
            validate_website = to_validate_dct.get("company_url", "")
            validate_country = to_validate_dct.get("country", "")
            validate_city = to_validate_dct.get("city", "")
            
            if source_stripped_name == validate_stripped_name:
                validate_comp_name_regex = re.compile(r"^"+validate_comp_name+r"\b")
                validate_comp_name_search = re.search(validate_comp_name_regex, source_comp_name)
    
                source_comp_name_regex = re.compile(r"^"+source_comp_name+r"\b")
                source_comp_name_search = re.search(source_comp_name_regex, validate_comp_name)
                
                if validate_comp_name_search or source_comp_name_search:
                    merge_dct_flag = self.country_website_match(source_website, source_country, validate_website, validate_country, source_city, validate_city)
                    
                    if source_comp_name_search:
                        merge_source = True
        except Exception as er1:
            print "Exception in comp_merger", er1

        return merge_dct_flag, merge_source

    def comp_merger_caller(self, lst, to_validate_lst):
        final_output = []
        tmp_lst = [{}]
        try:
            for index, inner_dct in enumerate(lst):
                source_comp_name = inner_dct.get("company_name", "")
                source_comp_name = re.sub(r'[()-]', ' ', source_comp_name.lower())
                source_comp_name = re.sub(r'[\\\/.]', '', source_comp_name.lower())
                source_comp_name = re.sub(r'[^a-zA-Z0-9& ]', '', source_comp_name.lower())
                source_comp_name = re.sub(r'\s+', ' ', source_comp_name)
                # source_comp_name = re.sub(r''.join(exp), '', source_comp_name)
                source_comp_name = re.sub(r'&', '', source_comp_name)
        
                source_stripped_name = inner_dct.get("stripped_name", "")
                source_website = inner_dct.get("company_url", "")
                source_country = inner_dct.get("country", "")
                source_city = inner_dct.get("city", "")
                if source_country and len(source_country) <= 3:
                        return_source_country = self.get_country_names(source_country)
                        if return_source_country:
                            source_country = return_source_country          
                try:
                    for to_validate_dct in to_validate_lst:
                        if to_validate_dct == inner_dct:
                            continue
                        merge_dct_flag, merge_source = self.comp_merger(source_comp_name, source_stripped_name, source_website, source_country, to_validate_dct, source_city)
                        if merge_dct_flag:
                            
                            if merge_source:
                                lst[index] = self.merg_dict(to_validate_dct, inner_dct)
                                print "merge source", json.dumps(lst[index], indent = 5)
                            else:
                                lst[index] = self.merg_dict(inner_dct, to_validate_dct)
                                print "final merger", json.dumps(lst[index], indent = 5)
                            tmp_lst.append(to_validate_dct)
                except Exception as er1:
                    print "Exception in list checker", er1
        
        except Exception as er2:
            print "Exception in merger", er2
            
        try:
            for each in tmp_lst:
                if each in lst:
                    lst.remove(each)
        except Exception as er3:
            print "Exception in remove operation", er3
        return lst
    
    def get_country_names(self, c_id):
        returnvalue = ""
        c_id = c_id.upper()
        for country in pycountry.countries:
            country_match = re.findall(r'\'([a-zA-Z. ]+?)\'', str(country))
            if country_match and c_id in country_match:
                returnvalue =  country_match
                break
        return returnvalue

if __name__ == '__main__':
    obj = CompMerger()
    
    company_data_list = [ 
       {
            "city" : "",
            "stripped_country" : "US",
            "company_url" : "",
            "country" : "united states of america",
            "pid" : "",
            "site_link" : {
                "pivotal" : "",
                "discover" : "",
                "kable" : "",
                "iv" : ""
            },
            "duns" : "",
            "stripped_url" : "",
            "PageNumber" : "",
            "company_name" : "verizon",
            "address" : "",
            "result_page" : "",
            "search_term" : "verizon",
            "stripped_name" : "verizon",
            "ticker" : "",
            "id" : "dmVyaXpvbl9fdW5pdGVkIHN0YXRlcyBvZiBhbWVyaWNh"
        }
    ]


    validate_lst =[ 
        {
            "city" : "new york",
            "stripped_country" : "US",
            "company_url" : "www.verizon.com",
            "country" : "united states of america",
            "pid" : "1086",
            "site_link" : {
                "pivotal" : "pivotal",
                "discover" : "https://go.discoverydb.com/eui/api/rest/companies/2447",
                "kable" : "verizon_communications_inc"
            },
            "stripped_name" : "verizon communications",
            "stripped_url" : "verizon.com",
            "PageNumber" : "",
            "company_name" : "verizon communications inc",
            "address" : "1095 avenue of the americas,new york,new york,united states of america",
            "result_page" : 1,
            "search_term" : "verizon",
            "ticker" : "nyse.vz, nyse:vz, vz, vz.nyse, vz:nyse",
            "id" : "dmVyaXpvbiBjb21tdW5pY2F0aW9ucyBpbmNfbmV3IHlvcmtfdW5pdGVkIHN0YXRlcyBvZiBhbWVyaWNh",
            "duns" : 25284154
        }

    ]
    print "len: ", len(company_data_list)
    lst = obj.comp_merger_caller(company_data_list, validate_lst )
    print "len: ", len(lst)
    # obj.check_company_name("amazon.com")




