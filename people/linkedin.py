import json
import traceback
import requests
from bs4 import BeautifulSoup, Tag
import time
import urllib
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException
import time
import codecs

class Linkedin(object):

	def __init__(self):
		self.session = requests.session()
		self.driver = webdriver.Chrome()
		self.headers = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.81 Safari/537.36'}
		self.user_info = {
			"profile":{},
			"contact":{},
			"education":[],
			"experiance":[]
		}
	
	def login(self,link):        
		print "in login"
		HOMEPAGE_URL = 'https://www.linkedin.com'
		LOGIN_URL = 'https://www.linkedin.com/uas/login-submit'
		print "getting content"
		html = self.session.get(HOMEPAGE_URL).content
		soup = BeautifulSoup(html,'lxml')
		csrf = soup.find(id="loginCsrfParam-login")['value']
		print "got content"
		login_information = {
			'session_key':'shashankdeshpande18@gmail.com',
			'session_password':'testing',
			'loginCsrfParam': csrf,
		}
		print "sending request"
		res = self.session.post(LOGIN_URL, data=login_information, headers={'Connection':'close'})
		print "logged in successfully!"
		self.driver.get(link)
		for c in self.session.cookies:
			self.driver.add_cookie({'name': c.name, 'value': c.value, 'path': c.path, 'expiry': c.expires})
		print "added cookies"
		
	def check_exists_by_xpath(xpath):
		try:
			self.driver.find_element_by_xpath(xpath)
		except NoSuchElementException:
			return False
		return True
		
	def getInfo(self,link):
		self.login(link)
		self.driver.get(link)
		WebDriverWait(self.driver, 25).until(EC.presence_of_element_located((By.XPATH,'//*[@id="profile-content"]/div')))
		right_section = self.driver.find_element_by_xpath('//*[@id="profile-wrapper"]/div[2]/div[2]/section[1]')
		right_elements =  right_section.find_elements_by_xpath(".//*")
		for each in right_elements:
			if each.tag_name == "button":
				print "clicking"
				each.click()
				break
		self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
		time.sleep(4)
		# html = driver.find_element_by_xpath('//*[@id="profile-content"]/div').get_attribute('innerHTML')
		html = self.driver.page_source
		print type(html)
		html = html.encode("utf-8")
		self.htmlParser(html)
		return self.user_info
		
	def htmlParser(self, html):
		soup = BeautifulSoup(html,'lxml')
		profile = soup.find("section",{"class":"pv-profile-section artdeco-container-card pv-top-card-section ember-view"})
		contact = soup.find("div",{"class":"pv-profile-section__section-info section-info"})
		experiance = soup.find("section",{"class":"pv-profile-section experience-section ember-view"})
		education = soup.find("section",{"class":"pv-profile-section education-section ember-view"})
		if profile:
			print "in profile"
			self.getProfile(profile)
		if contact:
			print "in contact"
			self.getContact(contact)
		if experiance:
			print "in experience"
			self.getExp(experiance)
		if education:
			print "in education"
			self.getEducation(education)
	
	def getProfile(self, profile):
		person = {
			"influencer":0,
			"company": "",
			"education":""
		}
		person['name'] = profile.find("h1").text.strip()
		person['position'] = profile.find("h2").text.strip()
		influence = profile.find("div",{"class":"pv-member-badge pv-member-badge--influencer ember-view"})
		if influence:
			person['influencer'] = 1
		profile_exp = profile.find("div",{"class":"pv-top-card-section__experience truncate"}).find_all("h3")
		if profile_exp and len(profile_exp)>1:
			person['company'] = profile_exp[0].text.strip()
			person['education'] = profile_exp[1].text.strip()
		self.user_info["profile"] = person
	
	def getContact(self, contact):
		contact_info = {}
		linkedin = contact.find("section",{"class":"pv-contact-info__contact-type ci-vanity-url"})
		website = contact.find("section",{"class":"pv-contact-info__contact-type ci-websites"})
		twitter = contact.find("section",{"class":"pv-contact-info__contact-type ci-twitter"})
		contact_info['linkedin'] = ""
		contact_info['website'] = []
		contact_info['twitter'] = []
		if linkedin:
			linkedin_info = linkedin.find("div",{"class":"pv-contact-info__ci-container"})
			contact_info['linkedin'] = linkedin_info.text.strip()
		if website:
			website_info = website.find("ul",{"class":"pv-contact-info__list"}).find_all("li")
			contact_info['website'] = [each.find("a")["href"].strip() for each in website_info]
		if twitter:
			twitter_info = twitter.find("ul",{"class":"pv-contact-info__list"}).find_all("li")
			contact_info['twitter'] = [each.find("a")["href"].strip() for each in twitter_info]
		self.user_info["contact"] = contact_info
	
	def getExp(self, experiance):
		exp_info = []
		exp_area = experiance.find("ul")
		exp_list = exp_area.find_all("li")
		for each in exp_list:
			exp = {}
			exp_summary = each.find("div",{"class":"pv-entity__summary-info"})
			exp['position'] = exp_summary.find("h3").text.strip()
			exp['company'] = exp_summary.find_all("h4")[0].find_all("span")[1].text.strip()
			exp['year'] = exp_summary.find_all("h4")[1].find_all("span")[1].text.strip()
			exp['period'] = exp_summary.find_all("h4")[2].find_all("span")[1].text.strip()
			exp_info.append(exp)
		self.user_info["experiance"] = exp_info

	def getEducation(self, education):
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
			degree_info = each.find("div",{"class":"pv-entity__degree-info"})
			p_tags = degree_info.find_all("p")
			edu["institute"] = degree_info.find("h3").text.strip()
			if p_tags and p_tags[0]:
				edu["degree"] = degree_info.find_all("p")[0].find_all("span")[1].text.strip()
			elif p_tags and p_tags[1]:
				edu["specialization"] = degree_info.find_all("p")[1].find_all("span")[1].text.strip()
			children = [i for i in list(degree_info.parent.children) if isinstance(i, Tag) ]
			if children and children[1]:
				edu["year"] = children[1].find_all("span")[1].text.strip()
			edu_info.append(edu)
		self.user_info["education"] = edu_info

if __name__ == '__main__':
	obj = Linkedin()
	link = "http://www.linkedin.com/in/dieterzetsche"
	res = obj.getInfo(link)
	print json.dumps(res, indent=4)
	