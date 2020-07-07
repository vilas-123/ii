import re
import json
import time
import traceback
from pymongo import MongoClient,ASCENDING, DESCENDING
from tqdm import tqdm
from datetime import datetime
from collections import OrderedDict,Counter
from python3_gearman import GearmanWorker
from socketIO_client import SocketIO
socketIO = SocketIO('localhost', 9054, transports=['websocket'])

class CompetitionDatabase(object):
    def __init__(self):
        super(CompetitionDatabase,self).__init__()
        client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        self.sfdc_db = client["tata_sfdc_data"]

    def get_mongo_data_using_filter(self,diary,filters,distinct):
        aggregate = []
        mongo_data = []
        
        if distinct == "competitor":
            aggregate.append({
                "$match" : {"source_type": {"$eq": "competitors"}}
            })
        
        elif distinct == "sources":
            aggregate.append({
                "$match" : {"source_type": {"$in": ["analyst houses","cxo"]}}
            })

        elif distinct == "lob":
            aggregate.append(
                {"$unwind": "$lob"}
            )

        elif distinct == "region":
            aggregate.append(
                {"$unwind": "$region"}
            )
        
        elif distinct == "trend":
            aggregate.append(
                {"$unwind": "$trend"}
            )
        
        elif distinct == "type":
            aggregate.append(
                {"$unwind": "$type"}
            ) 

        #if not distinct and filters.get("date_range",[]):
        #    date_range = filters["date_range"]
        #    start_yr,start_month,start_day = map(int,date_range[0].split("-"))
        #    end_yr,end_month,end_day = map(int,date_range[1].split("-"))
        #    date_filter = {"$match":{"tweet_date":{"$gte" : datetime(start_yr,start_month,start_day),"$lte": datetime(end_yr,end_month,end_day)}}}
        #    aggregate.append(date_filter)

        if filters.get("competitor",[]) and filters.get("sources",[]):
            aggregate.extend([
                {"$unwind": "$mentions_data"},
                {"$match" : {"mentions_data.source_type": {"$in": filters["sources"]}}},
                {"$match" : {"screen_name": {"$in": filters["competitor"]}}}
            ])

        elif filters.get("sources",[]):
            aggregate.append({
                "$match" : {"source_type": {"$in": filters["sources"]}}
            })
        elif filters.get("competitor",[]):
            aggregate.append({
                "$match" : {"screen_name": {"$in": filters["competitor"]}}
            })
        if filters.get("lob",""):
            aggregate.extend([
                {"$unwind": "$lob"},
                {"$match" : {"lob.lob": {"$eq": filters["lob"]}}},
            ])
        if filters.get("region",[]):
            aggregate.extend([
                {"$unwind": "$region"},
                {"$match" : {"region.region": {"$in": filters["region"]}}},
            ])
        if filters.get("trend",[]):
            aggregate.extend([
                {"$unwind": "$trend"},
                {"$match" : {"trend": {"$in": filters["trend"]}}},
            ])
            
        if filters.get("type",[]):
            aggregate.extend([
                {"$unwind": "$type"},
                {"$match" : {"type": {"$in": filters["type"]}}},
            ])

        if not distinct and filters.get("date_range",[]):
            date_range = filters["date_range"]
            start_yr,start_month,start_day = map(int,date_range[0].split("-"))
            end_yr,end_month,end_day = map(int,date_range[1].split("-"))
            date_filter = {"$match":{"tweet_date":{"$gte" : datetime(start_yr,start_month,start_day),"$lte": datetime(end_yr,end_month,end_day)}}}
            aggregate.append(date_filter)

        if distinct:
            aggregate.extend([
                {
                    '$group': {
                        '_id': None,
                        'distinctValues':{
                            '$addToSet':
                                "$screen_name" if "competitor" == distinct else
                                "$source_type" if "sources" == distinct else
                                "$lob.lob" if "lob" == distinct else
                                "$region.region" if "region" == distinct else
                                "$trend" if "trend" == distinct else
				"$type"
                      }
                    }
                },
                {'$project' : {"_id":0,"distinctValues":1}}
            ])
        else:
            aggregate.append(
                {'$project' : {"_id":0}}
            )
        

        mongo_data_1 = list(self.sfdc_db["competition_tweets_processed"].aggregate(aggregate))
        
        if not distinct and filters.get("date_range",[]): #very import for blog data
            aggregate.pop(-2)

        mongo_data_2 = list(self.sfdc_db["competition_blogs_processed"].aggregate(aggregate))
        #print ("mongo_data_1-------->", len(mongo_data_1))
        #print ("mongo_data_2 --------->", len(mongo_data_2))
        if distinct:
            mongo_1_dis= mongo_data_1[0]['distinctValues'] if len(mongo_data_1) else []
            mongo_2_dis = mongo_data_2[0]['distinctValues'] if len(mongo_data_2) else []
            mongo_data = [{"distinctValues":list(set(mongo_1_dis + mongo_2_dis))}]
        else:
            if mongo_data_1: mongo_data.extend(mongo_data_1)
            if mongo_data_2: mongo_data.extend(mongo_data_2)
        return mongo_data


    def get_filters(self,diary):
        filters_dict = OrderedDict()
        multiselect_filters = OrderedDict()
        try:
            if filter(None,diary["filters"].values()):
                comp_filters = self.get_mongo_data_using_filter(diary,{
                    "lob" : diary["filters"]["lob"],
                    "trend" : diary["filters"]["trend"],
                    "region" : diary["filters"]["region"],
                    "sources" : diary["filters"]["sources"],
                    "type" : diary["filters"]["type"]
                    },"competitor")
                lob_filters = self.get_mongo_data_using_filter(diary,{
                    "competitor" : diary["filters"]["competitor"],
                    "trend" : diary["filters"]["trend"],
                    "region" : diary["filters"]["region"],
                    "sources" : diary["filters"]["sources"],
                    "type" : diary["filters"]["type"]
                    },"lob")
                source_filters = self.get_mongo_data_using_filter(diary,{
                    "competitor" : diary["filters"]["competitor"],
                    "trend" : diary["filters"]["trend"],
                    "lob" : diary["filters"]["lob"],
                    "region" : diary["filters"]["region"],
                    "type" : diary["filters"]["type"]
                    },"sources")
                region_filters = self.get_mongo_data_using_filter(diary,{
                    "competitor" : diary["filters"]["competitor"],
                    "trend" : diary["filters"]["trend"],
                    "lob" : diary["filters"]["lob"],
                    "sources" : diary["filters"]["sources"],
                    "type" : diary["filters"]["type"]
                    },"region")
                trend_filters = self.get_mongo_data_using_filter(diary,{
                    "competitor" : diary["filters"]["competitor"],
                    "lob" : diary["filters"]["lob"],
                    "sources" : diary["filters"]["sources"],
                    "region" : diary["filters"]["region"],
                    "type" : diary["filters"]["type"]
                    },"trend")

                type_filters = self.get_mongo_data_using_filter(diary,{
                    "competitor" : diary["filters"]["competitor"],
                    "lob" : diary["filters"]["lob"],
                    "sources" : diary["filters"]["sources"],
                    "region" : diary["filters"]["region"]
                    },"type")

                if comp_filters:
                    filters_dict["competitor"] = [c_filter for c_filter in comp_filters[0]["distinctValues"] if c_filter not in diary["filters"]["competitor"]]
                    multiselect_filters["competitor"]= True
                if lob_filters:
                    filters_dict["lob"] = [l_filter for l_filter in lob_filters[0]["distinctValues"] if l_filter !=  diary["filters"]["lob"]]
                    multiselect_filters["lob"] = False
                if source_filters:
                    filters_dict["sources"] = [s_filter for s_filter in source_filters[0]["distinctValues"] if s_filter not in diary["filters"]["sources"]]
                    multiselect_filters["sources"] = True
                if region_filters:
                    filters_dict["region"] = [r_filter for r_filter in region_filters[0]["distinctValues"] if r_filter not in diary["filters"]["region"] and r_filter != ""]
                    multiselect_filters["region"] = True

                if trend_filters:
                    filters_dict["trend"] = [t_filter for t_filter in trend_filters[0]["distinctValues"] if t_filter not in diary["filters"]["trend"]]
                    multiselect_filters["trend"] = True
                if type_filters:
                    filters_dict["type"] = [t_filter for t_filter in type_filters[0]["distinctValues"] if t_filter not in diary["filters"]["type"]]
                    multiselect_filters["type"] = True
            else:
                print("First Call")
                filters_dict["competitor"] = list(self.sfdc_db["competition_tweets_processed"].distinct("screen_name",{"source_type":"competitors"}))
                multiselect_filters["competitor"]= True
                filters_dict["lob"] = list(self.sfdc_db["competition_tweets_processed"].distinct("lob.lob"))
                multiselect_filters["lob"] = False
                filters_dict["sources"] = ["cxo","analyst houses"]
                multiselect_filters["sources"] = True
                filters_dict["region"] = list(self.sfdc_db["competition_tweets_processed"].distinct("region.region",{"region.region":{"$not":{"$in":[""]}}}))
                multiselect_filters["region"] = True

                filters_dict["trend"] = list(self.sfdc_db["competition_tweets_processed"].distinct("trend"))
                multiselect_filters["trend"] = True

        except Exception:
            print ("Error in get filters\n",traceback.format_exc())

        return filters_dict, multiselect_filters

    def getMongoData(self,diary,instant):
        competition_mongo_data = []
        try:
            competition_mongo_data = self.get_mongo_data_using_filter(diary,diary["filters"],"")
            competition_mongo_data = sorted(competition_mongo_data,key = lambda x : x["tweet_timestamp"],reverse=True)
        except Exception:
            print ("Error in Reading Data From Mongo\n",traceback.format_exc())
        return competition_mongo_data

    def save_user_data(self, instant, date_range):
        data_to_save = {}
        data_to_save["username"] = instant["username"]
        data_to_save["user_id"] = str(instant["userId"])
        data_to_save["email_id"] = instant["email"]
        data_to_save["timestamp"] = int(time.time())
        data_to_save["date_range"] = date_range
        self.sfdc_db["competition_dashboard_user_data"].update({"user_id":str(instant["userId"])},data_to_save,upsert=True)
        print ("USER DATA SAVED")

