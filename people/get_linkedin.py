import json
import traceback
import requests
from selenium import webdriver
import time
import re

class GetHandles(object):
	
	def __init__(self):
		self.user_key = "01dd73bcbbdfb9ae76af99f0e0a7a677"
		self.url = "https://api.crunchbase.com/v/3/odm-people"
		self.headers = {
			'User-Agent': 'Mozilla/5.0 (Windows; U; MSIE 9.0; Windows NT 9.0; en-US)'
		}
		
	def loginDiscover(self):
		auth = {
					"username":"neeraj.jain@tatacommunications.com",
					"password":"Tata@123",
					"_spring_security_remember_me":"true",
					"submit":"Login"
				}
		self.session = requests.Session()
		self.session.post("https://go.discoverydb.com/eui/api/authentication", params = auth)
		
	def discoverSearch(self, name, company=""):
		output = {
			"name": name.title(),
			"company": company.title(),
			"twitter": "", 
			"linkedin": "",
		}
		try:
			name = name.lower().strip()
			company = company.lower().strip()
			self.loginDiscover()
			query = name + " " + company
			search_string = str("%2525 ".join(query.split())+"%2525").lower()
			result = self.session.get("https://go.discoverydb.com/eui/api/rest/search/quicksearch?searchString={}".format(search_string))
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
		
		if company_list[0] in db_company_list or db_company_list[0] in company_list:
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
						res = self.session.get(person_link)
						res = res.json()
						if "linkedInUrl" in res and res["linkedInUrl"] and  not res["linkedInUrl"].startswith("Locked Content"):
							output["linkedin"] = res["linkedInUrl"]
						if "twitterHandle" in res and res["twitterHandle"] and  not res["twitterHandle"].startswith("Locked Content"):
							output["twitter"] = res["twitterHandle"]
						break
				else:
					if db_name == name:
						person_link = each["_links"]["self"]["href"]
						res = self.session.get(person_link)
						res = res.json()
						if "linkedInUrl" in res and res["linkedInUrl"] and  not res["linkedInUrl"].startswith("Locked Content"):
							output["linkedin"] = res["linkedInUrl"]
						if "twitterHandle" in res and res["twitterHandle"] and  not res["twitterHandle"].startswith("Locked Content"):
							output["twitter"] = res["twitterHandle"]
						break
		return output
		
	def crunchbase(self, name, company=""):
		print "inside crunchbase"
		company = company.lower().strip()
		link = "https://api.crunchbase.com/v/3/odm-people?name={}&user_key=01dd73bcbbdfb9ae76af99f0e0a7a677".format(name)
		output = {
				"name": name.title(),
				"company": company.title(),
				"twitter": "", 
				"linkedin": "",
			}
		try:
			res = requests.get(link)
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

	def searchPerson(self, name, driver, company="", ):
		self.driver = driver
		print "searching in crunchbase ..."
		result = self.crunchbase(name, company)
		if ("linkedin" not in result) or (not result["linkedin"]):
			print "searching in discoverOrg ..."
			result = self.discoverSearch(name, company)
		
		if not result["linkedin"]:
			result = {}
		return result
			
		

	def getNews(self, permalink):
		news_url = "https://www.crunchbase.com/person/{}/feed.json?page=1&limit=25".format(permalink)
		print news_url
		res = requests.get(news_url, headers=self.headers)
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