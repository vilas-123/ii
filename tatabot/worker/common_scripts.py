import re
import json
import redis
import traceback
import time
import random
from gearman import GearmanClient
from nltk import word_tokenize, pos_tag
from nltk.corpus import stopwords
from tatabot.worker import newsletter_store
from tatabot.helper.get_feature import GetFeature
from tatabot.helper.get_peopledata import getPersonFeatures
from nltk.stem import WordNetLemmatizer

class CommonScripts(object):

    def __init__(self):
        self.ttl = 80000
        with open("./web/config.json","r") as config_file:
            self.config = json.load(config_file)
        with open("tatabot/worker_name.config","r") as config_file:
            self.worker_name_config = json.load(config_file)
        with open("tatabot/helper/pre_classifier_keys.json", "r") as fr1:
            self.pre_classifier_keys = json.load(fr1)
        self.debug = 0
        self.feature_obj = GetFeature()
        self.person_feature_obj = getPersonFeatures()
        self.lemmatizer = WordNetLemmatizer()
        self.gm_client = GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=11)
        self.callFeatureFunc = {
            "strategy": self.feature_obj.strategyFeature,
            "finance": self.feature_obj.financeFeature,
            "overview": self.feature_obj.overviewFeature,
            "people": self.feature_obj.personQueries,
            "ict": self.feature_obj.ictFeature,
            "geographic": self.feature_obj.geographyFeature,
            "swot": self.feature_obj.swotFeature,
            "recent_development": self.feature_obj.recentDevFeatures,
            "vendor": self.feature_obj.vendorFeature,
            "research_expansion": self.feature_obj.researchExpansion,
            "research_finance": self.feature_obj.researchFinance,
            "research_locations": self.feature_obj.researchLocations,
            "research_product": self.feature_obj.researchProduct,
            "research_shareholding": self.feature_obj.researchShareholding,
            "research_technology": self.feature_obj.researchTechnology,
            "heatmap": self.feature_obj.heatmapFeature,
            "person_profile": self.person_feature_obj.getResponse
            }

    def resetCompanyContext(self, redis_data):
        redis_data["company_name"] = ""
        redis_data["company_dict"] = []
        redis_data["fetched_data"] = {
            "person_profile":{},
            "key_people_dict" : {},
            "overview": {},
            "geographic": {},
            "recent_development":{},
            "swot": {},
            "strategy":{},
            "finance":{},
            "ict":{}
        }
        redis_data["proactive_selected"] = []
        redis_data["proactive_selected_person"] = []
        redis_data["proactive_questions"] = {}
        return redis_data

    def resetPersonContext(self, redis_data):
        redis_data["person_name"] = ""
        redis_data["proactive_selected_person"] = []
        redis_data["fetched_data"]["person_profile"] = {}
        redis_data["proactive_questions"] = dict(filter(lambda x:x[1]["attributes"]["json_type"] != "person_profile", redis_data["proactive_questions"].items()))
        return redis_data

    def resetProductContext(self, redis_data):
        redis_data["product_name"] = ""
        redis_data["product_comp_name"] = ""
        redis_data["product_context"] = False
        redis_data["product_proactive_questions"] = []
        return redis_data

    def resetSFDCContext(self, redis_data):
        redis_data["SFDC_context"] = False
        return redis_data

    def callRandomBot(self, query, topic = "unknown"):
        result = "0"
        query = re.sub("\!", "", query)
        user_data = {'query':query, 'topic':topic}
        job_request = self.gm_client.submit_job(str(self.config["random_bot"]), json.dumps(user_data))
        if job_request and job_request.complete:
            result = job_request.result
        return result

    def getRedisData(self, session_id):
        redis_data = self.readRedisJson()
        try:
            redis_keys = self.redis_obj.keys(pattern = session_id)
            if session_id not in redis_keys:
                self.redis_obj.setex(session_id, self.ttl, json.dumps(redis_data))
            else:
                redis_data = json.loads(self.redis_obj.get(session_id))
        except Exception, e:
            print "Error in getRedisData:\n", traceback.format_exc()
        return redis_data

    def readRedisJson(self):
        with open("tatabot/db/redis_config_bot.json", "r") as f:
            return json.load(f)

    def substitutePersonContex(self, user_query, person_name):
        if self.debug : print "-=-=-=-=-=-=inside substitutePersonContex-=-=-=-=-=-\n", user_query, person_name
        person_name_replaced = False
        if user_query.strip():
            query = re.sub(" +", " ", user_query.strip())

            prp_dict = {
                "subjective" : ["he", "she", "they"], # verb after this
                "objective" : ["him", "her", "them"], # conjunction  before this
                "possesive" : ["his", "hers", "their", "theirs"], # noun and adjective any form after this
            }

            prp_check = {
                "subjective" : ["NN","VB", "VBZ", "VBP", "VBN", "VBG", "VBD"],
                "objective" : ["IN"], #Preposition or subordinating conjunction
                "possesive" : ["NN", "JJ", "JJS", "JJR", "NNP", "NNS", "NNPS"],
            }

            tagged_token_dict = {}
            for tagged_token_tuple in pos_tag(word_tokenize(query)):
                tagged_token_dict[tagged_token_tuple[0]] = tagged_token_tuple[1]

            for prp_type, prp_type_val in prp_dict.items():
                for each_prp in prp_type_val:
                    if bool(re.search(r'\b' + each_prp + r'\b', query)):
                        if prp_type == "objective":
                            token = "".join(re.split(r'\b'+ each_prp +r'\b', query)[0].strip()).split(" ")[-1]
                        else:
                            token = "".join(re.split(r'\b'+ each_prp +r'\b', query)[-1].strip()).split(" ")[0]

                        if token:
                            if token in tagged_token_dict and tagged_token_dict[token] in prp_check[prp_type]:
                                user_query = re.sub(r'\b' + each_prp + r'\b', str(person_name).title(), query)
                                person_name_replaced = True
                                break
                        elif query.startswith("wh"):
                            user_query = re.sub(r'\b' + each_prp + r'\b', str(person_name).title(), query)
                            person_name_replaced = True
                            break
                if person_name_replaced:
                    break
        if self.debug : print "-=-=-=-=-=-end of substitutePersonContex-=-=-=-=-=-", user_query
        return user_query


    def checkPersonTypeQuery(self, user_query, person_name):
        person_found = False
        try:
            pronouns = ["he", "his", "him", "himself", "she", "her", "hers", "herself"]
            query = re.sub(" +", " ", user_query.strip())
            person_name = person_name.strip().lower()
            if person_name:
                cleaned_person_name = re.sub(r'\s+',' ',re.sub('[^a-z0-9 ]',' ',person_name))
                cleaned_name_regex = [re.escape(i) for i in cleaned_person_name.split() if len(i)>1]
                if person_name and re.search(r'\b'+ re.escape(person_name) + r'\b',query.lower()):
                    person_found = True
                elif person_name and re.search(r'\b'+ re.escape(cleaned_person_name) + r'\b',query.lower()):
                    person_found = True
                elif person_name and re.search(r'\b('+ '|'.join(cleaned_name_regex) +r')\b',query.lower()):
                    person_found = True
                elif any(map(lambda x: x in query.split(), pronouns)):
                    person_found = True
        except Exception, e:
            print "Error in checkPersonTypeQuery:\n", traceback.format_exc()
        return person_found


    def substituteCompanyContext(self, user_query, company_name):
        company_name_replaced = False
        if user_query.strip():
            query,tagged_token_dict = re.sub(" +", " ", user_query.strip()),{}
            prp_dict = {"possesive" : ["its", "it's"]}
            prp_check = {"possesive" : ["NN", "JJ", "JJS", "JJR", "NNP", "NNS", "NNPS"]}
            for tagged_token_tuple in pos_tag(word_tokenize(query)):tagged_token_dict[tagged_token_tuple[0]] = tagged_token_tuple[1]

            for prp_type, prp_type_val in prp_dict.items():
                for each_prp in prp_type_val:
                    if bool(re.search(r'\b' + each_prp + r'\b', query)):
                        token = "".join(re.split(r'\b'+ each_prp +r'\b', query)[-1].strip()).split(" ")[0]
                        if token:
                            if token in tagged_token_dict and tagged_token_dict[token] in prp_check[prp_type]:
                                user_query = re.sub(r'\b' + each_prp + r'\b', company_name, query)
                                company_name_replaced = True
                                break
                if company_name_replaced:
                    break
        if not company_name_replaced:
            words_in_query = ["this company", "company"]
            if filter(lambda words: bool(re.search(r'\b' + words + r'\b', query)), words_in_query):
                user_query =  "{0}, {1}".format(company_name, user_query)
        return user_query


    def callLightAPI(self, user_query, redis_data,query_id, user_id, json_data):
        # print "----"*10
        session_id = redis_data["session_id"]
        person_name = redis_data["person_name"]
        company_name = redis_data["company_name"]
        data_for_decider = {"query": user_query,
                          "query_id": query_id,
                          "timestamp" : str(int(time.time())),
                          "sessionId":session_id,
                          "person_name":person_name,
                          "company_name": company_name,
                          "user_id": user_id,
                          "company_suggestions": redis_data["company_suggestion_asked"],
                          "redirection_resp_flag": json_data.get("redirection_resp_flag",False),
                          "channel": "light"}
        if not self.allStopwordQuery(user_query):
            print ":"*4,"Background call to LightAPI",":"*4
            if person_name and not company_name:
                ques_patterns = ["information about"]
                user_query = random.choice(ques_patterns) + " " + person_name
            if person_name:
                user_query = self.substitutePersonContex(user_query, person_name)
            if company_name:
                user_query = self.substituteCompanyContext(user_query, company_name)
            data_for_decider["query"] = user_query
            self.gm_client.submit_job(str(self.worker_name_config["call_light_api"]), json.dumps(data_for_decider), background = True)
        else:
            print "All Stopwords query, calling RandomBot"
            data_for_decider["response_text"] = self.callRandomBot(user_query)
            data_for_decider["channel"] = "random_bot"
            self.gm_client.submit_job(str(self.worker_name_config["decider"]), json.dumps(data_for_decider), background = True)
        redis_data["query_details"] = data_for_decider
        redis_data["query_details"]["channel"] = "SFB"
        # print "----"*10
        return redis_data

    def allStopwordQuery(self,query):
        flag = True
        stop_on = set(stopwords.words('english'))
        if filter(lambda word: word not in stop_on,word_tokenize(query.lower())):flag = False
        return flag

    def askNewsletterSub(self, redis_data, response, user_id):
        subscription_data = newsletter_store.getUserDetails(user_id)
        option = "Subscribe to newsletter"
        button = '''<input class= 'company_list' comp-data= ' '''+ option + ''' ' selection-type= 'newsletter_question' comp-name= ' ''' +str(option).title() + ''' ' type="button" value = ' ''' +option+ ''' ' />'''
        if redis_data['company_dict'] and redis_data['company_dict'][0]["id"] not in subscription_data["subscribed_company_ids"]:
            newsltter_resp = "If you want to get recent developments in your inbox "
            response["response_text"] = response["response_text"] + "<br><br>" + newsltter_resp + button
            redis_data["newsletter_subscription"] = "ask_subscription"
        return redis_data, response

    def checkNewsletter(self, query):
        newsletter_query = False
        if re.search(r"\b(newsletters?|subscribe|subscription)\b", query, re.I):
            newsletter_query = True
        return newsletter_query

    def newsletter_subscribe_bot_flow(self, user_query, json_data, redis_data, response, newsletter_query, call_crore_extraction):
        user_id = json_data["user_id"]
        try:
            if not json_data["selection_type"] == "proactive_question" and redis_data["company_dict"]:
                if newsletter_query:
                    company_id = redis_data["company_dict"][0].get('id','')
                    subscription_data = newsletter_store.getUserDetails(user_id)
                    if company_id not in subscription_data.get('subscribed_company_ids',[]):
                        redis_data["newsletter_subscription"] = "ask_subscription"
                        json_data["flag"] = "btn"
                    else:
                        resp_day = " " + subscription_data["day"].title() if subscription_data["type"] == "weekly" else "day"
                        response["response_text"] = "You have already subscribed to this company. You will receive newsletters via mail every{} at {}".format(resp_day,subscription_data["time"].lower())

                if redis_data["newsletter_subscription"]:
                    if json_data.get("flag","") == "btn":
                        call_crore_extraction = False
                        redis_data, response = newsletter_store.newsletterSection(redis_data, user_id, user_query, response, json_data)
                    else:
                        redis_data["newsletter_subscription"] = ""
                        call_crore_extraction = True
        except Exception as e:
            print "Error in newsletter_subscribe_bot_flow:\n", traceback.format_exc(), e
        return call_crore_extraction, response, redis_data

    def preClassification(self, query):
        classifier_label = ""
        user_query = re.sub('@sharepoint','',query, flags=re.IGNORECASE)
        # user_query = re.sub(r"\s+"," ", re.sub(r"[^A-Za-z0-9&\-' ]", " ", user_query))
        # person_name_list, company_name_list = self.org_obj.findOrgPrsn(user_query, redis_data)
        to_check_query = " ".join([ self.lemmatizer.lemmatize(word) for word in user_query.lower().split() ])
        matched_keyword = ""
        # if self.common_scripts.checkPersonTypeQuery( user_query, redis_data["person_name"]):
        #     redis_data["classifier_label"] = "people"
        to_check_desgn = [ each.strip().lower() for key in self.feature_obj.desg_syn.keys() for each in self.feature_obj.desg_syn[key] if key.strip().lower() != "president"]
        to_check_desgn.extend(self.feature_obj.keyppl_req_data["key_people_queries"])
        to_check_desgn = map(lambda x:x.strip().lower(),to_check_desgn)
        if re.findall(r'\b(' + '|'.join(to_check_desgn) + r')\b', to_check_query):
            classifier_label = "people"
        if not classifier_label:
            for topic, keywords in self.pre_classifier_keys.items():
                if keywords:
                    matched_keyword = re.search(r'(\b'+'|'.join(keywords)+r'\b)', to_check_query)
                    if matched_keyword:
                        matched_keyword = matched_keyword.groups()[0]
                        classifier_label = topic
                        break
        return classifier_label, matched_keyword

    def createFeatureResp(self, user_query, tab_name, addition_needs):
        catched_keywords = []
        if tab_name in ["people"]:
            resp, _, catched_keywords, _,_ = self.callFeatureFunc[tab_name]({}, {}, user_query, "",addition_needs)
        elif tab_name in ["strategy"] or tab_name.startswith("research"):
            if tab_name.startswith("research"):
                catched_keywords.append(tab_name.split("_")[1])
                tab_name = "research"
            else:
                catched_keywords.append("strategy")
        elif tab_name in ["geographic","recent_development","heatmap"]:
            resp, _, catched_keywords, _ = self.callFeatureFunc[tab_name]({},user_query,[],addition_needs)
        else:
            resp, _, catched_keywords = self.callFeatureFunc[tab_name]({},user_query,[],addition_needs)

        main_upper_keywords = ["geographic_all_locations","swot","heatmap","recent_development"]
        for main_keyword in main_upper_keywords:
            if main_keyword in catched_keywords and len(catched_keywords)>1:
                catched_keywords = [main_keyword]
                break

        feature_words = filter(None,map(lambda x: random.choice(self.feature_obj.response_obj.feature_words_mapping.get(tab_name,{}).get(x,[0])),list(set(catched_keywords))))
        prefix = random.choice(["Please help me with a company name","Please provide a company name"]) + random.choice([" to show you "," to give you ", " so that I can show you ", " so that I can give you "])
        if feature_words == ['Income (After tax)', 'total revenue', 'Income (Before tax)', 'Net Income', 'operating income']: feature_words = ["financial details"]
        if feature_words:
            response_text = prefix + self.feature_obj.joinStrList(feature_words)
        else:
            feature_keyword = tab_name
            if tab_name == "people": feature_keyword = random.choice(["key people","key executives"])
            if tab_name == "recent_development": feature_keyword = random.choice(["recent developments","recent news"])
            if tab_name == "geographic": feature_keyword = "geographical presence"
            response_text = prefix + feature_keyword + (random.choice([" information."," details."]) if tab_name not in ["people","recent_development","geographic"] else ".")
            feature_words.append(feature_keyword)
        return response_text, self.feature_obj.joinStrList(feature_words)

if __name__ == '__main__':
    obj = CommonScripts()
    obj.getRedisData("OPT9AL6MLNPJ_tgdAABm")
