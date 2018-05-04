import json, time, re
import requests
from bs4 import BeautifulSoup
import traceback
from helper.cleaner import Cleaner
from common.get_proxy import GetProxyClass
from copy import deepcopy
from datetime import datetime
from dateutil.relativedelta import relativedelta
# from selenium import webdriver
# from selenium.webdriver.common.keys import Keys
# from selenium.webdriver.common.by import By
# from selenium.webdriver.support.ui import WebDriverWait
# from selenium.webdriver.support import expected_conditions as EC
# from selenium.common.exceptions import NoSuchElementException
# from selenium.webdriver.chrome.options import Options
# from selenium.webdriver import Chrome

class Bloomberg(object):
	
	def __init__(self):
		self.proxy_dict = GetProxyClass().getProxy()
		self.cleaner_obj = Cleaner()
		self.month_dict = {"1":"Jan","2":"Feb","3":"Mar","4":"Apr","5":"May","6":"Jun","7":"Jul","8":"Aug","9":"Sep","10":"Oct","11":"Nov","12":"Dec"}
		# self.url = "https://www.bloomberg.com/asia"
		# self.chrome_options = Options()
		# self.chrome_options.add_argument('--dns-prefetch-disable')
		# self.driver = Chrome()

	def getInfoByID(self, id):
		output = {}
		user_info = {
				"profile":{"name":"", "company":"","exec_summary":"", "influencer":0, "position":"", "img_url":""},
				"contact":{ "website":[], "twitter_id":[], "email":[], "linkedin":""},
				"education":[],
				"experience":[],
				"skills" : [],
				"twitter_details": {},
				"membership":[],
				"publications": [],
				"honors":[],
				"company_overview": {},
				"existing_customer": False
			}
		try:
			if id.strip():
				user_link = "https://www.bloomberg.com/profiles/people"+str(id)
				user_info = self.get_info(user_link, user_info)
			if self.resultExists(user_info):
				output = user_info
		except Exception:
			print "Error in getInfoByID: \n", traceback.format_exc()
		return output

	def start(self, name, company, default_output):
		print "inside bloomberg"
		mongo_company = company
		output = {}
		user_link = ""
		user_info = deepcopy(default_output)
		query = name
		company =  self.cleaner_obj.synonymsMatch(company, True)
		bloomberg_url = "https://search.bloomberg.com/lookup.json"
		payload = {
			"types":"Person",
			"group_size":20,
			"fields":"name,slug,ticker_symbol,url,organization,title,primary_site",
			"query":name,
		}
		try:
			res = requests.get(bloomberg_url, params = payload, proxies = self.proxy_dict)
			# print dir(res)
			if "json" in dir(res):
				search_res = res.json()
				if search_res:
					user_link = self.validateResult(name, company, search_res)
			if user_link:
				print "Getting..", user_link
				user_info = self.get_info(user_link, user_info)
			else:
				print "Not found any match"
			if self.resultExists(user_info):
				output['name'] = name
				output['company'] = mongo_company
				output['info'] = user_info
		except Exception:
			print "Error in bloomberg: \n", traceback.format_exc()
		return output

	def validateResult(self, name, company, search_res):
		# print "inside validateResult"
		data = {}
		link = ""
		name_list = name.strip().lower().split()
		company_list = company.strip().lower().split()
		if len(search_res)>0:
			data = search_res[0]
		if data and "results" in data and data["results"]:
			results = data["results"]
			for each in results:
				res_name_list = each["name"].strip().lower().split()
				res_company_list = each["organization"].strip().lower().split()
				if any(map(lambda x : x in res_name_list, name_list)) and any(map(lambda x : x in res_company_list, company_list)):
					link = each["url"]
					break
		return link

	# def start(self, name,company, driver, sample_output):
	# 	user_info = sample_output
	# 	output = {}
	# 	query = name
	# 	# self.driver = driver
	# 	main_window = self.driver.current_window_handle
	# 	
	# 	# self.driver.maximize_window()
	# 	# self.driver.get(self.url)
	# 	try:
	# 		self.driver.execute_script('''window.open("{}","_blank");'''.format(self.url))
	# 		self.driver.set_page_load_timeout(50)
	# 		print "loading bloomberg.."
	# 		print "after new tab: ",self.driver.window_handles
	# 		self.driver.switch_to_window(self.driver.window_handles[1])
	# 		try:
	# 			if self.check_exists_by_id("closeChromeTout"):
	# 				self.driver.find_element_by_id('closeChromeTout').click()
	# 		except Exception:
	# 			print "pop-up is absent"
	# 
	# 		WebDriverWait(self.driver, 10).until(EC.presence_of_element_located((By.XPATH,'//*[@id="bb-nav"]/div[1]/div/span')))
	# 		search = self.driver.find_element_by_xpath('//*[@id="bb-nav"]/div[1]/div/span')
	# 		search.click()
	# 		# search.send_keys(Keys.ENTER)
	# 		WebDriverWait(self.driver, 10).until(EC.presence_of_element_located((By.XPATH,'//*[@id="bb-nav"]/div[1]/div/div[5]/form/input')))
	# 		searchbox = self.driver.find_element_by_xpath('//*[@id="bb-nav"]/div[1]/div/div[5]/form/input')
	# 		searchbox.send_keys(name[:-1])
	# 		time.sleep(1)
	# 		searchbox.send_keys(Keys.SPACE)
	# 		time.sleep(1)
	# 		searchbox.send_keys(Keys.BACKSPACE)
	# 		searchbox.send_keys(name[-1])
	# 		time.sleep(2)
	# 		# suggestion = self.driver.find_element_by_xpath('//*[@id="bb-nav"]/div[1]/div/div[5]/div/div/bb-search-suggestions/section')
	# 		WebDriverWait(self.driver, 10).until(EC.presence_of_element_located((By.XPATH,'//*[@id="bb-nav"]/div[1]/div/div[5]/div/div/bb-search-suggestions/section/div/section[3]')))		
	# 		if self.check_exists_by_xpath('//*[@id="bb-nav"]/div[1]/div/div[5]/div/div/bb-search-suggestions/section/div/section[3]'):
	# 			people_section = self.driver.find_element_by_xpath('//*[@id="bb-nav"]/div[1]/div/div[5]/div/div/bb-search-suggestions/section/div/section[3]')
	# 			if people_section.find_element_by_tag_name("ul"):
	# 				person_list = people_section.find_elements_by_tag_name("li")
	# 				for each in person_list:
	# 					# if each.text.strip().lower().strip() == name.lower().strip():
	# 					link = each.find_element_by_tag_name("a").get_attribute("href")
	# 					user_info = self.get_info(link, user_info)
	# 		
	# 		if self.resultExists(user_info):
	# 			output['name'] = name
	# 			output['company'] = company
	# 			output['info'] = user_info
	# 	except Exception:
	# 		print "ERROR in bloomberg: \n", traceback.format_exc()
	# 	self.driver.close()
	# 	self.driver.switch_to_window(main_window)
	# 	return output

	def get_info(self, link, user_info):
		res = requests.get(link, proxies = self.proxy_dict)
		html = res.content
		soup = BeautifulSoup(html, 'lxml')
		profile = soup.find("div",{"class":"header"})
		experience = soup.find("div",{"class":"markets_module bio_career"})
		education = soup.find("div",{"class":"markets_module personal_info"})
		# corporate_info = soup.find("div",{"class":"markets_module corporate_info"})
		membership = soup.find("div",{"class":"markets_module bio_membership"})
		honors = soup.find("div", {"class":"awards"})
		publications = soup.find("div", {"class":"publications"})
		if profile:
			print "in profile"
			user_info = self.getProfile(profile, user_info)
		if experience:
			print "in experience"
			user_info = self.getExp(experience, user_info)
		if education:
			print "in education"
			user_info = self.getEducation(education, user_info)
		# if corporate_info:
		# 	print "in corporate info"
		# 	user_info = self.getCorpInfo(corporate_info, user_info)
		if membership:
			print "in membership"
			user_info = self.getMembership(membership, user_info)
		if honors:
			print "in honors"
			user_info = self.getHonors(honors, user_info)
		if publications:
			print "in publications"
			user_info = self.getPublications(publications, user_info)
		return user_info

	def getProfile(self, profile, user_info):
		person = user_info["profile"]
		if profile.find("h1") and profile.find("h1").text.strip():
			person["name"] =  profile.find("h1").text.strip()
		if profile.find("h2") and profile.find("h2").text.strip():	
			person["position"] = profile.find("h2").text.strip()
		if profile.find("a") and profile.find("a").text.strip():	
			person["company"] = profile.find("a").text.strip()
		user_info["profile"] = person
		return user_info

	def getExp(self, experience, user_info):
		exp_info = experience.find_all("li")
		for each in exp_info:
			exp = {"period":"", "year":"", "company":""}
			exp["position"] = each.find("span").text.strip()
			each.find("span").decompose()
			exp_details = each.find("span").text.strip().split(",")
			date_found = re.search(r'(\b\d{4}\b|PRESENT)', exp_details[-1].strip() )
			if date_found and exp_details:
				date_query = exp_details[-1]
				exp["year"] = self.dateFormatChanger(date_query)
			exp["company"] = ",".join([i for i in exp_details if not re.search(r'(\b\d{4}\b|PRESENT)',i.strip())])
			if exp["year"]:
				exp["period"] = self.getPeriodDiff( exp["year"] )
				user_info["experience"].append(exp)
		return user_info

	def getEducation(self, education, user_info):
		edu_info = education.find_all("li")
		for each in edu_info:
			edu = {}
			edu["specialization"] = ""
			edu["institute"] = each.find("span").text.strip()
			each.find("span").decompose()
			edu_details = each.find("span").text.strip().split(",")
			edu["degree"] = ",".join([i for i in edu_details if not re.search(r'\b\d{4}\b',i.strip())])
			edu["year"] = " ".join([i for i in edu_details if re.search(r'\b\d{4}\b',i.strip())])
			user_info["education"].append(edu)
		return user_info

	# def getCorpInfo(self, corporate_info, user_info):
	# 	address = corporate_info.find("div",{"class":"address"})
	# 	phone = corporate_info.find("div",{"class":"phone"})
	# 	fax = corporate_info.find("div",{"class":"fax"})
	# 	website = corporate_info.find("div",{"class":"website"})
	# 	if address:
	# 		user_info["corporate_info"]["address"] = " ".join([each.text.strip() for each in address.find_all("div")])
	# 	if phone and phone.find("a"):
	# 		user_info["corporate_info"]["phone"] = phone.find("a").text.strip()
	# 	if fax and fax.find("a"):
	# 		user_info["corporate_info"]["fax"] = fax.find("a").text.strip()
	# 	if website and website.find("a"):
	# 		user_info["corporate_info"]["website"] = website.find("a")["href"]
	# 	return user_info

	def getMembership(self, membership, user_info):
		section = membership.find("div",{"class":"board_memberships"})
		if section:
			membership_info = section.find_all("li")
			for each in membership_info:
				member = {}
				member["company"] = each.find("span").text.strip()
				each.find("span").decompose()
				member_details = each.find("span").text.strip().split(",")
				member["year"] = " ".join([i for i in member_details if re.search(r'(\b\d{4}\b|PRESENT)',i.strip())])
				member["position"] = ",".join([i for i in member_details if not re.search(r'(\b\d{4}\b|PRESENT)',i.strip())])
				member["period"] = ""
				user_info["membership"].append(member)
		return user_info

	def getHonors(self, honors, user_info):
		honors_info = honors.find_all("li")
		for each in honors_info:
			awards = {}
			award_details  = each.text.strip().split(",")
			award_year = " ".join([i for i in award_details if re.search(r'\b\d{4}\b',i.strip())])
			award_details = [ i.title() for i in award_details[:len(award_details)-1] if not i.lower().strip().startswith("award")]
			award_details = ",".join(award_details)
			awards["title"] = award_details
			awards["date"] = award_year
			awards["description"] = ""
			user_info["honors"].append(awards)
		return user_info

	def getPublications(self, publications, user_info):
		pub_info = publications.find_all("li")
		for each in pub_info:
			pub = {}
			pub["title"] = each.find("span").text.strip()
			each.find("span").decompose()
			pub_details = each.find("span").text.strip().split(",")
			pub["date"] = " ".join([i for i in pub_details if re.search(r'\b\d{4}\b',i.strip())])
			pub["publisher"] = ",".join([i for i in pub_details if not re.search(r'\b\d{4}\b',i.strip())])
			pub["link"] = ""
			user_info["publications"].append(pub)
		return user_info

	def dateFormatChanger(self, date_query):
		output = ""
		match = []
		date_query = date_query.replace("-"," - ").replace("PRESENT", "Present")
		final = []
		dates = date_query.split(" - ")
		if dates:
			for date in dates:
				if "/" in date:
					match = date.split("/")
					month_num = match[0].split("/")[0].strip()
					date = re.sub(r'(.*)(?=\d{4})',self.month_dict[month_num] + " ", date)
				final.append(date)
		date_query = " - ".join(final)
		if "-" in date_query:
			output = date_query
		return output

	def getPeriodDiff(self, period):
		period_diff = ""
		period = period.lower()
		if not "unknown" in period:
			period = period.split("-")
			period = [ i.strip() for i in period ]
			date_type_list = ["startDate","endDate"]
			period_dict = { date_type: period[ date_type_list.index(date_type) ] for date_type in date_type_list }
			period_dict = { k: v for k,v in period_dict.items() if v != "present" }
			datetime_dict = {}
			for date_type in date_type_list:
				if date_type in period_dict and period_dict[date_type]:
					month, year = 1, 0
					date = period_dict[date_type]
					date = date.title()
					yr_match = re.findall(r'\d{4}',date)
					if yr_match:
						year = int(yr_match[0])
					mos_match = re.findall(r'|'.join(self.month_dict.values()),date)
					if mos_match:
						rev_month_dict = dict((v, k) for k, v in self.month_dict.iteritems())
						month = int( rev_month_dict[ mos_match[0] ] )
					if year:
						datetime_dict[date_type] = datetime(year, month, 1,0,0)
			if all(map(lambda x: x in datetime_dict, date_type_list)):
				period_diff = self.stringifyPeriod( datetime_dict["startDate"], datetime_dict["endDate"])
			elif "startDate" in datetime_dict and "endDate" not in datetime_dict:
				current_date = datetime.now()
				period_diff = self.stringifyPeriod( datetime_dict["startDate"], current_date)
		return period_diff

	def stringifyPeriod(self, start_date, end_date):
		stringify_period = ""
		diff = relativedelta(end_date, start_date)
		yrs = diff.years
		mos = diff.months
		if yrs and mos:
			stringify_period = str(yrs) + " yrs " + str(mos) + " mos"
		elif yrs:
			stringify_period = str(yrs) + " yrs"
		elif mos:
			stringify_period = str(mos) + " mos"
		return stringify_period

	def check_exists_by_tag_name(self, tag_name):
		try:
			self.driver.find_element_by_tag_name(tag_name)
		except NoSuchElementException:
			return False
		return True
	
	def check_exists_by_xpath(self, xpath):
		try:
			self.driver.find_element_by_xpath(xpath)
		except NoSuchElementException:
			return False
		return True

	def check_exists_by_id(self, id):
		try:
			self.driver.find_element_by_id(id)
		except NoSuchElementException:
			return False
		return True
	
	def resultExists(self, final_result):
		result = deepcopy(final_result)
		result["profile"] = {key: result["profile"][key] for key in result["profile"] if key in ["exec_summary"]}
		result["contact"] = {key: result["contact"][key] for key in result["contact"] if key in ["twitter_id"]}
		if "interests" in result:
			del result["interests"]
		flag = False
		for topic in result:
			if isinstance(result[topic], dict):
				for each in result[topic]:
					if result[topic][each]:
						flag = True
						break
				if flag:
					break
			else:
				if result[topic]:
					flag = True
					break
		return flag

if __name__ == '__main__':
	obj = Bloomberg()
	name = "dieter zetsche"
	company = "daimler"
	default_output = {
			"profile":{"name":"", "company":"","exec_summary":"", "influencer":0, "position":"", "img_url":""},
			"contact":{ "website":[], "twitter_id":[], "email":"", "linkedin":""},
			"education":[],
			"experience":[],
			"skills" : [],
			"twitter_details": {},
			"membership":[],
			"publications": [],
			"honors":[],
			"interests":{"influencers":[],"companies":[],"groups":[],"schools":[]},
			"company_overview": {},
			"existing_customer": False
		}
	# while True:
	# 	name = raw_input("Name: ")
	# 	company = raw_input("Company: ")
	# 	res = {}
	# res = obj.start(name,company, default_output)
	# res = obj.dateFormatChanger("present")
	res = obj.getInfoByID("/1983575-marc-r-benioff")
	print json.dumps(res, indent=4)