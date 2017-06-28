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
import time
import re
from bs4 import BeautifulSoup
from common.get_proxy import GetProxyClass

class GetHandles(object):
	
	def __init__(self):
		self.cln_obj = Cleaner()
		self.proxy_dict = GetProxyClass().getProxy()
		self.user_key = "01dd73bcbbdfb9ae76af99f0e0a7a677"
		self.url = "https://api.crunchbase.com/v/3/odm-people"
		self.headers = {
			'User-Agent': 'Mozilla/5.0 (Windows; U; MSIE 9.0; Windows NT 9.0; en-US)'
		}
		
	def loginDiscover(self):
		auth = {
					"username":"neeraj.jain@tatacommunications.com",
					"password":"Insights@123",
					"_spring_security_remember_me":"true",
					"submit":"Login"
				}
		self.session = requests.Session()
		self.session.post("https://go.discoverydb.com/eui/api/authentication", params = auth, proxies = self.proxy_dict)
		
	def discoverSearch(self, name, company=""):
		name = name.encode('utf-8')
		company = company.encode('utf-8')
		output = {
			"name": name.title(),
			"company": company.title(),
			"twitter": "", 
			"linkedin": "",
			"source": "discoverorg"
		}
		try:
			name = name.lower().strip()
			company = company.lower().strip()
			self.loginDiscover()
			query = name + " " + company
			search_string = str("%2525 ".join(query.split())+"%2525").lower()
			result = self.session.get("https://go.discoverydb.com/eui/api/rest/search/quicksearch?searchString={}".format(search_string), proxies = self.proxy_dict)
			result_dict = json.loads(result.text)
			if "_embedded" in result_dict.keys():
				result_dict = result_dict["_embedded"]["quickSearchResultList"]
				output = self.discover(result_dict, name, company, output)
		except Exception:
			print "ERROR in Discover search ...\n",traceback.format_exc()
		self.session.close()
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

	def discover(self, result_dict, name, company, output):
		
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
						res = self.session.get(person_link, proxies = self.proxy_dict)
						res = res.json()
						if "linkedInUrl" in res and res["linkedInUrl"] and  not res["linkedInUrl"].startswith("Locked Content"):
							output["linkedin"] = res["linkedInUrl"]
						if "twitterHandle" in res and res["twitterHandle"] and  not res["twitterHandle"].startswith("Locked Content"):
							output["twitter"] = res["twitterHandle"]
						break
				else:
					if db_name == name:
						person_link = each["_links"]["self"]["href"]
						res = self.session.get(person_link, proxies = self.proxy_dict)
						res = res.json()
						if "linkedInUrl" in res and res["linkedInUrl"] and  not res["linkedInUrl"].startswith("Locked Content"):
							output["linkedin"] = res["linkedInUrl"]
						if "twitterHandle" in res and res["twitterHandle"] and  not res["twitterHandle"].startswith("Locked Content"):
							output["twitter"] = res["twitterHandle"]
						break
		return output
		
	def crunchbase(self, name, company=""):
		output = {
					"name": name.title(),
					"company": company.title(),
					"twitter": "", 
					"linkedin": "",
					"source": "crunchbase"
				}
		try:
			print "inside crunchbase"
			company = company.lower().strip()
			link = "https://api.crunchbase.com/v/3/odm-people?name={}&user_key=01dd73bcbbdfb9ae76af99f0e0a7a677".format(name.encode('utf-8'))
			res = requests.get(link, proxies = self.proxy_dict)
			data = res.json()["data"]["items"]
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
		print json.dumps(output, indent = 4)
		return output
	
	# def login(self,link):        
	# 	print "in login"
	# 	HOMEPAGE_URL = 'https://www.linkedin.com'
	# 	LOGIN_URL = 'https://www.linkedin.com/uas/login-submit'
	# 	print "getting content"
	# 	html = self.session.get(HOMEPAGE_URL).content
	# 	soup = BeautifulSoup(html,'lxml')
	# 	csrf = soup.find(id="loginCsrfParam-login")['value']
	# 	print "got content"
	# 	login_information = {
	# 		'session_key':'shashankdeshpande18@gmail.com',
	# 		'session_password':'testing',
	# 		# 'session_key':'rahul@lightinfosys.com',
	# 		# 'session_password':'UWLIGHT123',
	# 		'loginCsrfParam': csrf,
	# 	}
	# 	print "sending request"
	# 	res = self.session.post(LOGIN_URL, data=login_information, headers={'Connection':'close'})
	# 	print "logged in successfully!"
	# 	self.driver.get(HOMEPAGE_URL)
	# 	for c in self.session.cookies:
	# 		self.driver.add_cookie({'name': c.name, 'value': c.value, 'path': c.path, 'expiry': c.expires})
	# 	print "added cookies"
	# 	response = self.driver.get(link)

	def matchPerson(self, res_list, name):
		company = self.comp_strip_name
		res_list = res_list[:3]
		link = ""
		name = re.sub(r'[^A-Za-z0-9 ]', " ", name)
		name = re.sub(r'\s+', " ", name)
		name = name.split()
		name = [i.strip().lower() for i in name]
		name = [i for i in name if len(i)>1]
		
		company = company.split()
		company = [i.strip().lower() for i in company]
		
		for res in res_list:
			name_flag = False
			company_flag = False
			l_name = ""
			l_name = res.find("span",{"class":"name actor-name"})
			if l_name:
				l_name = l_name.text
				l_name = l_name.split()
				l_name = [i.strip().lower() for i in l_name]
			else:
				l_name = ""	
			
			if len(name) == 1 and name[0] in l_name:
				name_flag = True
			
			elif len(name) >= 2 and name[0] in l_name and name[1] in l_name:
				name_flag = True
			l_company = ""
			l_company = res.find("p",{"class":"subline-level-1"})
			if l_company:
				l_company = l_company.text
				l_company = l_company.split()
			
			l_company_2 = ""
			l_company_2 = res.find("p",{"class":"search-result__snippets"})
			if l_company_2:
				l_company_2 = l_company_2.text
				l_company_2 = l_company_2.split()
				l_company_2 = [i.strip().lower() for i in l_company_2]
				if not ("past" in l_company_2 or "past:" in l_company_2):
					l_company += l_company_2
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
				print "l_name: ", l_name
				print "l_company: ",l_company
				link = res.find("a")["href"]
				if link == '#':
					link = ""
				if link:
					if link.startswith('/in/'):
						link = link[4:]
						break
		return link

	def hitLinkedInSearch(self, search_phrase):
		results = ""
		try:
			self.driver.get("https://www.linkedin.com/")
			class_name = "nav-search-bar"
				
			WebDriverWait(self.driver, 35).until(EC.presence_of_element_located((By.CLASS_NAME, class_name)))
			div_tag = self.driver.find_element_by_class_name(class_name)
			
			search_box = div_tag.find_element_by_tag_name("input")
			search_box.send_keys(search_phrase)
			time.sleep(2)
			search_box.send_keys(Keys.ENTER)
			
			WebDriverWait(self.driver, 25).until(EC.presence_of_element_located((By.CLASS_NAME, "search-results-container")))
			search_result = self.driver.page_source
			search_result = search_result.encode("utf-8")
			soup = BeautifulSoup(search_result,'lxml')
			results = soup.find("ul", {"class":"results-list"})
		except Exception:
			print traceback.format_exc()
		return results

	def nameCleaner(self, name):
		name = re.sub(r'[^A-Za-z0-9 ]', " ", name)
		name = re.sub(r'\s+', " ", name)
		split_name = name.split()
		if split_name and len(split_name[0])>1 and len(split_name[-1])>1:
			split_name = [i.strip().lower() for i in split_name]
			split_name = [i for i in split_name if len(i)>1]
			name = " ".join(split_name)
		return name

	def linkedinSearch(self, name, company):
		# print "-------",company
		# print "-------",self.comp_strip_name
		output = {
				"name": name.title(),
				"company": company.title(),
				"twitter": "", 
				"linkedin": "",
				"source": "linkedin"
			}
		try:
			name = self.nameCleaner(name)
			search_phrase = name + ' ' + company
			search_phrase = search_phrase.strip()
			search_list = [ name + ' ' + self.company_clean_name, name + ' ' + self.comp_strip_name ]
			print "Search Phrases: ", search_list, search_phrase
			print " LinkedIn search phrase >>>>",search_phrase
			results = self.hitLinkedInSearch(search_phrase)
			# print "result :",results
			if results:
				print "found search results on linkedIn for ",search_phrase
				res_info = results.findAll("div", {"class":"search-result__info"})
				if res_info:
					output["linkedin"] = self.matchPerson(res_info, name)	
			elif not all(map(lambda x: x == search_phrase, search_list)):
				print "No result found"
				output = self.repeatLinkedinSearch(name, output, 1)
				if "linkedin" in output and not output["linkedin"] and not self.company_clean_name == self.comp_strip_name:
					output = self.repeatLinkedinSearch(name, output)

			if results and "linkedin" in output and not output["linkedin"] and not all(map(lambda x: x == search_phrase, search_list)):
				print "Results found but No match"
				output = self.repeatLinkedinSearch(name, output, 1)
				if "linkedin" in output and not output["linkedin"] and not self.company_clean_name == self.comp_strip_name:
					output = self.repeatLinkedinSearch(name, output)
		except Exception:
			print traceback.format_exc()
		self.driver.get("https://www.linkedin.com/")	
		return output
	
	def getCompanyCleanName(self, company):
		company_clean_name = re.sub(r'[^A-Za-z0-9 ]', ' ', company)
		company_clean_name = re.sub(r'\s+',' ', company_clean_name)
		company_clean_name = self.cln_obj.synonymsMatch(company_clean_name, True)
		return company_clean_name

	def repeatLinkedinSearch(self, name, output, first_call = 0):
		if first_call:
			search_phrase = name + ' ' + self.company_clean_name
			print " LinkedIn search phrase 2 (company_clean_name) >>>>",search_phrase
		else:
			search_phrase = name + ' ' + self.comp_strip_name
			print " LinkedIn search phrase 2 (comp_strip_name) >>>>",search_phrase
		wait_time = random.uniform(1.1,3.1)
		print "wait time : ",wait_time
		time.sleep(wait_time)
		results = self.hitLinkedInSearch(search_phrase)
		# print "result :",results
		if results:
			print "found search results on linkedIn for ",search_phrase
			res_info = results.findAll("div", {"class":"search-result__info"})
			if res_info:
				output["linkedin"] = self.matchPerson(res_info, name)
		return output

	def searchPerson(self, name, driver, go_on_linkedin, company, comp_strip_name):
		result = {}
		if not go_on_linkedin:
			return result
		
		self.driver = driver
		print "searching in crunchbase ..."
		self.comp_strip_name = comp_strip_name.lower().strip()
		self.company_clean_name = self.getCompanyCleanName(company).lower().strip()
		result = self.crunchbase(name, company)
		if ("linkedin" not in result) or (not result["linkedin"]):
			print "searching in discoverOrg ..."
			result = self.discoverSearch(name, company)
		if ("linkedin" not in result) or (not result["linkedin"]):
			print "searching in LinkedIn ..."
			result = self.linkedinSearch(name, company)
		# if not result["linkedin"]:
		# 	result = {}
		return result
			
		

	def getNews(self, permalink):
		news_url = "https://www.crunchbase.com/person/{}/feed.json?page=1&limit=25".format(permalink)
		print news_url
		res = requests.get(news_url, headers=self.headers, proxies = self.proxy_dict)
		print dir(res)
		print res.text
		
if __name__ == '__main__':
	obj = GetHandles()
	name ="mark sunday"
	company = "oracle"
	# name = raw_input("Name: ")
	# company = raw_input("Company: ")
	res = obj.discoverSearch(name, company)
	print json.dumps(res,indent=4)
	# 
	# permalink = "mark-zuckerberg"
	# obj.getNews(permalink)