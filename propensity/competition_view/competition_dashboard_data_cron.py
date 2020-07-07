import re
import json
import time
import spacy
import pycountry
from pymongo import MongoClient
from collections import OrderedDict
from tqdm import tqdm
import traceback
import nltk
import tldextract
from datetime import datetime,timedelta
from dateutil.relativedelta import relativedelta
from unidecode import unidecode
import multiprocessing
from numpy import array_split,percentile
from nltk.stem import WordNetLemmatizer
from people.wordcloud_tata import WordCloud, STOPWORDS
from propensity.competition_view.competition_classifier import CompetitionClassifier
from propensity.competition_view.twitter_cron import TwitterCron

class PrepareCompetitionData():
    def __init__(self):
        with open("propensity/competition_view/twitter_handles.json","r") as rf:
            self.twitter_handles = json.load(rf)
        with open("propensity/competition_view/domain_handler.json","r") as rf:
            self.domain_handler = json.load(rf)
        with open("geographic/tata_region_mapping.json") as rf1:
            self.country_region_mapping = json.load(rf1)
        with open("propensity/competition_view/blacklisted_words.json","r") as rf2:
            self.blacklisted_words = json.load(rf2)
        client_ = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        self.sfdc_db = client_["tata_sfdc_data"]
        self.company_db = client_["tata_company_data"]
        self.nlp_model = spacy.load("en_md")
        self.stop_words = list(set(STOPWORDS))
        self.stop_words.extend(["think","thank","youre","will","thanks","help"])
        self.classifier_obj = CompetitionClassifier()
        self.twitter_cron =  TwitterCron()

    def getMongoConnection(self):
        active = True
        while active:
            try:
                client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
            except Exception:
                print (traceback.format_exc())
            if client:
                active = False
        return client

    def disconnectMongoConnection(self,client):
        try:
            client.close()
        except Exception:
            print (traceback.format_exc())

    def multiprocessing_interface(self,all_tweets_data, date_range, weekly_range,additional_data = {}):
        return_data = []
        mp_data_list = multiprocessing.Manager().list()
        mongo_data_chucks = list(map(lambda i: i.tolist(),array_split(all_tweets_data,multiprocessing.cpu_count()*3.5)))
        proc_time = int(time.time())
        procs = []
        for i,m_d__chucks in enumerate(mongo_data_chucks):
            if "get_all_tweets_data" in additional_data:
                proc = multiprocessing.Process(target=self.get_all_tweets_data, args=(i,m_d__chucks, mp_data_list))
	    elif "get_all_blogs_data" in additional_data:
		proc = multiprocessing.Process(target=self.get_all_blogs_data, args=(i,m_d__chucks, mp_data_list))
	    elif 'prepare_data_blog' in additional_data:
		proc = multiprocessing.Process(target=self.prepare_blogs_data, args=(i,date_range, weekly_range, m_d__chucks, mp_data_list))
            else:
                proc = multiprocessing.Process(target=self.prepare_data, args=(i,date_range, weekly_range, m_d__chucks, mp_data_list))
            if "daemon" in additional_data: proc.daemon = additional_data["daemon"]
            procs.append(proc)
            proc.start()
        for proc in tqdm(procs,total=len(procs)) if "daemon" not in additional_data else procs:
            proc.join()
        return_data = list(mp_data_list)
        print("COMPLETED JOB IN :",int(time.time()) - proc_time," SECONDS")
        return return_data


    def storeData(self, final_tweets_data):
        ## First drop the collection
        print "Dropping Collection"
        self.sfdc_db["competition_tweets_processed"].drop()
        ## Then insert the new values in collection
        print "Inserting Data..."
        self.sfdc_db["competition_tweets_processed"].insert_many(final_tweets_data)
        print "Dump Data In Collection"

    def storeBlogData(self, final_blogs_data):
        ## First drop the collection
        print "Dropping Collection"
        self.sfdc_db["competition_blogs_processed"].drop()
        ## Then insert the new values in collection
        print "Inserting Data..."
        self.sfdc_db["competition_blogs_processed"].insert_many(final_blogs_data)
        print "Dump Data In Collection"

    def get_objective(self, tweet_data):
        objective = ""
        if tweet_data.get("classification_results",{}).get("objective",{}):
            objective = tweet_data["classification_results"]["objective"].keys()[0]

        return objective

    def get_themes_data(self, tweet_data):
        themes_data = []
        primary_theme = OrderedDict()
        try:
            if tweet_data.get("classification_results",{}).get("primary_theme",{}):
                for theme, sub_themes in tweet_data["classification_results"]["primary_theme"].items():
                    temp_data = OrderedDict()
                    temp_data["type"] = "primary theme"
                    temp_data["theme"] = theme
                    temp_data["sub_themes"] = sub_themes
                    primary_theme[theme] = temp_data
            if tweet_data.get("classification_results",{}).get("secondary_theme",{}):
                for sec_theme,sec_subtheme in tweet_data["classification_results"]["secondary_theme"].items():
                    temp_data = OrderedDict()
                    if sec_theme in primary_theme:
                        primary_theme[sec_theme]["sub_themes"] = list(set(sec_subtheme + primary_theme[sec_theme]["sub_themes"]))
                    else:
                        primary_theme[sec_theme] = OrderedDict()
                        temp_data["type"] = "secondary theme"
                        temp_data["theme"] = sec_theme
                        temp_data["sub_themes"] = sec_subtheme
                        primary_theme[sec_theme] = temp_data
            themes_data = primary_theme.values()
        except Exception:
            print "Error in themes data",traceback.format_exc()
        return themes_data

    def get_lob_data(self, tweet_data):
        lob_data = []
        if tweet_data.get("classification_results",{}).get("lob",{}):
            for lob, sub_lob in tweet_data["classification_results"]["lob"].items():
                temp_data = OrderedDict()
                temp_data["lob"] = lob
                temp_data["sub_lob"] = sub_lob
                lob_data.append(temp_data)
        return lob_data

    def get_tweets_timestamp(self, tweet_data,client):
        timestamp = 0
        created_date = ""
        try:
            mongo_data = client['tata_sfdc_data']["competition_tweets"].find_one({"id_str":tweet_data["tweet_id_str"]},{"_id":0})
            if mongo_data:
                created_date = str(mongo_data["tweet_date"])
                date_str, time_str = created_date.split()
                year, mon,day = date_str.split("-")
                hr,min,sec = time_str.split(":")
                tstamp = datetime(int(year),int(mon),int(day),int(hr),int(min),int(sec))
                timestamp = int((tstamp-datetime(1970, 1, 1)).total_seconds())
        except Exception:
            print traceback.format_exc()

        return timestamp ,mongo_data["tweet_date"]

    def get_region_from_text(self, tweet_data,client):
        region_list = []
        country_names_list = [unidecode(each_obj.name).lower() for each_obj in pycountry.countries]
        country_code_list = [each_obj_1.alpha_2 for each_obj_1 in pycountry.countries]
        tweet_text = tweet_data["tweet_text"]
        remove_links = re.sub(r'http\S+', '', tweet_text)
        clean_unicode = re.sub(r"\\[a-z][a-z]?[0-9]+", '', remove_links)
        clean_string = re.sub('[^A-Za-z ]+', '', clean_unicode).replace("RT","").strip()
        doc = self.nlp_model(clean_string)
        entity_list = [(ent.text, ent.label_) for ent in doc.ents if ent.label_ == "GPE"]
        if entity_list:
            for each_entity in entity_list:
                temp_dict = {}
                capital_city_record = client['tata_company_data']["country_city_mapping_new"].find_one({"capital_city": each_entity[0].title()},{"_id":0})
                if each_entity[0].lower() in country_names_list:
                    ## First check if country name is present:
                    temp_dict["country_name"] = each_entity[0].title()
                    temp_dict["country_code"] = unidecode(pycountry.countries.get(name = temp_dict["country_name"]).alpha_2).upper()

                elif each_entity[0] in country_code_list:
                    temp_dict["country_code"] = each_entity[0]
                    temp_dict["country_name"] = pycountry.countries.get(alpha_2 = temp_dict["country_code"]).name

                elif capital_city_record:
                    temp_dict["country_code"] = capital_city_record["country_code"]
                    temp_dict["country_name"] = capital_city_record["country_name"]

                if temp_dict:
                    regions = [region for region, country_list in self.country_region_mapping.items() if temp_dict["country_name"].lower() in country_list]
                    temp_dict["region"] =  regions[0] if regions else ""
                    region_list.append(temp_dict)

        return region_list

    def get_trend(self, tweet_data):
        trend_list = []
        split_hashtags = lambda x: " ".join([a for a in re.split('([A-Z][a-z]+)', x) if a])

        tweet_text = tweet_data["tweet_text"]
        expanded_tweet = re.sub(r"#(\w+)", lambda x: split_hashtags(x.group()), tweet_text)
        remove_links = re.sub(r'http\S+', ' ', expanded_tweet)
        clean_unicode = re.sub(r"\\[a-z][a-z]?[0-9]+", ' ', remove_links)
        clean_string = re.sub(r'[^A-Za-z ]+', ' ', clean_unicode).replace("RT","").strip()
        clean_string = re.sub(r'\s+', ' ', clean_string)

        covid_pattern = re.compile(r"(\bcorona\b|\bcoronavirus|\bcovid\b|\bcovid19\b)", flags=re.I)
        wfh_keywords = [
                "BusinessContinuity", "Business Continuity",
                "RemoteWorking", "Remote Working", "WorkingRemotely", "WorkingRemotely", "RemoteWork", "Remote Work",
                "WFH", "Work From Home", "WorkFromHome", "WorkingFromHome", "Working From Home",
                "HomeOffice", "Home Office", "OfficeHome", "Office Home"
            ]
        wfh_pattern = re.compile(r"\b(" + r"|".join(wfh_keywords) + r")\b", flags=re.I)

        if re.findall(covid_pattern, clean_string):
            trend_list.append("COVID-19")
        if re.findall(wfh_pattern, clean_string):
            trend_list.append("Work From Home")

        return trend_list

    def get_tweet_tags(self, each_data):
        tags = []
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
        return tags

    def get_mentions_data(self, competition_tweets_data):
        mentions_data = []
        if competition_tweets_data["entities"]["user_mentions"]:
            for each_user in competition_tweets_data["entities"]["user_mentions"]:
                temp_data = OrderedDict()
                temp_data["user_name"] = each_user["name"]
                temp_data["screen_name"] = each_user["screen_name"]
                temp_data["source_type"] = self.get_source_handle_type(temp_data)
                mentions_data.append(temp_data)
        return mentions_data

    def get_source_handle_type(self, competition_tweets_data):
        source_type = ""
        handle_name = competition_tweets_data["screen_name"]
        for handle_type,handle_values in self.twitter_handles.items():
            if handle_name in handle_values:
                source_type = " ".join(handle_type.split("_"))
                break
        return source_type

    def extract_wordcloud_data(self, tweet_data):
        wordcloud_list = []
        try:
            if tweet_data:
                lemmatizer = WordNetLemmatizer()
                wc_string = tweet_data["tweet_text"]
                remove_links = re.sub(r'http\S+', '', wc_string)
                clean_unicode = re.sub(r"\\[a-z][a-z]?[0-9]+", '', remove_links)
                clean_data = re.sub('[^A-Za-z ]+', '', clean_unicode)
                clean_words = clean_data.split(" ")
                ## Lemmatize the words and reduce them to their root form
                stemmed_words= [lemmatizer.lemmatize(each_token.lower()) for each_token in clean_words if each_token.lower() not in self.stop_words and len(each_token) > 2]
                tagged_words = nltk.pos_tag(stemmed_words)
                tags_to_ignore = ["PRP","PRP$","RB","RBR","RBS","WRB","VB","VBD","VBG","VBN","VBP","VBZ","WP","WP$","JJ"]
                final_words = [each_word[0] for each_word in tagged_words if each_word[1] not in tags_to_ignore]
                wordcloud_list = list(filter(lambda x : x not in self.blacklisted_words, final_words))
        except Exception:
            print traceback.format_exc()
        return wordcloud_list

    def get_hashtags_list(self, competition_tweets_data):
        hashtag_list = []
        try:
            if competition_tweets_data["entities"]["hashtags"]:
                for each_hashtag_data in competition_tweets_data["entities"]["hashtags"]:
                    hashtag_list.append(each_hashtag_data["text"].lower())
        except Exception:
            print "Error in hashtag Function:\n",traceback.format_exc()

        return hashtag_list

    def prepare_data(self, p_id, date_range, weekly_range,all_tweets_data,final_data):
        #final_data = []
        #print "Preparing Tweets Data\n"
        client = self.getMongoConnection()
        for tweet_data in tqdm(all_tweets_data):
            temp_data = OrderedDict()
            competition_tweets_data = client['tata_sfdc_data']["competition_tweets"].find_one({"id_str":tweet_data["tweet_id_str"]},{"_id":0})
            temp_data["tweet_id"] = tweet_data["tweet_id"]
            temp_data["tweet_id_str"] = tweet_data["tweet_id_str"]
            temp_data["verified"] = competition_tweets_data["user"]["verified"]
            temp_data["name"] = competition_tweets_data["user"]["name"]
            temp_data["screen_name"] = competition_tweets_data["user"]["screen_name"]
            temp_data["tweet_text"] = tweet_data["tweet_text"]
            temp_data["objective"] = self.get_objective(tweet_data)
            temp_data["themes"] = self.get_themes_data(tweet_data)
            temp_data["lob"] = self.get_lob_data(tweet_data)
            temp_data["tags"] = list(set(self.get_tweet_tags(temp_data)))
            # temp_data["timestamp"] = int(time.time())
            temp_data['type'] = 'tweet'
            temp_data["tweet_timestamp"],temp_data["tweet_date"] = self.get_tweets_timestamp(tweet_data,client)
            temp_data["profile_image_url"] = competition_tweets_data["user"]["profile_image_url"]
            temp_data["likes"] = competition_tweets_data["favorite_count"]
            temp_data["retweet_count"] = competition_tweets_data["retweet_count"]
            temp_data["mentions_count"] = len(competition_tweets_data["entities"]["user_mentions"])
            temp_data["mentions_data"] = self.get_mentions_data(competition_tweets_data)
            temp_data["source_type"] = self.get_source_handle_type(temp_data)
            temp_data["region"] = self.get_region_from_text(tweet_data,client)
            temp_data["trend"] = self.get_trend(tweet_data)
            temp_data["wordcloud_data"] = self.extract_wordcloud_data(tweet_data)
            temp_data["hashtags"] = self.get_hashtags_list(competition_tweets_data)
	    temp_data["date_range"] = date_range
            temp_data["week_range"] = weekly_range
            final_data.append(temp_data)
        #return final_data
        self.disconnectMongoConnection(client)

    def getMatchingHandlrFromDomain(self, each_blog_data):
        link = each_blog_data.get('link', '')
        competition_name, domain_name, handler = '', '', ''
        for each_d in self.domain_handler:
            for each_domain in each_d['domain']:
                if each_domain in link:
                    domain_name = each_domain
                    competition_name = each_d['name']
                    handler = each_d['tw_hndle'][0]
                    break
            if domain_name and competition_name and handler:
                break
        if not competition_name and not domain_name:
            domain_name= tldextract.extract(link).registered_domain
            #print link,domain_name
        return competition_name, domain_name, handler
    
    def getBlogProfileImage(self,competition_name, domain_name, handler,client):
        blog_dp = "https://executivecareerbrand.com/wp-content/uploads/2011/04/blog-49006_640.png"
        if competition_name and handler:
            to_check_handler = handler.strip().replace('@', '')
            data = list(client["tata_sfdc_data"]["competition_tweets"].find({'user.screen_name': to_check_handler}, {'_id':0, 'user.profile_image_url_https': 1, 'user.profile_image_url': 1}).limit(1))
            if data:
                blog_dp = data[0]['user']['profile_image_url_https'] if data[0].get('user', {}).get('profile_image_url_https', '') else data[0].get('user', {}).get('profile_image_url', '')
        return blog_dp

        


    #def prepare_blogs_data(self, date_range, weekly_range, all_blogs_data, final_blog_data = []): #uncomment for testing
    def prepare_blogs_data(self, p_id, date_range, weekly_range, all_blogs_data, final_blog_data):
        #final_blog_data = []
        #print "Preparing blogs Data\n"
        #import pdb;pdb.set_trace()
        client = self.getMongoConnection()
        for tweet_data in tqdm(all_blogs_data):
            temp_data = OrderedDict()
            competition_name, domain_name, handler = self.getMatchingHandlrFromDomain(tweet_data)
	    #print list(client['tata_sfdc_data']["competition_blogs"].find({}).limit(5))
            #competition_blog_data = client['tata_sfdc_data']["competition_blogs"].find_one({"id_str":tweet_data["para_id"]},{"_id":0})
            temp_data["tweet_id"] = tweet_data["para_id"]
            temp_data["tweet_id_str"] = str(tweet_data["para_id"])
            temp_data["verified"] = True
            temp_data["name"] = competition_name if competition_name else domain_name
            temp_data["screen_name"] = tweet_data.get('link', '')
            temp_data["tweet_text"] = tweet_data["para_text"]
            tweet_data['tweet_text'] = tweet_data['para_text']
            temp_data["objective"] = self.get_objective(tweet_data)
            temp_data["themes"] = self.get_themes_data(tweet_data)
            temp_data["lob"] = self.get_lob_data(tweet_data)
            temp_data["tags"] = list(set(self.get_tweet_tags(temp_data)))
            temp_data["tweet_timestamp"],temp_data["tweet_date"] = tweet_data.get('timestamp', 0) , datetime.fromtimestamp(tweet_data.get('timestamp',0)/1000).strftime("%Y-%m-%d") 
            temp_data["profile_image_url"] = self.getBlogProfileImage(competition_name, domain_name, handler,client)
            #print temp_data["profile_image_url"]
            temp_data["likes"] = 0
            temp_data["retweet_count"] = 0
            temp_data["mentions_count"] = 0
            temp_data["mentions_data"] = 0
            temp_data["source_type"] = ""
            temp_data["type"] = "blog"
            temp_data["region"] = self.get_region_from_text(tweet_data,client)
            temp_data["trend"] = self.get_trend(tweet_data)
            temp_data["wordcloud_data"] = self.extract_wordcloud_data(tweet_data)
            temp_data["hashtags"] = [] #self.get_hashtags_list(competition_tweets_data)
            temp_data["date_range"] = date_range
            temp_data["week_range"] = weekly_range
            final_blog_data.append(temp_data)
        self.disconnectMongoConnection(client)
    #    return final_blog_data

    def get_weekwise_range(self, date_range):
        week_range = []
        date_format = "%d-%m-%Y"
        start_date = datetime.strptime(date_range[0], date_format).date()
        end_date = datetime.strptime(date_range[1], date_format).date()
        new_date = start_date
        step = timedelta(days=7)
        while new_date <= end_date:
            week_range.append(new_date.strftime(date_format))
            new_date += step
        if week_range[-1] != date_range[1]: week_range[-1] = date_range[1]
        return week_range

    def classify_db_tweets(self):
        competition_tweets_data = list(self.sfdc_db["competition_tweets"].find({},{"_id":0}))
        #print "Getting Tweets Data.....",len(competition_tweets_data)
        for each_tweet_data in tqdm(competition_tweets_data):
            id_str = each_tweet_data["id_str"]
            classification_data = self.sfdc_db["competition_tweets_classification"].find_one({"tweet_id_str":id_str},{"_id":0})
            if not classification_data:
                self.classifier_obj.classify_text(each_tweet_data,{"section":"twitter"})

    def get_all_tweets_data(self,p_id,competition_tweets_data,all_tweets_data):
        #print "get_all_tweets_data"
        try:
            client = self.getMongoConnection()
            for each_tweet_data in tqdm(competition_tweets_data):
                id_str = each_tweet_data["id_str"]
                correction_tweets_data = client['tata_sfdc_data']["competition_tweets_corrections"].find_one({"tweet_id_str":id_str},{"_id":0})
                if correction_tweets_data:
                    all_tweets_data.append(correction_tweets_data)
                else:
                    classification_data = client['tata_sfdc_data']["competition_tweets_classification"].find_one({"tweet_id_str":id_str},{"_id":0})
                    if classification_data:
                        all_tweets_data.append(classification_data)
            self.disconnectMongoConnection(client)
        except Exception:
            print (traceback.format_exc())
    #def get_all_blogs_data(self, competition_blogs_data, all_blogs_data=[]): For testing without multiprocess
    def get_all_blogs_data(self, p_id, competition_blogs_data, all_blogs_data):
        #print "get_all_blogs_data"
        #all_blog_data = []
        try:
            client = self.getMongoConnection()
            for each_blog_data in tqdm(competition_blogs_data):
                for each_para in each_blog_data['para_list']:
                    id_str = each_para["id"]
                    correction_blogs_data = list(client['tata_sfdc_data']["competition_blogs_corrections"].find({"para_id": id_str},{"_id":0}))
                    if not 'delete_para' in correction_blogs_data:
                        if correction_blogs_data and correction_blogs_data[0].get('classification_results', {}):
                            correction_blogs_data[0]['link'] = each_blog_data['timestamp']
                            correction_blogs_data[0]['link'] = each_blog_data['link']
                            all_blogs_data.extend(correction_blogs_data)
                        else:
                            classification_data = list(client['tata_sfdc_data']["competition_blogs_classification"].find({"para_id":id_str},{"_id":0}))
                            if classification_data and classification_data[0].get('classification_results', {}):
                                classification_data[0]['timestamp']=  each_blog_data['timestamp']
                                classification_data[0]['link'] = each_blog_data['link']
                                all_blogs_data.extend(classification_data)
            self.disconnectMongoConnection(client)
        except Exception:
            print (traceback.format_exc())
        #return all_blogs_data Uncomment for testing



    def main(self):
        self.twitter_cron.main()
        all_tweets_data = []
        competition_tweets_data = []
        current_date = datetime.today()
        start_date = datetime.today() + relativedelta(months=-3)
        #start_date = datetime.today() + relativedelta(days=-12)
        date_range = [start_date.strftime("%d-%m-%Y"), current_date.strftime("%d-%m-%Y")]
        weekly_range = self.get_weekwise_range(date_range)
        competition_tweets_data = list(self.sfdc_db["competition_tweets"].aggregate([{"$match":{"tweet_date":{"$gte" : start_date,"$lte": current_date}}}]))

        print "Getting Tweets Data for .. ", len(competition_tweets_data), " Tweets"
        all_tweets_data = self.multiprocessing_interface(competition_tweets_data, {},{},{'get_all_tweets_data': True})
        print "Tweets Data Found --> {}".format(len(all_tweets_data))
        #final_tweets_data = self.prepare_data(all_tweets_data, date_range, weekly_range)
        final_tweets_data = self.multiprocessing_interface(all_tweets_data, date_range, weekly_range)
        print "Inserting Tweets --> {}".format(len(final_tweets_data))
        self.storeData(final_tweets_data)

        competition_blogs_data = list(self.sfdc_db["competition_blogs"].find({}, {'_id':0}))
        print "Getting blogs Data for .. ", len(competition_blogs_data), " blogs"
        #all_blogs_data = self.get_all_blogs_data(competition_blogs_data)
        all_blogs_data = self.multiprocessing_interface(competition_blogs_data, {},{},{'get_all_blogs_data': True})
	print "Blogs Data Found --> {}".format(len(all_blogs_data))
        #final_blogs_data = self.prepare_blogs_data(date_range, weekly_range, all_blogs_data)
	final_blogs_data = self.multiprocessing_interface(all_blogs_data, date_range, weekly_range, {'prepare_data_blog': True})
        self.storeBlogData(final_blogs_data)
        print "Inserting Blogs --> {}".format(len(final_blogs_data))


if __name__ == '__main__':
    #PrepareCompetitionData().classify_db_tweets()
    PrepareCompetitionData().main()