class CompetitionDataProcessing(object):
    def __init__(self):
        super(CompetitionDataProcessing,self).__init__()
        self.source_type_order = ['competitors', 'cxo', 'analyst houses', '']
        with open("propensity/competition_view/twitter_handles.json","r") as rf:
            self.twitter_handles = json.load(rf)
        with open("propensity/competition_view/blacklisted_words.json","r") as rf1:
            self.blacklisted_words = json.load(rf1)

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
                data_timestamp = list(self.sfdc_db["competition_tweets_processed"].find({}).sort([("tweet_timestamp", DESCENDING)]).limit(1))[0]["tweet_timestamp"]
                if user_data["timestamp"] >= data_timestamp:
                    data_valid = True
        except Exception:
            print (traceback.format_exc())
        return user_data, data_valid

    def get_data_range(self, instant):
        date_range, selected_date = [], []
        try:
            if instant["filters"].get("date_range",[]):
                date_range = self.convert_date_range(instant["filters"]["date_range"],dmy_format=True)
                selected_date = instant["filters"]["date_range"]
                self.save_user_data(instant, date_range)
            else:
                user_data, data_valid = self.get_user_specific_data(instant)
                if user_data and data_valid:
                    date_range = user_data["date_range"]
                    selected_date = self.convert_date_range(date_range)
                else:
                    date_range = self.get_complete_date_range(instant,max_min = True)
                    selected_date = []
                    self.save_user_data(instant, date_range)
        except Exception:
            print ("ERROR IN DATE FUNCTION\n",traceback.format_exc())
        return date_range, selected_date

    def divide_chunks(self, tweets_data, n):
        for i in range(0, len(tweets_data), n):
            yield tweets_data[i:i + n]

    def format_tweet_date(self, each_data):
        date_time_str = ""
        t_stamp = each_data["tweet_timestamp"] if each_data['type'] == 'tweet' else each_data["tweet_timestamp"]/1000
        time_ = datetime.utcfromtimestamp(t_stamp).strftime("%I:%M %p")
        date_ =  datetime.utcfromtimestamp(t_stamp).strftime('%d %B %Y')
        date_str = time_ + " - " + date_
        return date_str

    def create_themes_data(self, diary, instant):
        return_themes_data = []
        # x_label = ['Awareness','Consideration','Decision']   ## objectives
        # y_label = ['Testimony','Business',"Technology"]    ## Themes
        if instant.get("expand",False) or (diary["themes_sub_filter"]["themes"] and isinstance(diary["themes_sub_filter"]["themes"],str)):
            graphs_index = {"Awareness": 0, "Consideration" : 1, "Decision" : 2}
            return_themes_data = [{"lob" : {}, "wordcloud_data" :{}, "objectives" :"Awareness"},{"lob" : {}, "wordcloud_data" :{}, "objectives" :"Consideration"},{"lob" : {}, "wordcloud_data" :{}, "objectives" :"Decision"}]
        else:
            graphs_index = dict((objectives,0) for objectives in diary["themes_sub_filter"]["objectives"])
            return_themes_data = [{"lob" : {}, "wordcloud_data" :{}, "objectives" :""}]
        if diary["themes_sub_filter"]["themes"] and isinstance(diary["themes_sub_filter"]["themes"],str):
            diary["themes_sub_filter"]["themes"] = [diary["themes_sub_filter"]["themes"]]
        elif not diary["themes_sub_filter"]["themes"]:
            diary["themes_sub_filter"]["themes"] = []
        if diary["mongo_data"]:
            for each_tweet in tqdm(diary["mongo_data"]):
                # print ("------",each_tweet["objective"])
                # print ([x["theme"] for x in each_tweet["themes"]])
                if each_tweet["themes"] and each_tweet["objective"].title() in diary["themes_sub_filter"]["objectives"]:
                    graph_index = graphs_index[each_tweet["objective"].title()]
                    statistics = {
                        # "theme" : set(),
                        "sub_theme" : set(),
                        "sub_lob" : set()
                    }
                    for each_theme_info in each_tweet["themes"]:
                        if each_theme_info["theme"] and each_theme_info["theme"].title() in diary["themes_sub_filter"]["themes"]:
                            # statistics["theme"].add(each_theme_info["theme"].title())
                            sub_themes = [sub_theme for sub_theme in each_theme_info["sub_themes"] if sub_theme.title() not in statistics["sub_theme"]]
                            if sub_themes:
                                statistics["sub_theme"].update(set([x.title() for x in sub_themes]))
                                self.create_themes_data_helper(each_tweet,sub_themes,graph_index,return_themes_data)
                            #for each_sub_theme in sub_themes:
                            #    if each_sub_theme not in return_themes_data[graph_index]["wordcloud_data"]:
                            #        return_themes_data[graph_index]["wordcloud_data"][each_sub_theme] = {
                            #            "name" : each_sub_theme.title(),
                            #            "count" : 0,
                            #            "tooltip" : {}
                            #        }
                            #    if each_tweet["name"] not in return_themes_data[graph_index]["wordcloud_data"][each_sub_theme]["tooltip"]:
                            #        return_themes_data[graph_index]["wordcloud_data"][each_sub_theme]["tooltip"][each_tweet["name"]] = {
                            #                "name" : each_tweet["name"].title(),
                            #                "count" : 0,
                            #                "source_type" : each_tweet["source_type"]
                            #            }
                            #    return_themes_data[graph_index]["wordcloud_data"][each_sub_theme]["count"] += 1
                            #    return_themes_data[graph_index]["wordcloud_data"][each_sub_theme]["tooltip"][each_tweet["name"]]["count"] += 1
                            #    return_themes_data[graph_index]["wordcloud_data"][each_sub_theme]["size"] = 12
                    for each_lob in each_tweet["lob"]:
                        if each_lob["lob"].title() not in return_themes_data[graph_index]["lob"]:
                            return_themes_data[graph_index]["lob"][each_lob["lob"].title()] = 0
                        return_themes_data[graph_index]["lob"][each_lob["lob"].title()] += 1
                        sub_lobs = [sub_lob for sub_lob in each_lob["sub_lob"] if sub_lob.title() not in statistics["sub_lob"]]
                        if sub_lobs:
                            statistics["sub_lob"].update(set([x.title() for x in sub_lobs]))
                            self.create_themes_data_helper(each_tweet,sub_lobs,graph_index,return_themes_data)
        if return_themes_data:
            for each_theme_data in return_themes_data:
                each_theme_data["wordcloud_data"] = list(sorted(each_theme_data["wordcloud_data"].values(), key = lambda d: d["count"], reverse= True)) if each_theme_data["wordcloud_data"] else []
                for each_wordcloud_data in each_theme_data["wordcloud_data"]:
                    each_wordcloud_data["tooltip"] =  list(sorted(each_wordcloud_data["tooltip"].values(), key = lambda d: (self.source_type_order.index(d['source_type']), -d["count"])))[:5]
        diary["themes_data_ui"] = {
            "data" : return_themes_data,
            "themes_sub_filter" : diary["themes_sub_filter"]
        }
        if instant.get("expand",False) :
            diary["themes_data_ui"]["expand"] = True
        if instant["module_request"] == "all":
            diary["themes_data_ui"]["expand"] = False
        #print (json.dumps(diary["themes_data_ui"],indent =4))

    def create_themes_data_helper(self,each_tweet,sub_themes,graph_index,return_themes_data):
        for each_sub_theme in sub_themes:
            if each_sub_theme not in return_themes_data[graph_index]["wordcloud_data"]:
                return_themes_data[graph_index]["wordcloud_data"][each_sub_theme] = {
                    "name" : each_sub_theme.title(),
                    "count" : 0,
                    "tooltip" : {}
                }
            if each_tweet["name"] not in return_themes_data[graph_index]["wordcloud_data"][each_sub_theme]["tooltip"]:
                return_themes_data[graph_index]["wordcloud_data"][each_sub_theme]["tooltip"][each_tweet["name"]] = {
                                  "name" : each_tweet["name"].title(),
                        "count" : 0,
                        "source_type" : each_tweet["source_type"]
                    }
            return_themes_data[graph_index]["wordcloud_data"][each_sub_theme]["count"] += 1
            return_themes_data[graph_index]["wordcloud_data"][each_sub_theme]["tooltip"][each_tweet["name"]]["count"] += 1
            return_themes_data[graph_index]["wordcloud_data"][each_sub_theme]["size"] = 12

    def create_tweets_data(self,diary, instant, flag=''):
        final_data = []
        tweets_text = []
        #print (flag)
        #import pdb;pdb.set_trace()
        if diary["mongo_data"]:
            try:
                for each_data in tqdm(diary["mongo_data"]):
                    if flag == each_data['type']:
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
                print ("Error in preparing Tweets Data\n",traceback.format_exc())
        return final_data, tweets_text

    def generate_word_cloud(self, diary,instant):
        wordcloud_data = []
        try:
            if diary["mongo_data"]:
                extracted_words = {}
                for each_tweet in tqdm(diary["mongo_data"]):
                    for each_word in each_tweet.get("wordcloud_data",[]):
                        if each_word not in extracted_words:
                            extracted_words[each_word] = {
                                "count" : 0,
                                "text": each_word.title(),
                                "tooltip": {}
                            }
                        if each_tweet["name"] not in extracted_words[each_word]["tooltip"]:
                            extracted_words[each_word]["tooltip"][each_tweet["name"]] = {
                                "name" : each_tweet["name"].title(),
                                "count" : 0,
                                "source_type" : each_tweet["source_type"]
                            }
                        extracted_words[each_word]["count"] += 1
                        extracted_words[each_word]["tooltip"][each_tweet["name"]]["count"] += 1
                        extracted_words[each_word]["size"] = 12
                # print(json.dumps(extracted_words,indent =4))
                for index, each_extracted_words in enumerate(list(sorted(extracted_words.values(), key = lambda d: d["count"], reverse= True)) if extracted_words else []):
                    each_extracted_words["tooltip"] = list(sorted(each_extracted_words["tooltip"].values(), key = lambda d: (self.source_type_order.index(d['source_type']), -d["count"])))[:5]
                    wordcloud_data.append(each_extracted_words)
                    if index>100: break
                # print(json.dumps(wordcloud_data,indent =4))
        except Exception:
            print ("Error in Generating WordCloud\n",traceback.format_exc())
        # print json.dumps(wordcloud_data)
        return wordcloud_data

    def create_twitter_analysis_data(self,diary,instant):
        retweeted_data = {}
        hashtags = []
        hashtag_data = {}
        mentions = []
        mentions_data = {}
        twitter_analysis = {}
        try:
            for each_tweet in diary["mongo_data"]:
                if each_tweet['type'] == 'blog' : continue
                # tw_name = "@" + tw_obj["screen_name"]
                # if not tw_obj["tweet_text"].startswith("RT ") and tw_obj["retweet_count"]:
                #     retweeted_data.setdefault(tw_name,0)
                #     retweeted_data[tw_name] += tw_obj["retweet_count"]
                if each_tweet["tweet_text"].startswith("RT ") and each_tweet["mentions_data"]:
                    for each in each_tweet["mentions_data"]:
                        tw_name = "@" + each["screen_name"]
                        retweeted_data.setdefault(tw_name,0)
                        retweeted_data[tw_name] += 1

                if each_tweet.get("hashtags",[]):
                    hashtags.extend(each_tweet["hashtags"])

                if each_tweet.get("mentions_data",[]):
                    for each_mention in each_tweet["mentions_data"]:
                        mentions.append(each_mention["screen_name"])

                if each_tweet["tweet_date"]:
                    if each_tweet['type'] == 'tweet':
                         each_tweet_date = datetime.strftime(each_tweet["tweet_date"],"%d-%b-%Y")
                    else:
                         each_tweet_date = datetime.strptime(each_tweet['tweet_date'], '%Y-%m-%d').strftime('%d-%b-%Y')
                         #each_tweet_date = datetime.fromtimestamp(each_tweet.get('tweet_timestamp',0)/1000).strftime("%d-%b-%Y")
                         #print (each_tweet_date, each_tweet['tweet_date'])
                   # print (each_tweet)
                    for each_tweet_lob in each_tweet["lob"]:
                        twitter_analysis.setdefault(each_tweet_lob["lob"], {})
                        twitter_analysis[each_tweet_lob["lob"]].setdefault(each_tweet_date,0)
                        twitter_analysis[each_tweet_lob["lob"]][each_tweet_date] += 1
            if twitter_analysis:
                for lob, lob_datewise_data in twitter_analysis.items():
                    twitter_analysis[lob] = OrderedDict(sorted(lob_datewise_data.items(), key=lambda dt:datetime.strptime(dt[0], "%d-%b-%Y")))
            if hashtags:
                hashtag_counts = Counter(hashtags)
                hashtag_data = OrderedDict([ ("#"+x[0],x[1]) for x in hashtag_counts.most_common(10)])
            if mentions:
                mentions_counts = Counter(mentions)
                mentions_data = OrderedDict([ ("@"+x[0],x[1]) for x in mentions_counts.most_common(10)])
            if retweeted_data:
                retweeted_data = OrderedDict(sorted(retweeted_data.items(), key=lambda x:x[1], reverse=True)[:10])
        except Exception as e:
            print("Error in create_retweeted_data:\n", traceback.format_exc())
        return {
            "twitter_analysis_chart_data" : twitter_analysis,
            "twitter_analysis_retweets_graph": retweeted_data,
            "twitter_analysis_hashtags_graph": hashtag_data,
            "twitter_analysis_mentions_graph" : mentions_data,
        }


