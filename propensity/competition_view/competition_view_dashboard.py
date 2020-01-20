import json
import re
import os
import redis
import time
import nltk
import randomcolor
import pandas as pd
import numpy as np
import itertools
import traceback
from pymongo import MongoClient
from datetime import datetime
from collections import OrderedDict,Counter
from tqdm import tqdm
from nltk.stem import WordNetLemmatizer
# from wordcloud import WordCloud, STOPWORDS
from people.wordcloud_tata import WordCloud, STOPWORDS
import matplotlib.pyplot as plt
from gearman import GearmanWorker
from nltk.tokenize import word_tokenize
from socketIO_client import SocketIO
socketIO = SocketIO('localhost', 9054, transports=['websocket'])

class CompetitionViewDashboard():
    def __init__(self):
        with open("propensity/competition_view/twitter_handles.json","r") as rf:
            self.twitter_handles = json.load(rf)
        client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        self.sfdc_db = client["tata_sfdc_data"]
        self.stop_words = list(set(STOPWORDS))
        self.stop_words.extend(["think","thank","youre","will","thanks","help"])
        self.gm_worker = GearmanWorker(["localhost:4730"])
        self.gm_worker.register_task("competition_view_dashboard", self.interface)
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=5)
        self.redis_ttl = 86400
        print ("Running CompetitionViewDashboard !!!")

    def emit_data_to_ui(self, instant, data_to_ui):
        try:
            if instant.get("get_tweets_data",False):
                socketIO.emit("competition_view_dashboard_pagination", data_to_ui)
            else:
                socketIO.emit("competition_view_dashboard", data_to_ui)
            print "DATA EMITTED TO UI"
        except Exception:
            print "Error in Emitting Data\n",traceback.format_exc()


    def convert_date_range(self, date_range,dmy_format=False):
        converted_range = []
        if dmy_format:
            s_day,s_mon,s_yr = date_range[0].split("-")
            e_day,e_mon ,e_yr = date_range[1].split("-")
            start_date = s_yr + "-" + s_mon + "-"+ s_day
            end_date = e_yr + "-" + e_mon + "-" + e_day
        else:
            ## y/m/d format tp d/m/y format
            s_yr,s_mon,s_day = date_range[0].split("-")
            e_yr,e_mon ,e_day = date_range[1].split("-")
            start_date = s_day + "-" + s_mon + "-"+ s_yr
            end_date = e_day + "-" + e_mon + "-" + e_yr
        converted_range = [start_date, end_date]
        return converted_range

    def readMongoData(self,date_range,instant):
        competition_mongo_data = []
        agg_pipeline = []
        try:
            start_yr,start_month,start_day = map(int,date_range[0].split("-"))
            end_yr,end_month,end_day = map(int,date_range[1].split("-"))
            date_filter = {"$match":{"tweet_date":{"$gte" : datetime(start_yr,start_month,start_day),"$lte": datetime(end_yr,end_month,end_day)}}}
            agg_pipeline.append(date_filter)
            if instant["filters"].get("region",[]):
                region_filter = {"$match":{"region.region":{"$in": instant["filters"]["region"]}}}
                agg_pipeline.append(region_filter)
            if instant["filters"].get("competitor",[]) and not instant["filters"].get("sources",[]):
                competitor_filter = {"$match":{"screen_name":{"$in": instant["filters"]["competitor"]}}}
                agg_pipeline.append(competitor_filter)
            elif instant["filters"].get("sources",[]) and not instant["filters"].get("competitor",[]):
                sources = ["_".join(e.split()).lower() for e in instant["filters"]["sources"]]
                source_filter = {"$match":{"source_type":{"$in": sources}}}
                agg_pipeline.append(source_filter)
            elif instant["filters"].get("competitor",[]) and instant["filters"].get("sources",[]):
                sources = ["_".join(e.split()).lower() for e in instant["filters"]["sources"]]
                source_filter = {"$match":{"source_type":{"$in": sources}}}
                competitor_filter = {"$match":{"mentions_data.screen_name":{"$in": instant["filters"]["competitor"]}}}
                agg_pipeline.extend([source_filter,competitor_filter])
            if instant["filters"].get("lob",""):
                lob_filter = {"$match":{"lob.lob":instant["filters"]["lob"]}}
                agg_pipeline.append(lob_filter)

            agg_pipeline.append({"$project":{"_id":0}})
            competition_mongo_data = list(self.sfdc_db["competition_tweets_processed"].aggregate(agg_pipeline))
            ### Sort data on dates in descending order
            competition_mongo_data = sorted(competition_mongo_data,key = lambda x : x["tweet_timestamp"],reverse=True)
            # print len(competition_mongo_data)
        except Exception:
            print "Error in Reading Data From Mongo\n",traceback.format_exc()

        return competition_mongo_data

    def get_complete_date_range(self,instant, max_min = False):
        complete_date_range = []
        if max_min:
            current_date_range = self.sfdc_db["competition_tweets_processed"].find_one({},{"date_range":1})["date_range"]
            complete_date_range = self.convert_date_range(current_date_range, dmy_format=True)
        else:
            complete_date_range = self.sfdc_db["competition_tweets_processed"].find_one({},{"week_range":1})["week_range"]
        return complete_date_range

    def get_user_specific_data(self, instant):
        data_valid = False
        user_data = {}
        try:
            user_data = self.sfdc_db["competition_dashboard_user_data"].find_one({"user_id": str(instant["userId"])},{"_id":0})
            if user_data:
                data_timestamp = self.sfdc_db["competition_tweets_processed"].find_one({},{"_id":0})["timestamp"]
                if user_data["timestamp"] >= data_timestamp:
                    data_valid = True
        except Exception:
            print traceback.format_exc()
        return user_data, data_valid

    def save_user_data(self, instant, date_range):
        data_to_save = {}
        data_to_save["username"] = instant["username"]
        data_to_save["user_id"] = str(instant["userId"])
        data_to_save["email_id"] = instant["email"]
        data_to_save["timestamp"] = int(time.time())
        data_to_save["date_range"] = date_range
        self.sfdc_db["competition_dashboard_user_data"].update({"user_id":str(instant["userId"])},data_to_save,upsert=True)
        print "USER DATA SAVED"

    def format_tweet_date(self, each_data):
        date_time_str = ""
        t_stamp = each_data["tweet_timestamp"]
        time_ = datetime.utcfromtimestamp(t_stamp).strftime("%I:%M %p")
        date_ =  datetime.utcfromtimestamp(t_stamp).strftime('%d %B %Y')
        date_str = time_ + " - " + date_
        return date_str

    def read_redis_data(self,offset):
        tweets = []
        redis_key = 'competitor_dashboard_tweets'
        if self.redis_obj.exists(redis_key):
            redis_data = json.loads(self.redis_obj.get(redis_key))
            tweets = redis_data[str(offset)]
        return tweets

    def save_tweets_in_redis(self, mongo_tweets):
        ## genearte chunks of data each of size 10 using yield
        redis_key = "competitor_dashboard_tweets"
        tweet_chunks = list(self.divide_chunks(mongo_tweets,10))
        data_to_redis = {index : t_data for index,t_data in enumerate(tweet_chunks)}
        self.redis_obj.setex(redis_key, self.redis_ttl, json.dumps(data_to_redis))
        print "Saved data in redis: ", redis_key

    def divide_chunks(self, tweets_data, n):
        # looping till length l
        for i in range(0, len(tweets_data), n):
            yield tweets_data[i:i + n]

    def get_tweet_tags(self, each_data):
        tags = []
        try:
            if each_data["objective"]:
                tags.append(each_data["objective"].title())
            if each_data["themes"]:
                for each_theme in each_data["themes"]:
                    tags.append(each_theme["theme"].title())
                    if each_theme["sub_themes"]:
                        tags.extend([s_theme.title() for s_theme in each_theme["sub_themes"]])
            if each_data["lob"]:
                for each_lob in each_data["lob"]:
                    tags.append(each_lob["lob"].title())
                    if each_lob["sub_lob"]:
                        tags.extend([s_lob.title() for s_lob in each_lob["sub_lob"]])
        except Exception:
            print traceback.format_exc()
        return tags

    def prepare_tweets_data(self, tweets_mongo_data):
        final_data = []
        tweets_text = []
        print "Getting All Tweets"
        if tweets_mongo_data:
            try:
                for each_data in tqdm(tweets_mongo_data):
                    temp_data = OrderedDict()
                    temp_data["verified"] = each_data["verified"]
                    temp_data["name"] = each_data["name"]
                    temp_data["screen_name"] = each_data["screen_name"]
                    temp_data["tweet_text"] = each_data["tweet_text"]
                    temp_data["tags"] = list(set(each_data["tags"]))
                    temp_data["profile_image_url"] = each_data["profile_image_url"]
                    temp_data["tweet_date"] = self.format_tweet_date(each_data)
                    temp_data["timestamp"] = each_data["tweet_timestamp"]
                    final_data.append(temp_data)
                    tweets_text.append(each_data["tweet_text"])
                final_data = sorted(final_data,key=lambda x:x["timestamp"],reverse=True)
            except Exception:
                print "Error in preparing Tweets Data\n",traceback.format_exc()

        return final_data, tweets_text

    def generate_word_cloud(self, tweets_text, filters):
        print "Generating Word Cloud Data.."
        wordcloud_data = []
        try:
            if tweets_text:
                random_color = randomcolor.RandomColor()
                lemmatizer = WordNetLemmatizer()
                wc_string = " ".join(tweets_text)
                remove_links = re.sub(r'http\S+', '', wc_string)
                clean_unicode = re.sub(r"\\[a-z][a-z]?[0-9]+", '', remove_links)
                clean_data = re.sub('[^A-Za-z ]+', '', clean_unicode)
                clean_words = clean_data.split(" ")
                ## Lemmatize the words and reduce them to their root form
                stemmed_words= [lemmatizer.lemmatize(each_token.lower()) for each_token in clean_words if each_token.lower() not in self.stop_words and len(each_token) > 2]
                tagged_words = nltk.pos_tag(stemmed_words)
                tags_to_ignore = ["PRP","PRP$","RB","RBR","RBS","WRB","VB","VBD","VBG","VBN","VBP","VBZ","WP","WP$","JJ"]
                final_words = [each_word[0] for each_word in tagged_words if each_word[1] not in tags_to_ignore]
                word_count = OrderedDict(sorted(Counter(final_words).items(),key = lambda kv:kv[1],reverse=True))
                min_count = min(word_count.values())
                max_count = max(word_count.values())
                for word, count in word_count.items():
                    temp_dict = {}
                    temp_dict["text"] = word
                    if not min_count == max_count:
                        temp_dict["size"] = int(round(self.re_range(count,min_count,max_count,10,90)))
                    else:
                        if min_count == max_count and count <5:temp_dict["size"] =count *20
                        else: temp_dict["size"] =count
                    temp_dict["tooltip"] = str(count)
                    temp_dict["color"] = random_color.generate()[0]
                    wordcloud_data.append(temp_dict)
                wordcloud_data = wordcloud_data[:200] if len(wordcloud_data) > 200 else wordcloud_data
        except Exception:
            print "Error in Generating WordCloud\n",traceback.format_exc()
        # print json.dumps(wordcloud_data)
        return wordcloud_data

    def prepare_lob_data(self, themes_lob_data, each_data, ref_key):
        try:
            if each_data["lob"]:
                for each_lob in each_data["lob"]:
                    lob_name = each_lob["lob"]
                    if ref_key not in themes_lob_data:
                        themes_lob_data[ref_key] = {}
                        themes_lob_data[ref_key][lob_name] = {}
                        themes_lob_data[ref_key][lob_name]["sub_lob"] = {}
                        themes_lob_data[ref_key][lob_name][lob_name] = 1
                        if each_lob["sub_lob"]:
                            for s_lob in each_lob["sub_lob"]:
                                themes_lob_data[ref_key][lob_name]["sub_lob"][s_lob] = 1

                    elif ref_key in themes_lob_data:
                        if lob_name in themes_lob_data[ref_key]:
                            themes_lob_data[ref_key][lob_name][lob_name] += 1
                            if each_lob["sub_lob"]:
                                for s_lob in each_lob["sub_lob"]:
                                    if s_lob in themes_lob_data[ref_key][lob_name]["sub_lob"]:
                                        themes_lob_data[ref_key][lob_name]["sub_lob"][s_lob] += 1
                                    else:
                                        themes_lob_data[ref_key][lob_name]["sub_lob"][s_lob] = 1
                        else:
                            themes_lob_data[ref_key][lob_name] = {}
                            themes_lob_data[ref_key][lob_name]["sub_lob"] = {}
                            themes_lob_data[ref_key][lob_name][lob_name] = 1
                            if each_lob["sub_lob"]:
                                for s_lob in each_lob["sub_lob"]:
                                    themes_lob_data[ref_key][lob_name]["sub_lob"][s_lob] = 1
        except Exception:
            print traceback.format_exc()
        return themes_lob_data

    def get_lob_count(self, themes_lob_data, graph_key):
        lob_count = OrderedDict()
        try:
            lob_data = themes_lob_data.get(graph_key,{})
            if lob_data:
                for lob, each_lob_dict in lob_data.items():
                    lob_count[lob] = each_lob_dict[lob]

        except Exception:
            print traceback.format_exc()
        return lob_count

    def get_competitors_count(self, themes_competitor_data, graph_key):
        temp_dict = OrderedDict()
        try:
            competitor_count_dict = themes_competitor_data.get(graph_key,{})
            if competitor_count_dict:
                for sub_theme, competitor_dict in competitor_count_dict.items():
                    temp_dict[sub_theme] = OrderedDict(sorted(competitor_dict.items(), key = lambda kv:kv[1],reverse = True))
        except Exception:
            print traceback.format_exc()
        return temp_dict

    def re_range(self, d_value,d_min,d_max,r_min,r_max):
        re_value = r_min
        try:
            re_value = float((((d_value - d_min) * (r_max - r_min)) / (d_max - d_min)) + r_min) if d_value > 0 else float(r_min)
        except Exception:
            print (traceback.format_exc())
        return re_value

    def merge_graph_data(self, coordinate_dict, themes_lob_data, themes_competitor_data ,wordcloud_graph):
        print "Merging data"
        radius_range = [value_dict["count"] for ref_key,value_dict in coordinate_dict.items()]
        min_rad = min(radius_range)
        max_rad = max(radius_range)
        final_graph_data = []
        coordinate_shades = {
            "Testimony": "blue",
            "Business" : "yellow",
            "Technology": "red"
        }
        shade_dict = {
                "red": ["#f22411","#f66558","#faa7a0"],
                "yellow" : ["#fbae1b","#fcc65f","#fddfa4"],
                "blue" : ["#325efc","#6f8efd","#adbffe"]
                }
        try:
            for graph_key, graph_values in coordinate_dict.items():
                temp_data = OrderedDict()
                temp_data["x"] = graph_values["x_axis"]
                temp_data["y"] = graph_values["y_axis"]
                # temp_data["count"] = graph_values["count"]   ## For Now keep it as Count
                if graph_key == "|":
                    temp_data["r"] = 0
                else:
                    temp_data["r"] = self.re_range(graph_values["count"], min_rad, max_rad,5,20)
                temp_data["x_label"] = graph_values["x_label"]
                temp_data["y_label"] = graph_values["y_label"]
                temp_data["tooltip_data"] = {}

                if wordcloud_graph:
                    # s_theme_counts = graph_values["sub_themes"].values()
                    temp_data["tooltip_data"]["sub_themes"] = {s_theme: s_tvalue*10 for s_theme,s_tvalue in graph_values["sub_themes"].items()}
                    temp_data["tooltip_data"]["competitors_sub_theme_count"] = self.get_competitors_count(themes_competitor_data, graph_key)
                else:
                    temp_data["tooltip_data"]["sub_themes"] = OrderedDict(sorted(graph_values["sub_themes"].items(),key= lambda kv:kv[1],reverse=True)[:4]) if len(graph_values["sub_themes"]) > 4 else graph_values["sub_themes"]
                    temp_data["tooltip_data"]["lob_count"] = self.get_lob_count(themes_lob_data, graph_key)
                    if graph_key == "|":
                        temp_data["color"] = "#ffffff"
                    else:
                        temp_data["color"] = shade_dict[coordinate_shades[graph_values["y_label"]]][graph_values["x_axis"]-1]

                final_graph_data.append(temp_data)
        except Exception:
            print traceback.format_exc()

        return final_graph_data

    def prepare_competitor_data(self,themes_competitor_data, each_theme, competitor_name ,ref_key):
        try:
            if each_theme["sub_themes"]:
                for s_theme in each_theme["sub_themes"]:
                    if ref_key not in themes_competitor_data:
                        themes_competitor_data[ref_key] = {}
                        themes_competitor_data[ref_key][s_theme] = {}
                        themes_competitor_data[ref_key][s_theme][competitor_name] = 1

                    elif ref_key in themes_competitor_data:
                        if s_theme not in themes_competitor_data[ref_key]:
                            themes_competitor_data[ref_key][s_theme] = {}
                            themes_competitor_data[ref_key][s_theme][competitor_name] = 1
                        else:
                            if competitor_name not in themes_competitor_data[ref_key][s_theme]:
                                themes_competitor_data[ref_key][s_theme][competitor_name] = 1
                            else:
                                themes_competitor_data[ref_key][s_theme][competitor_name] += 1
        except Exception:
            print traceback.format_exc()

        return themes_competitor_data


    def create_themes_graph_data(self, themes_mongo_data, wordcloud_graph = False):
        print "Preparing Initial Graph Data"
        themes_graph_data = OrderedDict()
        themes_lob_data = OrderedDict()
        themes_competitor_data = OrderedDict()
        temp_data = []
        x_label = ["",'Awareness','Consideration','Decision']   ## objectives
        y_label = ["",'Testimony','Business',"Technology"]    ## Themes
        reference_dict = {"|".join(list(each_tup)):(x_label.index(each_tup[0]),y_label.index(each_tup[1])) for each_tup in list(itertools.product(x_label,y_label))}
        if wordcloud_graph:
            themes_graph_data["graph_type"] = "wordcloud graph"
        else:
            themes_graph_data["graph_type"] = "bubble graph"
        themes_graph_data["data"] = []
        themes_graph_data["x_label"] = x_label
        themes_graph_data["y_label"] = y_label
        if themes_mongo_data:
            coordinate_dict = OrderedDict()
            ## creating an empty data dictionary -only for ui
            coordinate_dict["|"] = OrderedDict()
            coordinate_dict["|"]["x_axis"] = 0
            coordinate_dict["|"]["y_axis"] = 0
            coordinate_dict["|"]["count"] = 0
            coordinate_dict["|"]["x_label"] = ""
            coordinate_dict["|"]["y_label"] = ""
            coordinate_dict["|"]["sub_themes"] = {}
            for each_data in tqdm(themes_mongo_data):
                if each_data["objective"]:
                    try:
                        objective = each_data["objective"].title()
                        if each_data["themes"]:
                            ##### USES COMPETITOR NAME AND NOT SCREEN NAME
                            competitor_name = each_data["name"]
                            for each_theme in each_data["themes"]:
                                each_theme["theme"] = each_theme["theme"].title()
                                ref_key = objective + "|" + each_theme["theme"]
                                if wordcloud_graph:
                                    themes_competitor_data = self.prepare_competitor_data(themes_competitor_data,each_theme, competitor_name, ref_key)
                                else:
                                    themes_lob_data = self.prepare_lob_data(themes_lob_data, each_data, ref_key)
                                if ref_key not in coordinate_dict:
                                    coordinate_dict[ref_key] = OrderedDict()
                                    coordinate_dict[ref_key]["x_axis"] = reference_dict[ref_key][0]
                                    coordinate_dict[ref_key]["y_axis"] = reference_dict[ref_key][1]
                                    coordinate_dict[ref_key]["count"] = 1
                                    coordinate_dict[ref_key]["x_label"] = objective
                                    coordinate_dict[ref_key]["y_label"] = each_theme["theme"]
                                    coordinate_dict[ref_key]["sub_themes"] = {}
                                    if each_theme["sub_themes"]:
                                        for s_theme in each_theme["sub_themes"]:
                                            coordinate_dict[ref_key]["sub_themes"][s_theme] = 1

                                elif ref_key in coordinate_dict:
                                    coordinate_dict[ref_key]["count"] += 1
                                    if each_theme["sub_themes"]:
                                        for s_theme in each_theme["sub_themes"]:
                                            if s_theme not in coordinate_dict[ref_key]["sub_themes"]:
                                                coordinate_dict[ref_key]["sub_themes"][s_theme] = 1
                                            else:
                                                coordinate_dict[ref_key]["sub_themes"][s_theme] += 1

                    except Exception:
                        print "Error in themes graph data\n",traceback.format_exc()
            if wordcloud_graph:
                themes_graph_data["data"].extend(self.merge_graph_data(coordinate_dict, themes_lob_data, themes_competitor_data, wordcloud_graph))
            else:
                themes_graph_data["data"].extend(self.merge_graph_data(coordinate_dict, themes_lob_data, themes_competitor_data, wordcloud_graph))

        # print json.dumps(themes_graph_data["data"])
        return themes_graph_data

    def twitter_analysis_data(self, tweets_mongo_data):
        print "Preparing Analysis Data..."
        analysis_dict = OrderedDict()
        likes,retweets,mentions = 0,0,0
        total_tweets = len(tweets_mongo_data)
        theme_count_dict = {}
        likes_theme_count = {}
        mentions_theme_count = {}
        retweet_theme_count = {}
        if tweets_mongo_data:
            for each_tweet_data in tqdm(tweets_mongo_data):
                try:
                    if each_tweet_data["likes"]:likes += 1
                    if each_tweet_data["retweet_count"]:retweets += 1
                    if each_tweet_data["mentions_count"]:mentions +=1
                    if each_tweet_data["themes"]:
                        for each_theme in each_tweet_data["themes"]:
                            if each_theme["theme"] not in theme_count_dict:
                                theme_count_dict[each_theme["theme"]] = 1
                            elif each_theme["theme"] in theme_count_dict:
                                theme_count_dict[each_theme["theme"]] += 1
                            if each_tweet_data["likes"] and each_theme["theme"] not in likes_theme_count:
                                likes_theme_count[each_theme["theme"]] = 1
                            elif each_tweet_data["likes"] and each_theme["theme"] in likes_theme_count:
                                likes_theme_count[each_theme["theme"]] += 1
                            if each_tweet_data["retweet_count"] and each_theme["theme"] not in retweet_theme_count:
                                retweet_theme_count[each_theme["theme"]] = 1
                            elif each_tweet_data["retweet_count"] and each_theme["theme"] in retweet_theme_count:
                                retweet_theme_count[each_theme["theme"]] += 1
                            if each_tweet_data["mentions_count"] and each_theme["theme"] not in mentions_theme_count:
                                mentions_theme_count[each_theme["theme"]] = 1
                            if each_tweet_data["mentions_count"] and each_theme["theme"] in mentions_theme_count:
                                mentions_theme_count[each_theme["theme"]] += 1
                except Exception:
                    print "error in generating twitter analysis data\n",traceback.format_exc()

            analysis_dict["tweets"] = {
                        "percent" : 100,
                        "count" : total_tweets,
                        "tooltip_data" : [{theme.title() : round((count/float(total_tweets))*100,1) for theme,count in theme_count_dict.items()}]
                        }
            analysis_dict["likes"] = {
                            "percent" : round((likes/float(total_tweets))*100,1) ,
                            "count" : likes,
                            "tooltip_data": [{l_theme.title() : round((l_count/float(total_tweets))*100,1) for l_theme,l_count in likes_theme_count.items()}]
                            }

            analysis_dict["retweets"] = {
                            "percent" : round((retweets/float(total_tweets))*100,1) ,
                            "count" : retweets,
                            "tooltip_data": [{r_theme.title() : round((r_count/float(total_tweets))*100,1) for r_theme,r_count in retweet_theme_count.items()}]
                            }
            analysis_dict["mentions"] = {
                            "percent" : round((mentions/float(total_tweets))*100,1) ,
                            "count" : mentions,
                            "tooltip_data": [{m_theme.title() : round((m_count/float(total_tweets))*100,1) for m_theme,m_count in mentions_theme_count.items()}]
                            }
        return analysis_dict

    def get_competitor_filters(self, instant):
        competitors_list = []
        try:
            if instant["filters"].get("sources",[]):
                sources = ["_".join(e.split()).lower() for e in instant["filters"]["sources"]]

            if instant["filters"].get("lob","") and not instant["filters"].get("sources",[]) and not instant["filters"].get("region",[]):
                ## Only Lob Filter Applied
                temp_list =  list(self.sfdc_db["competition_tweets_processed"].distinct("screen_name",{"lob.lob":instant["filters"]["lob"]}))
            elif instant["filters"].get("sources",[]) and not instant["filters"].get("lob","") and not instant["filters"].get("region",[]):
                ## Only Sources Filter Applied
                temp_list = list(self.sfdc_db["competition_tweets_processed"].distinct("mentions_data.screen_name",{"source_type":{"$in":sources}}))
            elif instant["filters"].get("region",[]) and not instant["filters"].get("lob","") and not instant["filters"].get("sources",[]):
                ## Only Region Filter Applied
                temp_list = list(self.sfdc_db["competition_tweets_processed"].distinct("screen_name",{"region.region":{"$in":instant["filters"]["region"]}}))

            elif instant["filters"].get("lob","") and instant["filters"].get("sources",[]) and not instant["filters"].get("region",[]):
                ### Both lob and sources filters are applied
                temp_list = list(self.sfdc_db["competition_tweets_processed"].distinct("mentions_data.screen_name",{"lob.lob":instant["filters"]["lob"],"source_type":{"$in":sources}}))

            elif instant["filters"].get("lob","") and instant["filters"].get("region",[]) and not instant["filters"].get("sources",[]):
                ## Both LOB and Region Filter Applied
                temp_list = list(self.sfdc_db["competition_tweets_processed"].distinct("screen_name",{"lob.lob":instant["filters"]["lob"],"region.region":{"$in":instant["filters"]["region"]}}))

            elif instant["filters"].get("region",[]) and  instant["filters"].get("sources",[]) and not instant["filters"].get("lob",""):
                ## Both Sources and Region  Filter Applied
                temp_list = list(self.sfdc_db["competition_tweets_processed"].distinct("mentions_data.screen_name",{"region.region":instant["filters"]["region"],"source_type":{"$in":sources}}))

            elif instant["filters"].get("lob","") and instant["filters"].get("region",[]) and instant["filters"].get("sources",[]):
                ## All 3 Filters Applied
                temp_list = list(self.sfdc_db["competition_tweets_processed"].distinct("mentions_data.screen_name",{"lob.lob":instant["filters"]["lob"],"region.region":instant["filters"]["region"],"source_type":{"$in":sources}}))
            else:
                ## No Filters Applied
                temp_list =  list(self.sfdc_db["competition_tweets_processed"].distinct("screen_name",{"source_type":"competitors"}))

            competitors_list = [e_name for e_name in temp_list if e_name not in instant["filters"].get("competitor",[]) and e_name in self.twitter_handles["competitors"]]
            # competitors_list = [e_name for e_name in temp_list if e_name in self.twitter_handles["competitors"]]
        except Exception:
            print "error in getting competitor filters\n",traceback.format_exc()

        return competitors_list

    def get_lob_filters(self, instant):
        lob_list = []
        try:
            if instant["filters"].get("sources",[]):
                sources = ["_".join(e.split()).lower() for e in instant["filters"]["sources"]]

            if instant["filters"].get("competitor",[]) and not instant["filters"].get("sources",[]) and not instant["filters"].get("region",[]):
                ## Only Competitor Filter Applied
                temp_list = list(self.sfdc_db["competition_tweets_processed"].distinct("lob.lob",{"screen_name":{"$in":instant["filters"]["competitor"]}}))
            elif instant["filters"].get("sources",[]) and not instant["filters"].get("competitor",[]) and not instant["filters"].get("region",[]):
                ## Only Sources filter Applied
                temp_list = list(self.sfdc_db["competition_tweets_processed"].distinct("lob.lob",{"source_type":{"$in":sources}}))

            elif instant["filters"].get("region",[]) and not instant["filters"].get("sources",[]) and not instant["filters"].get("competitor",[]):
                ## Only Region Filter Applied
                temp_list = list(self.sfdc_db["competition_tweets_processed"].distinct("lob.lob",{"region.region":{"$in":instant["filters"]["region"]}}))

            elif instant["filters"].get("competitor",[]) and instant["filters"].get("sources",[]) and not instant["filters"].get("region",[]):
                ## Both Competitor and Sources filter applied
                temp_list = list(self.sfdc_db["competition_tweets_processed"].distinct("lob.lob",{"screen_name":{"$in":instant["filters"]["competitor"]},"mentions_data.source_type":{"$in":sources}}))

            elif instant["filters"].get("competitor",[]) and instant["filters"].get("region",[]) and not instant["filters"].get("sources",[]):
                ## Both Competitor and Region Filters Applied
                temp_list = list(self.sfdc_db["competition_tweets_processed"].distinct("lob.lob",{"screen_name":{"$in":instant["filters"]["competitor"]},"region.region":{"$in":instant["filters"]["region"]}}))
            elif instant["filters"].get("region",[]) and instant["filters"].get("sources",[]) and not instant["filters"].get("competitor",[]):
                ## Both Sources and Region Filters Applied
                temp_list = list(self.sfdc_db["competition_tweets_processed"].distinct("lob.lob",{"source_type":{"$in":sources},"region.region":{"$in":instant["filters"]["region"]}}))

            elif instant["filters"].get("competitor",[]) and instant["filters"].get("sources",[]) and instant["filters"].get("region",[]):
                ## All 3 Filters Applied
                temp_list = list(self.sfdc_db["competition_tweets_processed"].distinct("lob.lob",{"mentions_data.source_type":{"$in":sources},"region.region":{"$in":instant["filters"]["region"]},"screen_name":{"$in":instant["filters"]["competitors"]}}))
            else:
                ### No filter
                temp_list = list(self.sfdc_db["competition_tweets_processed"].distinct("lob.lob"))

            lob_list = [l_name for l_name in temp_list if l_name != instant["filters"].get("lob","")]
            # lob_list = temp_list
        except Exception:
            print "Error in getting lob filters\n",traceback.format_exc()
        return lob_list

    def get_sources_filters(self, instant):
        sources_list = []
        try:
            if instant["filters"].get("competitor",[]) and not instant["filters"].get("lob",[]) and not instant["filters"].get("region",[]):
                ### Only Competitor filter applied
                temp_list = list(self.sfdc_db["competition_tweets_processed"].distinct("mentions_data.source_type",{"screen_name":{"$in":instant["filters"]["competitor"]}}))
            elif instant["filters"].get("lob",[]) and not instant["filters"].get("competitor",[]) and not instant["filters"].get("region",[]):
                ### Only Lob Filter Applied
                temp_list = list(self.sfdc_db["competition_tweets_processed"].distinct("source_type",{"lob.lob":instant["filters"]["lob"]}))

            elif instant["filters"].get("region",[]) and not instant["filters"].get("competitor",[]) and not instant["filters"].get("lob",[]):
                ## Only Region Filter Applied
                temp_list = list(self.sfdc_db["competition_tweets_processed"].distinct("source_type",{"region.region":{"$in":instant["filters"]["region"]}}))

            elif instant["filters"].get("competitor",[]) and instant["filters"].get("lob",[]) and not instant["filters"].get("region",[]):
                ## Both Competitor and lob filters applied
                temp_list = list(self.sfdc_db["competition_tweets_processed"].distinct("mentions_data.source_type",{"screen_name":{"$in":instant["filters"]["competitor"]},"lob.lob":instant["filters"]["lob"]}))

            elif instant["filters"].get("competitor",[]) and instant["filters"].get("region",[]) and not instant["filters"].get("lob",[]):
                ## Both Competitor and Region Filter Applied
                temp_list = list(self.sfdc_db["competition_tweets_processed"].distinct("mentions_data.source_type",{"screen_name":{"$in":instant["filters"]["competitor"]},"region.region":{"$in":instant["filters"]["region"]}}))

            elif instant["filters"].get("lob",[]) and instant["filters"].get("region",[]) and not instant["filters"].get("competitor",[]):
                ## Both LOB  and Region Fiters Applied
                temp_list = list(self.sfdc_db["competition_tweets_processed"].distinct("source_type",{"lob.lob":instant["filters"]["lob"],"region.region":{"$in":instant["filters"]["region"]}}))

            elif instant["filters"].get("competitor",[]) and instant["filters"].get("lob",[]) and instant["filters"].get("region",[]):
                ## All 3 Filters Applied
                temp_list = list(self.sfdc_db["competition_tweets_processed"].distinct("mentions_data.source_type",{"screen_name":{"$in":instant["filters"]["competitor"]},"region.region":{"$in":instant["filters"]["region"]},"lob.lob":instant["filters"]["lob"]}))

            else:
                ## No Filter Applied
                temp_list = list(self.sfdc_db["competition_tweets_processed"].distinct("source_type"))

            sources_list = [" ".join(s_name.split("_")).lower() for s_name in temp_list if s_name and s_name not in instant["filters"].get("sources",[]) and s_name not in ["","competitors"]]
        except Exception:
            print "Error in getting sources\n",traceback.format_exc()

        return sources_list

    def get_region_filters(self, instant):
        region_list = []
        try:
            if instant["filters"].get("sources",[]):
                sources = ["_".join(e.split()).lower() for e in instant["filters"]["sources"]]

            if instant["filters"].get("competitor",[]) and not instant["filters"].get("lob","") and not instant["filters"].get("sources",[]):
                ## Only Competitor Filter Applied
                temp_list = list(self.sfdc_db["competition_tweets_processed"].distinct("region.region", {"screen_name":{"$in":instant["filters"]["competitor"]}}))
            elif instant["filters"].get("lob","") and not instant["filters"].get("competitor",[]) and not instant["filters"].get("sources",[]):
                ## Only LOB Filter Applied
                temp_list = list(self.sfdc_db["competition_tweets_processed"].distinct("region.region", {"lob.lob":instant["filters"]["lob"]}))
            elif instant["filters"].get("sources",[]) and not instant["filters"].get("lob","") and not instant["filters"].get("competitor",[]):
                ## Only Sources Filter Applied
                temp_list = list(self.sfdc_db["competition_tweets_processed"].distinct("region.region", {"source_type":{"$in":instant["filters"]["sources"]}}))

            elif instant["filters"].get("competitor",[]) and instant["filters"].get("lob","") and not instant["filters"].get("sources",[]):
                ## Both Competitor and LOB filters applied
                temp_list = list(self.sfdc_db["competition_tweets_processed"].distinct("region.region",{"screen_name":{"$in":instant["filters"]["competitor"]}, "lob.lob":instant["filters"]["lob"]}))

            elif instant["filters"].get("competitor",[]) and instant["filters"].get("sources",[]) and not instant["filters"].get("lob",""):
                ## Both Competitor and Sources Filter Applied
                temp_list = list(self.sfdc_db["competition_tweets_processed"].distinct("region.region",{"screen_name":{"$in":instant["filters"]["competitor"]},"mentions_data.source_type":{"$in":instant["filters"]["sources"]}}))

            elif instant["filters"].get("lob","") and instant["filters"].get("sources",[]) and not instant["filters"].get("competitor",[]):
                ## Both LOB and Sources Filters Applied
                temp_list = list(self.sfdc_db["competition_tweets_processed"].distinct("region.region",{"lob.lob":instant["filters"]["lob"], "source_type":{"$in":instant["filters"]["sources"]}}))

            elif instant["filters"].get("competitor",[]) and instant["filters"].get("lob","") and instant["filters"].get("sources",[]):
                ## All 3 Filters Applied
                temp_list = list(self.sfdc_db["competition_tweets_processed"].distinct("region.region",{"screen_name":{"$in":instant["filters"]["competitor"]},"mentions_data.source_type":{"$in":instant["filters"]["sources"]}, "lob.lob":instant["filters"]["lob"]}))
            else:
                ## No Filter
                temp_list = list(self.sfdc_db["competition_tweets_processed"].distinct("region.region"))

            region_list = [reg for reg in temp_list if reg not in instant["filters"].get("region",[]) and reg != ""]
        except Exception:
            print "Error in getting regions\n",traceback.format_exc()
        return region_list

    def get_filters(self,instant):
        filters_dict = OrderedDict()
        multiselect_filters = OrderedDict()
        try:
            if instant.get("filters",{}):
                comp_filters =   self.get_competitor_filters(instant)
                lob_filters = self.get_lob_filters(instant)
                source_filters = self.get_sources_filters(instant)
                region_filters = self.get_region_filters(instant)
                if comp_filters:
                    filters_dict["competitor"] = comp_filters
                    multiselect_filters["competitor"]= True
                if lob_filters:
                    filters_dict["lob"] = lob_filters
                    multiselect_filters["lob"] = False
                if source_filters:
                    filters_dict["sources"] = source_filters
                    multiselect_filters["sources"] = True
                if region_filters:
                    filters_dict["region"] = region_filters
                    multiselect_filters["region"] = True
            else:
                filters_dict["competitor"] = list(self.sfdc_db["competition_tweets_processed"].distinct("screen_name",{"source_type":"competitors"}))
                multiselect_filters["competitor"]= True
                filters_dict["lob"] = list(self.sfdc_db["competition_tweets_processed"].distinct("lob.lob"))
                multiselect_filters["lob"] = False
                filters_dict["sources"] = ["cxo","analyst houses"]
                multiselect_filters["sources"] = True
                filters_dict["region"] = list(self.sfdc_db["competition_tweets_processed"].distinct("region.region"))
                multiselect_filters["region"] = True

        except Exception:
            print "Error in get filters\n",traceback.format_exc()

        return filters_dict, multiselect_filters

    def prepare_dashboard_data(self,tweets_mongo_data, data_to_ui, instant, selected_date, wordcloud_flow = False):
        try:
            tweets_data,tweets_text = self.prepare_tweets_data(tweets_mongo_data)
            tweet_chunks = list(self.divide_chunks(tweets_data,10))
            if len(tweet_chunks) > instant["offset"]:
                data_to_ui["competition_view_data"]["tweets"] = tweet_chunks[instant["offset"]]
            else:
                data_to_ui["competition_view_data"]["tweets"] = []

            data_to_ui["competition_view_data"]["wordcloud"] = self.generate_word_cloud(tweets_text, instant["filters"])
            data_to_ui["competition_view_data"]["twitter_analysis"] = self.twitter_analysis_data(tweets_mongo_data)
            data_to_ui["competition_view_data"]["filters"],data_to_ui["competition_view_data"]["multiselect_filters"] = self.get_filters(instant)
            data_to_ui["competition_view_data"]["date_range"] = self.get_complete_date_range(instant)
            data_to_ui["competition_view_data"]["selected_date"] = selected_date
            if wordcloud_flow:
                data_to_ui["competition_view_data"]["themes"] = self.create_themes_graph_data(tweets_mongo_data,wordcloud_graph = True)
            else:
                data_to_ui["competition_view_data"]["themes"] = self.create_themes_graph_data(tweets_mongo_data)
                # print json.dumps(data_to_ui)

        except Exception:
            print "Error in prepare dashboard data\n",traceback.format_exc()
        return data_to_ui

    def get_tweets_data_date_range(self, instant):
        date_range, selected_date = [],[]
        try:
            ### Step 1 - Check user Data in collection "competition_dashboard_user_data"
            user_data, data_valid = self.get_user_specific_data(instant)
            if user_data and data_valid:
                if instant["filters"].get("date_range",[]):
                    # date_range = instant["filters"]["date_range"]
                    date_range = self.convert_date_range(instant["filters"]["date_range"],dmy_format=True)
                    selected_date = instant["filters"]["date_range"]
                    self.save_user_data(instant, date_range)
                else:
                    date_range = user_data["date_range"]
                    selected_date = self.convert_date_range(date_range)
            else:
                date_range = self.get_complete_date_range(instant,max_min = True)
                selected_date = []
                self.save_user_data(instant, date_range)
        except Exception:
            print "ERROR IN DATE FUNCTION\n",traceback.format_exc()
        return date_range, selected_date

    def main(self, instant):
        try:
            selected_date = []
            data_to_ui = {"sId":instant["socket_id"], "competition_view_data":{}}
            date_range, selected_date = self.get_tweets_data_date_range(instant)
            ## Get Mongo Data According to filters given
            tweets_mongo_data = self.readMongoData(date_range, instant)
            if not instant["filters"].get("lob",""):
                ### If no filters then initial page flow
                data_to_ui= self.prepare_dashboard_data(tweets_mongo_data, data_to_ui, instant,selected_date)
            else:
                data_to_ui = self.prepare_dashboard_data(tweets_mongo_data, data_to_ui, instant, selected_date, wordcloud_flow =True)
            # print json.dumps(data_to_ui['competition_view_data']["selected_date"])
            self.emit_data_to_ui(instant, data_to_ui)

        except Exception :
            print "Error in main\n",traceback.format_exc()

    def interface(self, gjob, gdata):
        print ("Call Received")
        # import pdb; pdb.set_trace()
        instant = json.loads(gdata.data)
        print json.dumps(instant,indent=4)
        self.main(instant)
        return json.dumps({})


if __name__ == '__main__':
    instant = {
        "username": "sanjeev",
        "socket_id": "842y-HLdd2UEkHwjAAAF",
        "userId": 4,
        "filters": {
            "lob": "",
            "competitor": ["airtelindia"],
            "sources": ""
            },
        # "filters":{},
        "offset": 0,
        "email": "sanjeev.nair2@contractor.tatacommunications.com",

    }
    # CompetitionViewDashboard().main(instant)
    CompetitionViewDashboard().gm_worker.work()
