import re
import json
import tweepy
import traceback
from tqdm import tqdm
from pytz import UTC
from common.logger import Logger
from pymongo import MongoClient, ASCENDING, DESCENDING
from dateutil.parser import parse
from datetime import datetime
import time
from dateutil.relativedelta import relativedelta
from propensity.competition_view.competition_classifier import CompetitionClassifier

class TwitterCron():

    def __init__(self):
        self.logger = Logger.init_logger(self.__class__.__name__)
        mongo_conn = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        self.sfdc_db = mongo_conn["tata_sfdc_data"]
        self.twitter_collection = self.sfdc_db["competition_tweets"]
        access_token = "514045233-r6wpWvyQDKI3aYEuEgztF3OjphWoe33g8PF4elSi"
        access_token_secret = "9RqT4RJcMQgVzvWMeTaDmCRTMPDqwndGuiXnk2awUQ0DR"
        consumer_key = "UTKLbLteek4rrOKzn4xWLfNlR"
        consumer_secret = "Man0tHx7yRda455qKvbTTOEQr208Xcl4sCyp4VyCqvn65F4NGf"
        auth = tweepy.OAuthHandler(consumer_key, consumer_secret)
        auth.set_access_token(access_token, access_token_secret)
        self.api = tweepy.API(auth, wait_on_rate_limit=False, wait_on_rate_limit_notify=True)
        with open("./propensity/competition_view/twitter_handles.json") as f:
            self.twitter_handles = json.load(f)
        self.classifier_obj = CompetitionClassifier()

    def extract_tweets(self, screen_name, thres_date=""):
        try:
            self.logger.info("Extracting Tweets: " + screen_name)
            id_range = {}
            #self.logger.info("Extracting Tweets :%s ",screen_name)
            user_info = self.get_user_info(screen_name)
            if user_info:
                args_dict = dict(screen_name=screen_name, tweet_mode="extended")
                recent_tweets = list(self.twitter_collection.find({"user.id_str": user_info["id_str"]}).sort([("tweet_date", DESCENDING)]).limit(1))
                if recent_tweets:
                    args_dict["since_id"] = int(recent_tweets[0]["id"])
                    id_range["pre_since_id"] = int(recent_tweets[0]["id"])
                self.get_user_timeline(screen_name, args_dict, thres_date)
                #recent_tweets = list(self.twitter_collection.find({"user.id_str": user_info["id_str"]}).sort([("tweet_date", DESCENDING)]).limit(1))
                #if recent_tweets: id_range["post_since_id"] = int(recent_tweets[0]["id"])
                #older_tweets = list(self.twitter_collection.find({"user.id_str": user_info["id_str"]}).sort([("tweet_date", ASCENDING)]).limit(1))
                #if older_tweets: id_range["post_max_id"] = int(older_tweets[0]["id"])

            self.logger.info("------"*15)
        except Exception as e:
            self.logger.error("Error in extract_tweets:{0}\n{1}".format(traceback.format_exc(),e))
        return id_range

    def get_user_timeline(self, screen_name, args_dict, thres_date):
        count = 0
        for status in tqdm(tweepy.Cursor(self.api.user_timeline, **args_dict).items()):
            status_data = self.process_status(status)
            corrected_tweet = self.sfdc_db["competition_tweets_corrections"].find_one({"tweet_id_str":status_data["id_str"]})
            if not corrected_tweet:
                classified_tweet = self.sfdc_db["competition_tweets_classification"].find_one({"tweet_id_str":status_data["id_str"]})
                if not classified_tweet:
                    classified_data = self.classifier_obj.classify_text(status_data,{"section":"twitter"})
            self.twitter_collection.update({"id":status_data["id"]}, status_data, upsert=True)
            count +=1
            if thres_date and status_data.get("tweet_date") and thres_date.replace(tzinfo=UTC) > status_data["tweet_date"].replace(tzinfo=UTC):
                print "BREAKING BCZ LAST # MONTHS LIMIT CROSSED : ",status_data["tweet_date"]
                break
        return count

    def get_user_info(self, screen_name):
        user_info = {}
        try:
            response = self.api.get_user(screen_name)
            user_info = response._json
        except Exception as e:
            self.logger.warning("Handled Error: {0} :{1}".format(e,screen_name))
        return user_info

    def process_status(self, status):
        status_data = status._json
        tweet_text = status_data["full_text"]
        prefix = re.findall(r'RT @.+?:', tweet_text)
        if status_data.get("retweeted_status",{}).get("full_text", ""):
            tweet_text = status_data['retweeted_status']['full_text']
        status_data["tweet_text"] = (prefix[0] + " " + tweet_text) if prefix else tweet_text
        status_data["tweet_date"] = parse(status_data["created_at"])
        return status_data

    def update_records(self,screen_name,tweet_id_range,thres_date = ""):
        """ Updates the twitter record for each company from last tweet """
        try:
            if tweet_id_range.get("pre_since_id") and tweet_id_range["pre_since_id"] != tweet_id_range["post_since_id"]:
                args_dict = dict(screen_name=screen_name, tweet_mode="extended")
                args_dict["max_id"] = int(tweet_id_range["pre_since_id"])
                self.logger.info("updating records for:%s", screen_name)
                self.get_user_timeline(screen_name, args_dict, thres_date)
            else :
                self.logger.info("Found updated tweets as pre_since_id and post_since_id are same for :%s", screen_name)
                print "pre_since_id and post_since_id are same"
        except Exception as e:
            self.logger.error("Handled Error: {0}".format(e))

    def main(self):
        tracking_handles = sum(self.twitter_handles.values(),[])
        tracking_handles_searched = self.twitter_collection.distinct("user.screen_name")
        tracking_handles = list(set(tracking_handles).union(set(tracking_handles_searched)))
        try:
            thres_date = datetime.today() - relativedelta(months=+3)
            for screen_name in tqdm(tracking_handles):
                id_range = self.extract_tweets(screen_name,thres_date = thres_date)
                # self.update_records(screen_name,id_range)
        except Exception as e:
            self.logger.error("Error in main: {0}\n{1}".format(traceback.format_exc(),e))


if __name__ == '__main__':
    obj = TwitterCron()
    obj.main()
