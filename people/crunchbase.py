import json
import traceback
import requests
from selenium import webdriver
import time
from fake_useragent import UserAgent

class CrunchBase(object):
	
	def __init__(self):
		self.user_key = "01dd73bcbbdfb9ae76af99f0e0a7a677"
		self.url = "https://api.crunchbase.com/v/3/odm-people"
		self.headers = {
			'User-Agent': 'Mozilla/5.0 (Windows; U; MSIE 9.0; Windows NT 9.0; en-US)'
		}
		
	def getInfo(self, name, company=""):
		company = company.lower().strip()
		link = "https://api.crunchbase.com/v/3/odm-people?name={}&user_key=01dd73bcbbdfb9ae76af99f0e0a7a677".format(name)
		res = requests.get(link)
		data = res.json()["data"]["items"]
		output = {
			"name": name.title(),
			"company": company.title(),
			"twitter": "", 
			"linkedin": "",
		}
		if data:
			for each in data:
				if each["type"] == "Person" and each["properties"] and each["properties"]["organization_name"]:
					company_db_name = each["properties"]["organization_name"].lower().strip()
					if company:
						if company_db_name == company:
							if each["properties"]["twitter_url"]:
								output["twitter"] = each["properties"]["twitter_url"]
							if each["properties"]["linkedin_url"]:
								output["linkedin"] = each["properties"]["linkedin_url"]
							permalink = each["properties"]["permalink"]
							# user["news"] = self.getNews(permalink)
							break
					else:
						print "in else"
						output["company"] = each["properties"]["organization_name"]
						if each["properties"]["twitter_url"]:
							output["twitter"] = each["properties"]["twitter_url"]
						if each["properties"]["linkedin_url"]:
							output["linkedin"] = each["properties"]["linkedin_url"]
						break
		return output

	def getNews(self, permalink):
		news_url = "https://www.crunchbase.com/person/{}/feed.json?page=1&limit=25".format(permalink)
		print news_url
		res = requests.get(news_url, headers=self.headers)
		print dir(res)
		print res.text
		
if __name__ == '__main__':
	obj = CrunchBase()
	name ="mark sunday"
	company = "oracle corporation"
	# name = raw_input("Name: ")
	# company = raw_input("Company: ")
	res = obj.getInfo(name)
	print json.dumps(res,indent=4)
	# 
	# permalink = "mark-zuckerberg"
	# obj.getNews(permalink)