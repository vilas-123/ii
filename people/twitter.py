import tweepy
from tweepy.error import TweepError
import json
import re
from unidecode import unidecode

class Twitter(object):
	
	def __init__(self):
		self.access_token = "514045233-AcBIY78lQEcTGB6Onfn6Kzx5bFwRipuGgzSgCYLG"
		self.access_token_secret =	"K8Gbb6RBRPAryZL2wqq4Sb7YiSSOzpp8IBzCPBA1amc4K"
		self.consumer_key = "pDQivIDhjLk2M8dr5Aw13EArN"
		self.consumer_secret = "rXlos1fdkLVcevM43iHarSGG9nntrgsvaPQx1kVvMrhVVZmlKK"

	def get_all_tweets(self, twitter_link):
		screen_name = ""
		user_info = {}
		match = re.findall(r'twitter.com\/([^\/]*)\/?', twitter_link)
		if match:
			screen_name = match[0]
		if screen_name:
			try:
				auth = tweepy.OAuthHandler(self.consumer_key, self.consumer_secret)
				auth.set_access_token(self.access_token, self.access_token_secret)
				api = tweepy.API(auth)
				tweets = api.user_timeline(screen_name,count=5)
				tweets_list = [{"time":str(tweet.created_at),"tweet": unidecode(tweet.text)} for tweet in tweets]
				user = api.get_user(screen_name)
				user_info = {
					"followers_count": user.followers_count,
					"friends_count": user.friends_count,
					"location": user.location,
					"twitter_name": user.name,
					"tweets":tweets_list
				}
			except TweepError:
				print "User has protected tweets"
		# print "TWEETS===>", json.dumps(user_info, indent=4)
		return user_info

if __name__ == '__main__':
	obj = Twitter()
	res = obj.get_all_tweets("https://twitter.com/vinay_bagare")
	print json.dumps(res, indent=4)