class CompetitionViewDashboard(CompetitionDatabase,CompetitionDataProcessing):
    def __init__(self):
        super(CompetitionViewDashboard,self).__init__()
        self.gm_worker = GearmanWorker(["localhost:4730"])
        self.gm_worker.register_task("competition_view_dashboard", self.interface)
        self.request_type_mapping = {
            "tweets" : self.tweetsDataInterface,
            "blogs": self.blogsDataInterface,
            "themes" : self.themesDataInterface,
            "twitter_analysis" : self.twitterAnalysisDataInterface,
            "wordcloud" : self.wordCloudInterface
        }
        # self.twitter_analysis_sub_operations = {
            # "twitter_analysis": self.create_twitter_analysis,
            # "retweets_graph": self.create_retweeted_data,
            # "hashtags_graph": self.create_hashtag_data,
            # "mentions_graph": self.create_mentions_data,
        # }

        print ("Running Competition Dashboard !!!")

    def emit_data_to_ui(self, diary, instant):
        data_to_ui = {"sId":instant["socket_id"], "competition_view_data":{}}
        try:
            data_to_ui["competition_view_data"]["filters"],data_to_ui["competition_view_data"]["multiselect_filters"] = self.get_filters(diary)
            data_to_ui["competition_view_data"]["date_range"],data_to_ui["competition_view_data"]["selected_date"] = self.get_complete_date_range(instant) ,diary["selected_date"]
            if instant["module_request"] == "blogs":
                data_to_ui["competition_view_data"]["blogs"] = diary["blogs_data_ui"]
                socketIO.emit("competition_view_dashboard_blogs", data_to_ui)
                print ("BLOGS DATA EMITTED")
            elif instant["module_request"] == "tweets":
                data_to_ui["competition_view_data"]["tweets"] = diary["tweets_data_ui"]
                socketIO.emit("competition_view_dashboard_tweets", data_to_ui)
                print ("TWEETS DATA EMITTED")
            elif instant["module_request"] == "themes":
                data_to_ui["competition_view_data"]["themes"] = diary["themes_data_ui"]
                socketIO.emit("competition_view_dashboard_themes", data_to_ui)
                print ("THEMES DATA EMITTED")
            elif instant["module_request"] == "twitter_analysis":
                data_to_ui["competition_view_data"]["twitter_analysis"] = diary["twitter_analysis_data_ui"]
                socketIO.emit("competition_view_dashboard_twitter_analysis", data_to_ui)
            #     print ("TWITTER_ANALYSIS DATA EMITTED")
            # elif instant["module_request"] == "wordcloud":
            #     data_to_ui["competition_view_data"]["wordcloud"] = diary["wordcloud_data_ui"]
            #     socketIO.emit("competition_view_dashboard_wordcloud", data_to_ui)
            #     print ("WORDCLOUD DATA EMITTED")
            else:
                data_to_ui["competition_view_data"]["tweets"] = diary["tweets_data_ui"]
                data_to_ui["competition_view_data"]["blogs"] = diary["blogs_data_ui"]
                data_to_ui["competition_view_data"]["themes"] = diary["themes_data_ui"]
                data_to_ui["competition_view_data"]["wordcloud"] = diary["wordcloud_data_ui"]
                data_to_ui["competition_view_data"]["twitter_analysis"] = diary["twitter_analysis_data_ui"]
                socketIO.emit("competition_view_dashboard", data_to_ui)
                #print(json.dumps(list(data_to_ui["competition_view_data"].keys()),indent=4))
                # print(json.dumps(data_to_ui["competition_view_data"]["date_range"],indent=4))
                # print(json.dumps(data_to_ui["competition_view_data"]["selected_date"],indent=4))
                print ("ALL EMITTED TO UI")
        except Exception:
            print ("Error in Emitting Data\n",traceback.format_exc())

    def tweetsDataInterface(self, diary, instant):
        #import pdb;pdb.set_trace()
        tweets_data,tweets_text = self.create_tweets_data(diary,instant, flag= 'tweet')
        diary["tweets_data_ui"] = {
            "data" : [],
            "count" : len(tweets_data)
        }
        print ("count:",len(tweets_data))
        tweet_chunks = list(self.divide_chunks(tweets_data,10))
        if len(tweet_chunks) > instant["offset"]:
            diary["tweets_data_ui"]["data"] = tweet_chunks[instant["offset"]]

        # print(json.dumps(diary["tweets_data_ui"],indent=4))

    def blogsDataInterface(self, diary, instant):

        tweets_data,tweets_text = self.create_tweets_data(diary,instant, flag='blog')
        diary["blogs_data_ui"] = {
            "data" : [],
            "count" : len(tweets_data)
        }
        print ("count:",len(tweets_data))
        tweet_chunks = list(self.divide_chunks(tweets_data,10))
        if len(tweet_chunks) > instant.get("offset_blog",0):
            diary["blogs_data_ui"]["data"] = tweet_chunks[instant.get("offset_blog",0)]

        # print(json.dumps(diary["blogs_data_ui"],indent=4))



    def themesDataInterface(self,diary, instant):
        if instant.get("themes_sub_filter"):
            diary["themes_sub_filter"] = instant["themes_sub_filter"]
        # elif instant.get("expand",False):
        #     diary["themes_sub_filter"] = {
        #         "themes" : ["Technology"],
        #         "objectives" : ["Awareness","Consideration","Decision"]
        #     }
        else:
            diary["themes_sub_filter"] = {
                "themes" : ["Technology"],
                "objectives" : ["Awareness","Consideration","Decision"]
            }
        self.create_themes_data(diary,instant)

    def wordCloudInterface(self,diary,instant):
        diary["wordcloud_data_ui"] = self.generate_word_cloud(diary,instant)

    def twitterAnalysisDataInterface(self,diary,instant):
        diary["twitter_analysis_data_ui"] =  self.create_twitter_analysis_data(diary,instant)
        # print(json.dumps(diary["twitter_analysis_data_ui"],indent =4))

    def main(self, instant):
        try:
            selected_date = []
            diary = {}
            diary["mongo_data"] = []
            diary["date_range"] ,diary["selected_date"] = self.get_data_range(instant)
            if not instant.get("module_request","") and False:
                print("module request not given")
                instant["module_request"] = instant.get("module_request","tweets")
            diary["filters"] = {
                "competitor" : instant["filters"].get("competitor",[]),
                "lob" : instant["filters"].get("lob",""),
                "sources" : instant["filters"].get("sources",[]),
                "region" : instant["filters"].get("region",[]),
                "trend" : instant["filters"].get("trend",[]),
                "date_range" : diary["date_range"],
                "type": instant['filters'].get('type', [])
                }
            mongo_data = self.getMongoData(diary, instant)
            for each_mongo_data in mongo_data:
                if diary["filters"]["competitor"] and diary["filters"]["sources"]:
                    each_mongo_data["mentions_data"] = [each_mongo_data["mentions_data"]] if each_mongo_data["mentions_data"] else []
                if diary["filters"]["lob"]:
                    each_mongo_data["lob"] = [each_mongo_data["lob"]] if each_mongo_data["lob"] else []
                if diary["filters"]["region"]:
                    each_mongo_data["region"] = [each_mongo_data["region"]] if each_mongo_data["region"] else []
                diary["mongo_data"].append(each_mongo_data)
            if instant["module_request"] == "all":
                for each_module_request in self.request_type_mapping:
                    self.request_type_mapping[each_module_request](diary,instant)
            else:
                self.request_type_mapping[instant["module_request"]](diary,instant)
            self.emit_data_to_ui(diary,instant)
            # if request_type == "all":
            # for each_request_type in self.request_type_mapping:
            #     self.request_type_mapping[each_request_type](instant, tweets_mongo_data)
            # else:
            #     self.request_type_mapping[request_type](instant, tweets_mongo_data)
        except Exception as e:
            print (traceback.format_exc())
        print("DONE WITH THE JOB...")
        return json.dumps({})

    def interface(self, gjob, gdata):
        print ("Call Received")
        instant = json.loads(gdata.data)
        print (json.dumps(instant,indent=4))
        self.main(instant)
        return json.dumps({})

    def get_corona_stats(self):
        from dateutil.relativedelta import relativedelta
        from collections import Counter
        start_date = datetime.today() - relativedelta(months=+3)
        mongo_data = list(self.sfdc_db["competition_tweets_processed"].aggregate([
            {"$match":{
               "source_type": "competitors",
                "tweet_date": {"$gte": start_date}
                }},
            {"$group":{
                "_id":"$screen_name",
                "tweets":{"$push":"$$ROOT"}
                }}
            ]))

        corona_pattern = re.compile(r"\b(corona|covid)", flags=re.I)
        filtered_tweets = []
        for each in mongo_data:
            screen_name = each["_id"]
            tweet_count = 0
            lob_counter = Counter({})
            sub_lob_counter = Counter({})
            theme_counter = Counter({})
            sub_theme_counter = Counter({})
            for i in each["tweets"]:
                hashtag_words = " ".join(i["hashtags"])
                valid_tweet = False
                if re.findall(corona_pattern, i["tweet_text"] + " " + hashtag_words):
                    valid_tweet = True

                if valid_tweet:
                    tweet_count += 1
                    lob_list = list(map(lambda x:x["lob"], i["lob"]))
                    sub_lob_list = sum(list(map(lambda x:x["sub_lob"], i["lob"])),[])

                    theme_list = list(map(lambda x:x["theme"], i["themes"]))
                    sub_theme_list = sum(list(map(lambda x:x["sub_themes"], i["themes"])),[])

                    lob_counter += Counter(lob_list)
                    sub_lob_counter += Counter(sub_lob_list)
                    theme_counter += Counter(theme_list)
                    sub_theme_counter += Counter(sub_theme_list)

            if tweet_count:
                data_dict = OrderedDict({})
                data_dict["screen_name"] = screen_name
                data_dict["tweet_count"] = tweet_count
                data_dict["lob"] = lob_counter
                data_dict["theme"] = theme_counter
                data_dict["sub_lob"] = sub_lob_counter
                data_dict["sub_theme"] = sub_theme_counter
                filtered_tweets.append(data_dict)
        import pandas as pd
        df = pd.io.json.json_normalize(filtered_tweets)
        df = df.fillna(value=0)
        writer = pd.ExcelWriter('propensity/competition_view/corona.xlsx', engine='xlsxwriter')
        df.to_excel(writer, index=False)
        writer.save()

if __name__ == '__main__':
    CompetitionViewDashboard().gm_worker.work()
    #CompetitionViewDashboard().main({
   #"get_tweets_data": False,
   #"email": "mitali.juneja1@tatacommunications.com",
   #"userId": 360,
   #"offset": 0,
   #"themes_sub_filter": {},
   #"module_request": "all",
   #"filters": {},
   #"username": "MITALI JUNEJA <contractor>",
   #"socket_id": "JCTwIvz8Zf6YQkUIAAAD"
#})
                           
    #CompetitionViewDashboard().main({
    #     "username" : "vishwvir",
    #     "userId" : "1345432",
    #     "socket_id" : "123454321",
    #     "email" : "vishwvir@lightinfosys.com",
    #     "module_request" : "all",
    #     "filters":{},
    #     "offset" : 0,
    #     "offset_blog" : 0,
    #     "themes_sub_filter" : {}
    # })
    #CompetitionViewDashboard().get_corona_stats()
