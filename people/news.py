from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import json
import time
from bs4 import BeautifulSoup
import traceback
from helper.cleaner import Cleaner
import requests

class News():
	
	def __init__(self):
		self.cleaner_obj = Cleaner()

	def main(self, name, company, driver):
		self.driver = driver
		output = []
		output = self.start(name, company)
		if not output:
			print "not found from first source"
			output = self.fromSecondSource( name , company )
		return output

	def start(self, name, company):
		company = self.cleaner_obj.synonymsMatch(company, True)
		query = name + " " + company
		url = "http://intelligentonlinetools.com/cgi-bin/g/faroo_news.cgi"
		output = []
		main_window = self.driver.current_window_handle
		self.driver.execute_script('''window.open("{}","_blank");'''.format(url))
		print "after new tab: ",self.driver.window_handles
		self.driver.switch_to_window(self.driver.window_handles[1])	
		try:
			WebDriverWait(self.driver, 5).until(EC.presence_of_element_located((By.XPATH,'/html/body/form/input[1]')))
			self.driver.find_element_by_xpath('/html/body/form/input[1]').send_keys(query)
			self.driver.find_element_by_xpath('/html/body/form/input[2]').click()
			time.sleep(2)
			html = self.driver.page_source
			self.driver.quit()
			output = self.processHTML(html)
		except Exception, e:
			print "Error: ", traceback.format_exc()
		self.driver.close()
		self.driver.switch_to_window(main_window)
		return output
	
	def processHTML(self, html):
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
				news_list.append(news)
		return news_list


	def fromSecondSource(self , name , company):
		output = []
		try:
			reqUrl = self.createNtQuery( name , company )
			# print "\n" + reqUrl + "\n"
			response = requests.get( reqUrl )
			newsDict = json.loads(response.content)
			output = self.formatNews( newsDict )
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


	def formatNews(self , newsDict ):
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
				if doc["headline"]["main"]:
					news["heading"] =  doc["headline"]["main"]
				if doc["pub_date"]:
					news["publish_date"] = doc["pub_date"]
				newsList.append(news)
		return newsList

if __name__ == '__main__':
	obj = News()
	# name = raw_input("Name: ")
	# company = raw_input("Company: ")
	name = "Rajesh Gopinathan"
	company = "tcs"
	res = obj.main(name, company)
	print json.dumps(res, indent=4)