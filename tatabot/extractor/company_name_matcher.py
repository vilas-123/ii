import os
import traceback
import json
import time
import re
import codecs
import itertools
from nltk.stem import WordNetLemmatizer
from pattern.en import singularize
from create_company_name_variations import CompanyVariationsGenerator
from tatabot.worker.city_comp_resolution import CityCompResolution
from pymongo import MongoClient
from nltk import word_tokenize

class CompanyNameFinder(object):

    def __init__(self):
        self.wn = WordNetLemmatizer()
        self.city_comp_obj = CityCompResolution()
        with open("./web/config.json","r") as config_file:
            self.config = json.load(config_file)
        # self.mongo_client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        if self.config["mongo_security_flag"]:
            self.mongo_client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        else:
            self.mongo_client = MongoClient()

        self.modified_company_db = self.mongo_client["tata_compname_resolution"]["tata_modified_companies"]
        self.city_comp_collection = self.mongo_client["tata_company_data"]["tata_comp_city_resolution"]
        # self.company_variations_list = self.readJson("tatabot/extractor/modified_company_db.json")
        # self.all_company_names = [each['company_name'] for each in self.company_variations_list]
        self.blacklist = self.readJson("tatabot/extractor/blacklist.json")
        self.comp_var_obj = CompanyVariationsGenerator()
        with open('tatabot/extractor/industry_variations.json') as f:
            self.industry_phrases = json.load(f)
        with open('tatabot/extractor/company_abbreviations.json') as fr:
            self.company_abbreviations = json.load(fr)
        with codecs.open('geographic/country_city.json', "r",encoding='utf-8', errors='ignore') as f:
            all_city_dict = json.load(f)
            self.all_cities = map(lambda x: x.strip().lower(), list(itertools.chain.from_iterable(all_city_dict.values())))
        self.exclude_keywords = ["peoplesectionkeyword"]

    def lemmatization(self, word):
        gramslist = word.lower().split()
        return " ".join([self.wn.lemmatize(g, "n") for g in gramslist])

    def readJson(self, filename):
        di = {}
        with open(filename, "r") as rj:
            di = json.load(rj)
        return di

    # def cleaner(self, query):
    #     query = query.lower().strip()
    #     query = re.sub("\'s", " ", query)
    #     query = re.sub("[^A-Za-z0-9 ]", " ", query)
    #     query = re.sub("\s+", " ", query)
    #     return query.lower().strip()

    def modifyQuery(self, query):
        mod_query = ""
        try:
            query = re.sub(r'\b'+'\b|\b'.join(self.exclude_keywords)+r'\b','',query.lower())
            query_tokens = []
            query_tokens = word_tokenize(query)
            lemm_query = self.lemmatization(query)
            # lemm_query_dict = {self.lemmatization(i) : i for i in query_tokens}
            # for index, token in enumerate(query_tokens):
            #     if self.lemmatization(token) not in self.blacklist:
            #         query_tokens = query_tokens[index:]
            #         break
            for ph in self.industry_phrases:
                if not lemm_query and len(lemm_query.split()) == 1: #dont write this outside of loop
                    break
                pat = str(r"\b" + ph + r"\b")
                match_found = re.search(pat, lemm_query)
                if match_found:
                    query = ''
            #     lemm_query = re.sub(pat,"", lemm_query)
            #     lemm_query = re.sub(r"\s+", " ", lemm_query)
            #     lemm_query = lemm_query.strip()
            # query = " ".join([lemm_query_dict[word] for word in lemm_query.split()])

            query_tokens = word_tokenize(query)
            blacklist_found_flag = False

            if query in self.blacklist:
                blacklist_found_flag = True
                mod_query = ""
            else:
                for index, token in enumerate(query_tokens):
                    if self.lemmatization(token) in self.blacklist:
                        blacklist_found_flag = True
                        mod_query = " ".join(query_tokens[:index])
                        break

            if not blacklist_found_flag or (not mod_query and len(query_tokens) > 1):
                mod_query = " ".join(query_tokens)

            if mod_query and len(mod_query.strip()) == 1:
                mod_query = " ".join(query_tokens[:2])

            if mod_query in self.all_cities:
                match = self.city_comp_collection.find_one({"name":mod_query.strip().lower()})
                if match and "city" in match and match["city"]:
                    mod_query = ""

            if mod_query and mod_query.split()[-1] in ["and","&"]:
                and_index = query_tokens.index(mod_query.split()[-1])
                if and_index: mod_query = " ".join(query_tokens[:and_index+2])

            if mod_query.isdigit():
                mod_query = ""

        except Exception as e:
            print "\n Error in modify Query : ", traceback.format_exc(), e
        return mod_query.lower().strip()

    def main(self, query):
        matched_abbr_flag = False
        query = self.comp_var_obj.cleaner(query)
        query = self.cleaner_obj.synonymsMatch(query)
        print "input: ", query

        company_name_list = []
        # if query.lower().strip() not in self.blacklist and query in self.all_company_names:
        #     company_name_list.append(query)
        lemmatize_query = self.lemmatization(query)
        if not set(lemmatize_query.lower().split()) <= set(self.blacklist) and not set(query.lower().split()) <= set(self.all_cities):
            if self.modified_company_db.find_one({"company_name":query.strip().lower()}):
                company_name_list.append(query)
            elif query in self.company_abbreviations:
                abbr_query = self.company_abbreviations[query].strip().lower()
                if self.modified_company_db.find_one({"company_name":abbr_query}):
                    company_name_list.append(abbr_query)
                    matched_abbr_flag = True

        if not company_name_list or matched_abbr_flag:
            # query = self.lemmatization(query)
            query = self.modifyQuery(query) if not matched_abbr_flag else query
            # if type(query) == list:
            #     query = " ".join(query)
            print "-mod-: ", query
            try:
                if query:
                    # splitted_query = [i.strip().lower() for i in query.split()]
                    # if all(map(lambda x:len(x)==1,splitted_query)): splitted_query.append("".join(splitted_query))
                    # fullform_abbr = [self.company_abbreviations[token] for token in splitted_query if token in self.company_abbreviations]
                    # splitted_query.extend(fullform_abbr)
                    # splitted_query = filter(None, splitted_query)
                    # regex_pattern = "|".join([re.escape(word) for word in splitted_query])
                    # company_variations_list = self.modified_company_db.find({"company_name":{"$regex":"\\b" + regex_pattern + "\\b", "$options":"i"}, "variations":{"$in":[query]}})
                    matched_company_names = list(self.modified_company_db.find({"variations":{"$in":[query]}},{"company_name":1,"_id":0}))
                    company_name_list.extend(map(lambda x: x["company_name"],matched_company_names))
                    # for di in company_variations_list:
                    #     if "variations" in di and di["variations"]:
                    #         # shortest_variation = di["variations"][0]
                    #         # if shortest_variation and query == shortest_variation:
                    #         if query in di["variations"]:
                    #             company_name_list.append(di["company_name"])
                                # break
            except Exception as e:
                print "\n Error in main : ", traceback.format_exc(), e
        company_name_list = self.city_comp_obj.removeSmallComp(query, company_name_list)
        company_name_list = [i.lower() for i in company_name_list]
        return tuple((query.lower(),company_name_list))

if __name__ == "__main__":
    obj = CompanyNameFinder()
    company_name_list = []
    query = raw_input("Enter your query : ")
    company_name_list = obj.main(query)
    print "\n company_name_list : ", json.dumps(company_name_list, indent = 4)
