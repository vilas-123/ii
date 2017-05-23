import tweepy
import json
import re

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
			auth = tweepy.OAuthHandler(self.consumer_key, self.consumer_secret)
			auth.set_access_token(self.access_token, self.access_token_secret)
			api = tweepy.API(auth)
			tweets = api.user_timeline(screen_name,count=5)
			tweets_list = [{"id":tweet.id_str, "time":str(tweet.created_at),"tweet":tweet.text.encode("utf-8")} for tweet in tweets]
			user = api.get_user(screen_name)
			user_info = {
				"description" : user.description,
				"followers_count": user.followers_count,
				"friends_count": user.friends_count,
				"id": user.id_str,
				"location": user.location,
				"name": user.name,
				"url": user.url,
				"tweets":tweets_list
			}
		return user_info

if __name__ == '__main__':
	obj = Twitter()
	obj.get_all_tweets("https://twitter.com/_sachinbansal")
