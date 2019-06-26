import time
import json
import redis
import traceback
from tqdm import tqdm
from itertools import islice
from gearman import GearmanWorker
from socketIO_client import SocketIO
from datetime import datetime, timedelta
from propensity.competition_view.twitter_cron import TwitterCron
from propensity.competition_view.blog_crawler import ParaExtractor
from propensity.competition_view.competition_classifier import CompetitionClassifier
socketIO = SocketIO('localhost', 9054, transports=['websocket'])

class CompetitionViewCorrection():

    def __init__(self):
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=5)
        self.prefix_name, self.redis_ttl = "competition_view", 3600
        self.twitter_cron_obj = TwitterCron()
        self.blog_crawler_obj = ParaExtractor()
        self.classifier_obj = CompetitionClassifier()
        self.gm_worker = GearmanWorker(["localhost:4730"])
        self.gm_worker.register_task("competition_view_correction", self.main)
        self.emit_event_name = "competition_view_correction"

    def get_all_tweets(self, user_info, start_date, end_date):
        all_tweets = []
        try:
            user_id_str = user_info["id_str"]
            screen_name = user_info["screen_name"]
            if user_id_str not in self.twitter_cron_obj.twitter_collection.distinct("user.id_str"):
                print "Fetching tweets for the first time.."
                self.twitter_cron_obj.extract_tweets(screen_name)
            all_tweets = list(self.twitter_cron_obj.twitter_collection.aggregate([
                {"$match":{
                    "user.id_str": user_id_str,
                    "tweet_date":{"$gte": start_date, "$lte":end_date}
                    }},
                {"$lookup":{
                    "from": "competition_tweets_classification",
                    "localField": "id_str",
                    "foreignField": "tweet_id_str",
                    "as": "classify_doc"
                    }},
                {"$addFields":{"classify_doc":{"$ifNull":[{"$arrayElemAt":["$classify_doc",0]},{}]}}},
                {"$project":{
                    "_id":0,
                    "tweet_text":1,
                    "id_str":1,
                    "id":1,
                    "classification_results":"$classify_doc.classification_results",
                    "verified":"$user.verified",
                    "name":"$user.name",
                    "screen_name":"$user.screen_name",
                    "profile_image_url":"$user.profile_image_url",
                    "urls": "$entities.urls.expanded_url",
                    "tweet_date": "$tweet_date"
                    }},
                {"$sort":{"tweet_date":-1}}
                ]))
            for each in all_tweets:
                each["tweet_date"] = datetime.strftime(each["tweet_date"],"%I:%m %p - %d %b %y")
        except Exception as e:
            print "Error in get_all_tweets:\n", traceback.format_exc(), e
        return all_tweets

    def get_twitter_data(self, json_data):
        data_dict = {}
        try:
            screen_name = json_data["screen_name"]
            start_dt = json_data.get("start_date","")
            end_dt = json_data.get("end_date", "")

            if json_data.get("autocomplete_flag", False):
                twitter_users = self.search_twitter_users(screen_name)
                data_dict["autocomplete_results"] = twitter_users

            elif start_dt and end_dt:
                end_dt = datetime.strftime(datetime.strptime(end_dt,"%d/%m/%Y") + timedelta(days=1), "%d/%m/%Y")
                start_date = datetime.strptime(start_dt,"%d/%m/%Y")
                end_date = datetime.strptime(end_dt,"%d/%m/%Y")

                redis_key = self.prefix_name + "_" + "_".join([screen_name,start_dt,end_dt]).replace(" ","_")
                all_tweets = self.get_redis_Data(redis_key)
                if not all_tweets:
                    print "Redis data not present for: ", screen_name
                    user_info = self.twitter_cron_obj.get_user_info(screen_name)
                    if user_info:
                        all_tweets = self.get_all_tweets(user_info, start_date, end_date)
                        self.store_redis_data(all_tweets, redis_key)
                    else:
                        data_dict["error"] = "User @{} does not exists.".format(screen_name)

                if all_tweets:
                    view_limit = 10
                    offset = json_data.get("offset",0)
                    filtered_tweets = self.sampling(all_tweets, view_limit, offset)
                    data_dict["recent_tweets"] = self.classify_data_list(filtered_tweets, json_data)
                    data_dict["total_count"] = len(all_tweets)
                    data_dict["limit"] = view_limit
                    data_dict["classification_values"] = {
                        "primary_theme": ["testimony","business","technology"],
                        "secondary_theme": ["testimony","business","technology"],
                        "objective": ["consideration","awareness","decision"],
                        "lob": self.classifier_obj.keyword_classifier.keyword_dict
                        }
        except Exception as e:
            print "Error in get_twitter_data:\n", traceback.format_exc(), e
        return data_dict

    def get_blog_data(self, json_data):
        data_dict = {}
        try:
            blog_link = json_data["link"]
            redis_key = self.prefix_name + "_" + str(blog_link).replace(" ","_")
            para_list = self.get_redis_Data(redis_key)
            if not para_list:
                para_list = self.blog_crawler_obj.extractDataFromLinks(blog_link)
                self.store_redis_data(para_list, redis_key)

            if para_list:
                view_limit = 10
                offset = json_data.get("offset",0)
                filtered_paras = self.sampling(para_list, view_limit, offset)
                data_dict["blog_texts"] = self.classify_data_list(filtered_paras, json_data)
                data_dict["total_count"] = len(filtered_paras)
                data_dict["limit"] = view_limit
                data_dict["classification_values"] = {
                    "primary_theme": ["testimony","business","technology"],
                    "secondary_theme": ["testimony","business","technology"],
                    "objective": ["consideration","awareness","decision"],
                    "lob": self.classifier_obj.keyword_classifier.keyword_dict
                    }
        except Exception as e:
            print "Error in get_blog_data:\n", traceback.format_exc(), e
        return data_dict

    def search_twitter_users(self, query):
        results = []
        try:
            a = time.time()
            results = self.twitter_cron_obj.api.search_users(query, count=5)
            results = filter(None,map(lambda usr:dict(filter(lambda x:x[0] in ["name","screen_name","profile_image_url","verified"],usr._json.items())), results))
            print "Total time:", time.time()-a
        except Exception as e:
            print "Error in search_twitter_users:\n", traceback.format_exc(), e
        return results

    def store_redis_data(self, data, redis_key):
        try:
            self.redis_obj.setex(redis_key, self.redis_ttl, json.dumps(data))
        except Exception as e:
            print "Error in store_redis_data:\n", traceback.format_exc(), e
        print "Saved data in redis: ", redis_key

    def get_redis_Data(self, redis_key):
        redis_data = []
        try:
            if self.redis_obj.exists(redis_key):
                redis_data = json.loads(self.redis_obj.get(redis_key))
        except Exception as e:
            print "Error in get_redis_Data:\n", traceback.format_exc(),e
        return redis_data

    def sampling(self, data_list, limit, offset):
        offset = offset * limit
        return list(islice(islice(data_list, offset, None), limit))

    def classify_data_list(self, data_list, json_data):
        for data_dict in tqdm(data_list, desc="Classifying..", ncols=80):
            data_dict = self.classifier_obj.classify_text(data_dict, json_data)
        return data_list

    def correct_twitter_data(self, json_data):
        try:
            user_details = {
                "email_id": json_data["email"].strip().lower(),
                "username": json_data["username"],
                "time": int(time.time() * 1000)
                }
            correction_data = json_data["correction_data"]
            tweet_id_str = correction_data["id_str"]
            delete_flag = correction_data.get("delete", False)
            print "Updating...", tweet_id_str
            mongo_doc = self.twitter_cron_obj.twitter_collection.find_one({"id_str": tweet_id_str})
            data_to_save = {
                "tweet_id": mongo_doc["id"],
                "tweet_id_str": tweet_id_str,
                "tweet_text": mongo_doc["tweet_text"]
                }
            if delete_flag:
                data_to_save["delete_tweet"] = True
            else:
                data_to_save["classification_results"] = dict(filter(lambda x:x[1],correction_data["results"].items()))
                self.classifier_obj.tweets_classification_collection.update({"tweet_id_str": tweet_id_str}, data_to_save, upsert=True)

            data_to_save.update({"corrected_by":user_details})
            self.twitter_cron_obj.sfdc_db["competition_tweets_corrections"].update({"id_str": tweet_id_str}, data_to_save, upsert=True)
        except Exception as e:
            print "Error in correct_twitter_data:\n", traceback.format_exc(), e

    def main(self, gjob, gdata):
    # def main(self, json_data):
        print "Call received.."
        try:
            json_data = json.loads(gdata.data)
            data_to_send = {"socket_id":json_data["socket_id"]}
            data_dict = {}
            if json_data["section"] == "twitter":
                if json_data.get("correction_data",{}):
                    self.correct_twitter_data(json_data)
                else:
                    data_dict = self.get_twitter_data(json_data)
            else:
                print "Need to handle Blogs section"
                if json_data.get("correction_data",{}):
                    pass
                else:
                    data_dict = self.get_blog_data(json_data)

            data_to_send.update(data_dict)
            socketIO.emit(self.emit_event_name, data_to_send)
            print "Emitted to UI"
            print "-------"*15
        except Exception as e:
            print "Error in main:\n", traceback.format_exc(), e

        return json.dumps({})

if __name__ == '__main__':
    obj = CompetitionViewCorrection()
    print "Waiting for call..!!"
    obj.gm_worker.work()
    # obj.get_blog_data({
    #     "section":"blog",
    #     "link":'https://www.emeoutlookmag.com/news/mwc-exclusive-vodafones-phil-skipper-on-the-future-of-iot'
    #     })
    # # with open("twitter_handles.json") as f:
    # #     twitter_handles = json.load(f)
    # # tracking_handles = sum(twitter_handles.values(),[])
    # # for each in tracking_handles:
    # #     obj.main({
    # #         "twitter_section":True,
    # #         "screen_name":each,
    # #         "start_date":"10/06/2014",
    # #         "end_date": "22/06/2019",
    # #         "socket_id":"test"
    # #         })
