import json
import requests
import re
import traceback
import time
import random
from helper.cleaner import Cleaner
from common.get_proxy import GetProxyClass
from bs4 import BeautifulSoup
from copy import deepcopy
from unidecode import unidecode
from datetime import datetime
from dateutil.relativedelta import relativedelta

class LinkedinRequests():
	
	def __init__(self):
		self.proxy_dict = GetProxyClass().getProxy()
		# self.session = requests.session()
		# self.login()
		self.month_dict = {1:"Jan",2:"Feb",3:"Mar",4:"Apr",5:"May",6:"Jun",7:"Jul",8:"Aug",9:"Sep",10:"Oct",11:"Nov",12:"Dec"}

	def login(self):
		print "-----"*20
		print "in login"
		HOMEPAGE_URL = 'https://www.linkedin.com'
		LOGIN_URL = 'https://www.linkedin.com/uas/login-submit'
		print "getting content"
		html = self.session.get(HOMEPAGE_URL, proxies = self.proxy_dict).content

		soup = BeautifulSoup(html,'lxml')
		csrf_login_token = soup.find(id="loginCsrfParam-login")['value']
		print "got content"
		login_information = {
			'session_key':'joshi.sachin@yandex.com',
			'session_password':'light123',
			'loginCsrfParam': csrf_login_token
		}
		print "Login CSRF ==> ", csrf_login_token 
		headers = {
			'Connection':'close',
			"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.36"
			}
		print "sending request"
		res = self.session.post(LOGIN_URL, data=login_information, headers=headers, proxies = self.proxy_dict)
		
		#for captcha and restricted account
		if "CaptchaV2ChallengeForm" in res.content:
			raw_input("********** Captcha...!!!")
		elif "account-restricted" in res.content:
			raw_input("********** Account restricted..!!")

		code = soup.find("code", {"id":"__pageContext__"})
		if code.contents:
			contents = json.loads(code.contents[0])
			if contents and "csrfToken" in contents and contents["csrfToken"]:
				self.csrf_token = contents["csrfToken"]
				print "CSRF token ==> ", self.csrf_token
		self.headers = {
			"csrf-token": self.csrf_token
		}
		print "logged in successfully!"
		print "-----"*20

	# def deleteAllSessions(self):
	# 	print "-----"*20
	# 	print "Deleting all sessions"
	# 	headers = {
	# 		'Connection':'close',
	# 		"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.36"
	# 		}
	# 	params = {
	# 		"csrfToken":self.csrf_token,
	# 		"password":"testing"
	# 	}
	# 	logout_url = "https://www.linkedin.com/psettings/sessions/delete-all-sessions"
	# 	res = self.session.post(logout_url, data = params, headers=headers, proxies = self.proxy_dict)
	# 	if res.status_code == 200:
	# 		print "Deleted all sessions successfully :)"
	# 	else:
	# 		print "Error.. some sessions are active!!"
	# 	print "-----"*20

	def logout(self):
		print "-----"*20
		print "logging out.."
		headers = {
			'Connection':'close',
			"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.36"
			}
		params = {
			"csrfToken":self.csrf_token,
			"session_redirect":"/voyager/loginRedirect.html"
		}
		logout_url = "https://www.linkedin.com/uas/logout"
		res = self.session.post(logout_url,data = params, headers=headers, proxies = self.proxy_dict)
		if res.status_code == 200:
			print "Logout successfully :)"
		else:
			print "Not logged out, session is active!!"
		print "-----"*20

	def getPersonInfo(self, link, session, csrf_token, user_agent, default_output, name, company=""):
		name = name.strip()
		output = {}
		self.session = session
		linkedin_id = self.linkCleaner(link, user_agent)
		user_info = deepcopy(default_output)
		data = []
		url = "https://www.linkedin.com/voyager/api/identity/profiles/{}/profileView".format(linkedin_id)
		self.headers = {
			"User-Agent": user_agent,
			"csrf-token": csrf_token
		}
		try:
			if linkedin_id:
				print "Getting data for ", linkedin_id
				self.randomWait()
				resp = self.session.get(url, headers=self.headers, proxies = self.proxy_dict)
				if resp.status_code == 200 and "json" in dir(resp):
					data = resp.json()
				else:
					print "Linkedin profile fetch failed ", resp.status_code, resp.content
			if data:
				person_api_id = ""
				if "entityUrn" in data and data["entityUrn"]:
					match = re.findall(r':([^:]+)$',data["entityUrn"])
					if match:
						person_api_id = str(match[0])
				if "profile" in data and data["profile"]:
					profile_section = data["profile"]
					user_info = self.getProfile(profile_section, user_info)
				if "educationView" in data and data["educationView"]:
					edu_details = data["educationView"]
					user_info = self.getEducation(edu_details, user_info, person_api_id)
				if "positionView" in data and data["positionView"]:
					exp_details = data["positionView"]
					user_info = self.getExperience(exp_details, user_info, person_api_id)
				if "skillView" in data and data["skillView"]:
					skill_details = data["skillView"]
					user_info = self.getSkills(skill_details, user_info, person_api_id)
				if "organizationView" in data and data["organizationView"]:
					if "elements" in data["organizationView"] and data["organizationView"]["elements"]:
						member_section = data["organizationView"]["elements"]
						user_info = self.getMemberships(member_section, user_info)
				if "publicationView" in data and data["publicationView"]:
					if "elements" in data["publicationView"] and data["publicationView"]["elements"]:
						pub_section = data["publicationView"]["elements"]
						user_info = self.getPublications(pub_section, user_info)
				if "honorView" in data and data["honorView"]:
					if "elements" in data["honorView"] and data["honorView"]["elements"]:
						honor_section = data["honorView"]["elements"]
						user_info = self.getHonors(honor_section, user_info)
				#getting contacts info
				user_info = self.getContacts(user_info, linkedin_id)
				#getting interests
				if self.resultExists(user_info):
					user_info = self.getInterests(user_info, linkedin_id)
			if user_info["experience"]:
				user_info["membership"].extend(self.addMemberships(user_info["experience"]))
			if self.resultExists(user_info):
				output['name'] = name
				if company:
					output['company'] = company
				else:
					output['company'] = user_info["profile"]["company"]
				output['info'] = user_info
		except Exception as e:
			print "Error in Linkedin: \n", traceback.format_exc()
		return output

	def getAllFields(self, field_name, person_api_id, field_details ):
		field_section = []
		if "elements" in field_details and field_details["elements"]:
			field_section = field_details["elements"]
		if "paging" in field_details and field_details["paging"]:
			total = field_details["paging"]["total"]
			count = field_details["paging"]["count"]
		try:
			more_info = []
			if count < total :
				print "\tGetting more fields.."
				more_url = "https://www.linkedin.com/voyager/api/identity/profiles/{0}/{1}?count={2}&start={3}".format(person_api_id, field_name, total, count)
				self.randomWait()
				resp = self.session.get(more_url, headers=self.headers, proxies = self.proxy_dict)
				if "json" in dir(resp):
					resp = resp.json()
					if "elements" in resp:
						more_info = resp["elements"]
			field_section.extend(more_info)
		except Exception, e:
			print "Can't get more fields of {}".format(field_name)
		return field_section

	def getProfile(self, profile_section, user_info):
		print "in getProfile"
		#influence remaining but its not present json
		person = user_info["profile"]
		person_name = ""
		if "firstName" in profile_section and profile_section["firstName"]:
			person_name = profile_section["firstName"]
		if "lastName" in profile_section and profile_section["lastName"]:
			person_name = person_name + " " + profile_section["lastName"]
		if person_name:
			person["name"] = person_name
		if "summary" in profile_section and profile_section["summary"]:
			summary = profile_section["summary"]
			person["exec_summary"] = self.createSummary(summary)
		if "headline" in profile_section and profile_section["headline"]:
			person["position"] = profile_section["headline"]
		if "pictureInfo" in profile_section and profile_section["pictureInfo"]:
			img = profile_section["pictureInfo"]
			if "masterImage" in img and img["masterImage"]:
				fixed_url = "https://media.licdn.com/mpr/mpr/shrinknp_400_400"
				person["img_url"] = str(fixed_url) + str(img["masterImage"])
		user_info["profile"] = person
		return user_info

	def getEducation(self, edu_details, user_info, person_api_id):
		print "in getEducation"
		edu_info = []
		edu_section = self.getAllFields( "educations", person_api_id, edu_details)
		for each in edu_section:
			edu = {
				"institute":"",
				"degree":"",
				"specialization":"",
				"year":""
			}
			if "schoolName" in each and each["schoolName"]:
				edu["institute"] = each["schoolName"]
			if "degreeName" in each and each["degreeName"]:
				edu["degree"] = each["degreeName"]
			if "fieldOfStudy" in each and each["fieldOfStudy"]:
				edu["specialization"] = each["fieldOfStudy"]
			if "timePeriod" in each and each["timePeriod"]:
				edu["year"] = self.parsePeriod(each["timePeriod"])
			edu_info.append(edu)
		user_info["education"] = edu_info
		return user_info

	def getExperience(self, exp_details, user_info, person_api_id):
		print "in getExperience"
		exp_info = []
		exp_section = self.getAllFields( "positions", person_api_id, exp_details)
		for each in exp_section:
			exp = {
				"position":"",
				"company":"",
				"year":"",
				"period":""
			}
			if "title" in each and each["title"]:
				exp["position"] = each["title"]
			if "companyName" in each and each["companyName"]:
				exp["company"] = each["companyName"]
			if "timePeriod" in each and each["timePeriod"]:
				exp["year"] = self.parsePeriod(each["timePeriod"])
				exp["period"] = self.getPeriodDiff(each["timePeriod"])
			if exp['year']:  #as of now, we can't display exp without year. Ex. genpact india - amit chandra
				exp_info.append(exp)
		user_info["experience"] = exp_info
		return user_info

	def getSkills(self, skill_details, user_info, person_api_id):
		print "in getSkills"
		skills_section = self.getAllFields( "skills", person_api_id, skill_details)
		user_info["skills"] = [ each["name"] for each in skills_section]
		if len(user_info["skills"]) >10:
			user_info["skills"] = user_info["skills"][:10]
		return user_info

	def getMemberships(self, member_section, user_info):
		print "in getMemberships"
		org_info = []
		for each in member_section:
			org = {
				"position":"",
				"company":"",
				"year":"",
				"period":""
			}
			if "position" in each and each["position"]:
				org["position"] = each["position"]
			if "name" in each and each["name"]:
				org["company"] = each["name"]
			if "timePeriod" in each and each["timePeriod"]:
				org["year"] = self.parsePeriod(each["timePeriod"])
				org["period"] = self.getPeriodDiff(each["timePeriod"])
			if org["company"]: #atleast this field should present
				org_info.append(org)
		user_info["membership"] = org_info
		return user_info

	def getPublications(self, pub_section, user_info):
		print "in getPublications"
		pub_info = []
		for each in pub_section:
			pub = {
				"title":"",
				"date":"",
				"publisher":"",
				"link":""
			}
			if "name" in each and each["name"]:
				pub["title"] = each["name"]
			if "publisher" in each and each["publisher"]:
				pub["publisher"] = each["publisher"]
			if "url" in each and each["url"]:
				pub["link"] = each["url"]
			if "date" in each and each["date"]:
				pub["date"] = self.dateParser(each["date"])
			if pub["title"]: #atleast this field should present
				pub_info.append(pub)
		user_info["publications"] = pub_info
		return user_info

	def getHonors(self, honor_section, user_info ):
		print "in getHonors"
		honors_info = []
		for each in honor_section:
			honor = {
				"title":"",
				"date":"",
				"description":"",
				"source" : ""
			}
			if "title" in each and each["title"]:
				honor["title"] = unidecode(each["title"])
			if "description" in each and each["description"]:
				honor["description"] = each["description"]
			if "issuer" in each and each["issuer"]:
				honor["source"] = each["issuer"]
			if "issueDate" in each and each["issueDate"]:
				honor["date"] = self.dateParser(each["issueDate"])
			if honor["title"]: #atleast this field should present
				honors_info.append(honor)
		user_info["honors"] = honors_info
		return user_info

	def getContacts(self, user_info, linkedin_id):
		print "in getContacts"
		contact_info = user_info["contact"]
		contact_resp= {}
		contact_url = "https://www.linkedin.com/voyager/api/identity/profiles/{}/profileContactInfo".format(linkedin_id)
		self.randomWait()
		res = self.session.get(contact_url, headers=self.headers, proxies = self.proxy_dict)
		if "json" in dir(res):
			contact_resp = res.json()
		contact_info["linkedin"] = linkedin_id
		if "twitterHandles" in contact_resp and contact_resp["twitterHandles"]:
			contact_info["twitter_id"] = [ each["name"] for each in contact_resp["twitterHandles"]]
		if "websites" in contact_resp and contact_resp["websites"]:
			contact_info["website"] = [ each["url"] for each in contact_resp["websites"]]
		if "emailAddress" in contact_resp and contact_resp["emailAddress"]:
			contact_info["email"].append(contact_resp["emailAddress"])
		user_info["contact"] = contact_info
		return user_info

	def getInterests(self, user_info, linkedin_id):
		print "in getInterests"
		interest_details = user_info["interests"]
		interest_dict = {
			"influencers": {"keyword":"INFLUENCER", "req_key":"firstName","pattern":"/in/{}/", "parent":"com.linkedin.voyager.identity.shared.MiniProfile"},
			"companies": {"keyword":"COMPANY", "req_key":"name","pattern":"/company-beta/{}/", "parent":"com.linkedin.voyager.entities.shared.MiniCompany"},
			"schools": {"keyword":"SCHOOL", "req_key":"schoolName","pattern":"/school/{0}/?legacySchoolId={0}", "parent":"com.linkedin.voyager.entities.shared.MiniSchool"},
			"groups": {"keyword":"GROUP", "req_key":"groupName","pattern":"/groups/{}", "parent":"com.linkedin.voyager.entities.shared.MiniGroup"}
			}
		for key, int_details in interest_dict.iteritems():
			int_info = []
			int_data = []
			interest_url = "https://www.linkedin.com/voyager/api/identity/profiles/{0}/following?count=10&entityType={1}&q=followedEntities"
			interest_url = interest_url.format(linkedin_id, int_details["keyword"])
			self.randomWait()
			res = self.session.get( interest_url, headers=self.headers, proxies = self.proxy_dict)
			if "json" in dir(res):
				res = res.json()
				if "elements" in res and res["elements"]:
					int_data = res["elements"]
					parent = int_details["parent"]
					int_data = [ each["entity"][parent] for each in int_data if "entity" in each and each["entity"] and parent in each["entity"] and each["entity"][parent]]
			if int_data:
				for each in int_data:
					interest = {"name":"", "link":""}
					if key == "influencers":
						name = ""
						if "firstName" in each and each["firstName"]:
							name = each["firstName"]
						if "lastName" in each and each["lastName"]:
							name = name + " " + each["lastName"]
						interest["name"] = name.strip()
						if "publicIdentifier" in each and each["publicIdentifier"]:
							id = each["publicIdentifier"]
							interest["link"] = int_details["pattern"].format(id)
					else:
						if int_details["req_key"] in each and each[int_details["req_key"]]:
							interest["name"] = each[int_details["req_key"]]
						if "objectUrn" in each and each["objectUrn"]:
							match = re.findall(r':([^:]+)$',each["objectUrn"])
							if match:
								id = match[0]
								interest["link"] = int_details["pattern"].format(id)
					if interest["name"]:
						int_info.append(interest)
			interest_details[ key ] = int_info
		user_info["interests"] = interest_details
		return user_info

	def addMemberships(self, exp_list):
		membership_data = []
		for each in exp_list:
			if "member of the board" in each["position"].lower():
				membership_data.append(each)
		return membership_data

	def getPeriodDiff(self, period_dict):
		period_diff = ""
		date_type_list = ["startDate","endDate"]
		datetime_dict = {}
		for date_type in date_type_list:
			if date_type in period_dict and period_dict[date_type]:
				month, year = 1, 0
				date = period_dict[date_type]
				if "month" in date and date["month"]:
					month = int(date["month"])
				if "year" in date and date["year"]:
					year = int(date["year"])
				if year:
					datetime_dict[date_type] = datetime(year, month, 1,0,0)
		if all(map(lambda x: x in datetime_dict, date_type_list)):
			period_diff = self.stringifyPeriod( datetime_dict["startDate"], datetime_dict["endDate"])
		elif "startDate" in datetime_dict and "endDate" not in datetime_dict:
			current_date = datetime.now()
			period_diff = self.stringifyPeriod( datetime_dict["startDate"], current_date)
		return period_diff

	def stringifyPeriod(self, start_date, end_date):
		stringify_period_ = ""
		diff = relativedelta(end_date, start_date)
		yrs = diff.years
		mos = diff.months
		if yrs and mos:
			stringify_period_ = str(yrs) + " yrs " + str(mos) + " mos"
		elif yrs:
			stringify_period_ = str(yrs) + " yrs"
		elif mos:
			stringify_period_ = str(mos) + " mos"
		return stringify_period_

	def parsePeriod(self, period_dict):
		period = ""
		date_type_list = ["startDate","endDate"]
		date_dict = {}
		for date_type in date_type_list:
			if date_type in period_dict and period_dict[date_type]:
				month, year = "", ""
				date = period_dict[date_type]
				if "month" in date and date["month"]:
					month = self.month_dict[int(date["month"])]
				if "year" in date and date["year"]:
					year = date["year"]
				date_val = str(month) + " " + str(year)
				date_val = date_val.strip()
				date_dict[date_type] = date_val
		if "startDate" in date_dict and "endDate" in date_dict:
			period = date_dict["startDate"] + " - " + date_dict["endDate"]
		if "startDate" in date_dict and not "endDate" in date_dict:
			period = date_dict["startDate"] + " - Present" 
		if not "startDate" in date_dict and "endDate" in date_dict:
			period = "Unknown - " + date_dict["endDate"]
		return period

	def dateParser(self, date_dict):
		day, month, year = "","",""
		if "day" in date_dict and date_dict["day"]:
			day = str(date_dict["day"])
		if "month" in date_dict and date_dict["month"]:
			month = self.month_dict[int(date_dict["month"])]
		if "year" in date_dict and date_dict["year"]:
			year = str(date_dict["year"])
		output_date = " ".join([day, month])
		output_date = output_date.strip()
		output_date = ", ".join([output_date,year])
		output_date = output_date.strip().strip(",")
		return output_date

	def createSummary(self, summary):
		summary = unidecode(summary)
		summary = summary.replace("\n", " ")
		summary = re.sub(r'\s+',' ', summary)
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

	def linkCleaner(self, link, user_agent):
		print "Got this link: ", link
		linkedin_id = ""
		if re.search(r'\/pub\/', link):
			headers = {
				"User-Agent": user_agent
				}
			resp = self.session.get(link, headers=headers, proxies = self.proxy_dict)
			if resp.status_code == 200:
				link = resp.url
		match = re.findall(r'in\/([^\/]+)\/?', link)
		if match:
			linkedin_id = match[0]
			linkedin_id.strip()
			if linkedin_id.lower() == "unavailable":
				linkedin_id = ""
		return linkedin_id

	def randomWait(self):
		wait_time = random.uniform(1,4)
		print "wait time : ",wait_time
		time.sleep(wait_time)

	def resultExists(self, final_result):
		result = deepcopy(final_result)
		result["profile"] = {key: result["profile"][key] for key in result["profile"] if key in ["exec_summary"]}
		result["contact"] = {key: result["contact"][key] for key in result["contact"] if key in ["twitter_id"]}
		del result["interests"]
		del result["skills"]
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
	obj = LinkedinRequests()
	default_output = {
			"profile":{"name":"", "company":"","exec_summary":"", "influencer":0, "position":"", "img_url":""},
			"contact":{ "website":[], "twitter_id":[], "email":[], "linkedin":""},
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
	link = "https://www.linkedin.com/in/sachinbansal/"
	name = "Mark Sunday"
	company = "oracle"
	session = ""
	a = time.time()
	res = obj.getPersonInfo(link, session, name, company,default_output)
	print json.dumps(res, indent=4)
	print time.time() - a
		