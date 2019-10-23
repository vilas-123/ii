import re,json,traceback,os,redis
from datetime import datetime, timedelta
from pymongo import MongoClient
from people.wordcloud_tata import WordCloud, STOPWORDS
from gearman import GearmanWorker
import matplotlib
import matplotlib.pyplot as plt
import tqdm
from socketIO_client import SocketIO
socketIO = SocketIO('localhost', 9054, transports=['websocket'])
if os.environ.get('DISPLAY','') == '':
    print('no display found. Using non-interactive Agg backend')
    matplotlib.use('Agg')

class CompetitionViewDashboard():
    def __init__(self):
        print ("Running CompetitionViewDashboard !!!")
        mongo_conn = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        self.sfdc_db = mongo_conn["tata_sfdc_data"]
        self.twitter_collection = self.sfdc_db["competition_tweets"]
        self.twitter_classification = self.sfdc_db["competition_tweets_classification"]
        with open("./propensity/competition_view/twitter_handles.json") as f: self.twitter_handles = json.load(f)
        self.stopwords = STOPWORDS
        self.word_cloud_folder = 'tweets_word_cloud/'
        self.x_axis = ['technology','business','testimonial']
        self.y_axis = ['awareness','consideration','decision']
        self.theme_points = ['{}|{}'.format(self.x_axis.index(x),self.y_axis.index(y)) for y in self.y_axis for x in self.x_axis]
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=5)
        self.redis_ttl = 86400
        self.gm_worker = GearmanWorker(["localhost:4730"])
        self.gm_worker.register_task("competition_view_dashboard", self.main)
        self.emit_event_name = "competition_view_dashboard"
        
    def getTweets(self,filter_data):
        print ("*"*20+" Tweets from Mongo")
        try:
            tweets = []
            match = {}
            theme = filter_data.get("theme","")
            security = filter_data.get("security","").lower()
            competitor = filter_data.get("competitor","").lower()
            region = filter_data.get("region","").lower()
            source = filter_data.get("source",[])
            start_date = filter_data.get("start_date","")
            end_date = filter_data.get("end_date", "")
            
            query = [{"$lookup":{
                        "from": "competition_tweets_classification",
                        "localField": "id_str",
                        "foreignField": "tweet_id_str",
                        "as": "classify_doc"
                        }},
                    {"$addFields":{"classify_doc":{"$ifNull":[{"$arrayElemAt":["$classify_doc",0]},{}]}}},
                    {"$project":{
                        "_id":0,
                        "tweet_text":1,
                        "favorite_count":1,
                        "id_str":1,
                        "id":1,
                        "classification_results":"$classify_doc.classification_results",
                        "verified":"$user.verified",
                        "name":"$user.name",
                        "screen_name":"$user.screen_name",
                        "profile_image_url":"$user.profile_image_url",
                        "urls": "$entities.urls.expanded_url",
                        "tweet_date": "$tweet_date",
                        "mentions" : "$entities.user_mentions"
                        }}
                    ]
            if theme or security or competitor or region or source or start_date or end_date:
                if source :
                    twitter_handles_list = [item for sublist in [self.twitter_handles.get(each.lower(),[]) for each in source] for item in sublist]
                    if twitter_handles_list : match['user.screen_name'] = { '$in': twitter_handles_list }
                
                if start_date or end_date:
                    match["tweet_date"] = {}
                    if start_date : match["tweet_date"]["$gte"] = datetime.strptime(start_date,"%d/%m/%Y")
                    if end_date :
                        end_dt = datetime.strftime(datetime.strptime(end_date,"%d/%m/%Y") + timedelta(days=1), "%d/%m/%Y")
                        match["tweet_date"]["$lte"] = datetime.strptime(end_dt,"%d/%m/%Y")
                if match : query.insert(0,{"$match":match})
                    
                if security or competitor or theme :
                    match = {}
                    if theme : match["classification_results.lob."+theme] = {'$exists': True}
                    if security :
                        match['classification_results.lob'] = {'$exists': True}
                        match['classification_results.primary_theme.'+security ] = {'$exists': True}
                    if match : query.append({"$match":match})
                    
            if query:
                # query.append({ "$limit": 20})    
                query.append({"$sort":{"tweet_date":-1}})
                # print json.dumps(query)
                tweets = list(self.twitter_collection.aggregate(query,allowDiskUse=True))

        except Exception as e:
            print "Error in main:\n", traceback.format_exc(), e
            
        return tweets
    
    def formatThemesData(self,key,count):
        data = key.split('|')
        return {'x_axis':int(data[0]),'y_axis':int(data[1]),'count':count}
        
    def getThemesData(self,each,theme_dict):
        try:
            objective = each.get('classification_results',{}).get('objective',{}).keys()
            primary = each.get('classification_results',{}).get('primary_theme',{}).keys()
            if objective and primary:
                for each_prim in primary:
                    for each_obj in objective:
                        if each_obj and each_prim:
                            key = each_prim +'|'+ each_obj
                            if key in self.theme_points: theme_dict[key] = theme_dict[key] + 1
        except Exception as e:
            print traceback.format_exc()
    
    def processTwitterData(self,tweets):
        print ("*"*20+" Processing Twitter Data")
        tweet_text_list = []
        retweet_text_list = []
        mentions = 0
        likes = 0
        analysis_data = {'tweets_perc':0,'retweet_perc':0,'mentions_perc':0}
        tweets_for_ui = []
        merged_tweets = ''
        theme_data = {"data":[],"x_axis":self.x_axis,"y_axis":self.y_axis}
        theme_dict = {k:0 for k in self.theme_points}
        
        try:
            for each in tqdm.tqdm(tweets):
                tweet_text = each.get('tweet_text','')
                if tweet_text and tweet_text not in tweet_text_list and tweet_text not in retweet_text_list:
                    tweet_text_split = tweet_text.split()
                    if tweet_text_split[0] == 'RT': retweet_text_list.append(tweet_text)
                    else : tweet_text_list.append(tweet_text)
                if each.get('mentions',[]) : mentions += 1
                tweets_for_ui.append({k:each.get(k,"").strftime("%I:%M %p - %d %B %Y") if k == "tweet_date" and each.get(k,"") else each.get(k,"") for k in ["verified","name", "tweet_text", "profile_image_url","tweet_date","screen_name"]})
                self.getThemesData(each,theme_dict)
            
            theme_data['data'] = [self.formatThemesData(k, v) for k, v in theme_dict.items()]
            merged_tweets = ' '.join(tweet_text_list+retweet_text_list)
            if tweet_text_list or retweet_text_list:
                total_tweets = len(tweet_text_list+retweet_text_list)
                analysis_data['tweets_perc'] =  float(abs(len(tweet_text_list) - mentions)) /total_tweets
                analysis_data['retweet_perc'] = float(len(retweet_text_list))/total_tweets
                analysis_data['mentions_perc'] = float(mentions)/total_tweets
        except Exception as e:
            print "Error in processTwitterData:\n", traceback.format_exc(), e
            
        print json.dumps(analysis_data,indent= 4)
        return analysis_data,tweets_for_ui,theme_data,merged_tweets

    def getWordCloud(self,word_string,socket_id):
        print ("*"*20+" GET WordCloud")
        word_cloud_link = ""
        try:
            img_path = "./web/"+self.word_cloud_folder
            word_string = re.sub(r'https?:\/\/(www\.)?[-a-zA-Z0-9@:%._\+~#=]{1,256}\.[a-z]{2,6}\b([-a-zA-Z0-9@:%_\+.~#?&//=]*)',"", word_string)
            self.stopwords = list(self.stopwords)
            self.stopwords.append("https")
            stop_words = set(self.stopwords)
            wordcloud = WordCloud(stopwords = stop_words,
                                      background_color = 'white',
                                      width = 1200,
                                      height = 1000
                                     ).generate(word_string)
            plt.imshow(wordcloud)
            plt.axis('off')
            # plt.show()
            if not os.path.exists(img_path):
                os.makedirs(img_path)
            plt.savefig(str(img_path+socket_id+".png"), bbox_inches='tight',pad_inches = 0,dpi = 300, transparent = True)
            word_cloud_link = self.word_cloud_folder +socket_id+ ".png"
        except Exception as e:
            print traceback.format_exc()
        # print word_cloud_link
        return word_cloud_link
    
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
    
    def getRedisTweets(self,socket_id):
        print ("Tweets from Redis")
        tweets = self.get_redis_Data('twitter_dashboard_'+socket_id)
        return tweets
    
    def get_fillters(self,):
        filters = self.twitter_handles
        lob = list(self.twitter_classification.distinct("classification_results.lob",{"classification_results.lob":{'$exists': True}}))
        filters['theme'] = list(set([each_lob for each in lob for each_lob in each.keys()]))
        filters['security'] = []
        filters['region'] = []
        filters['source'] = []
        return filters
        
    def main(self, gjob, gdata):
        print ("\nCall Recived")
        json_data = json.loads(gdata.data)
        tweets_by_page = json_data.get('tweets_by_page',False)
        socket_id = json_data.get('socket_id','')
        final_result ={'themes':{},'tweets':{},'twitter_analysis':{}, 'wordcloud':''}
        data_to_send = {"sId":socket_id,'competition_view_data':{'filters':self.get_fillters()}}
        print (json.dumps(json_data,indent=4))
        try :
            if tweets_by_page : data_to_send['competition_view_data']['tweets'] = self.getRedisTweets(socket_id)
            if not data_to_send['competition_view_data'].get('tweets',[]):
                data_to_send['competition_view_data']['selected_filters'] = {"theme":"Digital"} if not json_data.get("filters",{}) else json_data.get('filters',{})
                tweets = self.getTweets(data_to_send['competition_view_data']['selected_filters'])
                
                data_to_send['competition_view_data']['twitter_analysis'],data_to_send['competition_view_data']['tweets'],data_to_send['competition_view_data']['themes'],merged_tweets = self.processTwitterData(tweets)
                if merged_tweets : data_to_send['competition_view_data']['wordcloud'] = self.getWordCloud(merged_tweets,socket_id)
                if socket_id : self.store_redis_data(data_to_send['competition_view_data']['tweets'], 'twitter_dashboard_'+socket_id)
                if data_to_send['competition_view_data']['tweets'] and len(data_to_send['competition_view_data']['tweets'])>4 : data_to_send['competition_view_data']['tweets'] = data_to_send['competition_view_data']['tweets'][:5]
        except Exception as e:
            print traceback.format_exc()
        print "-------"*15    
        print (json.dumps(data_to_send,indent=4))
        print "-------"*15
        print "\nEmitted to UI"
        socketIO.emit(self.emit_event_name, data_to_send)
        return json.dumps({})
        
if __name__ == '__main__':
    obj = CompetitionViewDashboard()
    obj.gm_worker.work()
    # obj.main()
