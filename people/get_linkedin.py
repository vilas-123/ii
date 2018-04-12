import json
import random
import traceback
import requests
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.desired_capabilities import DesiredCapabilities
from helper.cleaner import Cleaner
from people.agent3 import Agent3
import time
import re
from bs4 import BeautifulSoup
from common.get_proxy import GetProxyClass

class GetHandles(object):
	
	def __init__(self):
		self.cln_obj = Cleaner()
		self.agent3_obj = Agent3()
		self.proxy_dict = GetProxyClass().getProxy()
		self.user_key = "01dd73bcbbdfb9ae76af99f0e0a7a677"
		self.url = "https://api.crunchbase.com/v/3/odm-people"

	# def loginLinkedin(self):
	# 	print "-----"*20
	# 	print "in login"
	# 	linkedin_session = requests.session()
	# 	HOMEPAGE_URL = 'https://www.linkedin.com'
	# 	LOGIN_URL = 'https://www.linkedin.com/uas/login-submit'
	# 	print "getting content"
	# 	html = linkedin_session.get(HOMEPAGE_URL, proxies = self.proxy_dict).content
	# 
	# 	soup = BeautifulSoup(html,'lxml')
	# 	csrf_login_token = soup.find(id="loginCsrfParam-login")['value']
	# 	print "got content"
	# 	login_information = {
	# 		'session_key':'kohli.v2018@yandex.com',
	# 		'session_password':'vir@123',
	# 		'loginCsrfParam': csrf_login_token,
	# 	}
	# 	print "Login CSRF ==> ", csrf_login_token
	# 	user_agent = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.36"
	# 	headers = {
	# 		'Connection':'close',
	# 		"User-Agent": user_agent
	# 		}
	# 	print "sending request"
	# 	res = linkedin_session.post(LOGIN_URL, data=login_information, headers=headers, proxies = self.proxy_dict)
	# 	
	# 	#for captcha and restricted account
	# 	if "CaptchaV2ChallengeForm" in res.content:
	# 		print "Login failed: Captcha"
	# 		# raw_input("********** Captcha...!!!")
	# 	elif "account-restricted" in res.content:
	# 		print "Login failed: Restricted"
	# 		# raw_input("********** Account restricted..!!")
	# 
	# 	code = soup.find("code", {"id":"__pageContext__"})
	# 	csrf_token = ""
	# 	if code.contents:
	# 		contents = json.loads(code.contents[0])
	# 		if contents and "csrfToken" in contents and contents["csrfToken"]:
	# 			csrf_token = contents["csrfToken"]
	# 			print "CSRF token ==> ", csrf_token
	# 	self.headers = {
	# 		"csrf-token": csrf_token
	# 	}
	# 	print "logged in successfully!"
	# 	print "-----"*20
	# 	return linkedin_session, csrf_token, user_agent

	def loginDiscover(self, discover_session):
		auth = {
					"username":"neeraj.jain@tatacommunications.com",
					"password":"Insights@123",
					"_spring_security_remember_me":"true",
					"submit":"Login"
				}
		discover_session.post("https://go.discoverydb.com/eui/api/authentication", params = auth, proxies = self.proxy_dict)
		return discover_session
		
	def discoverSearch(self, output, name, company=""):
		# import pdb;pdb.set_trace()
		name = name.encode('utf-8')
		company = company.encode('utf-8')
		output["source"] = "discoverorg"
		discover_session = requests.Session()
		result_dict={}
		try:
			name = name.lower().strip()
			company = company.lower().strip()
			discover_session = self.loginDiscover( discover_session )
			query = name + " " + company
			search_string = str("%2525 ".join(query.split())+"%2525").lower()
			result = discover_session.get("https://go.discoverydb.com/eui/api/rest/search/quicksearch?searchString={}".format(search_string), proxies = self.proxy_dict)
			if isinstance(result.text, dict): result_dict = json.loads(result.text)
			if "_embedded" in result_dict.keys():
				result_dict = result_dict["_embedded"]["quickSearchResultList"]
				output = self.discover(result_dict, name, company, output, discover_session)
		except Exception:
			print "ERROR in Discover search ...\n",traceback.format_exc()
		discover_session.close()
		print "Linkedin ==> ", output["linkedin"]
		print "Twitter ==> ", output["twitter"]
		return output

	def companyMatch(self, discover_company, company):
		flag = False
		company_list = company.split()
		company_list = [i.strip().lower() for i in company_list]
		
		db_company_list = discover_company.split()
		db_company_list = [i.strip().lower() for i in db_company_list]
		
		if company_list and company_list[0] in db_company_list or db_company_list[0] in company_list:
			flag = True
		return flag

	def discover(self, result_dict, name, company, output, discover_session):
		for each in result_dict:
			if each["entityType"] == 'PERSON':
				disp_name = each["displayName"]
				split_name = disp_name.split(" - ")
				db_name = split_name[0].lower().strip()
				db_company = ""
				
				company_flag = False
				if len(split_name)>0:
					db_company = split_name[1].lower().strip()
					company_flag = self.companyMatch(db_company, company)
				if company:
					if db_company and company_flag and db_name == name:
						person_link = each["_links"]["self"]["href"]
						res = discover_session.get(person_link, proxies = self.proxy_dict)
						res = res.json()
						if "linkedInUrl" in res and res["linkedInUrl"] and  not res["linkedInUrl"].startswith("Locked Content"):
							output["linkedin"] = res["linkedInUrl"]
						if "twitterHandle" in res and res["twitterHandle"] and  not res["twitterHandle"].startswith("Locked Content"):
							output["twitter"] = res["twitterHandle"]
						break
				else:
					if db_name == name:
						person_link = each["_links"]["self"]["href"]
						res = discover_session.get(person_link, proxies = self.proxy_dict)
						res = res.json()
						if "linkedInUrl" in res and res["linkedInUrl"] and  not res["linkedInUrl"].startswith("Locked Content"):
							output["linkedin"] = res["linkedInUrl"]
						if "twitterHandle" in res and res["twitterHandle"] and  not res["twitterHandle"].startswith("Locked Content"):
							output["twitter"] = res["twitterHandle"]
						break
		return output
		
	def crunchbase(self, output, name, company=""):
		output["source"] = "crunchbase"
		try:
			print "inside crunchbase"
			company = company.lower().strip()
			link = "https://api.crunchbase.com/v/3/odm-people?name={}&user_key=01dd73bcbbdfb9ae76af99f0e0a7a677".format(name.encode('utf-8'))
			res = requests.get(link, proxies = self.proxy_dict)
			res = res.json()
			data = []
			if "data" in res and res["data"] and "items" in res["data"] and res["data"]["items"]:
				data = res["data"]["items"]
			if data:
				for each in data:
					if each["type"] == "Person" and each["properties"] and each["properties"]["organization_name"]:
						company_db_name = each["properties"]["organization_name"].lower().strip()
						if company:
							if company_db_name == company:
								if each["properties"]["twitter_url"]:
									output["twitter"] = each["properties"]["twitter_url"]
								if each["properties"]["linkedin_url"]:
									linkedin_url = each["properties"]["linkedin_url"]
									print "found linkedin_url :",linkedin_url
									# match = re.findall(r'linkedin.com\/in\/([^\/]*)\/?', linkedin_url, re.I)
									# if match:
									output["linkedin"] = linkedin_url
								permalink = each["properties"]["permalink"]
								# user["news"] = self.getNews(permalink)
								break
						else:
							print "in else"
							output["company"] = each["properties"]["organization_name"]
							if each["properties"]["twitter_url"]:
								output["twitter"] = each["properties"]["twitter_url"]
							if each["properties"]["linkedin_url"]:
								linkedin_url = each["properties"]["linkedin_url"]
								print linkedin_url
								match = re.findall(r'linkedin.com\/in\/([^\/]*)\/?', linkedin_url, re.I)
								if match:
									output["linkedin"] = match[0]
							break
		except Exception:
			print "ERROR in CrunchBase API call ...\n",traceback.format_exc()
		print "Linkedin ==> ", output["linkedin"]
		print "Twitter ==> ", output["twitter"]
		return output

	def matchPerson(self, results, name):
		company = self.comp_strip_name
		company = company.split()
		company = [i.strip().lower() for i in company]
		name = name.split()
		name = [i.strip().lower() for i in name]
		link = ""
		for each in results:
			name_flag = False
			company_flag = False
			# if each["name_match"]:
			# 	name_flag = True
			# else:
			l_name = each["first_name"] + " " + each["last_name"]
			l_name = l_name.strip()
			l_name = self.nameCleaner(l_name)
			if l_name:
				l_name = l_name.strip().split()
				l_name = [i.strip().lower() for i in l_name]
			else:
				l_name = ""
			if len(name) == 1 and name[0] in l_name:
				name_flag = True
			elif len(name) >= 2 and name[0] in l_name and name[-1] in l_name:
				name_flag = True
			
			l_company = each["occupation"]
			l_company = l_company.split()
			if each["heading_type"] != "PAST_POSITION" and each["heading"]:
				l_company += each["heading"].split()
			if l_company:
				l_company = [i.strip().lower() for i in l_company]
			if company:
				if set(company) < set(l_company):
					company_flag = True
				if not company_flag and set(self.company_clean_name.split()) < set(l_company):
					company_flag = True
				elif not company_flag:
					l_company = " ".join(l_company)
					l_company = re.sub(r'[^A-Za-z0-9 ]', " ", l_company)
					l_company = re.sub(r'\s+', " ", l_company)
					l_company = l_company.split()
					l_company = [i.strip().lower() for i in l_company ]
					if set(company) < set(l_company):
						company_flag = True
					if not company_flag and set(self.company_clean_name.split()) < set(l_company):
						company_flag = True
			if name_flag and company_flag:
				link = each["linkedin_id"]
				if link:
					break
		print "LINK ==>", link
		return link

	def nameCleaner(self, name):
		name = re.sub(r'[^A-Za-z0-9 ]', " ", name)
		name = re.sub(r'\s+', " ", name)
		split_name = name.split()
		if split_name and len(split_name[0])>1 and len(split_name[-1])>1:
			split_name = [i.strip().lower() for i in split_name]
			split_name = [i for i in split_name if len(i)>1]
			name = " ".join(split_name)
		return name

	def linkedinSearch(self, output, name, company, linkedin_session, csrf_token, user_agent):
		# self.loginLinkedin()
		output["source"] = "linkedin"
		try:
			name = self.nameCleaner(name)
			search_phrase = name + ' ' + company
			search_phrase = search_phrase.strip()
			search_list = [ name + ' ' + self.company_clean_name, name + ' ' + self.comp_strip_name ]
			print "Search Phrases: ", search_list, search_phrase
			print " LinkedIn search phrase >>>>",search_phrase
			results = self.getSearchResults(search_phrase, linkedin_session, csrf_token, user_agent)
			# print json.dumps(results, indent=4)
			if results:
				output["linkedin"] = self.matchPerson(results, name)
			elif not all(map(lambda x: x == search_phrase, search_list)):
				print "No result found"
				output = self.repeatLinkedinSearch(name, output, linkedin_session, csrf_token, user_agent, 1)
				if "linkedin" in output and not output["linkedin"] and not self.company_clean_name == self.comp_strip_name:
					output = self.repeatLinkedinSearch(name, output, linkedin_session, csrf_token, user_agent)

			if results and "linkedin" in output and not output["linkedin"] and not all(map(lambda x: x == search_phrase, search_list)):
				print "Results found but No match"
				output = self.repeatLinkedinSearch(name, output, linkedin_session, csrf_token, user_agent, 1)
				if "linkedin" in output and not output["linkedin"] and not self.company_clean_name == self.comp_strip_name:
					output = self.repeatLinkedinSearch(name, output, linkedin_session, csrf_token, user_agent)
		except Exception,e:
			print "Error in linkedinSearch: \n", traceback.format_exc()
		return output

	def getSearchResults(self, search_phrase, linkedin_session, csrf_token, user_agent):
		searchJson = {}
		search_link = "https://www.linkedin.com/voyager/api/search/cluster?count=10&guides=List(v-%3EPEOPLE)&keywords={}&origin=SWITCH_SEARCH_VERTICAL&q=guided&start=0".format(search_phrase.replace(" ","%20"))
		# print search_link
		headers = {
			"User-Agent": user_agent,
			"csrf-token": csrf_token
		}
		self.randomWait()
		resp = linkedin_session.get(search_link, headers=headers, proxies = self.proxy_dict)
		if resp.status_code == 200 and "json" in dir(resp):
			searchJson = resp.json()
		else:
			print "Linkedin search failed ", resp.status_code, resp.content
		search_results, profiles = [],[]
		if searchJson and "elements" in searchJson and searchJson["elements"]:
			search = searchJson["elements"][0]
			if "elements" in search and search["elements"]:
				profiles = search["elements"]
				profiles = [ each["hitInfo"] for each in profiles if "hitInfo" in each]
				profiles = [ each["com.linkedin.voyager.search.SearchProfile"] for each in profiles if "com.linkedin.voyager.search.SearchProfile" in each]
		for each in profiles:
			person = {
				"first_name":"",
				"last_name":"",
				"name_match": False,
				"linkedin_id":"",
				"heading":"",
				"heading_type":""
			}
			if "nameMatch" in each and each["nameMatch"]:
				person["name_match"] = True
			
			if "miniProfile" in each and each["miniProfile"]:
				if "firstName" in each["miniProfile"] and each["miniProfile"]["firstName"]:
					person["first_name"] = each["miniProfile"]["firstName"]
				if "lastName" in each["miniProfile"] and each["miniProfile"]["lastName"]:
					person["last_name"] = each["miniProfile"]["lastName"]
				if "occupation" in each["miniProfile"] and each["miniProfile"]["occupation"]:
					person["occupation"] = each["miniProfile"]["occupation"]
				if "publicIdentifier" in each["miniProfile"] and each["miniProfile"]["publicIdentifier"]:
					if each["miniProfile"]["publicIdentifier"] != "UNKNOWN":
						person["linkedin_id"] = each["miniProfile"]["publicIdentifier"]
			
			if "snippets" in each and each["snippets"]:
				snippet_info = each["snippets"][0]
				if "fieldType" in snippet_info and snippet_info["fieldType"]:
					person["heading_type"] = snippet_info["fieldType"]
				if "heading" in snippet_info and snippet_info["heading"]:
					if "text" in snippet_info["heading"] and snippet_info["heading"]["text"]:
						person["heading"] = snippet_info["heading"]["text"]
				if "body" in snippet_info and snippet_info["body"]:
					if "text" in snippet_info["body"] and snippet_info["body"]["text"]:
						person["heading"] = person["heading"] + " " + snippet_info["body"]["text"]
						person["heading"] = person["heading"].strip()

			if all(map(lambda x: person[x] , ["linkedin_id", "first_name"] )):
				search_results.append(person)
		# print json.dumps(search_results, indent=4)
		return search_results
	
	def getCompanyCleanName(self, company):
		company_clean_name = re.sub(r'[^A-Za-z0-9 ]', ' ', company)
		company_clean_name = re.sub(r'\s+',' ', company_clean_name)
		company_clean_name = self.cln_obj.synonymsMatch(company_clean_name, True)
		return company_clean_name

	def repeatLinkedinSearch(self, name, output, linkedin_session, csrf_token, user_agent, first_call = 0):
		if first_call:
			search_phrase = name + ' ' + self.company_clean_name
			print " LinkedIn search phrase 2 (company_clean_name) >>>>",search_phrase
		else:
			search_phrase = name + ' ' + self.comp_strip_name
			print " LinkedIn search phrase 2 (comp_strip_name) >>>>",search_phrase
		results = self.getSearchResults(search_phrase, linkedin_session, csrf_token, user_agent)
		if results:
			output["linkedin"] = self.matchPerson(results, name)
		return output

	def searchPerson(self, name, linkedin_session, csrf_token, user_agent, go_on_linkedin, company, comp_strip_name):
		# linkedin_session, csrf_token, user_agent = self.loginLinkedin()
		result = {}
		if not go_on_linkedin:
			return result

		self.comp_strip_name = comp_strip_name.lower().strip()
		self.company_clean_name = self.getCompanyCleanName(company).lower().strip()
		
		output = {
			"name": name.title(),
			"company": company.title(),
			"twitter": "", 
			"linkedin": "",
			"source": ""
		}
		
		print "searching in agent3"
		result = self.agent3_obj.getAgent3Profile(output, name, company, comp_strip_name)
		if ("linkedin" not in result) or (not result["linkedin"]):
			print "searching in crunchbase ..."
			result = self.crunchbase(output, name, company)
		if ("linkedin" not in result) or (not result["linkedin"]):
			print "searching in discoverOrg ..."
			result = self.discoverSearch(output, name, company)
		if ("linkedin" not in result) or (not result["linkedin"]):
			print "searching in LinkedIn ..."
			result = self.linkedinSearch(output, name, company, linkedin_session, csrf_token, user_agent)
		# if not result["linkedin"]:
		# 	result = {}
		return result

	def randomWait(self):
		wait_time = random.uniform(1,4)
		print "wait time : ",wait_time
		time.sleep(wait_time)
		
if __name__ == '__main__':
	obj = GetHandles()
	name ="sachin bansal"
	company = "flipkart"
	session, csrf, user_agent = "","",""
	go_on_linkedin = True
	comp_strip_name = "flipkart"
	# name = raw_input("Name: ")
	# company = raw_input("Company: ")
	res = obj.searchPerson(name, session, csrf, user_agent, go_on_linkedin, company, comp_strip_name)
	print json.dumps(res,indent=4)
	# 
	# permalink = "mark-zuckerberg"
	# obj.getNews(permalink)
