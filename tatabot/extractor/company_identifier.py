#!/usr/bin/env python
# -*- coding: utf-8 -*-

import json,gearman
from nltk import pos_tag, word_tokenize
# from terminaltables import AsciiTable
from nltk.corpus import stopwords
from pymongo import MongoClient
import many_stop_words
from nltk import Tree
import re
import nltk
import itertools
import traceback
from titlecase import titlecase
from nltk.stem import PorterStemmer
from pattern.en import singularize
from tatabot.extractor.pai_api import extractPersonOrgFromPAI
from tatabot.helper.cleaner import Cleaner
from tatabot.extractor.search_company_name import check_company_name
from tatabot.extractor.company_name_matcher import CompanyNameFinder
from tatabot.worker.city_comp_resolution import CityCompResolution
from tatabot.extractor.focus_word import FocusWord
from nltk.stem import WordNetLemmatizer

class CompanyIdentifier(FocusWord, CompanyNameFinder):
    def __init__(self):
        print "loading..."
        super(CompanyIdentifier, self).__init__()
        self.stm = PorterStemmer()
        self.cleaner_obj = Cleaner()
        self.city_comp_obj = CityCompResolution()
        self.lemmatizer = WordNetLemmatizer()
        # self.nlp = spacy.load('en_md', entity=False)
        with open("./web/config.json","r") as config_file:
            self.config = json.load(config_file)
        with open("common/worker_name.config","r") as config_file:
            self.worker_name_config = json.load(config_file)
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.stopwords = set(stopwords.words('english'))
        # self.mongo_client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        if self.config["mongo_security_flag"]:
            self.mongo_client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        else:
            self.mongo_client = MongoClient()
        self.company_search_collection = self.mongo_client["tata_company_data"]["tata_company_search"]
        self.comp_resolution_collection = self.mongo_client["tata_compname_resolution"]["tata_modified_companies"]
        self.manyStopWords = many_stop_words.get_stop_words()
        list(self.manyStopWords).extend(stopwords.words('english'))
        with open('tatabot/extractor/company_abbreviations.json') as fr:
            self.company_abbreviations = json.load(fr)

    def to_nltk_tree(self, node):
        return Tree(node.orth_, [self.to_nltk_tree(child) for child in node.children])

    def to_nltk_tree_pos(self, node):
        return Tree(self.tok_format(node), [self.to_nltk_tree_pos(child) for child in node.children])

    def to_nltk_tree_dep(self, node):
        return Tree(self.dep_format(node), [self.to_nltk_tree_dep(child) for child in node.children])

    def tok_format(self, tok):
        return "_".join([tok.orth_, tok.tag_])

    def dep_format(self, tok):
        return "_".join([tok.orth_, tok.dep_])

    def display(self, doc):
        print "original Tree".center(40, "*")
        [self.to_nltk_tree(sent.root).pretty_print() for sent in doc.sents]
        print "POS Tree".center(40, "*")
        [self.to_nltk_tree_pos(sent.root).pretty_print() for sent in doc.sents]
        print "Dep Tree".center(40, "*")
        [self.to_nltk_tree_dep(sent.root).pretty_print() for sent in doc.sents]

    def run(self, query):
        best_match_comp = {"focus_word":[]}
        try:
            query = query.replace("@sharepoint","").strip()
            query = re.sub(r"\s+", " ", query)
            # doc = self.nlp(unicode(query))
            table_data  = [["text", "dep_", "head", "tag_", "pos_"]]
            query = titlecase(query)
            print "Query for company identification Spacy Table: ", query
            focus_word_dict = self.gm_client.submit_job(str(self.worker_name_config["spacy_worker"]), json.dumps({"query" : unicode(query), "table_headings": table_data}))
            focus_word_dict = json.loads(focus_word_dict.result)

            focus_word_dict = focus_word_dict["output"]
            focus_word_dict[0] = ["Word", "Dep", "Head", "Pos", "Pos_t"]
            if focus_word_dict:
                # self.display(doc)
                table_data, focus_word = self.find_focus_words(focus_word_dict, query)
                # print json.dumps(focus_word_dict, indent=4)
                focus_word_dict = dict(focus_word)
                best_match_comp = self.getBestMatch(focus_word_dict, query)
                # best_match_comp = self.city_comp_obj.filterCities(doc, best_match_comp)
                # print "==>", best_match_comp
        except Exception:
            print traceback.format_exc()
        return best_match_comp

    # def get_words(self, doc, sent):
    #     org_query = sent
    #     print "query", sent
    #     parse = dict()
    #     parse["sent"] = sent
    #     parse["parse"] = []
    #
    #     table_data = [["Word", "Dep", "Head", "Pos", "Pos_t"]]
    #     for w in doc:
    #         # print dir(w)
    #         parse_list = [str(w), str(w.dep_), str(w.head), str(w.tag_), str(w.pos_)]
    #         table_data.append(parse_list)
    #
    #     table_data, focus_word = self.find_focus_words(table_data, org_query)
    #     # table = AsciiTable(table_data)
    #     # print table.table.decode('utf-8')
    #     # print ("-+- " * 50) + "\n"
    #     return focus_word

    def getBestMatch(self, focus_word_dict, query):
        # print json.dumps(focus_word_dict, indent =4)
        query_grams = self.getGrams(query, 1,3)
        query_grams = sorted(query_grams, key=lambda x: len(x.split()), reverse=True)
        comp_res_dict = {}
        for focus_word, variations in focus_word_dict.iteritems():
            comp_res_dict[focus_word] = []
            if focus_word in self.company_abbreviations:
                fullform = self.company_abbreviations[focus_word]
                if fullform in variations:
                    comp_res_dict[focus_word].append(fullform)
            for ngram in query_grams:
                if any(map(lambda x: bool(re.search(r'^' + ngram + r'\b', x)), variations)):
                    comp_res_dict[focus_word].append(ngram)
                    break
        for each in comp_res_dict.keys():
            if not comp_res_dict[each]:
                del comp_res_dict[each]
        return comp_res_dict

    def allStopwordQuery(self,query):
        flag = True
        stop_on = set(stopwords.words('english'))
        if filter(lambda word: word not in stop_on,word_tokenize(query.lower())):flag = False
        return flag

    def getCompany(self, query, channel):
        query = re.sub('\s+',' ',query.strip())
        original_query = query
        matched_company_dict = {}
        lemmatize_query = [ self.lemmatizer.lemmatize(i) for i in query.lower().split() ]

        if set(lemmatize_query) <= set(self.blacklist):
            query = ""

        print "Query for company identification: ", query
        if query and not self.allStopwordQuery(query):
            if self.comp_resolution_collection.find({"company_name":original_query.lower()}).count():
                matched_company_dict[original_query] = [original_query]
                print "Direct match Tata_all_companies: ", original_query
            if not matched_company_dict:
                matched_company_dict = self.run(query)

        print "Resolved Company ==>", matched_company_dict
        if channel == "ui":
            return list(itertools.chain.from_iterable(matched_company_dict.values()))
        else:
            return matched_company_dict

    def checkJson(self, sentence):
        new_sent = re.sub(" +", " ", sentence.lower())
        mapper = {}
        mapped_gram = ""
        matched_values = []
        try:
            #mongo_call
            splitted_query = [re.escape(i.lower()) for i in sentence.split()]
            comp_resolution_data = list(self.comp_resolution_collection.find({"company_name":{"$regex": "\\b("+"|".join(splitted_query)+")\\b", "$options":"i"}}))
            self.abbreviation_dict = {each["company_name"]:each["variations"] for each in comp_resolution_data}
            self.abbreviation_values_list = list(set(itertools.chain.from_iterable(self.abbreviation_dict.values())))

            query_value_grams = self.getGrams(sentence, 1, len(max(self.abbreviation_values_list, key=len).split())) if self.abbreviation_values_list else []
            # print "query_value_grams", query_value_grams

            query_value_grams.append(new_sent)
            query_value_grams.sort(key=len, reverse=True)
            for each_gram in query_value_grams:
                matched_values = list(set([each_gram]) & set(self.abbreviation_values_list))
                if matched_values:
                    mapped_gram = each_gram
                    break

            # print "matched_values json", matched_values
            best_matched_values = []
            count = 0
            for k,v in self.abbreviation_dict.items():
                if set(matched_values).intersection(v):
                    count+=1
                    v.sort(key=len, reverse=True)
                    best_matched_values.append(v[0])

            if count > 1: best_matched_values.extend(matched_values)

            # if not best_matched_values:
            #     query_key_grams = sentence.lower().split()
            #     matched_values_keys = list(set(query_key_grams) & set(self.abbreviation_dict.keys()))
            #
            #     for key in matched_values_keys:
            #         if key in self.abbreviation_dict:
            #             val = deepcopy(self.abbreviation_dict[key])
            #             val.sort(key=len, reverse=True)
            #             best_matched_values.append(val[0])
            #             if not mapped_gram : mapped_gram = key

            # print "best_matched_values json", best_matched_values
            if best_matched_values:
                if count > 1:
                    best_matched_values.sort(key=len)

                mapper[mapped_gram] = best_matched_values[0]
            # print mapper
        except Exception as e:
            print "Exception in check json ", e, traceback.format_exc()
        return mapper



    def enerApi(self, query):
        person_name = ""
        company_name = ""
        tmp_sent= []
        exclude_nouns = [self.stm.stem(singularize(i)) for i in [ "reports", "analysis", "financial","information", "results", "strategy", "year", "data", "analytic", "analyse", "details", "ict", "spendings", "merger","acquisition", "expenditure", "expense", "budget", "income", "revenue", "profit", "swot", "strength", "weakness", "opportunity", "threat", "risk", "overview", "headquarter"]]
        for i in word_tokenize(query):

            if self.stm.stem(singularize(i)) not in exclude_nouns:
                tmp_sent.append(i)

        chunk_pos_tagged = pos_tag(word_tokenize(" ".join(tmp_sent)))

        chunk_list = []
        for chunk in chunk_pos_tagged:
            if chunk[1] not in ["NN", "NNP", "NNS", "JJ"]:
                chunk_list.append(chunk[0])
            else:
                chunk_list.append(chunk[0].title())

        person_name_pai, org_name_pai = extractPersonOrgFromPAI(" ".join(chunk_list).lower())
        # print person_name_pai, org_name_pai
        main_classifier_list = ["recent developments","client relations","geographic presence","key people","swot","overview",
                                "recent development", "recent news","news","client relationship","client relationships"]

        if org_name_pai and org_name_pai[0].lower() in main_classifier_list:
            org_name_pai = []

        if org_name_pai: company_name = org_name_pai[0]
        if person_name_pai: person_name = person_name_pai[0]
        return company_name, person_name


    def checkSparql(self,query, search_type = "Company"):
        company_name = ""
        filter_dbpedia = []
        query = re.sub(r" +", " ", query.lower())
        query_grams = self.getGrams(query, 1, len(query.split()))
        # print  "query_grams: ", query_grams
        for name in query_grams:
            name_list = check_company_name(self.cleaner_obj, query, name,search_type = search_type)
            filter_dbpedia.extend(name_list)
            if name_list:
                break

        filter_dbpedia = list(set(filter_dbpedia))
        if filter_dbpedia:
            company_name = filter_dbpedia[0]
        return company_name

    def inSpecialCase(self, query):
        company_name = ""
        company_list = []
        print "inSpecialCase",
        company_list = filter(lambda x:x.lower() in nltk.word_tokenize(query.lower()), self.check_company_uk)
        if not company_list:
            alpha_list = map(lambda x:x[0],query.split())
            # print alpha_list
            if alpha_list :
                alpha_list = filter(lambda x:x in self.check_company_dict, alpha_list)
                # print alpha_list
            if alpha_list :
                company_list = sum(map(lambda x:self.check_company_dict[x], alpha_list), [])
                # print company_list
                company_list = filter(lambda x:x.lower() in nltk.word_tokenize(query.lower()), company_list)
                # print company_list
        if company_list:
            company_name = company_list[0]
        print "leaving inSpecialCase"
        return company_name

    #-=-=-=-=-=-=-=-=-=-=-=-- helper functions -=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
    def find_ngrams(self, input_list, n):
       return zip(*[input_list[i:] for i in range(n)])

    def getGrams(self, query, min_g, max_g):
        query = str(query).lower()
        filter_gram_list = []
        for i in range(min_g, (max_g+ 1)):
            ngrams_list = self.find_ngrams(query.split(), i)

            for _tuple in ngrams_list:
                # # if _tuple[0] not in self.manyStopWords and _tuple[-1] not in self.manyStopWords:
                if len(_tuple) == 1 and _tuple[0] in self.manyStopWords:
                    _tuple = ""
                if _tuple:
                    filter_gram_list.append(" ".join(_tuple))
        return list(set(sorted(filter_gram_list, key=lambda x: len(x.split()), reverse=True)))

    def getCompanyListMongo(self):
        company_list = []
        try:
            company_search_data = self.company_search_collection.find({})
            for each_comp in company_search_data:
                # company_list.append(each_comp.get("company_name",""))
                company_names = [[i.get("company_name",""),i.get("stripped_name","")] for i in each_comp["company_data_list"]]
                company_names = list(set(itertools.chain.from_iterable(company_names)))
                company_list.extend(company_names)
            company_list = list(set(company_list))
            company_list = [name for name in company_list if name]
        except Exception, e:
            print "Error in getCompanyList:\n", traceback.format_exc()
        return company_list

if __name__ == '__main__':
    obj = CompanyIdentifier()
    while True:
        print obj.getCompany(raw_input("Query: "), "bot")
