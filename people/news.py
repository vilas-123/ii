from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import json
import time
from bs4 import BeautifulSoup
import traceback

class News():
	
	def __init__(self):
		pass
	
	def start(self, name, company):
		query = name + " " + company
		url = "http://intelligentonlinetools.com/cgi-bin/g/faroo_news.cgi"
		output = []
		try:
			driver = webdriver.Chrome()
			driver.get(url)
			WebDriverWait(driver, 5).until(EC.presence_of_element_located((By.XPATH,'/html/body/form/input[1]')))
			driver.find_element_by_xpath('/html/body/form/input[1]').send_keys(query)
			driver.find_element_by_xpath('/html/body/form/input[2]').click()
			time.sleep(2)
			html = driver.page_source
			driver.quit()
			output = self.processHTML(html)
		except Exception, e:
			print "Error: ", traceback.format_exc()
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
					"link":""
				}
				news["link"] = each.find("a")["href"]
				each.find("a").decompose()
				news["heading"] = each.text
				news_list.append(news)
		return news_list

if __name__ == '__main__':
	obj = News()
	name = raw_input("Name: ")
	company = raw_input("Company: ")
	res = obj.start(name, company)
	print json.dumps(res, indent=4)