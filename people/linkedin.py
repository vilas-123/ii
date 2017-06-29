import json
import traceback
import requests
from bs4 import BeautifulSoup, Tag, NavigableString
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import NoSuchElementException
from selenium.common.exceptions import TimeoutException
import selenium.common.exceptions as selenium_exception
import time
import codecs
import re
import traceback
from common.get_proxy import GetProxyClass
from copy import deepcopy

class Linkedin(object):

	def __init__(self):
		self.proxy_dict = GetProxyClass().getProxy()
		# self.session = requests.session()
		# self.driver = webdriver.Chrome()
		# self.headers = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.81 Safari/537.36'}
		
	
	# def login(self,link):
	# 	print "in login"
	# 	HOMEPAGE_URL = 'https://www.linkedin.com'
	# 	LOGIN_URL = 'https://www.linkedin.com/uas/login-submit'
	# 	print "getting content"
	# 	html = self.session.get(HOMEPAGE_URL, proxies = self.proxy_dict).content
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
	# 	self.driver.get(link)
	# 	for c in self.session.cookies:
	# 		self.driver.add_cookie({'name': c.name, 'value': c.value, 'path': c.path, 'expiry': c.expires})
	# 	print "added cookies"
		
	def check_exists_by_class_name(self, classname):
		try:
			self.driver.find_element_by_class_name(classname)
		except NoSuchElementException:
			return False
		return True
			
	def clickSeeMore(self, class_name):
		print "expanding.. ", class_name
		try:
			WebDriverWait(self.driver, 5).until(EC.presence_of_element_located((By.CLASS_NAME, class_name)))
			section = self.driver.find_element_by_class_name(class_name)
			if class_name == "pv-top-card-section__rich-content":
				section_button = section.find_elements_by_tag_name("button")
				# # abc = section_button.find_element_by_tag_name("span")
				# print "2"
				# # abc.click()
				# section_button.send_keys(Keys.ENTER)
				# print "3"
				for each in section_button:
					try:
						each.send_keys(Keys.ENTER)
					except selenium_exception.ElementNotVisibleException:
						print "button is invisible"
			else:
				section_button = section.find_element_by_tag_name("button")
				section_button.send_keys(Keys.ENTER)
			
		except (selenium_exception.ElementNotVisibleException, TimeoutException, selenium_exception.WebDriverException) as e:
			print "Exception Occured : ",e

	def getKeyPoepleInfo(self, link, name , driver):
		output = {}
		user_info = {
				"profile":{"name":"", "company":"","exec_summary":"", "influencer":0, "position":"", "img_url":""},
				"contact":{ "website":[], "twitter_id":[], "email":"", "linkedin_id":""},
				"education":[],
				"experience":[],
				"skills" : [],
				"twitter_details": {},
				"membership":[],
				"company_overview": {},
				"existing_customer": False
			}
		try:
			self.driver = driver
			#-----------login for testing------------
			# self.driver.maximize_window()
			# self.driver.get("https://www.linkedin.com/")
			# WebDriverWait(self.driver, 10).until(EC.presence_of_element_located((By.XPATH,'//*[@id="application-body"]')))
			# self.driver.find_element_by_xpath('//*[@id="login-email"]').send_keys("shashankdeshpande18@gmail.com")
			# self.driver.find_element_by_xpath('//*[@id="login-password"]').send_keys("testing")
			# self.driver.find_element_by_xpath('//*[@id="login-submit"]').click()
			# ----------login ends ------------------
			if link and name:
				if link.startswith("www"):
					link = "https://" + link
				
				if not link.startswith("http"):
					link = "https://www.linkedin.com/in/" + link
				print "found linkedIn handle going on linkedIn ..."
				print "Opening... ", link
				self.driver.get(link)
				WebDriverWait(self.driver, 100).until(EC.presence_of_element_located((By.XPATH,'//*[@id="profile-content"]/div')))
				self.clickSeeMore('pv-contact-info')
				self.clickSeeMore("pv-top-card-section__rich-content")
				
				# self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
				self.driver.find_element_by_xpath('//body').send_keys(Keys.PAGE_DOWN)
				self.driver.find_element_by_xpath('//body').send_keys(Keys.PAGE_DOWN)
				self.driver.find_element_by_xpath('//body').send_keys(Keys.PAGE_DOWN)
				self.driver.find_element_by_xpath('//body').send_keys(Keys.CONTROL+Keys.END)
				time.sleep(4)
				
				self.clickSeeMore("experience-section")
				self.clickSeeMore("education-section")
				self.clickSeeMore("pv-featured-skills-section")
				if self.check_exists_by_class_name("pv-accomplishments-section"):
					user_info = self.getAccomplishments(user_info)
				# html = driver.find_element_by_xpath('//*[@id="profile-content"]/div').get_attribute('innerHTML')
				html = self.driver.page_source
				html = html.encode("utf-8")
				user_info = self.htmlParser(html, user_info)
				# self.driver.quit()
				# print json.dumps(user_info, indent=4)
				if user_info["experience"]:
					user_info["membership"] = self.getMembership(user_info["experience"])
				if self.resultExists(user_info):
					output['name'] = name
					output['info'] = user_info
				self.driver.get("https://www.linkedin.com/")
				self.driver.close
				print "driver closed"
		except Exception:
			print "Error in LinkedIn: \n", traceback.format_exc()
		return json.dumps(output)



	def getInfo(self,link, driver, name, company, default_output):
		self.driver = driver
		output = {}
		try:
			#-----------login for testing------------
			# self.driver.get("https://www.linkedin.com/")
			# WebDriverWait(self.driver, 10).until(EC.presence_of_element_located((By.XPATH,'//*[@id="application-body"]')))
			# self.driver.find_element_by_xpath('//*[@id="login-email"]').send_keys("shashankdeshpande18@gmail.com")
			# self.driver.find_element_by_xpath('//*[@id="login-password"]').send_keys("testing")
			# self.driver.find_element_by_xpath('//*[@id="login-submit"]').click()
			#-----------login ends -------------------
			print "Opening... ", link
			self.driver.get(link)
			user_info = deepcopy(default_output)
			WebDriverWait(self.driver, 25).until(EC.presence_of_element_located((By.XPATH,'//*[@id="profile-content"]/div')))
			current_url = self.driver.current_url
			# print "Current url: ", current_url
			if not re.search(r'\/unavailable\/', current_url):
				self.clickSeeMore('pv-contact-info')
				self.clickSeeMore("pv-top-card-section__rich-content")
	
				# self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
				self.driver.find_element_by_xpath('//body').send_keys(Keys.PAGE_DOWN)
				self.driver.find_element_by_xpath('//body').send_keys(Keys.PAGE_DOWN)
				self.driver.find_element_by_xpath('//body').send_keys(Keys.PAGE_DOWN)
				self.driver.find_element_by_xpath('//body').send_keys(Keys.CONTROL+Keys.END)
				time.sleep(4)
	
				self.clickSeeMore("experience-section")
				self.clickSeeMore("education-section")
				self.clickSeeMore("pv-featured-skills-section")
	
				if self.check_exists_by_class_name("pv-accomplishments-section"):
					user_info = self.getAccomplishments(user_info)

				# html = driver.find_element_by_xpath('//*[@id="profile-content"]/div').get_attribute('innerHTML')
				html = self.driver.page_source
				html = html.encode("utf-8")
				user_info = self.htmlParser(html, user_info)

				if self.check_exists_by_class_name("pv-interests-section"):
					user_info = self.getInterests(user_info)

				# self.driver.quit()
				# print json.dumps(user_info, indent=4)
				if user_info["experience"]:
					user_info["membership"].extend(self.getMembership(user_info["experience"]))
				if self.resultExists(user_info):
					output['name'] = name
					if company:
						output['company'] = company
					else:
						output['company'] = user_info["profile"]["company"]
					output['info'] = user_info
		except Exception as e:
			print "Error in Linkedin: \n", traceback.format_exc()
		self.driver.get("https://www.linkedin.com/")
		return output
		
		
	

	def htmlParser(self, html, user_info):
		soup = BeautifulSoup(html,'lxml')
		profile = soup.find("div",{"class":"pv-top-card-section__body"})
		contact = soup.find("div",{"class":"pv-profile-section__section-info section-info"})
		experience = soup.find("section",{"class":"pv-profile-section experience-section ember-view"})
		education = soup.find("section",{"class":"pv-profile-section education-section ember-view"})
		skills = soup.find("section",{"class":"pv-profile-section artdeco-container-card pv-featured-skills-section ember-view"})
		image = soup.find("div",{"class":"pv-top-card-section__header"})
		if profile:
			print "in profile"
			user_info = self.getProfile(profile, user_info)
		if contact:
			print "in contact"
			user_info = self.getContact(contact, user_info)
		if experience:
			print "in experience"
			user_info = self.getExp(experience, user_info)
		if education:
			print "in education"
			user_info = self.getEducation(education, user_info)
		if skills:
			print "in skills"
			user_info = self.getSkills(skills, user_info)
		if image:
			img_details =image.find("img")
			if img_details and img_details["src"].startswith("http"):
				user_info["profile"]["img_url"] = img_details["src"]
		return user_info
	
	def getProfile(self, profile, user_info):
		person = user_info["profile"]
		person['name'] = profile.find("h1").text.strip()
		person['position'] = profile.find("h2").text.strip()
		influence = profile.find("span",{"class":"pv-member-badge pv-member-badge--influencer ember-view"})
		if influence:
			person['influencer'] = 1
		profile_exp = profile.find("div",{"class":"pv-top-card-section__experience truncate"}).find_all("h3")
		if profile_exp and len(profile_exp)>1:
			person['company'] = profile_exp[0].text.strip()
		
		summary_div = profile.find("div", {"class" : "pv-top-card-section__rich-content"})
		if summary_div and summary_div.find("p"):
			buttons = summary_div.find("p").find_all("button")
			if buttons:
				for each in buttons:
					each.decompose()
			exec_summary = summary_div.find("p")
			exec_summary = exec_summary.text.strip()
			# print "SUMMARY ==>", exec_summary
			if exec_summary:
				person["exec_summary"] = self.createSummary(exec_summary)
		user_info["profile"] = person
		return user_info
	
	def getContact(self, contact, user_info):
		contact_info = user_info["contact"]
		linkedin = contact.find("section",{"class":"pv-contact-info__contact-type ci-vanity-url"})
		website = contact.find("section",{"class":"pv-contact-info__contact-type ci-websites"})
		twitter = contact.find("section",{"class":"pv-contact-info__contact-type ci-twitter"})
		email = contact.find("section",{"class":"pv-contact-info__contact-type ci-email"})
		if linkedin:
			linkedin_info = linkedin.find("div",{"class":"pv-contact-info__ci-container"})
			contact_info['linkedin'] = linkedin_info.text.strip().rstrip('/').split('/')[-1]
		if website:
			website_info = website.find("ul",{"class":"pv-contact-info__list"}).find_all("li")
			contact_info['website'] = [each.find("a")["href"].strip() for each in website_info]
		if twitter:
			twitter_info = twitter.find("ul",{"class":"pv-contact-info__list"}).find_all("li")
			contact_info['twitter_id'] = [each.find("a")["href"].strip() for each in twitter_info]
		if email:
			email_info = email.find("div",{"class":"pv-contact-info__ci-container"})
			contact_info['email'] = email_info.text.strip()
		user_info["contact"] = contact_info
		return user_info
	
	def getExp(self, experience, user_info):
		exp_info = []
		exp_area = experience.find("ul")
		exp_list = exp_area.find_all("li")
		for each in exp_list:
			exp = {
				"position":"",
				"company":"",
				"year":"",
				"period":""
			}
			exp_summary = each.find("div",{"class":"pv-entity__summary-info"})
			if exp_summary:
				if exp_summary.find("h3"):
					exp['position'] = exp_summary.find("h3").text.strip()
				if exp_summary.find_all("h4"):
					exp['company'] = exp_summary.find_all("h4")[0].find_all("span")[1].text.strip()
				if exp_summary.find_all("h4") and len(exp_summary.find_all("h4"))>1:
					exp['year'] = exp_summary.find_all("h4")[1].find_all("span")[1].text.strip()
				if exp_summary.find_all("h4") and len(exp_summary.find_all("h4"))>2:
					exp['period'] = exp_summary.find_all("h4")[2].find_all("span")[1].text.strip()
				if exp['year']:  #as of now, we can't display exp without year. Ex. genpact india - amit chandra
					exp_info.append(exp)
		user_info["experience"] = exp_info
		return user_info

	def getEducation(self, education, user_info):
		edu_info = []
		edu_area = education.find("ul")
		edu_list = edu_area.find_all("li")
		for each in edu_list:
			edu = {
				"institute":"",
				"degree":"",
				"specialization":"",
				"year":""
			}
			children = []
			degree_dates = each.find("p",{"class":"pv-entity__dates"})
			if degree_dates:
				edu["year"] = degree_dates.find_all("span")[1].text.strip()
			degree_info = each.find("div",{"class":"pv-entity__degree-info"})
			p_tags = degree_info.find_all("p")
			edu["institute"] = degree_info.find("h3").text.strip()
			if p_tags and p_tags[0]:
				edu["degree"] = degree_info.find_all("p")[0].find_all("span")[1].text.strip()
			elif p_tags and p_tags[1]:
				edu["specialization"] = degree_info.find_all("p")[1].find_all("span")[1].text.strip()
			# children = [i for i in list(degree_info.parent.children) if isinstance(i, Tag) ]
			# if children and len(children)>1:
			# 	edu["year"] = children[1].find_all("span")[1].text.strip()
			edu_info.append(edu)
		user_info["education"] = edu_info
		return user_info

	def getSkills(self, skills, user_info):
		skill_info = []
		skill_area = skills.find("ul")
		skill_list = skill_area.find_all("div",{"id":"pv-skill-entity-name-tooltip"})
		if skill_list:
			skill_info = [each.text.strip() for each in skill_list]
		expanded_skills = skills.find("div",{"id":"featured-skills-expanded"})
		if expanded_skills:
			expanded_skills_list = expanded_skills.find_all("div",{"id":"pv-skill-entity-name-tooltip"})
			skill_info.extend([each.text.strip() for each in expanded_skills_list])
		if len(skill_info)>10:
			skill_info = skill_info[:10]
		user_info["skills"] = skill_info
		return user_info

	def getMembership(self, exp_list):
		membership_data = []
		for each in exp_list:
			if "member of the board" in each["position"].lower():
				membership_data.append(each)
		return membership_data
	
	def getMemberOrg(self, org_html, user_info):
		org_info = []
		organizations = BeautifulSoup(org_html, 'lxml')
		org_area = organizations.find("ul", {"class":"pv-accomplishments-block__list"})
		org_list = org_area.find_all("li")
		for each in org_list:
			org = {
				"position":"",
				"company":"",
				"year":"",
				"period":""
			}
			title_name = each.find("h4")
			pos = each.find("span",{"class":"pv-accomplishment-entity__position"})
			date_info = each.find("span",{"class":"pv-accomplishment-entity__date"})
			org_descr = each.find("p",{"class":"pv-accomplishment-entity__description"})
			if title_name:
				org["company"] = " ".join([element.strip() for element in title_name if isinstance(element, NavigableString)]).strip()
			if date_info:
				org["year"] = " ".join([element.strip() for element in date_info if isinstance(element, NavigableString)]).strip()
			if pos:
				org["position"] = " ".join([element.strip() for element in pos if isinstance(element, NavigableString)]).strip()
			if org["company"]: #atleast this field should present
				org_info.append(org)
		user_info["membership"] = org_info
		return user_info

	def getInterests(self, user_info):
		print "in interests"
		try:
			person_link = self.driver.current_url
			if re.search(r'\/\?(.+)', person_link):
				person_link = re.sub(r'\/\?(.+)', '', person_link)
			if not person_link.endswith("/"):
				person_link = person_link + "/"
			interest_dict = {"influencers":"interests/influencers/",
							 "companies":"interests/companies/",
							 "groups":"interests/groups/",
							 "schools":"interests/schools/"}

			#-------for getting all interest fields and parsing first-------
			self.driver.get(person_link + "interests/")
			WebDriverWait(self.driver, 5).until(EC.presence_of_element_located((By.XPATH,'//*[@id="artdeco-modal-outlet"]')))
			dialog_box = ""
			dialog_box = self.driver.find_element_by_xpath('//*[@id="artdeco-modal-outlet"]')
			if dialog_box:
				int_html = dialog_box.get_attribute('innerHTML')
			int_fields_list, int_fields = [], []
			interest = BeautifulSoup(int_html, 'lxml')
			interest_value = ""
			match = re.findall(r'interests\/(.+)', self.driver.current_url )
			if match:
				interest_value = match[0].strip("/").lower().strip()
			if interest_value:
				user_info = self.interestParser(interest, interest_value, user_info )

			int_fields_info =  interest.find("ul", {"class":"display-flex justify-flex-start list-style-none mt3"})
			if int_fields_info:
				int_fields_list = int_fields_info.find_all("li")
			if int_fields_list:
				int_fields = [ "".join(re.findall(r'following-(.+)',each["class"][0])).lower().strip() for each in int_fields_list if each["class"] and re.findall(r'following-(.+)',each["class"][0]) ]
			if interest_value and int_fields and interest_value in int_fields:
				del int_fields[int_fields.index(interest_value)]
			interest_dict = {each:interest_dict[each] for each in int_fields}
			#-------for getting all interest fields and parsing first ENDS-------

			#-------for getting remaining interests fields--------
			for key, val in interest_dict.iteritems():
				interest_link = person_link + val
				self.driver.get(interest_link)
				WebDriverWait(self.driver, 5).until(EC.presence_of_element_located((By.XPATH,'//*[@id="artdeco-modal-outlet"]')))
				dialog_box = ""
				dialog_box = self.driver.find_element_by_xpath('//*[@id="artdeco-modal-outlet"]')
				if dialog_box:
					int_html = dialog_box.get_attribute('innerHTML')
				interest = BeautifulSoup(int_html, 'lxml')
				user_info = self.interestParser(interest, key, user_info)
		except Exception as e:
			print "Error in getInterests"
		# self.driver.get(person_link)
		return user_info

	def interestParser(self, interest, key, user_info):
		int_info, interest_list = [], []
		interest_area = interest.find("ul", {"class":"entity-list row"})
		if interest_area:
			interest_list = interest_area.find_all("li")
		if interest_list:
			for each in interest_list:
				int = {"name":"", "link":""}
				int_name = each.find("span", {"class":"pv-entity__summary-title-text"})
				int_link = each.find("a")
				if int_link:
					int["link"] = int_link["href"]
				if int_name:
					int["name"] = int_name.text.strip()
					int_info.append(int)
		user_info["interests"][key] = int_info
		return user_info

	def getAccomplishments(self, user_info):
		print "inside Accomplishments"
		try:
			req_fields = ["organizations", "publications", "honors"]
			section = self.driver.find_element_by_class_name("pv-accomplishments-section")
			for field in req_fields:
				try:
					print "getting..", field
					field_area = section.find_element_by_class_name(field)
					section_button = field_area.find_element_by_tag_name("button")
					section_button.send_keys(Keys.ENTER)
					field_html = field_area.get_attribute('innerHTML')
					if field == "organizations":
						user_info = self.getMemberOrg(field_html, user_info)
					if field == "publications":
						user_info = self.getPublications(field_html, user_info)
					if field == "honors":
						user_info = self.getHonors(field_html, user_info)
				except:
					print "\t", field, " not exist"
		except Exception as e:
			print "Error in getAccomplishments"
		return user_info
	
	def getPublications(self, pub_html, user_info):
		pub_info = []
		publications = BeautifulSoup(pub_html, 'lxml')
		pub_area = publications.find("ul", {"class":"pv-accomplishments-block__list"})
		pub_list = pub_area.find_all("li")
		for each in pub_list:
			pub = {
				"title":"",
				"date":"",
				"publisher":"",
				"link":""
			}
			title_name = each.find("h4")
			date_info = each.find("span",{"class":"pv-accomplishment-entity__date"})
			pub_name = each.find("span",{"class":"pv-accomplishment-entity__publisher"})
			links = each.find_all("a")
			if title_name:
				pub["title"] = " ".join([element.strip() for element in title_name if isinstance(element, NavigableString)]).strip()
			if date_info:
				pub["date"] = " ".join([element.strip() for element in date_info if isinstance(element, NavigableString)]).strip()
			if pub_name:
				pub["publisher"] = " ".join([element.strip() for element in pub_name if isinstance(element, NavigableString)]).strip()
			if links:
				pub["link"] = links[-1]["href"]
			if pub["title"]: #atleast this field should present
				pub_info.append(pub)
		user_info["publications"] = pub_info
		return user_info

	def getHonors(self, honors_html, user_info):
		honors_info = []
		honors = BeautifulSoup(honors_html, 'lxml')
		honors_area = honors.find("ul", {"class":"pv-accomplishments-block__list"})
		honors_list = honors_area.find_all("li")
		for each in honors_list:
			awards = {
				"title":"",
				"date":"",
				"description":""
			}
			title_name = each.find("h4")
			date_info = each.find("span",{"class":"pv-accomplishment-entity__date"})
			honor_descr = each.find("p",{"class":"pv-accomplishment-entity__description"})
			if title_name:
				awards["title"] = " ".join([element.strip() for element in title_name if isinstance(element, NavigableString)]).strip()
			if date_info:
				awards["date"] = " ".join([element.strip() for element in date_info if isinstance(element, NavigableString)]).strip()
			if honor_descr:
				awards["description"] = " ".join([element.strip() for element in honor_descr if isinstance(element, NavigableString)]).strip()
			if awards["title"]: #atleast this field should present
				honors_info.append(awards)
		user_info["honors"] = honors_info
		return user_info

	def createSummary(self, summary):
		output_summary = ""
		summary_list_temp = summary.split(".")
		summary_list_temp = [i + "." for i in summary_list_temp]
		summary_list = []
		abbr = ""
		for each in summary_list_temp:
			each = abbr + " " + each
			if len(each) > 5:
				summary_list.append(each)
				abbr = ""
			else:
				abbr = each
		for each in summary_list:
			check_output = output_summary + " " + each
			if len(check_output.split())>72:
				break
			output_summary = output_summary + " " + each
			output_summary = re.sub(r"\s+", " ", output_summary)
			output_summary = output_summary.strip()
		return output_summary

	def resultExists(self, final_result):
		result = deepcopy(final_result)
		result["profile"] = {key: result["profile"][key] for key in result["profile"] if key in ["exec_summary"]}
		result["contact"] = {key: result["contact"][key] for key in result["contact"] if key in ["twitter_id"]}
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
	obj = Linkedin()
	# link = "http://www.linkedin.com/in/dieterzetsche"
	link = "https://www.linkedin.com/in/sachinbansal/"
	# link = "https://www.linkedin.com/in/marksunday/"
	a = time.time()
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
			"interests":{"influencers":[""],"companies":[],"groups":[],"schools":[]},
			"company_overview": {},
			"existing_customer": False
		}
	name = "mark sunday"
	company = "oracle"
	driver = ""
	html = ""
	res = obj.getInfo(link,driver,name,company,default_output)
	# res = obj.htmlParser(html, default_output)
	print "time taken :",time.time() - a
	print json.dumps(res, indent=4)
	