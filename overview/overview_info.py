import json
import pdb
import sys
import pickle
import re
from copy import deepcopy
from bs4 import BeautifulSoup as bs
from common.get_proxy import GetProxyClass
import traceback
reload(sys)
sys.setdefaultencoding('utf-8')

class OverviewScrapper(object):
    
    def __init__(self ):
        self.proxy_dict = GetProxyClass().getProxy()

    def nestedSet(self, dic, keys, value):
        try:
            for key in keys[:-1]:
                dic = dic.setdefault(key, {})
            if value == None:
                dic[keys[-1]] = ""
            else:
                if keys[-1] == "employees" and str(value) in ["0", 0]:
                    value = ""
                dic[keys[-1]] = value
        except:
            print traceback.format_exc()

    def scrapOverviewKable(self, kable_source, summary_response, summary_link):
        # print "\n\tInside scrapOverviewKable"
        overview_json = json.load(open("./overview/overview.json", "r"))
        try:
            overview_mapper = {   "CompanyWebsiteUrl" : [ "overview", "website" ],
                                    # "KeyEmployees" : ["key_people"], "Products" : ["products"],
                                    "Overview" : ["overview", "description"],
                                    "Revenue" : ["key_financials", "revenue"],
                                    "FiscalYearEnd" : ["key_financials", "fiscal_year_end"],
                                    "TotalEmployees" : ["overview", "employees"],
                                    "BusinessSegment" : ["segments"],
                                    "Locations" : ["overview", "geographic_presence"]
                                }
            for k, v in overview_mapper.items():
                if k in summary_response:
                    self.nestedSet(overview_json, v, summary_response[k])
    
            address_keys = ["AddressLine1", "AddressLine2", "AddressLine3", "City", "Country", "ZipCode"]
            address_list = []
            for a_key in address_keys:
                if a_key in summary_response and summary_response[a_key]:
                    address_list.append(summary_response[a_key])

            overview_json["overview"]["address"] = ", ".join(address_list)
            if isinstance(overview_json["overview"]["founder"], list):
                overview_json["overview"]["founder"] = ", ".join(overview_json["overview"]["founder"])
            overview_json["source_link"].append(kable_source)
        except:
            print traceback.format_exc()
            
            
        try:
            country_list = sorted(list(set([location["Country"] for location in overview_json["overview"]["geographic_presence"]])))
            
            address_keys = ["City", "Country"]
            address_list = []
            string = ""
    
            for loc in overview_json["overview"]["geographic_presence"]:
                if "IsHeadOffice" in loc and loc["IsHeadOffice"]:
                    for a_key in address_keys:
                        if a_key in loc and loc[a_key]: address_list.append(loc[a_key])
                    break
           
            if address_list: overview_json["overview"]["headquarter"] = ", ".join(address_list)
            if country_list : string = "Located in " + ", ".join(country_list) 
            
    
            overview_json["overview"]["geographic_presence"] = string
    
            for overview_k, overview_val in overview_json["overview"].iteritems():
                if isinstance(overview_val, str) or isinstance(overview_val, unicode) and overview_k in ["headquarter", "address"]:
                    overview_json["overview"][overview_k] = str(overview_val).strip().title()
        except:
            print traceback.format_exc()
            
        return overview_json

    def getOverview(self, req_obj, company_dict):
        try:
            iv_mapper = {
                        "companyUrl" : ["overview", "website"],
                        "companyType" : ["overview", "class"],
                        # "address" : ["overview", "address"],
                        "primaryIndustry" : ["overview", "industry_type"],
                        "f" : ["overview", "employees"],
                        "revenue" : ["key_financials", "revenue"]
                    
                        }
            temp_location_mapper = {
                                    "city" : "City",
                                    "country" : "Country",
                                    "companyName" : "CompanyName",
                                    "state" : "State",
                                    "companyId" : "Id",
                        }
            req_obj = pickle.loads(req_obj)
            with open('./overview/overview.json', 'r') as fr:
                sample_overview = json.load(fr)
            with open('./overview/location.json', 'r') as fr:
                temp_location = json.load(fr)
            company_id = ""
            if req_obj:
                if len(company_dict) >= 0:
                    if 'site_link' in company_dict[0] and 'iv' in company_dict[0]['site_link'] and company_dict[0]['site_link']['iv']:
                        company_id = re.findall(r'\&id\=(\d+)\&', company_dict[0]['site_link']['iv'])
                    if 'address' in company_dict[0] and company_dict[0]['address']:
                        sample_overview['overview']['address'] = company_dict[0]['address']
                if len(company_id) > 0: 
                    company_id = company_id[0]
                    hoover_response = req_obj.get( 'https://my.insideview.com/iv/getCompanyHoverInfo.iv?id=' + str(company_id ), proxies = self.proxy_dict)
                   
                    temp_data = json.loads(hoover_response.content)
                    hoover_data = temp_data['data']
                    
                    for iv_k, iv_v in iv_mapper.iteritems():
                        self.nestedSet(sample_overview, iv_v, hoover_data[iv_k])
                 
                    if hoover_data['address'] and not sample_overview['overview']['address']:
                        sample_overview['overview']['address'] = hoover_data['address']
                 
                    for loc_k, loc_v in temp_location_mapper.iteritems():
                        temp_location[loc_v] = hoover_data[loc_k]
                        
                    iv_response = req_obj.get(company_dict[0]['site_link']['iv'], proxies = self.proxy_dict)
                    soup = bs(iv_response.content, 'lxml')
                    add = soup.find("div",{"class" :"column2"})
                    to_search = soup.find("div",{"id" : "showless", "class" :"dataContent"})
                    if to_search:
                        sample_overview['overview']['description'] = to_search.text.strip().replace('|less', '')
                    fiscl_search = soup.find("div",{"class" : "revenue-content"})
                    if fiscl_search:
                        temp_data = fiscl_search.text
                        temp_data = fiscl_search.text.split(":")
                        if len(temp_data) > 1:
                            temp_data = re.sub(r'\\n|\\t|\\r|\s+', '', temp_data[-1])
                            sample_overview['key_financials']['fiscal_year_end'] = temp_data
                    phone_search = soup.find("div",{"class" :"dataLabel dataLabelRight"})
                    if phone_search and phone_search.text == 'Phone':
                        phone_no = soup.find("div",{"class" :"dataLabel dataLabelRight"}).next_sibling.text
                        temp_location["TelephoneNumber"] = phone_no
                    sample_overview['overview']['geographic_presence'].append(temp_location)
                    sample_overview['sources'].append('https://my.insideview.com')
                # print json.dumps(sample_overview, indent = 4)
        except Exception as e:
                print "Error caused in IV", e
                print traceback.format_exc()
                print e.message
        return sample_overview

    def addData(self, kable_json, iv_json):
        for iv_key, iv_val in iv_json.iteritems():
            if isinstance(iv_val, dict):
                for iv_inner_key , iv_inner_val in iv_val.iteritems():
                     if iv_inner_val and not kable_json[iv_key][iv_inner_key]:
                            kable_json[iv_key][iv_inner_key] = iv_inner_val
            else:
                if iv_val and not kable_json[iv_key]:
                    kable_json[iv_key] = iv_val
                elif iv_key == 'sources':
                    kable_json[iv_key].extend(iv_val)
        return kable_json
