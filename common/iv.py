import requests
from bs4 import BeautifulSoup as bs
import json
import re
from helper.cleaner import Cleaner
from helper.country_abbr import nameChanger

def ivCall(req_obj, query):
	cln_obj = Cleaner()
	response = req_obj.get('https://my.insideview.com/iv/simplesearch.do?allCompanies=true&methodName=executeSearch&pageNum=1&searchTarget=COMPANY&gs_searchString=' + query)
	soup =  bs(response.content,'lxml')
	to_search = soup.find("div",{"id" : "company_results_table"})
	companies_list = []
	if to_search:
		for link in to_search.find_all('a',class_= "comp_name_class bluefont company-hover"):
			temp_dict = {"company_url":"","address":"","ticker":"","city":""}
			company_name = link.text.strip()
			company_id = link.get('name').split('_')[1]
			iv_link = 'https://my.insideview.com' + link.get('href')
			hoover_response = req_obj.get('https://my.insideview.com/iv/getCompanyHoverInfo.iv?id=' + company_id)
			temp_data = json.loads(hoover_response.content)
			if "data" in temp_data:
				hoover_data = temp_data['data']
			if "companyUrl"	in hoover_data and hoover_data["companyUrl"]:
				temp_dict["company_url"] = str(hoover_data["companyUrl"].encode("utf-8"))
				temp_dict["stripped_url"] = transformURL(str(hoover_data["companyUrl"].encode("utf-8")))
			if "address" in hoover_data and hoover_data["address"]:
				temp_dict["address"] = str(hoover_data["address"].encode("utf-8"))
			if "ticker"	in hoover_data and hoover_data["ticker"]:
				temp_dict["ticker"] = str(hoover_data["ticker"].encode("utf-8"))
			if "city" in hoover_data and hoover_data["city"]:
				temp_dict["city"] = str(hoover_data["city"].encode("utf-8"))
			if "country" in hoover_data and hoover_data["country"]:
				temp_dict["country"] = str(hoover_data["country"].encode("utf-8"))
				temp_dict["stripped_country"] = nameChanger(temp_dict["country"])
			temp_dict["company_name"] = str(company_name.encode("utf-8"))
			temp_dict["stripped_name"] = cln_obj.synonymsMatch(str(temp_dict["company_name"]), True)
			temp_dict["site_link"] = str(iv_link.encode("utf-8"))
			companies_list.append(temp_dict)
	return companies_list

def getOverview(req_obj, company_dict):
        try:
            print "1"
            with open('./overview/overview.json', 'r') as fr:
                sample_overview = json.load(fr)
            print "2"
            with open('./overview/location.json', 'r') as fr:
                temp_location = json.load(fr)
            print "3"
            try:
                if len(company_dict) >= 0:
                    if company_dict[0]['site_link']['iv']:
                        company_id = re.findall(r'\&id\=(\d+)\&', company_dict[0]['site_link']['iv'])
                    if company_dict[0]['address']:
                        sample_overview['overview']['address'] = company_dict[0]['address']
            except Exception as a:
                print "aa", a
            print "len(company_id)", len(company_id)
            if len(company_id) > 0: 
                company_id = company_id[0]
                try:
                        hoover_response = req_obj.get( 'https://my.insideview.com/iv/getCompanyHoverInfo.iv?id=' + company_id )
                        print "14"
                except Exception as b:
                        print "Error: b, ", b
                        
                temp_data = json.loads(hoover_response.content)
                hoover_data = temp_data['data']
                print json.dumps(hoover_data, indent =4)
                try:
                        if hoover_data['companyUrl']:
                            sample_overview['overview']['website'] = hoover_data['companyUrl']
                            temp_location['Url'] = hoover_data['companyUrl']
                        print "4"    
                        if hoover_data['companyType']:
                            sample_overview['overview']['class'] = hoover_data['companyType']
                        print "5"
                        if hoover_data['address'] and not sample_overview['overview']['address']:
                            sample_overview['overview']['address'] = hoover_data['address']
                        print "6"
                        if hoover_data['primaryIndustry']:
                            sample_overview['overview']['industry_type'] = hoover_data['primaryIndustry']
                        print "7"
                        if hoover_data['noOfEmployees']:
                            sample_overview['overview']['employees'] = hoover_data['noOfEmployees']
                        print "8"
                        if hoover_data['revenue']:
                            sample_overview['key_financials']['revenue'] = hoover_data['revenue']
                        print "9"
                        if hoover_data['city']:
                            temp_location['City'] = hoover_data['city']
                        print "10"
                        if hoover_data['country']:
                            temp_location['Country'] = hoover_data['country']
                        print "11"
                        if hoover_data['companyName']:
                            temp_location['CompanyName'] = hoover_data['companyName']
                        print "12"
                        if hoover_data['state']:
                            temp_location["State"] = hoover_data['state']
                        print "13"
                        if hoover_data['companyId']:	
                            temp_location["Id"] = hoover_data['companyId']
                        print "14"
                except Exception as c:
                        print "C, ", c
                try:
                        iv_response = req_obj.get(company_dict[0]['site_link']['iv'])
                        print "15"
                except Exception as w:
                        print "W", w
                try:
                        soup = bs(iv_response.content, 'lxml')
                        print "16"
                        add = soup.find("div",{"class" :"column2"})
                        print "17"
                        to_search = soup.find("div",{"id" : "showless", "class" :"dataContent"})
                        print "18"
                        if to_search:
                            sample_overview['overview']['description'] = to_search.text.strip().replace('|less', '')
                        fiscl_search = soup.find("div",{"class" : "revenue-content"})
                        print "19"
                        if fiscl_search:
                            temp_data = fiscl_search.text
                            temp_data = fiscl_search.text.split(":")
                            if len(temp_data) > 1:
                                temp_data = re.sub(r'\\n|\\t|\\r|\s+', '', temp_data[-1])
                                print "20"
                                sample_overview['key_financials']['fiscal_year_end'] = temp_data
                except Exception as w1:
                        print "W1", w1
                try:
                        phone_search = soup.find("div",{"class" :"dataLabel dataLabelRight"})
                        print "21"
                        if phone_search and phone_search.text == 'Phone':
                            phone_no = soup.find("div",{"class" :"dataLabel dataLabelRight"}).next_sibling.text
                            temp_location["TelephoneNumber"] = phone_no
                        print "22"
                        sample_overview['overview']['geographic_presence'].append(temp_location)
                        sample_overview['sources'].extend('https://my.insideview.com')
                        print "23"
                except Exception as w1:
                        print "W2", w1
            # addData( , sample_overview)
            # print json.dumps(sample_overview, indent = 4)
        except Exception as e:
                print "Error caused"
                e.message
        return sample_overview
def addData(kable_json, iv_json):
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

def getFinancialData(req_obj, company_dict):
	iv_response = req_obj.get()
	
def transformURL(url):
	corrected_url = url
	try:
		if url:
			regexp = re.compile(r'(?:https?:\/\/)?(?:www\.)?(.+)')
			corrected_url = re.search(regexp,url).group(1).rstrip('/')
	except:
		print "exception occurred in url ", url
	return corrected_url
