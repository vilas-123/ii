import json
import re
import os
import pickle
import redis
import traceback
from pymongo import MongoClient
from common.agent3_script import Agent3Functions
from common.get_proxy import GetProxyClass

class Agent3(object):

	def __init__(self):
		with open("./web/config.json") as filename:
			self.config = json.load(filename)
		self.agent3_obj = Agent3Functions()
		self.proxy_dict = GetProxyClass().getProxy()
		# self.mongo_client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
		if self.config["mongo_security_flag"]:
			self.mongo_client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
		else:
			self.mongo_client = MongoClient()
		self.emp_collection = self.mongo_client["tata_company_data"]["agent3employees"]
		self.redis_session_db = redis.StrictRedis(host='localhost', port=6379, db=9)

	def getAgent3Profile(self, output, name, company, comp_strip_name):
		print "inside agent3"
		output["source"] = "agent3"
		session = self.getAgent3Session()
		matched_result = self.agent3_obj.getMatchedId(comp_strip_name,comp_strip_name, session)
		if "matched_id" in matched_result and matched_result["matched_id"]:
			matched_person = self.getPersonID(name, matched_result["matched_id"])
			if "id" in matched_person and matched_person["id"]:
				output = self.getDetails(session, matched_person, output)
		print "Linkedin ==> ", output["linkedin"]
		print "Twitter ==> ", output["twitter"]
		return output

	def getDetails(self, session, person, output):
		print "getting details.."
		output = self.getProfile(session, person, output)
		output = self.getInterests(session, person, output)
		output = self.getNews(session, person, output)
		return output

	def getProfile(self, session, person, result):
		try:
			url = "https://tata.agent3.net/api/executives/"
			res = session.get(url + person["id"], proxies = self.proxy_dict, timeout=3)
			if res.status_code == 200 and "json" in dir(res):
				resp = res.json()
				if "profileText" in resp and resp["profileText"]:
					result["exec_summary"] = resp["profileText"]
				if "emails" in resp and resp["emails"]:
					result["email"] = [ each["value"] for each in resp["emails"] if "value" in each and each["value"]]
				if "telephoneNumbers" in resp and resp["telephoneNumbers"]:
					result["phone"] = [ each["value"] for each in resp["telephoneNumbers"] if "value" in each and each["value"]]
				if "twitterHandles" in resp and resp["twitterHandles"]:
					twitter_ids = [ re.sub('@','',each["value"]) for each in resp["twitterHandles"] if "value" in each and each["value"]]
					result["twitter"] = twitter_ids[0] if twitter_ids else ""
				if "linkedInProfiles" in resp and resp["linkedInProfiles"]:
					linkedin_ids = [ re.sub('in/','',each["value"]) for each in resp["linkedInProfiles"] if "value" in each and each["value"]]
					result["linkedin"] = linkedin_ids[0] if linkedin_ids else ""
		except Exception, e:
			print "Error in getProfile:\n", traceback.format_exc()
		return result

	def getInterests(self, session, person, result):
		try:
			if os.path.isfile("recent_development/agent3data/topics_map.json"):
				with open("recent_development/agent3data/topics_map.json", "r") as fr:
					mapping_file = json.load(fr)
					mapping_file = mapping_file["data"]
				response = "{0} is mentioned in {1}% of news in last 7 days."
				url = "https://tata.agent3.net/api/executives/{}/trends"
				res = session.get(url.format(person["id"]), proxies = self.proxy_dict, timeout=3)
				result["following"] = []
				following = []
				if res.status_code == 200 and "json" in dir(res):
					resp = res.json()
					if "results" in resp and resp["results"] and "keywords" in resp["results"] and resp["results"]["keywords"]:
						following = resp["results"]["keywords"]
				for field in following:
					if "id" in field and field["id"]:
						matching_field = {"name":each["name"] for each in mapping_file if each["id"] == field["id"]}
						if matching_field:
							field_name = matching_field['name']
							response_text = response.format(field_name, field["score"] )
							each_interest = { "topic": field_name, "response": response_text}
							result["following"].append(each_interest)
		except Exception, e:
			print "Error in getInterests:\n", traceback.format_exc()
		return result

	def getNews(self, session, person, result):
		try:
			all_news = []
			result["news"] = []
			url = "https://tata.agent3.net/api/executives/{}/articles?limit=10&orderDirection=Descending"
			res = session.get(url.format(person["id"]), proxies = self.proxy_dict, timeout=3)
			if res.status_code == 200 and "json" in dir(res):
				resp = res.json()
				if "articles" in resp and resp["articles"]:
					all_news = resp["articles"]
			all_articles = [ each_news for each_news in all_news if "displayAs" in each_news and each_news["displayAs"] == "article"]
			for each_article in all_articles:
				news = {
					"link":"",
					"publish_date":"",
					"description":"",
					"sort_date":"",
					"heading":""
				}
				if "displayTextSmall" in each_article and each_article["displayTextSmall"]:
					news["heading"] = each_article["displayTextSmall"]
				if "displayTextMedium" in each_article and each_article["displayTextMedium"]:
					news["description"] = each_article["displayTextMedium"]
				if "sourceUrl" in each_article and each_article["sourceUrl"]:
					news["link"] = each_article["sourceUrl"]
				if "publishedDate" in each_article and each_article["publishedDate"]:
					news["publish_date"] = each_article["publishedDate"]
				if news["publish_date"]:
					date = re.findall(r'\d{4}-\d{2}-\d{2}', news['publish_date'])
					if date:
						news["sort_date"] = re.sub(r'-','',date[0])
				if news["heading"]:
					result["news"].append(news)
		except Exception, e:
			print "Error in getNews:\n", traceback.format_exc()
		return result

	def getAgent3Session(self):
		session = ""
		try:
			login_objs = json.loads(self.redis_session_db.get("LOGIN_REQ_OBJECTS"))
			if "agent3" in login_objs:
				session = pickle.loads(login_objs["agent3"])
		except Exception as e:
			print "Error in loading agent3 session:\n", traceback.format_exc()
		return session

	def getPersonID(self, person_name, agent3_comp_id):
		matched_person = {}
		res = self.emp_collection.find_one({"fullName": {"$regex": person_name, "$options":"i"}, "accounts": agent3_comp_id})
		if res:
			matched_person = res
		if not matched_person:
			all_emp = list(self.emp_collection.find({"accounts": agent3_comp_id}))
			for emp in all_emp:
				cleaned_person_name = re.sub(r'\s+',' ',re.sub('[^a-z0-9 ]',' ', person_name.strip().lower()))
				cleaned_db_name = re.sub(r'\s+',' ',re.sub('[^a-z0-9 ]',' ', emp.get('fullName','').strip().lower()))
				if cleaned_db_name == cleaned_person_name:
					matched_person = emp
					break
		return matched_person

if __name__ == '__main__':
	obj = Agent3()
	name = "Aamir Hussain"
	company_dict = {
		"stripped_name" : "CenturyLink",
		"company_name" : "Coca-Cola Enterprises corporation",
	}
	r = obj.getAgent3Profile(name, company_dict)
	print json.dumps(r, indent=4)
