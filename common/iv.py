import requests
from bs4 import BeautifulSoup as bs
import json
import re
from helper.cleaner import Cleaner
from helper.country_abbr import nameChanger

class IV():
	def __init__():
		with open("../web/config.json") as filename:
			self.config = json.load(filename)
		self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
		self.gm_worker.register_task(str(self.config["iv_login"]),self.run)

	def run(self, gearman_job, job):
		"Inside IinsideviewLogin"
		output = []
		try:
			data = json.loads(job.data)
			print data + " :: Data from worker to Iinsideview Login"
			request_obj = pickle.loads(data["req_obj_iv"])
			company_name = data["company_name"]
			output = self.ivCall(request_obj,company_name)
		except Exception,e:
			print "Error in discover :: ", traceback.format_exc()
		return json.dumps(output)	

	def ivCall(self, req_obj, query):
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
					temp_dict["stripped_url"] = self.transformURL(str(hoover_data["companyUrl"].encode("utf-8")))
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
	
	def getOverview(self, req_obj, company_dict):
		with open('./overview/overview.json', 'r') as fr:
			sample_overview = json.load(fr)
		with open('./overview/location.json', 'r') as fr:
			temp_location = json.load(fr)
		if len(company_dict) >= 0:
			if company_dict[0]['site_link']['iv']:
				company_id = re.findall(r'\&id\=(\d+)\&',company_dict['site_link'])
			if company_dict[0]['address']:
				sample_overview['overview']['address'] = hoover_data['address']
		if len(company_id) > 0: 
			company_id = company_id[0]
			hoover_response = req_obj.get( 'https://my.insideview.com/iv/getCompanyHoverInfo.iv?id=' + company_id )
			temp_data = json.loads(hoover_response.content)
			hoover_data = temp_data['data']
			print hoover_data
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
			iv_response = req_obj.get(company_dict['site_link'])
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
		# addData( , sample_overview)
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
	
	def getFinancialData(self, req_obj, company_dict):
		iv_response = req_obj.get()
		
	def transformURL(self, url):
		corrected_url = url
		try:
			if url:
				regexp = re.compile(r'(?:https?:\/\/)?(?:www\.)(.+)')
				corrected_url = re.search(regexp,url).group(1).rstrip('/')
		except:
			print "exception occurred in url ", url
		return corrected_url