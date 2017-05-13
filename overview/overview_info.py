import requests
import json
import pdb
import sys
import pickle
import re
from copy import deepcopy
from bs4 import BeautifulSoup as bs

class OverviewScrapper(object):
    
    def __init__(self ):
        pass

    def nestedSet(self, dic, keys, value):
        for key in keys[:-1]:
            dic = dic.setdefault(key, {})
        dic[keys[-1]] = value

    def scrapOverviewKable(self, summary_response):
        print "\n\tInside scrapOverviewKable"
        overview_json = json.load(open("./overview/overview.json", "r"))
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

        overview_json["sources"].append("https://intelligence.kable.co.uk")
        return overview_json
    
    def getOverview(self, req_obj, company_dict):
        try:
            req_obj = pickle.loads(req_obj)
            with open('./overview/overview.json', 'r') as fr:
                sample_overview = json.load(fr)
            with open('./overview/location.json', 'r') as fr:
                temp_location = json.load(fr)
            if len(company_dict) >= 0:
                if company_dict[0]['site_link']['iv']:
                    company_id = re.findall(r'\&id\=(\d+)\&', company_dict[0]['site_link']['iv'])
                if company_dict[0]['address']:
                    sample_overview['overview']['address'] = company_dict[0]['address']
            if len(company_id) > 0: 
                company_id = company_id[0]
                hoover_response = req_obj.get( 'https://my.insideview.com/iv/getCompanyHoverInfo.iv?id=' + str(company_id ))
                temp_data = json.loads(hoover_response.content)
                hoover_data = temp_data['data']
                if hoover_data['companyUrl']:
                    sample_overview['overview']['website'] = hoover_data['companyUrl']
                    temp_location['Url'] = hoover_data['companyUrl']
                if hoover_data['companyType']:
                    sample_overview['overview']['class'] = hoover_data['companyType']
                if hoover_data['address'] and not sample_overview['overview']['address']:
                    sample_overview['overview']['address'] = hoover_data['address']
                if hoover_data['primaryIndustry']:
                    sample_overview['overview']['industry_type'] = hoover_data['primaryIndustry']
                if hoover_data['noOfEmployees']:
                    sample_overview['overview']['employees'] = hoover_data['noOfEmployees']
                if hoover_data['revenue']:
                    sample_overview['key_financials']['revenue'] = hoover_data['revenue']
                if hoover_data['city']:
                    temp_location['City'] = hoover_data['city']
                if hoover_data['country']:
                    temp_location['Country'] = hoover_data['country']
                if hoover_data['companyName']:
                    temp_location['CompanyName'] = hoover_data['companyName']
                if hoover_data['state']:
                    temp_location["State"] = hoover_data['state']
                if hoover_data['companyId']:	
                    temp_location["Id"] = hoover_data['companyId']
                iv_response = req_obj.get(company_dict[0]['site_link']['iv'])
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
