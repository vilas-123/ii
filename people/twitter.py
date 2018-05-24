import re
import json
import logging
import traceback
from collections import Counter
from datetime import datetime, timedelta

import tweepy
from dateutil.tz import tzutc
from unidecode import unidecode
from gearman import GearmanClient
from dateutil.parser import parse

from common.get_proxy import GetProxyClass
from people.mongodb_query import DBQuery
from people.WordCloudTata import GenerateWordCloud

logging.basicConfig(format='%(levelname)s : %(pathname)s : %(lineno)s : %(message)s', level=logging.CRITICAL)


class Twitter(object):
    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)

        with open("people/linkedin_twitter_login.json") as fr:
            self.login_file = json.load(fr)

        self.access_token = self.login_file["twitter"]["access_token"]
        self.access_token_secret = self.login_file["twitter"]["access_token_secret"]
        self.consumer_key = self.login_file["twitter"]["consumer_key"]
        self.consumer_secret = self.login_file["twitter"]["consumer_secret"]

        self.mongo_obj = DBQuery()

        self.proxy_url = GetProxyClass().getProxy()["https"]
        self.to_check_date = datetime.now() - timedelta(days=365)
        self.word_clod_obj = GenerateWordCloud()
        self.gm_client = GearmanClient([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])

    def tweet_xtract(self, api, screen_name):
        try:
            logging.info('Extracting tweets for {}'.format(screen_name))
            user = api.get_user(screen_name)
            tweets = user.timeline(count=200, page=1)
            try:
                _tweets = user.timeline(count=200, page=2)
                tweets.extend(_tweets)
            except Exception:
                print traceback.format_exc()

            _tweets = []
            retwtd_users = []

            for twt in tweets:
                twt = twt._json
                tmp = {}

                tmp['text'] = twt['text']
                tmp['created_at'] = twt['created_at']

                tmp['hashtags'] = []
                for hashtag in twt['entities']['hashtags']:
                    tmp['hashtags'].append(hashtag['text'])

                tmp['urls'] = []
                for url in twt['entities']['urls']:
                    if 'twitter.com' not in url['expanded_url']:
                        tmp['urls'].append(url['expanded_url'])

                _tweets.append(tmp)

                if tmp['text'].startswith('RT'):
                    retwtd_users.append('@'+twt['retweeted_status']['user']['screen_name'])
                else:
                    retwtd_users.append('<NOT A RETWEET>')
        except Exception:
            logging.info('User << {} >> not found'.format(screen_name))
            user = None
            _tweets = []
            retwtd_users = []

        return user, _tweets, retwtd_users

    def get_twt_index(self, data, last_time):
        logging.info('Binary search for finding index of latest tweets in the list..')
        data_len = len(data)

        start = 0
        end = data_len
        while end - start > 1:
            mid = (start + end) // 2
            # print 'start: {}, mid: {}, end: {}'.format(start, mid, end)
            curr_date = parse(data[mid]['created_at'])

            if curr_date > last_time:
                start = mid
            elif curr_date < last_time:
                end = mid
            else:
                start = end

        return start

    def get_all_tweets(self, twitter_link, person_name, company_id):
        twt_data = self.mongo_obj.getTwitterData(person_name, company_id)
        last_tweet_time = twt_data.get('last_tweet_time', '')
        if not last_tweet_time:
            last_tweet_time = datetime(2006, 03, 21, tzinfo=tzutc())
        else:
            last_tweet_time = parse(last_tweet_time)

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
                api = tweepy.API(auth, proxy=self.proxy_url)

                user_info = {}
                user, tweets, retwtd_users = self.tweet_xtract(api, screen_name)

                if user:
                    ind = self.get_twt_index(tweets, last_tweet_time)
                    if parse(tweets[ind]['created_at']) > last_tweet_time:
                        tweets = tweets[:ind+1]
                        retwtd_users = retwtd_users[:ind+1]
                    elif tweets[:ind]:
                        tweets = tweets[:ind]
                        retwtd_users = retwtd_users[:ind]
                    else:
                        tweets = []
                        retwtd_users = []

                    retwtd_users = Counter(retwtd_users)
                    if '<NOT A RETWEET>' in retwtd_users:
                        retwtd_users.pop('<NOT A RETWEET>')
                    for i in retwtd_users:
                        twt_data['most_retweeted'][i] = retwtd_users[i] + twt_data['most_retweeted'].get(i, 0)
                    retwtd_users = twt_data['most_retweeted'].items()
                    retwtd_users.sort(key=lambda x: x[1], reverse=True)
                    retwtd_users = dict(retwtd_users[:10])

                    hashtags = [item['hashtags'] for item in tweets]
                    hashtags = ['#'+tag for hash_list in hashtags for tag in hash_list if hash_list]
                    hashtags = Counter(hashtags)
                    for i in hashtags:
                        twt_data['hashtags_most_used'][i] = hashtags[i] + twt_data['hashtags_most_used'].get(i, 0)
                    hashtags = twt_data['hashtags_most_used'].items()
                    hashtags.sort(key=lambda x: x[1], reverse=True)
                    hashtags = dict(hashtags[:10])

                    _10tweets = [{'tweet': i['text'], 'time': i['created_at']} for i in tweets if not i['text'].startswith('RT')]
                    top10_tweets = twt_data['top_ten_tweets']
                    top10_tweets.extend(_10tweets)
                    top10_tweets = {
                            (('tweet', i['tweet']), ('time', i['time']))
                            for i in top10_tweets
                    }
                    top10_tweets = [dict(i) for i in top10_tweets]
                    top10_tweets.sort(key=lambda x: parse(x['time']), reverse=True)
                    top10_tweets = top10_tweets[:10]

                    if tweets:
                        twt_data['last_tweet_time'] = str(tweets[0]['created_at'])
                    twt_data['tweet_data'] = tweets
                    twt_data['most_retweeted'] = retwtd_users
                    twt_data['hashtags_most_used'] = hashtags
                    twt_data['top_ten_tweets'] = top10_tweets
                    twt_data['link'] = twitter_link

                    self.mongo_obj.insertTwitterData(twt_data)

                    if top10_tweets:
                        _10tweets = ' '.join([i['tweet'] for i in top10_tweets])
                        person_name = "_".join(person_name.lower().split())
                        word_cloud_link = self.word_clod_obj.generateWordCloud(_10tweets, person_name, company_id)

                    user_info = {
                        "followers_count": str(user.followers_count),
                        "friends_count": str(user.friends_count),
                        "location": str(unidecode(user.location)),
                        "twitter_name": str(unidecode(user.name)),
                        "tweets": top10_tweets,
                        "hashtags_most_used": hashtags,
                        "most_retweeted": retwtd_users,
                        "word_cloud_link": word_cloud_link,
                        "verified": bool(user.verified),
                        "description": str(unidecode(user.description)),
                    }
            except Exception:
                print traceback.format_exc()
        return user_info


if __name__ == '__main__':
    twt_obj = Twitter()
    twt_link = 'https://twitter.com/satyanadella'
    person_name = 'Satya Nadella'
    company_id = '123'
    userinfo = twt_obj.get_all_tweets(twt_link, person_name, company_id)
