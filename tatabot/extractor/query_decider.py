import json
import traceback
import nltk
import gearman
# from pattern.en import tag
import textacy
import spacy
import itertools
import re
import sklearn.feature_extraction.text
from nltk.stem import PorterStemmer
from pymongo import MongoClient

class Decider(object):

    def __init__(self):
        # print "\n loading spacy...."
        # self.nlp = spacy.load("en_md")
        # self.query_dict = self.readJson("tatabot/helper/combined_queries.json")
        with open("./web/config.json","r") as config_file:
            self.config = json.load(config_file)
        with open("common/worker_name.config","r") as config_file:
            self.worker_name_config = json.load(config_file)
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.stemmer = PorterStemmer()
        self.min_query_length = 3
        self.stemmed_attribute_keywords, self.max_phrase_len = self.loadAttrKeywords()
        self.normalized_dict = self.readJson("tatabot/helper/normalizer_keys.json")

    def readJson(self, filename):
        try:
            di = {}
            with open(filename, "r") as rj:
                di = json.load(rj)
        except Exception as e:
            print "\n Error in readJson : ", traceback.format_exc(), e
        return di

    def loadAttrKeywords(self):
        try:
            max_phrase_len = 1
            attr_list = []
            swot_keys =  self.readJson("tatabot/helper/swot_spell_keys.json")
            finance_keys = self.readJson("tatabot/helper/finance_spell_keys.json")
            ict_keys = self.readJson("tatabot/helper/ict_spell_keys.json")
            people_keys =  self.readJson("tatabot/helper/person_spell_keys.json")
            overview_keys = self.readJson("tatabot/helper/overview_spell_keys.json")
            recnt_dev_keys = self.readJson('tatabot/helper/recent_dev_spell_keys.json')
            key_people_values = self.readJson('tatabot/helper/key_people_requirements.json').get('key_people_queries',[])
            person_keys = self.readJson('tatabot/helper/syn2.json')
            blacklist_keywords = self.readJson("tatabot/helper/blacklist_keywords.json")
            research_keys = self.readJson('tatabot/helper/research_spell_keys.json')
            pre_classifier_keys = self.readJson('tatabot/helper/pre_classifier_keys.json')
            heatmap_keys = {"heatmap":["sfdc","ucc","iot","gsip","izo","wan","ucaas","ghcc","hosting","mss","move","mmx","ethernet","gvpn","internet"]}

            for attr_var in [swot_keys, finance_keys, ict_keys, people_keys, overview_keys, recnt_dev_keys, person_keys, blacklist_keywords,research_keys, pre_classifier_keys, heatmap_keys]:
                attr_list.extend(list(itertools.chain.from_iterable(attr_var.values())))

            mannual_blacklist = ["about","report","budget","interest area"]
            attr_list.extend(key_people_values)
            attr_list.extend(mannual_blacklist)
            # mannual_blacklist_vals = self.readJson('tatabot/helper/mannual_blacklist.json')
            attr_list = list(set(attr_list))
            stemmed_attribute_keywords = list(set([" ".join([self.stemmer.stem(word) for word in query.split()]) for query in attr_list]))
            max_phrase_len = max(map(lambda phrase: len(phrase.split()), stemmed_attribute_keywords))
            # with open('geographic/countries.json') as f:
                # countries_list = json.load(f)
            # with codecs.open('geographic/country_city.json', "r",encoding='utf-8', errors='ignore') as f:
                # cities = json.load(f)
        except Exception as e:
            print "\n Error in loadAttrKeywords : ", traceback.format_exc(), e
        return stemmed_attribute_keywords, max_phrase_len

    # def validateSOP(self, sop_list):
    #     try:
    #         for attr in self.attribute_keywords:
    #             for sop_tuple in
    #             if " " + attr + " " in
    #     except Exception as e:
    #         print "\n Error in validateSOP : ", traceback.format_exc(), e

    # def checkForSOP(self,doc, query):
        # try:
            # noun_chunk_list = []
            # sop_list = []
            # extended_sop_list = []
            # noun_chunk_list = [ " " + self.cleaner(i.text.lower()) + " " for i in textacy.extract.noun_chunks(doc) if i ]
            # sop_list = [ (" " + self.cleaner(i[0].text.lower()) + " ", " " + self.cleaner(i[1].text.lower()) + " ", " " + self.cleaner(i[2].text.lower()) + " ") for i in textacy.extract.subject_verb_object_triples(doc) if len(i) == 3 ]
            # extended_sop_list = self.extendSopList(sop_list, noun_chunk_list)
    #         sop_list.extend(extended_sop_list)
    #
    #         self.validateSOP(sop_list)
    #         # valid_sop_list = [ sop_tuple for sop_tuple in sop_list if " " + stripped_company_name + " " in sop_tuple[0] ]
    #         if valid_sop_list:
    #             flag = True
    #
        # except Exception as e:
            # print "\n Error in checkForSOP : ", traceback.format_exc(), e

    # def checkForVerb(self, doc, query):
    #     try:
    #         verb_flag = False
    #         # token_list = tag(query, tokenize = True)
    #         pos_list = [word.pos_ for word in doc if word.pos_]
    #         # for token_tuple in token_list:
    #         if "VERB" in pos_list:
    #             verb_flag = True
    #     except Exception as e:
    #         print "\n Error in checkForVerb : ", traceback.format_exc(), e
    #     return verb_flag

    def checkForAttr(self, query):
        try:
            attr_flag = False
            vect = sklearn.feature_extraction.text.CountVectorizer(ngram_range=( 1, self.max_phrase_len ))
            stemmed_query = " ".join([self.stemmer.stem(word) for word in query.split()])
            vect.fit([stemmed_query])
            stemmed_query_ngrams = vect.get_feature_names()
            for stemmed_query_gram in stemmed_query_ngrams:
                if stemmed_query_gram in self.stemmed_attribute_keywords:
                    attr_flag = True
                    break
        except Exception as e:
            print "\n Error in checkForAttr : ", traceback.format_exc(), e
        return attr_flag

    def queryPreprocessing(self, query):
        try:
            query = query.lower().strip()
            for key in self.normalized_dict:
                if " " + key + " " in " " + query + " ":
                    query = query.replace(key, self.normalized_dict[key])
            query = re.sub('@sharepoint', '', query, flags=re.IGNORECASE)
            query = re.sub('\s+', ' ', re.sub('[^A-Za-z0-9 &\-]', '', query))
        except Exception as e:
            print "\n Error in query preprocessing : ", traceback.format_exc(), e
        return query

    def checkForPRP(self, query):
        try:
            prp_flag = False
            pos_list = nltk.pos_tag(query.title().split())
            pos_list.extend(nltk.pos_tag(query.lower().split()))
            for pos_tuple in pos_list:
                if pos_tuple[1] in ["PRP"]:
                    prp_flag = True
                    break
        except Exception as e:
            print "\n Error in checkForPRP : ", traceback.format_exc(), e
        return prp_flag

    def getSpacyTable(self, query):
        spacy_table = []
        try:
            table_data  = [["text", "dep_", "head", "tag_", "pos_"]]
            spacy_job = self.gm_client.submit_job(str(self.worker_name_config["spacy_worker"]), json.dumps({"query" : unicode(query), "table_headings": table_data}))
            spacy_output = json.loads(spacy_job.result)
            spacy_table = spacy_output["output"]
            # spacy_table[0] = ["Word", "Dep", "Head", "Pos", "Pos_t"]
        except Exception as e:
            print "\n Error in getSpacyTable : ", traceback.format_exc(), e
        return spacy_table

    def callSpacyRule(self, query):
        # what do you have on starbucks
        # would you like to have coffee?
        flag = False
        prp_flag = False
        dep_flag = False
        try:
            spacy_table = self.getSpacyTable(query)
            root_word = ""
            count = 0
            for row in spacy_table[1:]:
                if row[0] in ["have"] and row[1] in ["ROOT"]:
                    root_word = row[0]
                    break

            for row in spacy_table[1:]:
                if (root_word == row[2] and row[3] in ["PRP"]):
                    prp_flag = True
                if (root_word == row[2] and row[1] in ["prep"]):
                    dep_flag = True
                if dep_flag and prp_flag:
                    flag = True
                    break
        except Exception as e:
            print "\n Error in callSpacyRule : ", traceback.format_exc(), e
        return flag

    def main(self, query):
        try:
            flag = True
            attr_flag = False
            prp_flag = False
            query = self.queryPreprocessing(query)
            if len(query.split()) > self.min_query_length:
                attr_flag = self.checkForAttr(query)
                prp_flag = self.checkForPRP(query)
                if not attr_flag and prp_flag:
                    flag = self.callSpacyRule(query)
                    # flag = False
        except Exception as e:
            print "\n Error in main : ", traceback.format_exc(), e
        return flag

    def tester(self):
        try:
            wrong_count = 0
            right_count = 0
            for ind, query in enumerate(self.query_dict):
                print "\n Query : ", query
                print "\n Index : ", ind + 1
                if query:
                    flag = self.main(query)
                    if flag and self.query_dict[query]:
                        right_count += 1
                    else:
                        wrong_count += 1
                print "\n right_count : ", right_count
                print "\n wrong_count : ", wrong_count
                print "=-"*40
        except Exception as e:
            print "\n Error in tester : ", traceback.format_exc(), e
    # def main(self, query):
    #     try:
    #         # doc = self.nlp(unicode(query))
    #         flag = True
    #         verb_flag = False
    #         if len(query.split()) > self.min_query_length:
    #             verb_flag = checkForVerb(doc, query)
    #             if verb_flag:
    #                 self.checkForSOP(doc, query):
    #
    #     except Exception as e:
    #         print "\n Error in main : ", traceback.format_exc(), e
    #     return flag

if __name__ == "__main__":
    obj= Decider()
    mongo_client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
    mongo_db = mongo_client["tata_company_data"]
    testing_collection = mongo_db["new_algo_in_flow_DECEMBER_decider"]
    cursor = testing_collection.find({"result_value":"missed","decider_flag": False},{"query":1})
    count = 0
    for i in cursor:
        print count
        count +=1
        print i["query"]
        flag =obj.main("what are the types of leaves?")
        print flag
    # Decider().tester()
