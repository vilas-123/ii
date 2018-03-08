import tweepy
from tweepy.error import TweepError
import json
import re
from unidecode import unidecode
from people.WordCloudTata import GenerateWordCloud
from datetime import datetime, timedelta
from common.get_proxy import GetProxyClass
from gearman import GearmanClient
#from people.twitterclassifier import TwitterClassifier



class Twitter(object):

	def __init__(self):
		with open("./web/config.json") as filename:
			self.config = json.load(filename)
		with open("people/linkedin_twitter_login.json") as fr:
			self.login_file = json.load(fr)
		self.proxy_url = GetProxyClass().getProxy()["https"]
		self.access_token = self.login_file["twitter"]["access_token"]
		self.access_token_secret = self.login_file["twitter"]["access_token_secret"]
		self.consumer_key = self.login_file["twitter"]["consumer_key"]
		self.consumer_secret = self.login_file["twitter"]["consumer_secret"]
		self.to_check_date = datetime.now() - timedelta(days = 365)
		self.gm_client = GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
		self.word_clod_obj = GenerateWordCloud()

	def get_all_tweets(self, twitter_link, person_name, company_id):
		person_name = "_".join(person_name.lower().split())
		screen_name = ""
		user_info = {}
		if twitter_link.startswith("http"):
			match = re.findall(r'twitter.com\/([^\/]*)\/?', twitter_link)
			if match:
				screen_name = match[0]
		else:
			screen_name = twitter_link.strip()
		if screen_name:
			try:
				auth = tweepy.OAuthHandler(self.consumer_key, self.consumer_secret)
				auth.set_access_token(self.access_token, self.access_token_secret)
				api = tweepy.API(auth, proxy = self.proxy_url)
				user = api.get_user(screen_name)
				

				tweets_list = []
				alltweets = api.user_timeline(screen_name = screen_name,count=100)
				if alltweets:
					oldest = alltweets[-1].id - 1
					oldest_tweet_time = alltweets[-1].created_at
					tweets_list = [{"time":str(tweet.created_at),"tweet": unidecode(tweet.text)} for tweet in alltweets if re.search(r'(#[^\s]+)', unidecode(tweet.text)) and not unidecode(tweet.text).startswith("RT") and tweet.created_at > self.to_check_date]
					while len(tweets_list) <= 10 and oldest_tweet_time > self.to_check_date:
						print "Hashtag not found, getting more tweets.."
						check_id = alltweets[-1].id - 1
						new_tweets = api.user_timeline(screen_name = screen_name,count=200,max_id=oldest)
						alltweets.extend(new_tweets)
						if new_tweets:
							oldest = new_tweets[-1].id - 1
							tweets_list.extend([{"time":str(tweet.created_at),"tweet": unidecode(tweet.text)} for tweet in new_tweets if re.search(r'(#[^\s]+)', unidecode(tweet.text)) and not unidecode(tweet.text).startswith("RT") and tweet.created_at > self.to_check_date])
							if check_id == oldest:
								break
						else:
							break
				tweets_list = tweets_list[:10]
				if tweets_list:
					all_tweet_data = " ".join([tweet_dict["tweet"] for tweet_dict in tweets_list if "tweet" in tweet_dict])
					# print all_tweet_data
					word_cloud_link = self.word_clod_obj.generateWordCloud(all_tweet_data, person_name, company_id)
					# all_tweets = " ".join(tweets_list)
					# print "all_tweets",all_tweets
					user_info = {
						"followers_count": str(user.followers_count),
						"friends_count": str(user.friends_count),
						"location": str(unidecode(user.location)),
						"twitter_name": str(unidecode(user.name)),
						"tweets":tweets_list,
						"hashtags_most_used":{},
						"most_retweeted":{},
						"word_cloud_link" : word_cloud_link,
						"verified": bool(user.verified),
						"description": str(unidecode(user.description))
					}
				if user_info:
					print "getting analysis of tweets"

					analysis_job =self.gm_client.submit_job("twitter_analysis", json.dumps({"screen_name" :screen_name}), poll_timeout = 100)
					if analysis_job.complete:
						worker_data = json.loads(analysis_job.result)
						if worker_data and "most_retweeted" in worker_data and worker_data["most_retweeted"]:
							user_info["most_retweeted"] = worker_data["most_retweeted"]
						if worker_data and "hashtags_most_used" in worker_data and worker_data["hashtags_most_used"]:
							user_info["hashtags_most_used"] = worker_data["hashtags_most_used"]
							#user_info["twitterIntrests"] = [{"TwitterMostUsedTag":str(eachTag), "TwitterIntrest":str(TwitterClassifier.TwitterInterestTest(eachTag))} for eachTag in worker_data["hashtags_most_used"]]
							#print "Twitter Classifir result>>", user_info["twitterInterests"]
							
						
			except TweepError:
				print "User has protected tweets"
		return user_info

if __name__ == '__main__':
	obj = Twitter()
	a = datetime.now()
	res = obj.get_all_tweets("mehulkapadia","mehul kapadia","dummy_testing")
	print json.dumps(res, indent=4)
	print "Time taken: ",datetime.now()-a
