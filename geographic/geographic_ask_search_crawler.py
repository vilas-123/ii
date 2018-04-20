# -*- coding: utf-8 -*-
from common.mongo_get_store import MongoGetStore
from incf.countryutils import transformations
from common.get_proxy import GetProxyClass
from difflib import SequenceMatcher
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
import pdb
# from geographic.GEODATASOURCE.corpus_creater import citiesOfCountriesJson
from common.shortform_url import ShortFormChecker

class AskReport(object):
	def __init__(self):
		self.link_list = []
		self.short_form_obj = ShortFormChecker()
		self.proxy_dict = GetProxyClass().getProxy()
		with codecs.open("./geographic/country_city.json", "r",encoding='utf-8', errors='ignore') as fdata:
			self.city_syn = json.loads(fdata.read())
			# self.city_syn = citiesOfCountriesJson(self.city_syn)
			self.city_syn = self.cityStateCleaner(self.city_syn)
		with codecs.open("./geographic/state_country.json", "r",encoding='utf-8', errors='ignore') as fdata1:
			self.state_country_syn = json.loads(fdata1.read())
			self.state_country_syn = self.cityStateCleaner(self.state_country_syn)
		with codecs.open("./geographic/countries.json", "r",encoding='utf-8', errors='ignore') as fdata2:
			self.country_syn = json.loads(fdata2.read())
			self.country_syn = [ " " + each + " " for each in self.country_syn]
		with open('./extract_company_name/abbrev.json', 'r') as fr:
			self.abbrev_data = json.load(fr)
		with open("./common/worker_name.config") as worker_names:
			self.worker_names = json.load(worker_names)
		with open("./web/config.json") as filename:
			self.config = json.load(filename)
		self.mongo_obj = MongoGetStore()
		self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
		self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
		self.gm_worker.register_task(str(self.worker_names["geographic_ask"]), self.getCountries)


	def cityStateCleaner(self, data):
		to_send = {}
		for each in data:
			temp_data = []
			for val in data[each]:
				val = self.cleaner(val)
				temp_data.append(val)
			to_send[each] = temp_data
		return to_send

	def getData(self, company, url):
		return_link = ""
		self.link_list = []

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
				if key and val:
					temp_data[key.text] = {}
					temp_data[key.text]["summary"] = val.text.strip().lower()
					if other:
						temp_data[key.text]["snip"] = other.text.strip().lower()
					if key.text not in self.link_list:
						self.link_list.append(key.text)
			# print json.dumps(temp_data, indent = 4)
			# print "\n\n"
		except Exception as e:
			print "Error: ", e
			print traceback.format_exc()
		return temp_data

	def getCountries(self, gjob, gdata):
		print "call received"
		sources = []
		data_dic = json.loads(gdata.data)
		data_dic["data"] = { "source_link" : [], "country_list": []}
		data_dic["crawler_type"] = "geographic"
		data_dic["crawler_name"] = "ask"
		data_dic["fresh_data"] = False
		data_dic["source_link"] = []
		company_dict = data_dic["company_data"]
		data_from_mongo = {}
		temp_data = {}
		to_check = []
		output = []
		check_url = ""
		stripped_check_url = ""

		unique_id = data_dic["unique_id"]
		data_from_mongo = data_dic[unique_id].get("ask", {})
		crawl_status = data_dic[unique_id].get("ask_crawl_status", True)

		if company_dict:
			company_name = company_dict[0]["stripped_name"]
			company_id = company_dict[0]["id"]
			if "company_url" in company_dict[0]:
				check_url = company_dict[0]["company_url"]
				check_url = check_url.split("/")[0]
			if "stripped_url" in company_dict[0]:
				stripped_check_url = company_dict[0]["stripped_url"]
				stripped_check_url = stripped_check_url.split("/")[0]
			else:
				stripped_check_url = check_url

		if crawl_status:
			try:
				st = time.time()
				data_dic["fresh_data"] = True
				country_keywords = [ "global locations", "locations worldwide"] #all office locations,  "contact us"
				for each in country_keywords:
					if check_url:
						url = "http://www.ask.com/web?q=" + check_url + " " + each
					else:
						url = "http://www.ask.com/web?q=" + company_name  + " " + each
					temp_data[each] = self.getData(company_name, url)
				# print "\n\n\nafter verifier"
				# import pdb; pdb.set_trace()
				company_dict = self.countryVerifier(company_name, temp_data, data_dic, stripped_check_url)
				# print json.dumps(company_dict , indent = 4)
				location_synm = ["locations worldwide","contact us" , "locations", "location" ,"global offices", "contactus","contact","about",
								 "corporate offices", "about offices" ,"offices", "offices around world","global", "office locations", "work locations", "locations", "offices around the world", "global presence", "worldwide", "regions", "field locations", "career locations", "sitemap", "location careers", "careers locations","cities", "about overview", "network"]
				general_list = []
				city_wise_counts = []
				CountryWiseCount = {}
				second_rule_output = []
				a_tag_output = []
				state_city_output = []
				for key in company_dict:
					# if key in company_dict.keys():
					temp_output, temp_aa_tag_output, temp_second_rule_output = [],[],[]
					temp_state_city_output = []
					try:
						response = ""
						to_check = re.findall(r'\/(.*)', key)
						if to_check:
							to_check = [each for each in to_check if each][0]
							to_check = re.sub(r'[^A-Za-z0-9 ]', ' ', to_check)
							to_check = re.sub(r'\s+', ' ', to_check)
							to_check = to_check.strip()
							if re.search(r''+'|'.join(location_synm), to_check.lower()):
								if key.startswith("https://"):
									response = requests.get(key, proxies = self.proxy_dict, timeout = 15)
									new_key = key
								else:

									response = requests.get("http://" + key, proxies = self.proxy_dict, timeout = 15)
									if not response:
										response = requests.get("https://" + key, proxies = self.proxy_dict, timeout = 15)
									# print "link crawling  " + key + "  ------------>", response
									new_key =   "http://" + key
								# import pdb; pdb.set_trace()

								if response.content:
									# print "crawling for -------->  ", key

									response = self.removeSelect(response)
									resp = response.get_text()
									c_id = GeoText(resp).country_mentions
									if c_id:
										temp_output = self.newLocationFinder(response, general_list, c_id)
									cities_id = GeoText(resp).cities
									if cities_id:
										city_wise_counts.extend(cities_id)
										city_set = list(set(city_wise_counts))
									# if (not c_id and cities_id) or (c_id and not temp_output and len(c_id)<10 and  cities_id):
									# if cities_id:
										# print "in this condition, will call location function"
										#import pdb; pdb.set_trace()
										temp_output_, CountryWiseCount = self.cityChecker(response, deepcopy(CountryWiseCount), city_set)
										# temp_output = self.getLocations(response, general_list, c_id)
										map(lambda c_code:  temp_output.append(c_code) if c_code not in temp_output else {}, temp_output_)
								if temp_output:
									general_list.extend(temp_output)
									# print json.dumps(general_list, indent = 4)
									sources.append(key)
						if response :
							temp_second_rule_output = self.secondRule(response)
							if temp_second_rule_output:
								sources.append(key)
								second_rule_output.extend(temp_second_rule_output)
							temp_aa_tag_output = self.getFromATag(response, new_key)
							if temp_aa_tag_output:
								sources.append(key)
								a_tag_output.extend(temp_aa_tag_output)
							# temp_state_city_output = self.checkForState(response)
							# if temp_state_city_output:
							# 	sources.append(key)
							# 	state_city_output.extend(state_city_output)
					except Exception:
						print "failed for:   ", key
						print traceback.format_exc()
						continue
				result = []
				result = self.dataMerger(general_list, a_tag_output, second_rule_output, state_city_output)
				# print json.dumps(result, indent = 4)
				if sources:
					temp_sources = []
					sources = list(set(sources))
					for each in sources:
						if each.startswith('https'):
							temp_sources.append(each.replace('https','http'))
						elif not each.startswith('http'):
							temp_sources.append('http://'+each)
					data_dic["data"]["source_link"] = temp_sources
				elif not sources:
					data_dic["data"]["source_link"] = []
				# data_dic["data"] = result
				data_dic["data"]["country_list"] = result
				CountryCodeWiseCount, countryWiseCityCount = self.get_country_wise_count(CountryWiseCount)
				data_dic["data"]["location_info"] = {"CountryCodeWiseCount": CountryCodeWiseCount,
														 "countryWiseCityCount" : countryWiseCityCount}
				stime = time.time() - st
				# print "countryWiseCityCount :",json.dumps(data_dic["data"]["location_info"]["countryWiseCityCount"],indent =4 )
				# print stime
			except Exception as e:
				print traceback.format_exc()
		else:
		   data_dic["data"] = data_from_mongo
		# import pdb; pdb.set_trace()
		self.gm_client.submit_job(str(self.worker_names["geographic_accumulator"]), json.dumps(data_dic), background= True)
		print "send to---------------------> accumulator"
		return json.dumps({})

	def cityChecker(self, response, CountryWiseCount, city_set):
		print "----------check for city-------------"
		# import pdb; pdb.set_trace()
		return_data = []
		try:
			st = time.time()
			response = response.get_text(separator="\n")
			cities = GeoText(response).cities
			response = re.sub(r'\n+', '\n', response)
			response = response.splitlines()
			response = [each for each in response if each.strip()]
			response = filter(lambda x: len(x.split(" ")) <= 10 and len(x.split(" ")) != 0, response)
			if cities:
				# response = filter(lambda x: len(x.split(" ")) <= 10 and len(x.split(" ")) != 0, response)
				index_dict = {}
				output = []
				for index, each in enumerate(response):
					new_each = self.cleaner(each)
					for city in cities:
						temp = []
						index_dict[city] = index_dict.get(city, [])
						if ' ' + city.lower() + ' ' in ' ' + new_each + ' ':
							index_dict[city].append(index)
				index_dict = {k:v for k,v in index_dict.items() if v}
			city_country = {}
			for each in index_dict:
				city_country[each] = []
				for country in self.city_syn:
					if each.lower() in self.city_syn[country]:
						city_country[each].append(country)
			# return_data = [city_country[each][0] for each in city_country if len(city_country[each]) == 1]
			return_data = []
			secondary_output = return_data
			to_check = [each for each in city_country if len(city_country[each]) >= 1]
			for each in to_check:
				line = ""
				for every in index_dict[each]:
					if every - 8 < 0 : l_limit = 0
					else: l_limit = every - 3
					if every + 8 < len(response): u_limit = len(response)
					else: u_limit = every + 8
					line = " ".join(response[l_limit:u_limit])
					
					for country in city_country[each]:
						# print "each in loop3>>", each, "country in loop3>>", country, "\n"
						if country in city_country[each] and country in self.state_country_syn.keys():
							val = (filter(lambda x: " " + x.lower() + " " in " " + line.lower() + " ", self.state_country_syn[country]))
							# val = (filter(lambda x: " " + x.lower() + " " in " " + line.lower() + " ", self.state_country_syn["United States"]))
							if val:
								temp.append(country)
								# print "Adding to count>>", each, "to>>", country 
								CountryWiseCount[country] = CountryWiseCount.get(str(country.strip()), []) + [each]
							# else:
							# 	print "City>>", each, "for country>>", country, "Not found, not adding to count!"
								# print "Not found, not adding to count!"  
					if temp and len(temp) == 1:
						output.extend(temp)
						break
			# import pdb; pdb.set_trace()
			return_data.extend(output)
			if not return_data:
				return_data = secondary_output
			return_data = list(set(return_data))
			if return_data:
				return_data = self.getCountryCodes(return_data)
			# print return_data
			# print "time----->", time.time() - st
		except Exception as e:
			print "Error in cityChecker", e, traceback.format_exc()
		return return_data, CountryWiseCount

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
		# for each in list(set(result)):
		# 	temp = pycountry.countries.get(alpha_2 = each)
		# 	if temp and temp.name:
		# 		to_send.append(temp.name)
		return to_send

	def removeSelect(self, response):
		response = BeautifulSoup(response.text, 'lxml')
		html_data = response.text
		encoded_html_data = html_data.strip().encode('utf8')
		soup = BeautifulSoup(encoded_html_data, 'lxml')
		# response =
		try:
			for i in range(100):
				if response.find('select'):
					try:
						response.find('select').replace_with('')
					except Exception as e:
						# print "finished removing select"
						break
				else:
					break
			for i in range(100):
				if response.find('option'):
					try:
						response.find('option').replace_with('')
					except Exception as e:
						# print "finished removing select"
						break
				else:
					break
			# response = BeautifulSoup(response, 'lxml')
		except Exception as e:
			print e, traceback.format_exc()
		return response

	def checkForState(self, response):
		print "-----checkForState-------"
		return_data = []
		try:
			output = []
			state_caught = []
			response = response.get_text()
			response = re.sub(r'\n+', '\n', response)
			response = response.splitlines()
			response = [each for each in response if each.strip()]
			for index,line in enumerate(response):
				state = []
				for country in self.state_country_syn:
					if country not in output:
						state_syn = [ " " + each + " " for each in self.state_country_syn[country] ]
						temp = filter(lambda x: " " + x + " " in " " + line + " ", self.state_country_syn[country])
						if temp and temp[0] not in state_caught:
							state_caught.append(temp)
							state.append(country)
				if state and len(state) == 1:
					ids = self.getCountryNames(state[0])
					if self.checkState(line, ids, index, response) and state[0] not in output:
						output.append(state[0])
			if output:
				return_data = self.getCountryCodes(output)
				# for each in output:
				# 	val = pycountry.countries.get(name = each)
				# 	return_data.append(val.alpha_2)
				# return_data = list(set(return_data))
		except Exception as e:
			print traceback.format_exc()
		return return_data

	def getCountryCodes(self, data):
		return_data = []
		for each in data:
			# val = pycountry.countries.get(name = each)
			try:
				val = pycountry.countries.get(name = each)
				return_data.append(val.alpha_2)
			except:
				return_data.append(each)
				continue
			return_data = list(set(return_data))
		return return_data

	def getFromATag(self, response, key):
		print "--------getFromATag----------"
		output = []
		try:
			check_keywords = ["locations","contacts","contact", "location"]
			cont_output = []
			# soup = BeautifulSoup(response.content, 'lxml')
			# soup = BeautifulSoup(response, 'lxml')
			soup = response
			a_tags = soup.find_all('a')
			# match = re.findall("(.*?)\/.*", key)
			match = re.findall("(?:https?:\/\/)(.*?)(?:.com|)\/.*", key)
			output = []
			for each in a_tags:
				if each.get('href'):
					mentioned_country = GeoText(each['href']).country_mentions
					if len(list(set(mentioned_country))) == 1:
						if match[0] in each['href'] or 'locations' in each['href']:
							if list(set(mentioned_country))[0] not in output:
								output.append(list(set(mentioned_country))[0])
					elif not mentioned_country:
						if 'href' in dir(each) and "text" in dir(each[href]):
							a_mentioned_country = GeoText(each['href'].text).country_mentions
							if not a_mentioned_country:
								a_mentioned_country = self.checkCountryName(each['href'].text)
								if a_mentioned_country: a_mentioned_country = GeoText(a_mentioned_country[0]).country_mentions
							if match[0] in str(each['href']) or re.search(r'\b'+ '|'.join(check_keywords) + r'\b', each['href']):
								if list(set(a_mentioned_country))[0] and list(set(a_mentioned_country))[0] not in output and filter(lambda x: " " + x.lower() + " " in " " + each['href'].text.strip().lower() + " ", self.getCountryNames(list(set(a_mentioned_country))[0])):
									output.append(list(set(a_mentioned_country))[0])

						elif "text" in dir(each):
							a_mentioned_country = GeoText(each.text).country_mentions
							if not a_mentioned_country:
								a_mentioned_country = self.checkCountryName(each.text)
								if a_mentioned_country: a_mentioned_country = GeoText(a_mentioned_country[0]).country_mentions
							if match[0] in each['href'] or re.search(r'\b'+ '|'.join(check_keywords) + r'\b', each['href']):
								if list(set(a_mentioned_country)) and list(set(a_mentioned_country))[0] not in output and filter(lambda x: " " + x.lower() + " " in " " + each.text.strip().lower() + " ", self.getCountryNames(list(set(a_mentioned_country))[0])):
									output.append(list(set(a_mentioned_country))[0])
			# cont_output = [transformations.cca_to_ctn(val) for val in output if transformations.cca_to_ctn(val)]
		except Exception as e:
			print traceback.format_exc()
		# print json.dumps(output, indent = 4)
		# print "exiting -getFromATag---"
		return output

	def snipVerifier(self, data, company):
		return_flag = False
		to_check_keys = [ 'locations', 'offices', 'global presence', 'branches', 'worldwide' ]
		to_check_keys.extend(company.split())
		snip = ""
		if "snip" in data:
			snip = data["snip"]
		if len(set(snip.split()) & set(to_check_keys)) >= len(company.split()):
			return_flag = True
		return return_flag

	def countryVerifier(self, company_name, country_link_dict, data_dic, company_url):
		try:
			new_dict = {}
			to_remove_words = [ 'faq', 'wikipedia', 'linkedin', 'overview', 'profileinside', 'profile', 'services', 'help business', 'business help', 'company info', 'newsroom', 'reviews', 'review']
			merged_dict = self.dictMerger(country_link_dict)
			# print json.dumps(merged_dict, indent =4),"\n\n\n\n"
			abbr_dict = {}
			stripped_name_dict = {}
			final_dict = {}
			abbr_name = []
			if not company_url:
				abbr_name = [each_key for each_key in self.abbrev_data if self.abbrev_data[each_key] == company_name]
				if not abbr_name:
					# ratios = { each : SequenceMatcher(lambda x: x == " ", self.abbrev_data[each], company_name).ratio() for each in self.abbrev_data.keys() }
					ratios = { each : fuzz.partial_ratio(" " + self.abbrev_data[each] + " "," " + company_name + " ") for each in self.abbrev_data.keys() }
					if max(ratios.values()) >= 90:
						abbr_name = [max(ratios, key = ratios.get)]
				if abbr_name:
					for key in merged_dict:
						to_check = re.findall(r'(?:https?:\/\/|www.|\.|worldwide.|)(.*?)(?:.com|)\/.*', key)
						if to_check:
							if re.search(r'\b' + str(abbr_name[0] + r'\b'), to_check[0]):
								abbr_dict[key] = merged_dict[key]
				if abbr_dict:
					final_dict = abbr_dict
			if not final_dict and company_url:
				for each in country_link_dict:
					for key in country_link_dict[each]:
						if self.checkLink(key, to_remove_words):
							if company_url in key:
								to_check = re.findall(r'(?:https?:\/\/|www.|\.|worldwide.|)(.*?)(?:.com|)\/.*', key)
								temp_key = company_url.split('.')[0]
								if to_check:
									to_check = to_check[0].split('.')[0:1]
								if to_check and to_check[0] == temp_key:
									new_dict[key] = country_link_dict[each][key]
				if new_dict:
					final_dict = new_dict
					stripped_name = re.sub(r'\s', '', company_name)
					for key in final_dict:
						to_check = re.findall(r'(?:https?:\/\/|www.|\.|worldwide.|)(.*?)(?:\.com|\.\w+)\/.*', key)
						if to_check:
							if to_check[0] == stripped_name:
								stripped_name_dict[key] = new_dict[key]
					if stripped_name_dict:
						final_dict = stripped_name_dict
			if not final_dict and not company_url:
				for each in country_link_dict:
					for key, vall in country_link_dict[each].items():
						new_key = key.split("/")[0]
						if new_key:
							new_key = " " + new_key + " "
							# new_key = new_key.groups()[0]
							new_company_name = " " + self.cleaner(company_name) + " "
							short_name_flag = self.short_form_obj.shortFormChecker(new_company_name, key, vall)
							if short_name_flag or (len(company_name.split()) == 1 and company_name in new_key) or (re.search(r''+'|'.join(new_company_name.split()), new_key) and len(company_name.split()) > 1) and key not in new_dict and not key.endswith('.pdf'):
								new_dict[key] = country_link_dict[each][key]
							# elif self.snipVerifier(country_link_dict[each][key], company_name) and key not in new_dict and not key.endswith('.pdf'):
							# 	new_dict[key] = country_link_dict[each][key]
				if new_dict:
					final_dict = new_dict
			# print json.dumps(final_dict, indent =4), "\n\n\n"
			
		except Exception as e:
			print traceback.format_exc()
		return final_dict

	def dictMerger(self, data):
		return_data = {}
		for each in data.values():
			for val in each:
				if val not in return_data:
					return_data[val] = each[val]
		return return_data

	def newLocationFinder(self, response, general_list, c_id):
		print "----------newLocationFinder---------------"
		return_data = []
		try:
			result_cids = {}
			for i in list(set(c_id)):
				if i not in general_list:
					result_cid = self.getCountryNames(i)
					if result_cid:
						result_cid = [ val for val in result_cid if val]
						result_cids[i] = result_cid
			city_country = {}
			for each in result_cids:
				country = set(result_cids[each]) & set(self.city_syn.keys())
				country = list(country)
				if len(country) == 1:
					city_country[country[0]] = self.city_syn[country[0]]
					if country[0] in self.state_country_syn and self.state_country_syn[country[0]]:
						city_country[country[0]].extend(self.state_country_syn[country[0]])
			response = response.get_text(separator="\n")
			response = re.sub(r'\n+', '\n', response)
			response = response.splitlines()
			response = [each.strip() for each in response if each.strip()]
			# response = filter(lambda x: len(x.split(" ")) <= 10 and len(x.split(" ")) != 0, response)
			
			index_dict = {}
			output = []
			for index, each in enumerate(response):
				new_each = self.cleaner(each)
				for country in city_country:
					temp = []
					index_dict[country] = index_dict.get(country, [])
					if ' ' + country.lower() + ' ' in ' ' + new_each + ' ':
						index_dict[country].append(index)

			index_dict = {k:v for k,v in index_dict.items() if v}
			# print index_dict
			for each in index_dict:
				if index_dict[each]:
					for each_index in index_dict[each]:
						temp = []
						if each_index - 4 < 0 : l_limit = 0
						else: l_limit = each_index - 4
						
						if each_index + 4 >= len(response):
							u_limit = len(response)
						else:
							u_limit = each_index + 8
						# for c in city_country[each]:
						# 	if " " + c + " " in " " + " ".join(response[l_limit:u_limit]) + " ":
						# 		temp.append(each)
						# 		break
						to_check_lines = " ".join(response[l_limit:u_limit])
						to_check_lines = " " + self.cleaner(to_check_lines) + " "
						
						for i in range(0, len(city_country[each]), 500):
							if re.search(r'\b('+'|'.join(city_country[each][i:i+500])+r')\b', to_check_lines):
								# print to_check_lines
								# print re.search(r'\b('+'|'.join(city_country[each][i:i+500])+r')\b', to_check_lines).groups()
								temp.append(each)
								# output.extend(temp)
								break
						if temp:
							output.extend(temp)
							break
			if output:
				return_data = self.getCountryCodes(output)
		except Exception as e:
			print "Error in newLocationFinder", e
			print traceback.format_exc()
		# print json.dumps(return_data, indent = 4)
		# print "exiting newLocationFinder"
		return return_data

	def getLocations(self, response, general_list, c_id):
		print "--------------getLocations-------------------"
		output = []
		try:
		# resp = response.text
		# resp = BeautifulSoup(response.content, 'lxml')
		# response = self.removeSelect(response)
			resp = response.get_text(separator="\n")
			# c_id = GeoText(resp).country_mentions
			# cities = GeoText(resp).cities
			result_cids = {}
			for i in list(set(c_id)):
				if i not in general_list:
					result_cid = self.getCountryNames(i)
					if result_cid:
						result_cid = [ " " + val + " " for val in result_cid if val]
						result_cids[i] = result_cid

			# resp = resp.splitlines()
			resp = re.sub(r'\n+', '\n', resp)
			resp = resp.splitlines()
			# resp = filter(lambda x: len(x.split(" ")) <= 2 and len(x.split(" ")) != 0, resp)
			resp = [each_key for each_key in resp if each_key]
			for index,each in enumerate(resp):
				new_each = self.cleaner(each)
				# or (len(new_each.split()) == 1 and re.search(r'' + '|'.join([i.strip() for i in result_cids[every]]), new_each))
				for every in result_cids:
					if every not in output:
						if new_each and re.search(r'' + '|'.join(result_cids[every]), " " +new_each + " "):
							if self.checkState(new_each, result_cids[every], index, resp):
								if every not in output:
									output.append(every)
								if len(c_id) == len(output):
									break
			# cont_output = [transformations.cca_to_ctn(val) for val in output if transformations.cca_to_ctn(val)]
		except Exception as e:
			print e, traceback.format_exc()
		return output

	def checkState(self, line, ids, index, response):
		return_flag = False
		n_ids = [each.strip() for each in ids]
		reqd_key = filter(lambda x: x.strip() in n_ids, self.city_syn.keys())
		if reqd_key:
			cities = [self.cleaner(each_key) for each_key in self.city_syn[reqd_key[0].strip()]]
			return_flag = self.checkInSameLine(line, cities)
			if not return_flag:
				return_flag = self.checkBelow(line, cities,index,response)
			if not return_flag:
				return_flag = self.checkAbove(line, cities,index,response)
		return return_flag

	def secondRule(self, response):
		print "<---secondRule--->"
		secondRule_output = []
		try:
			# response = requests.get( "http://" + "www.genpact.com/about-us/regions", timeout = 15)
			# response = BeautifulSoup(response.content, 'lxml')
			# response = self.removeSelect(response)
			response = response.get_text()
			response = re.sub(r'\n+', '\n', response)
			response = response.splitlines()
			response = [each for each in response if each.strip()]
			response = [each_key.strip() for each_key in response if each_key.strip() != ""]
			for index,each in enumerate(response):
				temp_output = []
				new_each = self.cleaner(each)
				new_each = " " + new_each + " "
				check_keys = [ "South America", "North America", "Latin America", "India", "Europe", "Asia", "Pacific", "Africa", "Australia & New Zealand", "Australia", "Oceania", "Americas", "Asia Pacific",
							  "Middle East", "Pacific","Latin America" ]
				if re.search(r'(' + '|'.join(check_keys) + ')', new_each):
					verified_key = re.search(r'(' + '|'.join(check_keys) + ')', new_each).groups()[0]
					if verified_key == "India":
						secondRule_output.append("IN")
					elif verified_key != "India":
						temp_output = self.secondRuleCountryCheck(new_each, index, response, verified_key)
					if temp_output:
						for val in temp_output:
							if val not in secondRule_output:
								secondRule_output.append(val)
		except Exception as e:
			print traceback.format_exc()
		# print json.dumps(secondRule_output, indent = 4)
		# print "exiting secondRule"
		return secondRule_output

	def secondRuleCountryCheck(self, line, index, response, verified_key):
		return_data = []
		try:
			key_mappers = {
							"Latin America" : ["South America"],
							"Middle East" : ["Asia"],
							"Americas" : ["North America", "South America"],
							"Australia & New Zealand" : ["Oceania"],
							"Australia" : ["Oceania"]
			}
			if verified_key in key_mappers:
				verified_key = key_mappers[verified_key]
			else: verified_key = [verified_key]
			return_flag = False
			for i in range(index+1, len(response)):
				if i < len(response):
					mentioned_country = GeoText(response[i]).country_mentions
					if mentioned_country:
						mentioned_country = list(set(mentioned_country))
						for each in mentioned_country:
							if each == "UK":
								each = "GB"
							try:
								v = transformations.cca_to_ctn(each)
							except:
								continue
							if v in verified_key:
								if each not in return_data:
									return_data.append(each)
							else:
								break
					else:
						break
		except Exception as e:
			print traceback.format_exc()
		return return_data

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

	def checkInSameLine(self, line, cities):
		return_flag = False
		line = self.cleaner(line)
		for val in cities:
			try:
				val = self.cleaner(val)
				if re.search(r'\b' + unidecode(val) + r'\b', line):
					return_flag = True
					break
			except Exception as e :
				continue
		return return_flag

	def checkAbove(self, line, cities, index, response):
		return_flag = False
		for i in range(index+1, index+5):
			if i < len(response):
				mentioned_country = ""
				mentioned_country = GeoText(response[i]).cities
				mentioned_country = list(set(mentioned_country))
				if mentioned_country and len(mentioned_country) == 1:
					if mentioned_country[0] in cities:
						return_flag = True
						break
				if not mentioned_country:
					if self.checkInSameLine(response[i], cities):
						return_flag = True
						break
		return return_flag

	def checkBelow(self, line, cities, index, response):
		return_flag = False
		for i in range(index-1, index-5,-1):
			if i > -1:
				mentioned_country = ""
				mentioned_country = GeoText(response[i]).cities
				mentioned_country = list(set(mentioned_country))
				if mentioned_country and len(mentioned_country) == 1:
					if mentioned_country[0] in cities:
						return_flag = True
						break
				if not mentioned_country:
					if self.checkInSameLine(response[i], cities):
						return_flag = True
						break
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
		# import pdb; pdb.set_trace()
		for each_country, city_list in CountryWiseCount.iteritems():
		# for i, (key, value) in enumerate(complete_results.iteritems()):
			try:
				formatted_country_name = each_country
				formatted_country_name = formatted_country_name.replace("(", "")
				formatted_country_name = formatted_country_name.replace(")", "")
				formatted_country_name = " ".join([x.title() if x not in ["and", "of", "the", "d"] else x for x in formatted_country_name.split()])
				temp_country_obj = Country(pycountry.countries.get(name=formatted_country_name).alpha_2)
				country_code = temp_country_obj.alpha2

			except Exception as e:
				print "Error in getting continent", e, "going for second pass"
				continent_name, country_code = self.getCountryCount(formatted_country_name)
			return_dict[country_code] = len(set(city_list))
			countryWiseCityCount[country_code] = list(set(city_list))
			# print "Country Code + Count dict>>", return_dict
		return return_dict,countryWiseCityCount

	def getCountryCount(self, formatted_country_name):
		try:
			if "Ivoire" in formatted_country_name:
				formatted_country_name = formatted_country_name.split()
				formatted_country_name[1] = "d'Ivoire"
				formatted_country_name = " ".join(formatted_country_name)
			elif "Macedonia" in formatted_country_name:
				formatted_country_name = "Macedonia, Republic of"
			elif "Moldova" in formatted_country_name:
				formatted_country_name = "Moldova, Republic of"
			elif "Korea" in formatted_country_name:
				formatted_country_name = "Korea, Republic of"
			temp_country_obj = Country(pycountry.countries.get(name=formatted_country_name).alpha_2)
			country_code = temp_country_obj.alpha2
			# print "Found country continent in second pass for", formatted_country_name
		except Exception as e:
			print "Still cannot get the country-continent in second pass", e
			continent_name = "other"
			country_code = "XX"
		return continent_name, country_code

if __name__ == '__main__':
	ask_obj = AskReport()
	print "listening..."
	ask_obj.gm_worker.work()
	# ask_obj.getLocations()
	# ask_obj.getCountries("genpact")
	# ask_obj.secondRule("")
