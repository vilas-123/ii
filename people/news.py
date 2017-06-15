from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from datetime import timedelta
from bs4 import BeautifulSoup
from helper.cleaner import Cleaner
import json
import time
import traceback
import requests
import re
import datefinder
import datetime
from pprint import pprint
from common.get_proxy import GetProxyClass

class News():
	
	def __init__(self):
		self.proxy_dict = GetProxyClass().getProxy()
		self.cleaner_obj = Cleaner()
		# self.driver = webdriver.Chrome()
		self.to_check_date = datetime.datetime.strftime(datetime.datetime.now() - timedelta(days = 365), "%Y-%m-%d")

	def main(self, driver, company, name = ""):
		print "inside News"
		self.driver = driver
		output = []
		company = self.cleaner_obj.synonymsMatch(company, True)
		name = re.sub(r'[^a-z]', ' ', name.lower())
		name = " ".join([each for each in name.lower().strip().split() if len(each)>1])
		print "Name: ",name,"\tCompany: ", company
		if name:
			print "Getting news for Person"
			guardian_news = self.sortByDate(self.callGuardian(name))
		else:
			print "Getting news for Company"
			guardian_news = self.sortByDate(self.callGuardian(company))
		yahoo_news = self.sortByDate(self.callYahoo(name,company))
		ft_news = self.sortByDate(self.callFT(name, company))
		news_dict = { "guardian_news" : guardian_news,
					  "yahoo_news" : yahoo_news,
					  "ft_news" : ft_news
					}
		output = self.quaterFilteration(news_dict)[:5]
		# if not output:
		# 	print "inside Faroo"
			# output = self.farooNews(name, company)

		# if not output:
		# 	print "not found from first source"
		# 	output = self.fromSecondSource( name , company )
		return output

	def quaterFilteration(self, news_data):
		key_list = ["guardian_news","yahoo_news","ft_news"]
		result_list = []
		if not news_data.values():
			print "Sorry, no info available...!!!"
		else:
			for quarter in range(1,5):
				quarter_date = self.findDate(datetime.datetime.strftime(datetime.datetime.now() - timedelta(days = 90*quarter), "%Y-%m-%d"))
				for key in key_list:
					if key in news_data and news_data[key]:
						result_list = [each for each in news_data[key] if int(each['sort_date']) >= int(quarter_date)]
					if result_list:
						break
				if result_list:
					break
		# print json.dumps(result_list, indent = 4)
		return result_list

	def sortByDate(self, output):
		for each in output:
			date = re.sub(r'\b\d{1,2}:\d{1,2}\s(?:AM|PM)','',each["publish_date"])
			each["sort_date"] = self.findDate(date)
		output = sorted(output, key=lambda x: x["sort_date"], reverse=True)
		return output

	def authenticate(self, name, company, heading, decription):
		flag = False
		if name and company:
			# print "validating news for person name and company"
			to_check = heading.lower().strip() + " " + decription.lower().strip()
			to_check = to_check.strip()
			to_check = re.sub(r"'s\b", ' ', to_check)
			user_list = name.lower().strip().split()
			company_list = company.lower().strip().split()
			user_list.extend(company_list)
			# print user_list, "\n", to_check
			# raw_input('??')
			flag = all(map(lambda x: x in to_check, user_list))
		elif company:
			# print "validating news for company"
			to_check = heading.lower().strip()
			to_check = to_check.strip()
			to_check = re.sub(r"'s\b", ' ', to_check)
			company_name = company.lower().strip()
			if company_name in to_check:
				flag = True
		return flag

	def farooNews(self, name, company):
		query = name + " " + company
		url = "http://intelligentonlinetools.com/cgi-bin/g/faroo_news.cgi"
		output = []
		main_window = self.driver.current_window_handle
		self.driver.execute_script('''window.open("{}","_blank");'''.format(url))
		try:
			self.driver.set_page_load_timeout(10)
			print "loading news section.."
			print "after new tab: ",self.driver.window_handles
			self.driver.switch_to_window(self.driver.window_handles[1])
			WebDriverWait(self.driver, 5).until(EC.presence_of_element_located((By.XPATH,'/html/body/form/input[1]')))
			self.driver.find_element_by_xpath('/html/body/form/input[1]').send_keys(query)
			self.driver.find_element_by_xpath('/html/body/form/input[2]').click()
			time.sleep(2)
			html = self.driver.page_source
			output = self.processHTML(html, name, company)
		except Exception, e:
			print "Error: ", traceback.format_exc()
		self.driver.close()
		self.driver.switch_to_window(main_window)
		return output

	def processHTML(self, html, name, company):
		soup = BeautifulSoup(html,"lxml")
		table = soup.find("table")
		news_list = []
		if table:
			all_tr = table.find_all("tr")
			only_news = [ each for each in all_tr if each.find("a") ]
			for each in only_news:
				news = {
					"heading": "",
					"link":"",
					"publish_date":""
				}
				news["link"] = each.find("a")["href"]
				each.find("a").decompose()
				news["heading"] = each.text
				if company.lower().strip() in news["heading"].lower().strip() and name.lower().strip() in news["heading"].lower().strip():
					news_list.append(news)
		return news_list

	def fromSecondSource(self , name , company):
		company = self.cleaner_obj.synonymsMatch(company, True)
		output = []
		try:
			reqUrl = self.createNtQuery( name , company )
			# print "\n" + reqUrl + "\n"
			response = requests.get( reqUrl, proxies = self.proxy_dict)
			newsDict = json.loads(response.content)
			output = self.formatNews( newsDict, name , company )
		except Exception as e:
			print "Error: ", traceback.format_exc()
		return output

	def createNtQuery(self , name , company):
		requestUrl = ""
		url = "http://developer.nytimes.com/proxy/https/api.nytimes.com/svc/search/v2/articlesearch.json?"
		api_key = "api-key=5178a6a29d14400496ee0ce0a74f077e"
		query = "&q="

		nameList = name.split(" ")
		for word in nameList:
			query = query + word + "+"
		companyList = company.split(" ")
		for word in companyList:
			query = query + word + "+"
		query = query[:len(query)-1]
		requestUrl = url + api_key + query
		return requestUrl

	def formatNews(self , newsDict, name , company ):
		newsList = []
		if 'docs' in newsDict["response"]:
			for doc in newsDict["response"]["docs"]:
				news = {
						"heading" : "" ,
						"link" : "" ,
						"publish_date" : ""
						}
				if doc["web_url"]:
					news["link"] =  doc["web_url"]
				if doc["pub_date"]:
					news["publish_date"] = doc["pub_date"]
				if doc["headline"]["main"]:
					news["heading"] =  doc["headline"]["main"]
				if company.lower().strip() in news["heading"].lower().strip() and name.lower().strip() in news["heading"].lower().strip():
					newsList.append(news)
		return newsList

	def callGuardian(self, person_name, company_name=""):
		to_send = []
		try:
			guardian_resp = requests.get('https://content.guardianapis.com/search?q="{0}"&from-date={1}&page-size=50&api-key=45c351d4-086f-4b48-bba3-816b5a407260'.format(person_name, self.to_check_date), proxies = self.proxy_dict)
			if guardian_resp.content:
				news = json.loads(guardian_resp.content)
				# print json.dumps(news, indent = 4)
			if 'response' in news and 'results' in news['response'] and news['response']['results']:
				for news_val in news['response']['results']:
					source_dict = {}
					if 'webTitle' in news_val:
						source_dict['heading'] = news_val['webTitle']
					if 'webUrl' in news_val:
						source_dict['link'] = news_val['webUrl']
					if 'webPublicationDate' in news_val:
						source_dict['publish_date'] = news_val['webPublicationDate']
					if source_dict:
						source_dict['description'] = ""
					if self.authenticate(person_name, company_name,source_dict['heading'],source_dict['description']):
						to_send.append(source_dict)
			# print json.dumps(to_send, indent = 4)
		except Exception:
			print "error in callGuardian:", traceback.format_exc()
		return to_send

	def callFT(self, person_name, company_name=""):
		to_send = []
		try:
			params = { 'apiKey' : 'pja48yvdk64nxu6584428sj3'}
			headers = { 'Content-Type' : 'application/json' }
			queryString = person_name + ' ' + company_name
			queryString = queryString.strip()
			body = {
					"queryString" :  queryString + " AND lastPublishDateTime:>" + self.to_check_date + "T00:00:00Z",
					"resultContext" : {
					 "aspects" :[  "title","lifecycle","location","summary","editorial" ]
					}
					}
			FT_response = requests.post('http://api.ft.com/content/search/v1' ,json = body ,params = params ,headers = headers, proxies = self.proxy_dict)
			if FT_response.content:
				news = json.loads(FT_response.content)
			if 'results' in news and news['results'] and 'results' in news['results'][0]:
				# print json.dumps(news['results'][0]['results'], indent = 4)
				for news_val in news['results'][0]['results']:
					source_dict = {
						"description":""
					}
					if 'location' in news_val and news_val['location'] and 'uri' in news_val['location']:
						source_dict['link'] = news_val['location']['uri']
					if 'summary' in news_val and news_val['summary'] and 'excerpt' in news_val['summary']:
						source_dict['description'] = news_val['summary']['excerpt']
					if 'title' in news_val and news_val['title'] and 'title' in news_val['title']:
						source_dict['heading'] = news_val['title']['title']
					if 'lifecycle' in news_val and news_val['lifecycle'] and 'lastPublishDateTime' in news_val['lifecycle']:
						source_dict['publish_date'] = news_val['lifecycle']['lastPublishDateTime']
					if source_dict and self.authenticate(person_name, company_name,source_dict['heading'],source_dict['description']):
						to_send.append(source_dict)
		except Exception:
				print "error in callFT:", traceback.format_exc()
		# print json.dumps(to_send, indent = 4)
		return to_send

	def callYahoo(self, person_name, company_name):
		to_send = []
		try:
			url = "https://in.news.search.yahoo.com/search?p=%s"
			to_search = person_name + ' ' + company_name
			to_search = to_search.strip()
			resp = requests.get(url % to_search, proxies = self.proxy_dict)
			soup = BeautifulSoup(resp.content, 'lxml')
			to_extract = soup.find_all('div', {'class': 'compTitle'})
			for vals in to_extract:
				source_dict = {}
				if vals.find('h3', {'class': 'title'}) and vals.find('h3', {'class': 'title'}).find('a')['href']:
					source_dict['heading'] = vals.text
					source_dict['link'] = vals.find('h3', {'class': 'title'}).find('a')['href'] 
					if vals.find('div').find_all('span'):
						source_dict['publish_date'] = vals.find('div').find_all('span')[-1].text
					if vals.next_sibling:
						source_dict['description'] = vals.next_sibling.text
				if source_dict and self.authenticate(person_name, company_name,source_dict['heading'],source_dict['description']) and "publish_date" in source_dict and source_dict["publish_date"] :
					date = re.sub(r'\b\d{1,2}:\d{1,2}\s(?:AM|PM)','',source_dict["publish_date"])
					if int(self.findDate(date))>int(self.findDate(self.to_check_date)):
						to_send.append(source_dict)
		except Exception:
			print "error in callYahoo:", traceback.format_exc()
		# print json.dumps(to_send, indent = 4)
		return to_send	

	def findDate(self, query):
		query = query.split("T")[0]
		# print in findDate
		contains_numbers = re.search(r'\d', query)
		returnvalue = ""
		day = ""
		month = ""
		year = ""
		try:
			if contains_numbers:
				if ":" in query:
					query = query.replace(":","/")
				date_pattern = re.search(r'\b([0-9]{1,2})[\/|.|-|\s]([0-9]{1,2})[\/|.|-|\s]([0-9]{1,4})\b', query)
				if date_pattern:
					date_tuple = date_pattern.groups()
					day_number = int(date_tuple[0])
					year_number = date_tuple[2]
					if len(year_number)!=3:
						if day_number < 13:
							match = datefinder.find_dates(query)
							for i in match:
								month = i.day
								day = i.month
								year = i.year
						else:
							match = datefinder.find_dates(query)
							for i in match:
								day = i.day
								month = i.month
								year = i.year
				else:
					match = datefinder.find_dates(query)
					for i in match:
						day = i.day
						month = i.month
						year = i.year
				str_day, str_month, str_year = str(day), str(month), str(year)
				if len(str_day) == 1:
					str_day = "0" + str_day
				if len(str_month) == 1:
					str_month = "0" + str_month
				if day < 32 and month < 13:
					returnvalue = str_year + str_month + str_day
		except Exception as e:
			print "Error"
		return returnvalue

if __name__ == '__main__':
	obj = News()

	# print data
	output ={}
	while True:
		print "---"*20
		# name = raw_input("Name: ")
		company = raw_input("Company: ")
		# name = "tim cook"
		# company = "apple"
		driver = ""
		res = obj.main(driver, company)
		print json.dumps(res, indent=4)
		# raw_input("????")
