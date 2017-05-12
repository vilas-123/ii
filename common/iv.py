import requests
from bs4 import BeautifulSoup as bs
import json
import re
from helper.cleaner import Cleaner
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
			temp_dict["company_name"] = str(company_name.encode("utf-8"))
			temp_dict["stripped_name"] = cln_obj.synonymsMatch(str(temp_dict["company_name"]), True)
			temp_dict["site_link"] = str(iv_link.encode("utf-8"))
			companies_list.append(temp_dict)
	return companies_list

def getOverview(req_obj, company_dict):
	hoover_response = req_obj.get('https://my.insideview.com/iv/getCompanyHoverInfo.iv?id=' + company_dict['company_id'])
	temp_data = json.loads(hoover_response.content)
	hoover_data = temp_data['data']
	iv_response = req_obj.get(company_dict['site_link'])
	pass

def getFinancialData(req_obj, company_dict):
	iv_response = req_obj.get()
	
def transformURL(url):
    corrected_url = url
    if url:
        regexp = re.compile(r'(?:https?://)?(?:www.)?(\w+\.[\w\./?=&#]+)')
        corrected_url = re.search(regexp,url).group(1).rstrip('/')
    return corrected_url

