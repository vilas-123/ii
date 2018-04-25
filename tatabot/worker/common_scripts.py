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
from tatabot.helper.get_feature import strategyFeature, financeFeature, overviewFeature, peopleFeature, ictFeature, geographyFeature, swotFeature, recentDevFeatures, vendorFeature, researchExpansion, researchFinance, researchLocations, researchProduct, researchShareholding, researchTechnology, heatmapFeature

class CommonScripts(object):

    def __init__(self):
        self.ttl = 80000
        with open("./web/config.json","r") as config_file:
            self.config = json.load(config_file)
        with open("tatabot/worker_name.config","r") as config_file:
            self.worker_name_config = json.load(config_file)
        self.debug = 0
        self.gm_client = GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=11)
        self.callFeatureFunc = {
            "strategy": strategyFeature,
            "finance": financeFeature,
            "overview": overviewFeature,
            "people": peopleFeature,
            "ict": ictFeature,
            "geographic": geographyFeature,
            "swot": swotFeature,
            "recent_development": recentDevFeatures,
            "vendor": vendorFeature,
            "research_expansion": researchExpansion,
            "research_finance": researchFinance,
            "research_locations": researchLocations,
            "research_product": researchProduct,
            "research_shareholding": researchShareholding,
            "research_technology": researchTechnology,
            "heatmap": heatmapFeature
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
        redis_data["proactive_questions"] = {}
        return redis_data

    def resetPersonContext(self, redis_data):
        redis_data["person_name"] = ""
        redis_data["fetched_data"]["person_profile"] = {}
        return redis_data

    def resetProductContext(self, redis_data):
        redis_data["product_name"] = ""
        redis_data["product_comp_name"] = ""
        redis_data["product_context"] = False
        redis_data["product_proactive_questions"] = []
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
            response["response_text"] = response["response_text"] + "<br>"  + button
            redis_data["newsletter_subscription"] = "ask_subscription"
        return redis_data, response

if __name__ == '__main__':
    obj = CommonScripts()
    obj.getRedisData("OPT9AL6MLNPJ_tgdAABm")
