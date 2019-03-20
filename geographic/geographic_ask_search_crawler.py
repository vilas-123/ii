# -*- coding: utf-8 -*-
from common.get_proxy import GetProxyClass
# from difflib import SequenceMatcher
from bs4 import BeautifulSoup
from fuzzywuzzy import fuzz
from geotext import GeoText
from copy import deepcopy
from incf.countryutils.datatypes import Country
import traceback
import requests
import gearman
import time
import json
import regex as re
import os
from urlparse import urlparse
from common.shortform_url import ShortFormChecker
from geographic.common import getCountryDetails,pycountry,unidecode

class AskReport(object):
	def __init__(self):
		self.short_form_obj = ShortFormChecker()
		self.proxy_dict = GetProxyClass().getProxy()
		with open('./extract_company_name/abbrev.json', 'r') as fr: self.abbrev_data = json.load(fr)
		with open("./web/config.json") as filename: self.config = json.load(filename)
		self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
		self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
		self.gm_worker.register_task("tata_geographic_ask", self.main)
		self.country_syn = self.getCountrySyn()
		self.location_synm = ["locations worldwide","contact us" , "locations", "location" ,"global offices", "contactus","contact","about","corporate offices", "about offices" ,"offices", "offices around world","global", "office locations", "work locations", "locations", "offices around the world", "global presence", "worldwide", "regions", "field locations", "career locations", "sitemap", "location careers", "careers locations","cities", "about overview", "network","field-offices"]
		self.exclude = ['play.google.com','itunes.apple.com','www.prnewswire.com']
	
	def getCountrySyn(self,):
		country_syn={}
		try:
			mongo_status = json.loads(self.gm_client.submit_job('mongo_reader', json.dumps({
				"operation":"getCountryCityRegion",
				"search_key":"country_code_name_mapped",
				"country_code":""}),background = False).result)
			if mongo_status:
				country_syn = mongo_status.get('country_code_name_mapped',{})
				country_syn = {str(name):code for code,name in country_syn.iteritems()}
		except Exception as e:
			print "Error: country_syn",traceback.format_exc()
		return country_syn
	
	def countryRegionCityMapping(self,code):
		try:
			mongo_status = json.loads(self.gm_client.submit_job('mongo_reader', json.dumps({
				"operation":"getCountryCityRegion",
				"search_key":"country_city_mapped",
				"country_code":code}),background = False).result)
			if mongo_status:
				country_city_mapped = mongo_status.get('country_city_mapped',{}).get(code,{})
		except Exception as e:
			print "Error: country_syn"
			country_city_mapped = {'cities':{},'all_cities':[]}
		return country_city_mapped	

	def getData(self, company, url):
		try:
			temp_data = {}
			priority_link = {}
			response_from_ask = requests.get(url, proxies = self.proxy_dict, timeout = 15)
			# print "link crawling------------>  ", response_from_ask.status_code
			soup = BeautifulSoup(response_from_ask.content, 'lxml')
			main_div = soup.find('div', {'class' : 'PartialSearchResults-body'})
			req_div = main_div.find_all('div', {'class' : 'PartialSearchResults-item'}) if main_div else []
			
			for each in req_div:
				other = each.find('div', { 'class' : 'PartialSearchResults-item-title'})
				key =  each.find('p', {'class' : 'PartialSearchResults-item-url'})
				val = each.find('p', {'class' : 'PartialSearchResults-item-abstract'})
				# if key.text not in temp_data : temp_data.update({key.text:{}})			
				if key and val and key.text not in temp_data:
					key = str(key.text)
					if [each for each in self.exclude if key.startswith(each)]:continue
					val = val.text.strip().lower()
					other = other.text.strip().lower()
					temp_data[key] = {"summary":val }
					if other: temp_data[key]["snip"] = other
					if re.search(r'\b('+company+r')\b', key) or re.search(r'\b('+company+r')\b', val) or re.search(r'\b('+company+r')\b', other) : priority_link[key] = temp_data[key]
			
			# print json.dumps(temp_data, indent = 4)
			# print "\n\n"
		except Exception as e:
			print "Error: ", e
			print traceback.format_exc()
		# print json.dumps(temp_data,indent=4)
		return temp_data,priority_link
	
	def countryVerifier(self, company_name, country_link_dict, data_dic, company_url):
		try:
			new_dict = {}
			to_remove_words = [ 'faq', 'wikipedia', 'linkedin', 'overview', 'profileinside', 'profile', 'services', 'help business', 'business help', 'company info', 'newsroom', 'reviews', 'review']
			country_link_dict['locations worldwide'].update(country_link_dict['global locations'])
			merged_dict = country_link_dict['locations worldwide']
			
			final_dict = {}
			if not company_url:
				abbr_name = [each_key for each_key in self.abbrev_data if self.abbrev_data[each_key] == company_name]
				if not abbr_name:
					ratios = { each : fuzz.partial_ratio(" " + self.abbrev_data[each] + " "," " + company_name + " ") for each in self.abbrev_data.keys() }
					if max(ratios.values()) >= 90: abbr_name = [max(ratios, key = ratios.get)]
				if abbr_name:
					for each , val in merged_dict.items():
						to_check = re.findall(r'(?:https?:\/\/|www.|\.|worldwide.|)(.*?)(?:.com|)\/.*', each)
						if to_check : to_check = to_check[0].split('.')[0:1]
						if to_check :
							for abbr in abbr_name :
								if re.search(r'\b' + str(abbr) + r'\b', to_check[0]): new_dict[each] = val
				if new_dict : final_dict = new_dict
			
			if not final_dict and company_url:
				temp_key = company_url.split('.')[0]
				stripped_name = re.sub(r'\s', '', company_name)
				search_term = [temp_key]
				if stripped_name.lower()!= temp_key.lower(): search_term.append(stripped_name)
				for each , val in merged_dict.items():
					if self.checkLink(each, to_remove_words) and company_url in each:
						to_check = re.findall(r'(?:https?:\/\/|www.|\.|worldwide.|)(.*?)(?:.com|)\/.*', each)
						if to_check :
							to_check = to_check[0].split('.')[0:1]
							for search in search_term:
								if to_check[0] == search: new_dict[each] = val
				if new_dict: final_dict = new_dict
			
			if not final_dict and not company_url:				
				for each , val in merged_dict.items():
					new_key = each.split("/")[0]
					if new_key and new_key not in self.exclude:
						new_key = " " + new_key + " "
						new_company_name = " " + self.cleaner(company_name) + " "
						short_name_flag = self.short_form_obj.shortFormChecker(new_company_name, each, val)
						if short_name_flag or (len(company_name.split()) == 1 and company_name in new_key) or (re.search(r''+'|'.join(new_company_name.split()), new_key) and len(company_name.split()) > 1) and each not in new_dict and not each.endswith('.pdf') : new_dict[each] = val
				
				if new_dict : final_dict = new_dict
			# print json.dumps(final_dict, indent =4), "\n\n\n"			
		except Exception as e:
			print traceback.format_exc()
		
		return final_dict
	
	def getAddressListFromJson(self,cityWithCountry):
		result = []
		for each_country, value in cityWithCountry.items():
			country_info = value.get('country_info',{})
			state_list = value.get('state_list',{})
			for state, cities  in state_list.items():
				for city in cities:
					result.append([city,state,each_country])
					result.append([city,state,country_info.get('country','')])
					result.append([city,state,country_info.get('country_official_name','')])
			
			for city in value.get('cities',[]) :					
				result.append([city,each_country])
				result.append([city,country_info.get('country','')])
				result.append([city,country_info.get('country_official_name','')])
			
		return result
	
	def getPossibleAddressList(self,value):
		result = []
		matched_in_response = value.get('matched_in_response',[])
		if matched_in_response:
			for city in value.get('cities',[]) :
				result.extend([[city,x] for x in matched_in_response])		
		return result
	
	def getRuleTwoResult(self,response,cityWithCountry):
		response_dict = {}
		for each_country, value in cityWithCountry.items():
			address_list = self.getPossibleAddressList(value)
			for address in address_list:
				for element in response:
					element = element.replace(', ,',',').replace(',,',',')
					try:
						if all([re.search(r'\b('+each+r')\b', element , re.IGNORECASE) for each in address]):
							country_info = value.get('country_info',{})							
							city,state,country = address[0], '' ,address[1]
							country = each_country
							if country not in response_dict:
								response_dict[country] = {'response_list':[],'state':{},'cities':[],'country_info':country_info,'matched_in_response' : value.get('matched_in_response',[])}
							if element not in response_dict[country]['response_list'] : response_dict[country]['response_list'].append(element)
							if city not in response_dict[country]['cities'] : response_dict[country]['cities'].append(city)
							if state :
								if state not in response_dict[country]['state'] : response_dict[country]['state'][state]=[]
								if city not in response_dict[country]['state'][state] : response_dict[country]['state'][state].append(city)
					except Exception:
						# print address,element
						# import pdb;pdb.set_trace()
						print traceback.format_exc()
						continue						
		return response_dict	
	
	def getRuleOneResult(self,response,cities):
		response_list =[]
		response_dict ={}
		resp_length = len(response)
		group_size = 5
		if resp_length > group_size:
			for index in range(0,resp_length):
				end_index = index+group_size
				if end_index > resp_length - 1: end_index = resp_length - 1
				tmp_element = (', ').join(response[index : end_index])
				tmp_element = (' ').join(tmp_element.split())
				if any([re.search(r'\b('+each+r')\b', tmp_element , re.IGNORECASE) for each in cities]):
					response_list.append(tmp_element)
		else :
			if any([re.search(r'\b('+each+r')\b', (' ').join(response) , re.IGNORECASE) for each in cities]):
					response_list.append(tmp_element)

		return response_list
	
	def verifyCityCountryResponse(self,cityWithCountry,response,CountryWiseCount,cities):
		country_list = []
		cities_list = []
		response = re.sub(r'\n+', '\n', response.get_text(separator="\n"))
		response = filter(lambda x: len(x.split(" ")) <= 10 and len(x.split(" ")) != 0, [each for each in response.splitlines() if each.strip()])
		response_list  = self.getRuleOneResult(response,cities)		
		response_dict  = self.getRuleTwoResult(response_list,cityWithCountry)
		# import pdb;pdb.set_trace()
		for country,dictionary in response_dict.items():			
			if country in CountryWiseCount : CountryWiseCount[country].extend(dictionary.get('cities',[]))
			else : CountryWiseCount[country] = dictionary.get('cities',[])
			CountryWiseCount[country] = list(set(CountryWiseCount[country]))
			
			country_list.append(country)			
			cities_list.extend([x for x in dictionary.get('cities',[])])
		
		return country_list,cities_list,CountryWiseCount

	def getCityCountriesFromResponse(self,key,response,CountryWiseCount,country_list,city_list,sources,index):
		temp_country_list,temp_cities_list=[],[]
		response = self.removeSelect(response)
		
		cityWithCountry = {}
		cities_id = []
		country_codes = {}
		for country in list(set(re.findall(r'\b('+'|'.join(self.country_syn.keys())+r')\b', response.text, re.IGNORECASE))):
			if isinstance(country, list) or isinstance(country, tuple) :
				country = [x for x in country if x]
				if country:country = country[0].lower()
			if isinstance(country, str): country = country.lower()
			country_key  = self.country_syn.get(country.lower()).split('|')[0]
			if country_key and country is not None: country_codes[country_key] = [country]
		
		for country in list(set(re.findall(r'\b('+'|'.join(self.country_syn.values())+r')\b', response.text))):
			if country is not None:
				if country in country_codes and country not in country_codes[country]:
					country_codes[country].append(country)
				if country not in country_codes:country_codes[country] = [country]
		
		for country in country_codes:
			country_info = getCountryDetails(country)
			c_code = country_info.get('country_code')
			country_data = self.countryRegionCityMapping(country)
			if not country_data and country_info:
				country_data = self.countryRegionCityMapping(country_info.get('country_code'))
			cities = country_data.get('all_cities',[])
			tmp_vb = re.findall(r'\b('+'|'.join(cities)+r')\b', response.text, re.IGNORECASE)
			tmp = []
			for each in tmp_vb:
				if isinstance(each, list) or isinstance(each, tuple) : tmp.extend([x for x in each if x])
				if isinstance(each, str):tmp.append(each)
			
			if tmp and country_info:
				cityWithCountry[c_code]= {'cities': list(set(tmp)),'country_info': country_info ,'matched_in_response':country_codes.get(country)}
				cities_id.extend(cityWithCountry[c_code]['cities'])
		
		temp_country_list,temp_cities_list,CountryWiseCount = self.verifyCityCountryResponse(cityWithCountry,response,CountryWiseCount,cities_id)
		# if not re.search(r'\b('+'|'.join(self.location_synm)+r')\b', key.lower()) :import pdb;pdb.set_trace()
		if re.search(r'\b('+'|'.join(self.location_synm)+r')\b', key.lower()):
			for each_code,value in country_codes.items():
				if [x for x in value if len(x)>3] :
					if each_code not in CountryWiseCount : CountryWiseCount[each_code] = []
					if each_code not in temp_country_list : temp_country_list.append(each_code)
				
		if temp_cities_list :
			city_list.extend(temp_cities_list)
		if temp_country_list:
			country_list.extend(temp_country_list)
			sources.append(self.source_formatter(key))											
		return response,CountryWiseCount,country_list,city_list,sources
	
	def getResponse(self,key,api_time,start_api_time,index,company_name):
		new_key, response = '',''
		try:
			flag = False
			if index == 1 and re.search(r'\b('+'|'.join(self.location_synm)+r')\b', key.lower()): flag = True
			if index == 0 : flag = True
			
			if flag :
				if key.startswith("https://") or key.startswith("http://") : new_key = key
				else: new_key =   "http://" + key
				regex = re.compile(
					r'^(?:http|ftp)s?://' # http:// or https://
					r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+(?:[A-Z]{2,6}\.?|[A-Z0-9-]{2,}\.?)|' #domain...
					r'localhost|' #localhost...
					r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})' # ...or ip
					r'(?::\d+)?' # optional port
					r'(?:/?|[/?]\S+)$', re.IGNORECASE)
				
				if re.match(regex, new_key) is not None:
					response = requests.get(new_key, proxies = self.proxy_dict, timeout = 15)
					if not response and new_key.startswith("http://"):
						new_key = "https://" + key
						response = requests.get(new_key, proxies = self.proxy_dict, timeout = 5)
					
				api_time = api_time + (time.time() - start_api_time)
		except Exception:
			print "getResponse failed for:   ", key
			print traceback.format_exc()
		
		company_domain_flag = False		
		if index == 1 : company_domain_flag = True
		if response and index == 0 :
			site_details = []
			tmp_response = BeautifulSoup(response.text, 'html.parser')
			site_details = [meta_content.attrs['content'] for meta_content in tmp_response.find_all('meta') if re.search(r'\b('+ company_name.lower() +r')\b', meta_content.attrs.get('content','').lower())]
			title = tmp_response.find('title')			
			if site_details or (title and re.search(r'\b('+ company_name.lower() +r')\b', title.text.lower())): company_domain_flag = True
			
		return new_key,response,start_api_time,api_time,company_domain_flag
					
	def main(self, gjob, gdata):
		print ":::-----------CALL RECIVED------------::::"
		data_dic = json.loads(gdata.data)
		data_dic.update({"module_data": { "source_link" : [], "country_list": []},"crawler_type":"geographic","crawler_name":"ask","fresh_data":False,"source_link": []})
		temp_data, priority_link= {},{}
		to_check, output = [],[]
		check_url, stripped_check_url = "",""
		company_dict = data_dic["company_data"]
		if company_dict:
			city = company_dict[0].get('city','')
			country = company_dict[0].get('country','').encode('utf-8')
			company_name = company_dict[0]["stripped_name"]
			company_id = company_dict[0]["id"]
			
			if "company_url" in company_dict[0]:
				if company_dict[0]["company_url"].startswith("http://") or company_dict[0]["company_url"].startswith("https://"):
					check_url = '{uri.scheme}://{uri.netloc}'.format(uri=urlparse(company_dict[0]["company_url"]))
				elif company_dict[0]["company_url"].startswith("www.") :
					check_url = '{uri.scheme}://{uri.netloc}'.format(uri=urlparse('https://' + company_dict[0]["company_url"]))
			if "stripped_url" in company_dict[0]: stripped_check_url = company_dict[0]["stripped_url"].split("/")[0]
			else: stripped_check_url = check_url
		else : company_name,company_id,country,city = '','','',''
		

		try:
			st = time.time()
			country_keywords = [ "global locations", "locations worldwide"] #all office locations,  "contact us"
			# if check_url : print "Domain Found ::::",check_url
			for each in country_keywords:					
				if check_url : url = "http://www.ask.com/web?q=" + check_url + " " + each
				else : url = "http://www.ask.com/web?q=" + company_name  + " " + each
				temp_data[each], priority_link[each] = self.getData(company_name, url)					
			company_dict = self.countryVerifier(company_name, temp_data, data_dic, stripped_check_url)
			# print "getting URL :: ",time.time() - st
			final_priority_dict={}
			
			if not check_url :
				company_dict = {}
				st = time.time()
				priority_company_dict= {}
				all_priority_links = {}				
				priority_dict = priority_link.get('global locations',{})
				priority_dict.update(priority_link.get('locations worldwide',{}))
				if priority_dict:
					for each_link in priority_dict:
						priority_company_dict[each_link]={}
						all_priority_links[each_link]={}
						priority_temp_data = {}
						for each in country_keywords:
							priority_tmp_link={}
							url = "http://www.ask.com/web?q=" + each_link + " " + each
							priority_temp_data[each], priority_tmp_link = self.getData(company_name, url)
							if priority_tmp_link : all_priority_links[each_link].update(priority_tmp_link)
						
						priority_company_dict[each_link] = self.countryVerifier(company_name, priority_temp_data, data_dic, url)
						if not priority_company_dict[each_link]: del priority_company_dict[each_link]
						if not all_priority_links[each_link]: del all_priority_links[each_link]
				
				if not priority_company_dict: priority_company_dict = all_priority_links
				for priority_links in priority_company_dict:
					for key, value in priority_company_dict[priority_links].items():
						if key not in final_priority_dict : final_priority_dict[key]= value
				print "getting URL if no company_domin and company_name found in summary,snip :: ",time.time() - st
						
			st = time.time()
			country_list, city_list, second_rule_output, a_tag_output, state_city_output, sources, hitted_keys = [],[],[],[],[],[],[]
			CountryWiseCount = {}
			api_time = 0.0
			# 
			# final_priority_dict["https://www.lightinfosys.com/"]= {"snip": "Light Information Systems...","summary": "Light Information Systems."}
			# if final_priority_dict : company_dict = {}
			
			for index, company_links in enumerate([final_priority_dict,company_dict]) :
				if company_links:
					loop_st = time.time()
					for key in company_links:
						if key not in hitted_keys:	
							temp_output, temp_aa_tag_output, temp_second_rule_output,temp_state_city_output = [],[],[],[]
							try:
								response = ""
								start_api_time = time.time()
								new_key,response,start_api_time,api_time,company_domain_flag = self.getResponse(key,api_time,start_api_time,index,company_name)
								
								if company_domain_flag:
									# if new_key :print 'KEY ::::',new_key
									api_time = api_time + (time.time() - start_api_time)
									if response and new_key and new_key not in hitted_keys:
										if response.content:
											# if new_key =='http://www.lightinfosys.com': import pdb;pdb.set_trace() 
											response,CountryWiseCount,country_list,city_list,sources = self.getCityCountriesFromResponse(new_key,response,CountryWiseCount,country_list,city_list,sources,index)
										
										hitted_keys.append(new_key)
										temp_aa_tag_output,temp_aa_tag_urls = self.getFromATag(response, new_key)
										for sub_key in temp_aa_tag_urls:
											if sub_key and sub_key not in hitted_keys:
												sub_response = " "
												sub_new_key,sub_response,start_api_time,api_time,company_domain_flag = self.getResponse(sub_key,api_time,time.time(),index,company_name)
												if sub_response and sub_new_key and sub_new_key not in hitted_keys:
													# print ':::: SUBKEY :::: ',sub_new_key	
													if sub_response.content:
														sub_response,CountryWiseCount,country_list,city_list,sources = self.getCityCountriesFromResponse(sub_new_key,sub_response,CountryWiseCount,country_list,city_list,sources,index)
													hitted_keys.append(sub_key)
												
											if temp_aa_tag_output:
												sources.append(self.source_formatter(key))
												a_tag_output.extend(temp_aa_tag_output)					
							except Exception:
								print "failed for:   ", key
								print traceback.format_exc()
								continue
					# print "getting address for :: ",'company_name ' if index==0 else 'domain ',time.time() - loop_st
			
			if country :
				country_code = self.country_syn.get(country)
				if country_code: country_code = country_code.split('|')[0]
				if country_code :
					if country_code not in CountryWiseCount :
						CountryWiseCount[country_code] = []
						country_list.append(country_code)
					if city and city not in CountryWiseCount[country_code] : CountryWiseCount[country_code].append(city)
				
			result = self.dataMerger(country_list, a_tag_output, second_rule_output, state_city_output)			
			CountryCodeWiseCount, countryWiseCityCount = self.get_country_wise_count(CountryWiseCount)
			# print ":::::::::: RESULT countryWiseCityCount"
			# print json.dumps(countryWiseCityCount,indent=4)
			# print ":::::::::: CountryCodeWiseCount"
			# print json.dumps(CountryCodeWiseCount,indent=4)
			# print "::::::::::"
			# import pdb;pdb.set_trace()
			data_dic["module_data"]["source_link"] = list(set(sources))
			data_dic["module_data"]["country_list"] = result	
			data_dic["module_data"]["location_info"] = {"CountryCodeWiseCount": CountryCodeWiseCount,"countryWiseCityCount" : countryWiseCityCount}

		except Exception as e:
			print traceback.format_exc()

		# print json.dumps(data_dic["module_data"]['country_list'],indent=4)
		self.gm_client.submit_job("tata_geographic_accumulator", json.dumps(data_dic), background= True)

		print ":::-----DATA SENT TO ACCUMULATOR------::::"
		return json.dumps({})

	def source_formatter(self,source):
		if source.startswith('https') : source = source.replace('https','http')
		elif not source.startswith('http'): source = 'http://'+source
		return source
			
	def checkCountryName(self, phrase):
		phrase = " " + phrase + " "
		country_matched = []
		name_check = self.country_syn.get(phrase.lower(),'')
		if name_check : country_matched.append(name_check)
		if not country_matched:
			country_matched = [each for each in self.country_syn.values() if phrase in each.split('|')]
		return country_matched

	def dataMerger(self, general_list, a_tag_output, second_rule_output, state_city_output):
		result = []
		to_send = []
		general_list = list(set(general_list))
		a_tag_output = list(set(a_tag_output))
		second_rule_output = list(set(second_rule_output))
		state_city_output = list(set(state_city_output))
		if general_list:
			result.extend(general_list)
		if a_tag_output:
			result.extend(a_tag_output)
		if second_rule_output:
			result.extend(second_rule_output)
		to_send = list(set(result))
		return to_send

	def removeSelect(self, response):
		try:
			response = BeautifulSoup(response.text, 'html.parser')
			for i in response.find_all("option"): i.replace_with("")		
			for i in response.find_all("select"):i.replace_with("")
		except Exception as e:
			print e, traceback.format_exc()
		return response

	def getFromATag(self, response, key):
		output = []
		url_output = []
		try:
			check_keywords = ["locations","contacts","contact", "location"]
			cont_output = []
			soup = response
			a_tags = soup.find_all('a')
			match = re.findall("(?:https?:\/\/)(.*?)(?:.com|)\/.*", key)
			output = []
			if match:
				for each in a_tags:
					if each.get('href'):
						mentioned_country = GeoText(each['href']).country_mentions
						if len(list(set(mentioned_country))) == 1:
							if match[0] in each['href'] or 'locations' in each['href']:
								if list(set(mentioned_country))[0] not in output:
									output.append(list(set(mentioned_country))[0])
									url_output.append(each['href'])
						elif not mentioned_country:
							if 'href' in dir(each) and "text" in dir(each[href]):
								a_mentioned_country = GeoText(each['href'].text).country_mentions
								if not a_mentioned_country:
									a_mentioned_country = self.checkCountryName(each['href'].text)
									if a_mentioned_country: a_mentioned_country = GeoText(a_mentioned_country[0]).country_mentions
								if match[0] in str(each['href']) or re.search(r'\b'+ '|'.join(check_keywords) + r'\b', each['href']):
									if list(set(a_mentioned_country))[0] and list(set(a_mentioned_country))[0] not in output and filter(lambda x: " " + x.lower() + " " in " " + each['href'].text.strip().lower() + " ", self.getCountryNames(list(set(a_mentioned_country))[0])):
										output.append(list(set(a_mentioned_country))[0])
										url_output.append(each['href'])
		
							elif "text" in dir(each):
								a_mentioned_country = GeoText(each.text).country_mentions
								if not a_mentioned_country:
									a_mentioned_country = self.checkCountryName(each.text)
									if a_mentioned_country: a_mentioned_country = GeoText(a_mentioned_country[0]).country_mentions
								if match[0] in each['href'] or re.search(r'\b'+ '|'.join(check_keywords) + r'\b', each['href']):
									if list(set(a_mentioned_country)) and list(set(a_mentioned_country))[0] not in output and filter(lambda x: " " + x.lower() + " " in " " + each.text.strip().lower() + " ", self.getCountryNames(list(set(a_mentioned_country))[0])):
										output.append(list(set(a_mentioned_country))[0])
										url_output.append(each['href'])
		except Exception as e:
			print traceback.format_exc()
		# print json.dumps(output, indent = 4)
		# print "exiting -getFromATag---"
		return output, url_output

	def checkLink(self, link, to_remove_words):
		return_flag = True
		# to_check = re.findall(r'\/(.*)', link)
		if link:
			# to_check = [each for each in to_check if each][0]
			to_check = re.sub(r'[^A-Za-z0-9 ]', ' ', link.lower())
			to_check = re.sub(r'\s+', ' ', to_check)
			to_check = to_check.strip()
			if re.search(r''+'|'.join(to_remove_words), to_check):
				return_flag = False
		return return_flag

	def cleaner(self, line):
		line = re.sub(r'[^a-zA-Z0-9 ]', ' ', line.lower())
		line = re.sub(r'\s+', ' ', line)
		line = line.strip()
		return line

	def getCountryNames(self, c_id):
		returnvalue = ""
		for country in pycountry.countries:
			country_match = re.findall(r'\'([a-zA-Z. ]+?)\'', str(country))
			if country_match and c_id in country_match:
				returnvalue =  country_match
				break
		return returnvalue

	def get_country_wise_count(self, CountryWiseCount):
		return_dict = {}
		countryWiseCityCount = {}
		for each_country, city_list in CountryWiseCount.iteritems():
			cities = set([x.lower() for x in city_list])
			if cities : return_dict[each_country] = len(cities)
			countryWiseCityCount[each_country] = list(cities)
		return return_dict,countryWiseCityCount
	
if __name__ == '__main__':
	ask_obj = AskReport()
	print "listening..."
	ask_obj.gm_worker.work()