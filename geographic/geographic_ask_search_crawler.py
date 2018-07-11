# -*- coding: utf-8 -*-
from common.mongo_get_store import MongoGetStore
from incf.countryutils import transformations
from common.get_proxy import GetProxyClass
# from difflib import SequenceMatcher
from unidecode import unidecode
from bs4 import BeautifulSoup
from fuzzywuzzy import fuzz
from geotext import GeoText
from copy import deepcopy
from incf.countryutils.datatypes import Country
import pycountry
import traceback
import requests
import gearman
import codecs
import time
import json
import re
from geopy.geocoders import Nominatim
import os
# from memory_profiler import profile
# from geographic.GEODATASOURCE.corpus_creater import citiesOfCountriesJson
from common.shortform_url import ShortFormChecker

class AskReport(object):
	def __init__(self):
		self.short_form_obj = ShortFormChecker()
		self.proxy_dict = GetProxyClass().getProxy()
		with open('./extract_company_name/abbrev.json', 'r') as fr: self.abbrev_data = json.load(fr)
		with open("./common/worker_name.config") as worker_names: self.worker_names = json.load(worker_names)
		with open("./web/config.json") as filename: self.config = json.load(filename)
		self.mongo_obj = MongoGetStore()
		self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
		self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
		self.gm_worker.register_task(str(self.worker_names["geographic_ask"]), self.main)
		self.geolocator = Nominatim(timeout=3)		
		self.country_syn = []
		self.country_city_mapped = self.countryRegionCityMapping()
		print "listening..."


	def countryRegionCityMapping(self):
		country_city_mapped = {}
		folder_path = './geographic/country_city_data/'
		json_files = [pos_json for pos_json in os.listdir(folder_path) if pos_json.endswith('.json')]
		# print json_files
		# i = 1
		for file_name in json_files:
			# i += 1
			# print i
			# if i == 44:
			# 	import pdb; pdb.set_trace()
				
			try:
				with open(folder_path + file_name ) as outfile:
					data = json.load(outfile)
					country_data = data.get('country_data',{})
					country_code = country_data.get('ISO','')
					country_info = self.getCountryDetails(country_code)
					if country_info:
						self.country_syn.append(country_data.get('country'))
						for each in data.get('cities',[]):
							if country_code not in country_city_mapped:country_city_mapped[country_code] = {'cities':[],'all_cities':[]}
							country_city_mapped[country_code]['cities'].append({'name':each['name'].lower(),'latitude': each['latitude'],'longitude':each['longitude']})
							if each['name'].lower() not in country_city_mapped[country_code]['all_cities'] : country_city_mapped[country_code]['all_cities'].append(each['name'].lower())
						
			except Exception as e:
				print "Error: ", e

		return country_city_mapped

	def getData(self, company, url):
		try:
			temp_data = {}
			response_from_ask = requests.get(url, proxies = self.proxy_dict, timeout = 15)
			# print "link crawling------------>  ", response_from_ask.status_code
			soup = BeautifulSoup(response_from_ask.content, 'lxml')
			main_div = soup.find('div', {'class' : 'PartialSearchResults-body'})
			req_div = main_div.find_all('div', {'class' : 'PartialSearchResults-item'})
			for each in req_div:
				other = each.find('div', { 'class' : 'PartialSearchResults-item-title'})
				key =  each.find('p', {'class' : 'PartialSearchResults-item-url'})
				val = each.find('p', {'class' : 'PartialSearchResults-item-abstract'})
				# if key.text not in temp_data : temp_data.update({key.text:{}})			
				if key and val and key.text not in temp_data:
					temp_data[key.text] = {}
					temp_data[key.text]["summary"] = val.text.strip().lower()
					if other: temp_data[key.text]["snip"] = other.text.strip().lower()

			# print json.dumps(temp_data, indent = 4)
			# print "\n\n"
		except Exception as e:
			print "Error: ", e
			print traceback.format_exc()
		# print json.dumps(temp_data,indent=4)
		return temp_data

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
					if new_key:
						new_key = " " + new_key + " "
						new_company_name = " " + self.cleaner(company_name) + " "
						short_name_flag = self.short_form_obj.shortFormChecker(new_company_name, each, val)
						if short_name_flag or (len(company_name.split()) == 1 and company_name in new_key) or (re.search(r''+'|'.join(new_company_name.split()), new_key) and len(company_name.split()) > 1) and each not in new_dict and not each.endswith('.pdf') : new_dict[each] = val
				if new_dict : final_dict = new_dict
			# print json.dumps(final_dict, indent =4), "\n\n\n"			
		except Exception as e:
			print traceback.format_exc()
		return final_dict
	
	def getGecoderData(self,city,country,country_code):
		try :			
			country_from_json = self.country_city_mapped.get(country_code,{})
			cities = []
			city = city.lower()
			if city in country_from_json.get('all_cities',[]) :
				cities = [each_city['name'] for each_city in country_from_json.get('cities',[]) if each_city['name'] == city]
				cities = list(set(cities))			
			display_name = ''
			if not cities : address = {}
			else : address ={'city':cities[0],'state' : '','country_code': country_code}
		
		except Exception as e:
			print "Error: in getting city from json", e
			data = city + ", " + country
			location = self.geolocator.geocode(data, addressdetails=True)
			if location :
				address = location.raw.get('address',{})
				if 'city' not in address and 'village' in address: address['city'] = address.get('village','')
				display_name = location.raw.get('display_name','')
			else: address, display_name = {},''	
		
		return address, display_name 
	
	def cityCountryMapping(self,cities,country_codes):
		response_dict = {}
		verified_city_list =[]
		exclude_country_list = []
		for each_city in cities:
			for each_country_codes in country_codes:
				try:
					city,state,country ='','',''
					country_info = self.getCountryDetails(each_country_codes)
					address, display_name = self.getGecoderData(each_city,country_info.get('country',''),country_info.get('country_code',''))
					city,state,country = address.get('city',''),str(address.get('state','')),address.get('country_code','')
					# if city == 'vilvoorde' and country_info.get('country','') == 'Belgium': import pdb;pdb.set_trace()
					if not state.isalpha():state = ''
					
					if country_info.get('country_code','') and country and each_country_codes == country_info.get('country_code') and each_country_codes == country.upper() :						
						# country_names = [country_info.get('country_official_name','').lower().strip(),country_info.get('country','').lower().strip()]
						# country_syn_intercection = set(country_names).intersection(set(self.country_syn))
						country_syn_intercection = True
						if country_syn_intercection:												
							if each_country_codes not in response_dict : response_dict[each_country_codes] = {'cities' :[],'country_info':country_info,'state_list':{}}
						
							if each_city not in response_dict[each_country_codes]['cities'] :
								response_dict[each_country_codes]['cities'].append(each_city)
								verified_city_list.append(each_city)
								
							if state:
								if state not in response_dict[each_country_codes]['state_list'] : response_dict[each_country_codes]['state_list'][state] = []
								if each_city not in response_dict[each_country_codes]['state_list'][state] :response_dict[each_country_codes]['state_list'][state].append(each_city)
							
						else :
							exclude_country_list.append(each_country_codes)
				except Exception:
					pass
					# print "failed for: " ,  [each_city,each_country_codes]
					
		unverified_city_list = set(cities) - set(verified_city_list)
		# print 'unverified_city_list After verification with country ::::::::::', list(unverified_city_list)
		
		# for each_city in unverified_city_list:
		# 	address, display_name  = self.getGecoderData(each_city)
		#   city,state,country = address.get('city'),address.get('state'),address.get('country_code')				
		# 	if country and country not in exclude_country_list:
		# 		country_info = self.getCountryDetails(country)
		# 		country = country_info.get('country_code','')
		# 		# country_names = [country_info.get('country_official_name','').lower().strip(),country_info.get('country','').lower().strip()]
		# 		# country_syn_intercection = set(country_names).intersection(set(self.country_syn))
		# 		country_syn_intercection = True
		# 		if country_syn_intercection:											
		# 			if country not in response_dict : response_dict[country] = {'cities' :[],'country_info':country_info,'state_list':{}}
		# 		
		# 			if each_city not in response_dict[country]['cities'] :
		# 				response_dict[country]['cities'].append(each_city)
		# 				if state:
		# 					if state not in response_dict[country]['state_list'] :
		# 						response_dict[country]['state_list'][state] = []
		# 					if state and each_city not in response_dict[country]['state_list'][state] :
		# 						response_dict[country]['state_list'][state].append(each_city)
		# 				verified_city_list.append(each_city)
		# 		
		# unverified_city_list = set(cities) - set(verified_city_list)
		# print 'unverified_city_list FINAL ::::::::::', list(unverified_city_list)
		return response_dict

	def getCountryDetails(self,country_code):
		response = {}
		# if country_code in ['BQ']:
		# 	import pdb; pdb.set_trace()
		try:
			pycountry_country_details = ''
			if len(country_code)== 2 : pycountry_country_details = pycountry.countries.get(alpha_2 = country_code)
			elif len(country_code)== 3 : pycountry_country_details = pycountry.countries.get(alpha_3 = country_code)
			else :
				try:
					pycountry_country_details = pycountry.countries.get(official_name = key)
				except OfficialNameException as one:
					pycountry_country_details = pycountry.countries.get(name = key)
				except NameException as ne:
					print "Error in getting continent name", e                      
			if pycountry_country_details :               
				country_code = pycountry_country_details.alpha_2
				continent_name = Country(pycountry_country_details.alpha_2).continent.name
				country_name = Country(pycountry_country_details.alpha_2).name
				country_official_name =Country(pycountry_country_details.alpha_2).official_name
			else :
				continent_name = country_name = country_official_name = ''
			response = {"continent" : continent_name,'country':country_name,'country_official_name':country_official_name,'country_code' : country_code }
		except Exception as e:
			print "Error : " ,e
		return response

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
	
	def getRuleOneResult(self,response,cities):
		response_list =[]
		resp_length = len(response)
		group_size = 3
		if resp_length > group_size:
			for index in range(0,resp_length-group_size):
				tmp_element = (' | ').join(response[index:index+group_size])
				rule_1_result = set([x.lower() for x in cities]).intersection(set([x.lower() for x in tmp_element.split(' ')]))
				if rule_1_result : response_list.append(tmp_element)
		else :
			tmp_element = (' ').join(response)
			rule_1_result = set([x.lower() for x in cities]).intersection(set([x.lower() for x in tmp_element.split(' ')]))
			if rule_1_result : response_list.append(tmp_element)
		
		return response_list
	
	def getRuleTwoResult(self,response,cityWithCountry):
		address_list =self.getAddressListFromJson(cityWithCountry)		
		response_dict = {}
		response_list = []
		for element in response:
			for address in address_list:
				rule_2_result = set([y.lower() for y in address]).issubset([x.lower() for x in element.split(' ')])
				if rule_2_result and element not in response_list:
					
					if len(address) == 3 : city,state,country = address[0], address[1], address[2]
					else : city,state,country = address[0], '' ,address[1]
					
					if len(country) > 2 :
						tmp_country =''
						for each in cityWithCountry:
							country_info = cityWithCountry.get(each,{}).get('country_info',{})
							if country.lower() in [country_info.get('country','').lower(),country_info.get('country_official_name','').lower()] : tmp_country = country_info.get('country_code')
							else : country_info = {}
							if tmp_country :
								country = tmp_country
								break
					else:
						country_info = cityWithCountry.get(country,{}).get('country_info',{})
					
					if country not in response_dict:
						response_dict[country] = {'response_list':[],'state':{},'cities':[],'country_info':country_info}
					if element not in response_dict[country]['response_list'] : response_dict[country]['response_list'].append(element)
					if city not in response_dict[country]['cities'] : response_dict[country]['cities'].append(city)
	
					if state :
						if state not in response_dict[country]['state'] : response_dict[country]['state'][state]=[]
						if city not in response_dict[country]['state'][state] : response_dict[country]['state'][state].append(city)
					response_list.append(element)
						
		return response_dict
	
	def verifyCityCountryResponse(self,cityWithCountry,response,CountryWiseCount):
		country_list = []
		cities_list = []
		cities = list(set(GeoText(response.get_text()).cities))
		response = re.sub(r'\n+', '\n', response.get_text(separator="\n"))
		response = filter(lambda x: len(x.split(" ")) <= 10 and len(x.split(" ")) != 0, [each for each in response.splitlines() if each.strip()])
		response_list  = self.getRuleOneResult(response,cities)		
		response_dict  = self.getRuleTwoResult(response_list,cityWithCountry)
		
		for country,dictionary in response_dict.items():
			
			if country in CountryWiseCount : CountryWiseCount[country].extend(dictionary.get('cities',[]))
			else : CountryWiseCount[country] = dictionary.get('cities',[])
			CountryWiseCount[country] = list(set(CountryWiseCount[country]))
			
			country_list.append(country)			
			cities_list.extend([x for x in dictionary.get('cities',[])])
		
		return country_list,cities_list,CountryWiseCount

	def getResponse(self,key,api_time,start_api_time):
		new_key, response = '',''
		location_synm = ["locations worldwide","contact us" , "locations", "location" ,"global offices", "contactus","contact","about","corporate offices", "about offices" ,"offices", "offices around world","global", "office locations", "work locations", "locations", "offices around the world", "global presence", "worldwide", "regions", "field locations", "career locations", "sitemap", "location careers", "careers locations","cities", "about overview", "network"]
		try:

			to_check = re.findall(r'\/(.*)', key)
			if to_check:
				to_check = re.sub(r'\s+',' ', re.sub(r'[^A-Za-z0-9 ]',' ',[each for each in to_check if each][0])).strip()	
				if re.search(r'\b('+'|'.join(location_synm)+r')\b', to_check.lower()):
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
							response = requests.get("https://" + key, proxies = self.proxy_dict, timeout = 5)
						
					api_time = api_time + (time.time() - start_api_time)
		except Exception:
			print "getResponse failed for:   ", key
			# print traceback.format_exc()
		
		return new_key,response,start_api_time,api_time
			
	def getCityCountriesFromResponse(self,key,response,CountryWiseCount,country_list,city_list,sources):
		temp_country_list,temp_cities_list=[],[]
		response = self.removeSelect(response)
		c_id = GeoText(response.get_text()).country_mentions
		country_codes = c_id.keys()
		cities_id = list(set(GeoText(response.get_text()).cities))
		cityWithCountry = self.cityCountryMapping(cities_id,country_codes)
		# print cityWithCountry
		temp_country_list,temp_cities_list,CountryWiseCount = self.verifyCityCountryResponse(cityWithCountry,response,CountryWiseCount)
		if temp_cities_list :
			city_list.extend(temp_cities_list)
			country_list.extend(temp_country_list)
			sources.append(self.source_formatter(key))											
		return response,CountryWiseCount,country_list,city_list,sources
	
	def main(self, gjob, gdata):
		print "call received"
		data_dic = json.loads(gdata.data)
		
		data_dic.update({"data": { "source_link" : [], "country_list": []},"crawler_type":"geographic","crawler_name":"ask","fresh_data":False,"source_link": []})
		temp_data = {}
		to_check, output = [],[]
		check_url, stripped_check_url = "",""

		unique_id = data_dic["unique_id"]
		data_from_mongo = data_dic[unique_id].get("ask", {})
		crawl_status = data_dic[unique_id].get("ask_crawl_status", True)
		
		company_dict = data_dic["company_data"]		
		if company_dict:
			company_name = company_dict[0]["stripped_name"]
			company_id = company_dict[0]["id"]
			if "company_url" in company_dict[0]: check_url = company_dict[0]["company_url"].split("/")[0]
			if "stripped_url" in company_dict[0]: stripped_check_url = company_dict[0]["stripped_url"].split("/")[0]
			else: stripped_check_url = check_url
		else : company_name,company_id= '',''

		try:
			st = time.time()
			data_dic["fresh_data"] = True
			country_keywords = [ "global locations", "locations worldwide"] #all office locations,  "contact us"
			for each in country_keywords:
				if check_url : url = "http://www.ask.com/web?q=" + check_url + " " + each
				else : url = "http://www.ask.com/web?q=" + company_name  + " " + each
				temp_data[each] = self.getData(company_name, url)
			company_dict = self.countryVerifier(company_name, temp_data, data_dic, stripped_check_url)
			# print "getting URL :: ",time.time() - st
			
			st = time.time()
			country_list, city_list, second_rule_output, a_tag_output, state_city_output, sources, hitted_keys = [],[],[],[],[],[],[]
			CountryWiseCount = {}
			api_time = 0.0
			for key in company_dict:
				if key not in hitted_keys:	
					temp_output, temp_aa_tag_output, temp_second_rule_output,temp_state_city_output = [],[],[],[]
					try:
						response = ""
						start_api_time = time.time()
						new_key,response,start_api_time,api_time = self.getResponse(key,api_time,start_api_time)
						# if new_key :print 'KEY ::::',new_key
						api_time = api_time + (time.time() - start_api_time)
						if response and new_key and new_key not in hitted_keys:
							if response.content:
								response,CountryWiseCount,country_list,city_list,sources = self.getCityCountriesFromResponse(new_key,response,CountryWiseCount,country_list,city_list,sources)
							hitted_keys.append(new_key)
							
							temp_aa_tag_output,temp_aa_tag_urls = self.getFromATag(response, new_key)
							for sub_key in temp_aa_tag_urls:
								if sub_key and sub_key not in hitted_keys:
									sub_response = " "
									sub_new_key,sub_response,start_api_time,api_time = self.getResponse(sub_key,api_time,time.time())
									if sub_response and sub_new_key and sub_new_key not in hitted_keys:
										# print ':::: SUBKEY :::: ',sub_new_key	
										if sub_response.content:
											sub_response,CountryWiseCount,country_list,city_list,sources = self.getCityCountriesFromResponse(sub_new_key,sub_response,CountryWiseCount,country_list,city_list,sources)
										hitted_keys.append(sub_key)
									
								if temp_aa_tag_output:
									sources.append(self.source_formatter(key))
									a_tag_output.extend(temp_aa_tag_output)					
					except Exception:
						print "failed for:   ", key
						print traceback.format_exc()
						continue
								
			result = self.dataMerger(country_list, a_tag_output, second_rule_output, state_city_output)			
			CountryCodeWiseCount, countryWiseCityCount = self.get_country_wise_count(CountryWiseCount)
			# print ":::::::::: RESULT countryWiseCityCount"
			# print json.dumps(countryWiseCityCount,indent=4)
			# print ":::::::::: CountryCodeWiseCount"
			# print json.dumps(CountryCodeWiseCount,indent=4)
			# print "::::::::::"
			# import pdb;pdb.set_trace()
			data_dic["data"]["source_link"] = list(set(sources))
			data_dic["data"]["country_list"] = result	
			data_dic["data"]["location_info"] = {"CountryCodeWiseCount": CountryCodeWiseCount,"countryWiseCityCount" : countryWiseCityCount}

		except Exception as e:
			print traceback.format_exc()
		
		# print len(company_dict),"Api hitting time :: ", api_time
		# print 'Process execution time:: ',(time.time() - st) - api_time
		# print 'Total execution time :: ',time.time() - st  
		# import pdb; pdb.set_trace()
		self.gm_client.submit_job(str(self.worker_names["geographic_accumulator"]), json.dumps(data_dic), background= True)
		print "send to---------------------> accumulator"
		return json.dumps({})

	def source_formatter(self,source):
		if source.startswith('https') : source = source.replace('https','http')
		elif not source.startswith('http'): source = 'http://'+source
		return source
			
	def checkCountryName(self, phrase):
		phrase = " " + phrase + " "
		country_mentions = []
		country_matched = [each for each in self.country_syn if each in phrase]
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
			return_dict[each_country] = len(cities)
			countryWiseCityCount[each_country] = list(cities)
		return return_dict,countryWiseCityCount

if __name__ == '__main__':
	ask_obj = AskReport()
	ask_obj.gm_worker.work()
	# ask_obj.getLocations()
	# ask_obj.getCountries("genpact")
	# ask_obj.secondRule("")
