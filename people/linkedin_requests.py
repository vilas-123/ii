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
from datetime import datetime, timedelta
from dateutil.relativedelta import relativedelta
from people.get_personal_characteristics import GetPersonalCharacteristics

class LinkedinRequests():

	def __init__(self):
		self.proxy_dict = GetProxyClass().getProxy()
		self.session = requests.session()
		# self.login()
		self.fixed_image_url = "https://media.licdn.com/mpr/mpr/shrinknp_400_400"
		self.person_char_obj = GetPersonalCharacteristics()
		self.month_dict = {1:"Jan",2:"Feb",3:"Mar",4:"Apr",5:"May",6:"Jun",7:"Jul",8:"Aug",9:"Sep",10:"Oct",11:"Nov",12:"Dec"}
		self.section_mapping_dict = {
			"education": {"check_key": "educationView", "func_name": self.getEducation},
			"experience": {"check_key": "positionView", "func_name": self.getExperience},
			"volunteer_experience": {"check_key": "volunteerExperienceView", "func_name": self.getVolunteerExperience},
			"certifications": {"check_key": "certificationView", "func_name": self.getCertifications},
			"skills": {"check_key": "skillView", "func_name": self.getSkills},
			"memberships": {"check_key": "organizationView", "func_name": self.getMemberships},
			"publications": {"check_key": "publicationView", "func_name": self.getPublications},
			"honors": {"check_key": "honorView", "func_name": self.getHonors},
			"projects": {"check_key": "projectView", "func_name": self.getProjects},
			"patents": {"check_key": "patentView", "func_name": self.getPatents},
			"languages": {"check_key": "languageView", "func_name": self.getLanguages}
			}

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
			'session_key':'rakesh.mehra@email.com',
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

		############# Important Links ################
		# profile : https://www.linkedin.com/voyager/api/identity/profiles/LINKEDIN_ID/profileView
		# contact : https://www.linkedin.com/voyager/api/identity/profiles/LINKEDIN_ID/profileContactInfo
		# interests: https://www.linkedin.com/voyager/api/identity/profiles/LINKEDIN_ID/following?count=10&entityType=INTEREST_TYPE&q=followedEntities
		# activity : https://www.linkedin.com/voyager/api/feed/updates?count=6&moduleKey=member-activity%3Aphone&profileId=LINKEDIN_ID&q=memberFeed
		# posts : https://www.linkedin.com/voyager/api/identity/profiles/LINKEDIN_ID/posts
		# comments:
		# 	received : https://www.linkedin.com/voyager/api/identity/profiles/LINKEDIN_ID/recommendations?q=received&recommendationStatuses=List(VISIBLE)
		# 	given: https://www.linkedin.com/voyager/api/identity/profiles/LINKEDIN_ID/recommendations?q=given
		############# Important Links Ends ################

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

				for section_mapping in self.section_mapping_dict.values():
					if section_mapping["check_key"] in data and data[section_mapping["check_key"]]:
						section_details = data[section_mapping["check_key"]]
						user_info = section_mapping["func_name"](section_details, user_info, person_api_id)

				# if "educationView" in data and data["educationView"]:
				# 	edu_details = data["educationView"]
				# 	user_info = self.getEducation(edu_details, user_info, person_api_id)
				# if "positionView" in data and data["positionView"]:
				# 	exp_details = data["positionView"]
				# 	user_info = self.getExperience(exp_details, user_info, person_api_id)
				# if "volunteerExperienceView" in data and data["volunteerExperienceView"]:
				# 	vol_exp_details = data["volunteerExperienceView"]
				# 	user_info = self.getVolunteerExperience(vol_exp_details, user_info, person_api_id)
				# if "certificationView" in data and data["certificationView"]:
				# 	certificate_details = data["certificationView"]
				# 	user_info = self.getCertifications(certificate_details, user_info, person_api_id)
				# if "skillView" in data and data["skillView"]:
				# 	skill_details = data["skillView"]
				# 	user_info = self.getSkills(skill_details, user_info, person_api_id)
				# if "organizationView" in data and data["organizationView"]:
				# 	if "elements" in data["organizationView"] and data["organizationView"]["elements"]:
				# 		member_section = data["organizationView"]["elements"]
				# 		user_info = self.getMemberships(member_section, user_info)
				# if "publicationView" in data and data["publicationView"]:
				# 	if "elements" in data["publicationView"] and data["publicationView"]["elements"]:
				# 		pub_section = data["publicationView"]["elements"]
				# 		user_info = self.getPublications(pub_section, user_info)
				# if "honorView" in data and data["honorView"]:
				# 	if "elements" in data["honorView"] and data["honorView"]["elements"]:
				# 		honor_section = data["honorView"]["elements"]
				# 		user_info = self.getHonors(honor_section, user_info)
				# if "projectView" in data and data["projectView"]:
				# 	if "elements" in data["projectView"] and data["projectView"]["elements"]:
				# 		project_section = data["projectView"]["elements"]
				# 		user_info = self.getProjects(project_section, user_info)
				# if "patentView" in data and data["patentView"]:
				# 	if "elements" in data["patentView"] and data["patentView"]["elements"]:
				# 		patent_section = data["patentView"]["elements"]
				# 		user_info = self.getPatents(patent_section, user_info)
				# if "languageView" in data and data["languageView"]:
				# 	if "elements" in data["languageView"] and data["languageView"]["elements"]:
				# 		language_section = data["languageView"]["elements"]
				# 		user_info = self.getLanguages(language_section,user_info)
				#getting contacts info
				user_info = self.getContacts(user_info, linkedin_id)
				user_info = self.getLinkedinActivity(user_info, linkedin_id)
				user_info["comments"]["given"] = self.getComments(linkedin_id,"given")
				user_info["comments"]["received"] = self.getComments(linkedin_id,"received")
				user_info = self.person_char_obj.main(user_info, name)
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
				if field_name.startswith("comments"):
					cmmt_type = field_name.split("-")[1]
					more_url = "https://www.linkedin.com/voyager/api/identity/profiles/{0}/recommendations?start={1}&count={2}&q={3}".format(person_api_id,count,total, cmmt_type)
				self.randomWait()
				resp = self.session.get(more_url, headers=self.headers, proxies = self.proxy_dict)
				if resp.status_code == 200 and "json" in dir(resp):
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
				person["img_url"] = str(self.fixed_image_url) + str(img["masterImage"])
		user_info["profile"] = person

		user_info["contact"]["address_dict"]["locality"] = profile_section.get("locationName","")
		user_info["contact"]["address_dict"]["country"] = profile_section.get("location",{}).get("basicLocation",{}).get("countryCode","").upper()
		user_info["contact"]["address_dict"]["zip"] = profile_section.get("location",{}).get("basicLocation",{}).get("postalCode","")

		return user_info

	def getEducation(self, edu_details, user_info, person_api_id):
		print "in getEducation"
		edu_info = []
		try:
			edu_section = self.getAllFields( "educations", person_api_id, edu_details)
			for each in edu_section:
				edu = {
					"institute": each.get("schoolName",""),
					"degree": each.get("degreeName",""),
					"specialization": each.get("fieldOfStudy",""),
					"description": each.get("activities",""),
					"institute_logo":"",
					"year":""
				}
				if "timePeriod" in each and each["timePeriod"]:
					edu["year"] = self.parsePeriod(each["timePeriod"])
				if each.get("school",{}).get("logo",{}).get("com.linkedin.voyager.common.MediaProcessorImage",{}).get("id",""):
					edu["institute_logo"] = str(self.fixed_image_url) + str(each["school"]["logo"]["com.linkedin.voyager.common.MediaProcessorImage"]["id"])
				edu_info.append(edu)
		except Exception as e:
			print "Error in getEducation:\n",traceback.format_exc()
		user_info["education"] = edu_info
		return user_info

	def getExperience(self, exp_details, user_info, person_api_id):
		print "in getExperience"
		exp_info = []
		try:
			exp_section = self.getAllFields( "positions", person_api_id, exp_details)
			for each in exp_section:
				exp = {
					"position": each.get("title",""),
					"company": each.get("companyName",""),
					"location": each.get("locationName",""),
					"company_industry":"",
					"company_logo":"",
					"description": each.get("description",""),
					"year":"",
					"period":""
				}
				if "timePeriod" in each and each["timePeriod"]:
					exp["year"] = self.parsePeriod(each["timePeriod"])
					exp["period"] = self.getPeriodDiff(each["timePeriod"])
				if each.get("company",{}).get("miniCompany",{}).get("logo",{}).get("com.linkedin.voyager.common.MediaProcessorImage",{}).get("id",""):
					exp["company_logo"] = str(self.fixed_image_url) + str(each["company"]["miniCompany"]["logo"]["com.linkedin.voyager.common.MediaProcessorImage"]["id"])
				if each.get("company",{}).get("industries",[]):
					exp["company_industry"] = ", ".join(each["company"]["industries"])
				if exp['year']:  #as of now, we can't display exp without year. Ex. genpact india - amit chandra
					exp_info.append(exp)
		except Exception as e:
			print "Error in getExperience:\n", traceback.format_exc()
		user_info["experience"] = exp_info
		return user_info

	def getSkills(self, skill_details, user_info, person_api_id):
		print "in getSkills"
		try:
			skills_section = self.getAllFields( "skills", person_api_id, skill_details)
			user_info["skills"] = [ each["name"] for each in skills_section]
			if len(user_info["skills"]) >10:
				user_info["skills"] = user_info["skills"][:10]
		except Exception as e:
			print "Error in getSkills:\n", traceback.format_exc()
		return user_info

	def getMemberships(self, member_details, user_info, person_api_id):
		print "in getMemberships"
		org_info = []
		try:
			member_section = self.getAllFields("organizations", person_api_id, member_details)
			for each in member_section:
				org = {
					"position": each.get("position",""),
					"company": each.get("name",""),
					"year":"",
					"description": each.get("description",""),
					"period":""
				}
				if "timePeriod" in each and each["timePeriod"]:
					org["year"] = self.parsePeriod(each["timePeriod"])
					org["period"] = self.getPeriodDiff(each["timePeriod"])
				if org["company"]: #atleast this field should present
					org_info.append(org)
		except Exception as e:
			print "Error in getMemberships:\n", traceback.format_exc()
		user_info["membership"] = org_info
		return user_info

	def getPublications(self, pub_details, user_info, person_api_id):
		print "in getPublications"
		pub_info = []
		try:
			pub_section = self.getAllFields("publications", person_api_id, pub_details)
			for each in pub_section:
				pub = {
					"title": each.get("name",""),
					"date":"",
					"publisher": each.get("publisher",""),
					"description": each.get("description",""),
					"link": each.get("url",""),
				}
				if "date" in each and each["date"]:
					pub["date"] = self.dateParser(each["date"])
				if pub["title"]: #atleast this field should present
					pub_info.append(pub)
		except Exception as e:
			print "Error in getPublications:\n", traceback.format_exc()
		user_info["publications"] = pub_info
		return user_info

	def getHonors(self, honor_details, user_info, person_api_id):
		print "in getHonors"
		honors_info = []
		try:
			honor_section = self.getAllFields("honors", person_api_id, honor_details)
			for each in honor_section:
				honor = {
					"title": unidecode(each.get("title","")),
					"date":"",
					"description": each.get("description",""),
					"source": each.get("issuer",""),
				}
				if "issueDate" in each and each["issueDate"]:
					honor["date"] = self.dateParser(each["issueDate"])
				if honor["title"]: #atleast this field should present
					honors_info.append(honor)
		except Exception as e:
			print "Error in getHonors:\n", traceback.format_exc()
		user_info["honors"] = honors_info
		return user_info

	def getContacts(self, user_info, linkedin_id):
		print "in getContacts"
		contact_info = user_info["contact"]
		try:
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

			#to get address from address_dict
			sorted_keys = ["building","street","locality", "city", "state", "zip", "country"]
			contact_info["address"] = ", ".join( [contact_info["address_dict"][key] for key in sorted_keys if key in contact_info["address_dict"] and contact_info["address_dict"][key]])
		except Exception as e:
			print "Error in getContacts:\n",traceback.format_exc()
		user_info["contact"] = contact_info
		return user_info

	def getInterests(self, user_info, linkedin_id):
		print "in getInterests"
		interest_details = user_info["interests"]
		try:
			interest_dict = {
				"influencers": {"keyword":"INFLUENCER", "req_key":"firstName","pattern":"https://www.linkedin.com/in/{}/", "parent":"com.linkedin.voyager.identity.shared.MiniProfile"},
				"companies": {"keyword":"COMPANY", "req_key":"name","pattern":"https://www.linkedin.com/company-beta/{}/", "parent":"com.linkedin.voyager.entities.shared.MiniCompany"},
				"schools": {"keyword":"SCHOOL", "req_key":"schoolName","pattern":"https://www.linkedin.com/school/{0}/?legacySchoolId={0}", "parent":"com.linkedin.voyager.entities.shared.MiniSchool"},
				"groups": {"keyword":"GROUP", "req_key":"groupName","pattern":"https://www.linkedin.com/groups/{}", "parent":"com.linkedin.voyager.entities.shared.MiniGroup"}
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
						interest = {"name":"", "link":"","img_url":""}
						if key == "influencers":
							name = each.get("firstName","")
							name = name + " " + each.get("lastName","")
							interest["name"] = name.strip()
							if "publicIdentifier" in each and each["publicIdentifier"]:
								id = each["publicIdentifier"]
								interest["link"] = int_details["pattern"].format(id)
							logo_url = each.get("picture",{}).get("com.linkedin.voyager.common.MediaProcessorImage",{}).get("id","")
							if logo_url:
								interest["img_url"] = str(self.fixed_image_url) + str(logo_url)
						else:
							if int_details["req_key"] in each and each[int_details["req_key"]]:
								interest["name"] = each[int_details["req_key"]]
							if "objectUrn" in each and each["objectUrn"]:
								match = re.findall(r':([^:]+)$',each["objectUrn"])
								if match:
									id = match[0]
									interest["link"] = int_details["pattern"].format(id)
							logo_url = each.get("logo",{}).get("com.linkedin.voyager.common.MediaProcessorImage",{}).get("id","")
							if logo_url:
								interest["img_url"] = str(self.fixed_image_url) + str(logo_url)
						if interest["name"]:
							int_info.append(interest)
				interest_details[ key ] = int_info
		except Exception as e:
			print "Error in getInterests:\n", traceback.format_exc()
		user_info["interests"] = interest_details
		return user_info

	def addMemberships(self, exp_list):
		membership_data = []
		exp_data = deepcopy(exp_list)
		for each in exp_data:
			if "member of the board" in each["position"].lower():
				map(lambda x:each.pop(x,None),["location","company_logo","company_industry"])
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

	def getComments(self, linkedin_id, cmmt_type):
		comments_url = "https://www.linkedin.com/voyager/api/identity/profiles/{0}/recommendations?q={1}".format(linkedin_id,cmmt_type)
		comment_list = []
		to_check_field = "recommendee" if cmmt_type == "given" else "recommender"
		try:
			resp = self.session.get(comments_url, headers=self.headers, proxies = self.proxy_dict)
			if resp.status_code == 200 and "json" in dir(resp):
				comment_info = resp.json()
				comment_section = self.getAllFields("comments-{}".format(cmmt_type),linkedin_id,comment_info)
				for each in comment_section:
					comment_data = {
						"name":"",
						"linkedin_id":"",
						"occupation":"",
						"relationship": each.get("relationship",""),
						"date":"",
						"comment": unidecode(each.get("recommendationText","").strip())
					}
					person_name = ""
					if to_check_field in each and each[to_check_field]:
						comment_data["linkedin_id"] = each[to_check_field].get("publicIdentifier","")
						comment_data["occupation"] = unidecode(each[to_check_field].get("occupation","").strip())
						person_name = each[to_check_field].get("firstName","")
						person_name += " " + each[to_check_field].get("lastName","")
						person_name.strip()
						if person_name:
							comment_data["name"] = unidecode(person_name)
					if "lastModified" in each and each["lastModified"]:
						comment_data["date"] = str(datetime.utcfromtimestamp(each["lastModified"]/1000).strftime('%d %B, %Y')) #divided by 1000 to convert miliseconds => seconds
					if comment_data["comment"]:
						comment_list.append(comment_data)
		except Exception as e:
			print "Error in getComments:\n", traceback.format_exc()
		return comment_list

	def getVolunteerExperience(self, exp_details, user_info, person_api_id):
		print "in getVolunteerExperience"
		vol_exp_info = []
		try:
			vol_exp_section = self.getAllFields( "volunteerExperiences", person_api_id, exp_details)
			for each in vol_exp_section:
				vol_exp = {
					"position": unidecode(each.get("role","")),
					"company": unidecode(each.get("companyName","")),
					"cause": each.get("cause","").replace("_"," ").title(),
					"company_logo":"",
					"year":"",
					"period":""
				}
				if "timePeriod" in each and each["timePeriod"]:
					vol_exp["year"] = self.parsePeriod(each["timePeriod"])
					vol_exp["period"] = self.getPeriodDiff(each["timePeriod"])
				if each.get("company",{}).get("miniCompany",{}).get("logo",{}).get("com.linkedin.voyager.common.MediaProcessorImage",{}).get("id",""):
					vol_exp["company_logo"] = str(self.fixed_image_url) + str(each["company"]["miniCompany"]["logo"]["com.linkedin.voyager.common.MediaProcessorImage"]["id"])
				vol_exp_info.append(vol_exp)
		except Exception as e:
			print "Error in getVolunteerExperience:\n", traceback.format_exc()
		user_info["volunteer_experience"] = vol_exp_info
		return user_info

	def getCertifications(self, exp_details, user_info, person_api_id):
		print "in getCertifications"
		certificate_info = []
		try:
			certificate_section = self.getAllFields( "certifications", person_api_id, exp_details)
			for each in certificate_section:
				certificate = {
					"name": unidecode(each.get("name","")),
					"authority": unidecode(each.get("authority","")),
					"authority_logo":"",
				}
				logo_url = each.get("company",{}).get("logo",{}).get("com.linkedin.voyager.common.MediaProcessorImage",{}).get("id","")
				if logo_url:
					certificate["authority_logo"] = str(self.fixed_image_url) + str(logo_url)
				certificate_info.append(certificate)
		except Exception as e:
			print "Error in getCertifications:\n", traceback.format_exc()
		user_info["certifications"] = certificate_info
		return user_info

	def getProjects(self, project_details, user_info, person_api_id):
		print "in getProjects"
		projects_info = []
		try:
			project_section = self.getAllFields("projects", person_api_id, project_details)
			for each in project_section:
				project = {
					"title": unidecode(each.get("title","")),
					"description": unidecode(each.get("description","")),
					"year":"",
					"period": "",
					"contributors":[]
				}
				if "timePeriod" in each and each["timePeriod"]:
					project["year"] = self.parsePeriod(each["timePeriod"])
					project["period"] = self.getPeriodDiff(each["timePeriod"])
				if "members" in each and len(each["members"])>1:
					project["contributors"] = filter(None, map(lambda x:x["name"].title() if "name" in x else " ".join([x.get("member",{}).get("firstName",""), x.get("member",{}).get("lastName","")]).strip(), each["members"][1:]))
				if project["title"]: #atleast this field should present
					projects_info.append(project)
		except Exception as e:
			print "Error in getProjects:\n", traceback.format_exc()
		user_info["projects"] = projects_info
		return user_info

	def getPatents(self, patent_details, user_info, person_api_id):
		print "in getPatents"
		patents_info = []
		try:
			patent_section = self.getAllFields("patents", person_api_id, patent_details)
			for each in patent_section:
				patent = {
					"title": unidecode(each.get("title","")),
					"description": unidecode(each.get("description","")),
					"issuer": unidecode(each.get("localizedIssuerCountryName","")),
					"number": each.get("number",""),
					"inventors":[],
					"issue_date":"",
					"link": each.get("url","")
				}
				if "issueDate" in each and each["issueDate"]:
					patent["issue_date"] = self.dateParser(each["issueDate"])
				if "inventors" in each and each["inventors"]:
					patent["inventors"] = filter(None, map(lambda x:x["name"].title() if "name" in x else " ".join([x.get("member",{}).get("firstName",""), x.get("member",{}).get("lastName","")]).strip(), each["inventors"]))
				if patent["title"]: #atleast this field should present
					patents_info.append(patent)
		except Exception as e:
			print "Error in getPatents:\n", traceback.format_exc()
		user_info["patents"] = patents_info
		return user_info

	# def getLinkedinPosts(self,linkedin_id):
	# 	all_posts = []
	# 	data = {}
	# 	req_url = "https://www.linkedin.com/voyager/api/identity/profiles/{}/posts?count=10".format(linkedin_id)
	# 	resp = self.session.get(req_url, headers=self.headers, proxies = self.proxy_dict)
	# 	if resp.status_code == 200 and "json" in dir(resp):
	# 		data = resp.json()
	# 	if data and "elements" in data and data["elements"]:
	# 		post_data = data["elements"]
	# 		for each in post_data:
	# 			post = {
	# 				"title": unidecode(each.get("title","")),
	# 				"link": each.get("permaLink",""),
	# 				"date": "",
	# 				"image_link":""
	# 				}
	# 			if "postedDate" in each and each["postedDate"]:
	# 				post["date"] = self.dateParser(each["postedDate"])
	# 			if each.get("image",{}).get("com.linkedin.voyager.common.MediaProcessorImage",{}).get("id",""):
	# 				post["image_link"] = self.fixed_image_url + each["image"]["com.linkedin.voyager.common.MediaProcessorImage"]["id"]
	# 			if post["title"]:
	# 				all_posts.append(post)
	# 	return all_posts

	def getLinkedinActivity(self, user_info, linkedin_id):
		print "in getLinkedinActivity"
		all_activities = user_info["linkedin_activity"]
		try:
			activity_data = []
			to_check_date = datetime.now() - timedelta(days = 365)
			url = "https://www.linkedin.com/voyager/api/feed/updates?count=20&profileId={}&q=memberShareFeed".format(linkedin_id)
			resp = self.session.get(url, headers=self.headers, proxies = self.proxy_dict)
			if resp.status_code == 200 and "json" in dir(resp):
				data = resp.json()
				if "elements" in data and data["elements"]:
					activity_data = data["elements"]
			for each in activity_data:
				activity_date = 0
				content_section = each.get("value",{}).get("com.linkedin.voyager.feed.ShareUpdate",{})
				content_subsection = content_section.get("content",{})
				content = content_subsection.get(content_subsection.keys()[0],{}) if content_subsection else {}
				if content:
					activity = {
						"content": str(content_subsection.keys()[0].split(".")[-1].lstrip("Share")),
						"linkedin_link": each.get("permalink",""),
						"title": unidecode(content.get("title","")),
						"description": unidecode(content.get("description","")),
						"link": content.get("url",""),
						"text": " ".join(filter(None,map(lambda x: unidecode(x.get("value","")).strip(),content.get("text",{}).get("values",[])))),
						"image_link": content.get("image",{}).get("com.linkedin.voyager.common.MediaProxyImage",{}).get("url",""),
						"date": "",
						"num_likes": each.get("socialDetail",{}).get("totalSocialActivityCounts",{}).get("numLikes",0),
						"num_comments": each.get("socialDetail",{}).get("totalSocialActivityCounts",{}).get("numComments",0),
						"num_shares": each.get("socialDetail",{}).get("totalShares",0)
					}
					if "createdTime" in content_section and content_section["createdTime"]:
						activity_date = datetime.utcfromtimestamp(content_section["createdTime"]/1000)
						activity["date"] = str(activity_date.strftime('%d %B, %Y')) #divided by 1000 to convert miliseconds => seconds
					if activity_date and activity_date > to_check_date:
						all_activities.append(activity)
						if len(activity_data) == 20: break
		except Exception as e:
			print "Error in getLinkedinActivity:\n", traceback.format_exc()
		user_info["linkedin_activity"] = all_activities
		return user_info

	def getLanguages(self, language_details, user_info, person_api_id):
		print "in getLanguages"
		language_section = self.getAllFields("languages", person_api_id, language_details)
		user_info["languages"] = map(lambda x: x["name"], language_section)
		return user_info

if __name__ == '__main__':
	obj = LinkedinRequests()
	default_output = {
			"profile":{"name":"", "company":"","exec_summary":"", "influencer":0, "position":"", "img_url":""},
			"contact":{"website" : [],"address_dict" : {"building":"","street" : "","locality":"","city" : "","state" : "","zip" : "","country" : ""},"mobile" : [],"twitter_id" : [],"linkedin" : "","phone" : [],"address" : "","email" : [],"fax": []},
			"education":[],
			"experience":[],
			"volunteer_experience":[],
			"certifications":[],
			"skills" : [],
			"twitter_details": {},
			"membership":[],
			"publications": [],
			"honors":[],
			"projects":[],
			"languages":[],
			"comments": {"received":[],"given":[]},
			"interests":{"influencers":[],"companies":[],"groups":[],"schools":[]},
			"company_overview": {},
			"news":[],
			"existing_customer": False,
			"excel_info":{},
			"linkedin_activity":[],
			"personal_attributes":[]
		}
	obj.login()
	user_agent = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.36"
	link = "https://www.linkedin.com/in/koshzow/"
	name = "Christina Koshzow"
	company = "Branding Brand"
	session = ""
	a = time.time()
	res = obj.getPersonInfo(link, session, obj.csrf_token, user_agent, default_output, name, company)
	print json.dumps(res, indent=4)
	with open("linkedin_testing/{}|{}.json".format(name.replace(" ","_"),company.replace(" ","_")),"w") as f: json.dump(res,f,indent=4)
	print time.time() - a
