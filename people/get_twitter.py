import tweepy
import re
import json
from helper.cleaner import Cleaner
from unidecode import unidecode
from common.get_proxy import GetProxyClass
import many_stop_words
from nltk.corpus import stopwords
import traceback

class TwitterSearch():

	def __init__(self):
		self.cleaner_obj = Cleaner()
		self.proxy_url = GetProxyClass().getProxy()["https"]
		print self.proxy_url
		with open("people/linkedin_twitter_login.json") as fr:
			self.login_file = json.load(fr)
		self.access_token = self.login_file["twitter"]["access_token"]
		self.access_token_secret = self.login_file["twitter"]["access_token_secret"]
		self.consumer_key = self.login_file["twitter"]["consumer_key"]
		self.consumer_secret = self.login_file["twitter"]["consumer_secret"]
		self.stopwords_list = list(set( list(many_stop_words.get_stop_words()) + stopwords.words() ))

	def search_person(self, person_name, company):
		print "inside get_twitter"
		screen_name = ""
		try:
			total_pages = 4
			person_name, company = person_name.lower().strip(), company.lower().strip()
			company = self.cleaner_obj.synonymsMatch(company, True)
			company = " ".join([ word for word in company.split() if word not in self.stopwords_list ] )
			print "Name: ",person_name,"\tCompany Name: ", company
			auth = tweepy.OAuthHandler(self.consumer_key, self.consumer_secret)
			auth.set_access_token(self.access_token, self.access_token_secret)
			api = tweepy.API(auth, proxy = self.proxy_url)
			for page in range(1,total_pages):
				# print "***** Page Number : ", page
				users = api.search_users(person_name,20,page)
				for each in users:
					# print each._json["name"],"------" ,each._json["screen_name"]
					twitter_name = each._json["name"].lower().strip()
					description = unidecode(each._json["description"]).lower().strip()
					description = re.sub(r'[^a-z0-9 ]', " ", description)
					desc_list, company_list = description.split(), company.split()
					if person_name == twitter_name and set(company_list) < set(desc_list):
						# print "MATCHING ==>", each._json["screen_name"]
						alltweets = api.user_timeline(screen_name = each._json["screen_name"],count=100)
						#checking if first 100 tweets of him has company name
						tweets_list = [unidecode(tweet.text) for tweet in alltweets if re.search(r'('+'|'.join(company_list)+r')',unidecode(tweet.text).lower())]
						if tweets_list:
							screen_name = each._json["screen_name"]
							break
				if screen_name or len(users)<20:
					break
		except Exception as e:
			print "Error in finding twitter id", traceback.format_exc(), e
		return screen_name

if __name__ == '__main__':
	obj = TwitterSearch()
	res =  obj.search_person("sachin bansal", "flipkart")
	if not res:
		print "Result: Not found"
	else:
		print "Result: ",res
