#!/usr/bin/env python
# -*- coding: utf-8 -*-

import json,gearman
from nltk import pos_tag, word_tokenize
from terminaltables import AsciiTable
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
from helper.cleaner import Cleaner
from tatabot.extractor.search_company_name import check_company_name
from tatabot.extractor.company_name_matcher import CompanyNameFinder
from tatabot.worker.city_comp_resolution import CityCompResolution
from tatabot.extractor.create_company_name_variations import CompanyVariationsGenerator
from tatabot.extractor.focus_word import FocusWord
from nltk.stem import WordNetLemmatizer
from tatabot.extractor.query_decider import Decider
from unidecode import unidecode

class CompanyIdentifier(FocusWord, CompanyNameFinder):
    def __init__(self):
        print "loading..."
        super(CompanyIdentifier, self).__init__()
        self.stm = PorterStemmer()
        self.cleaner_obj = Cleaner()
        self.city_comp_obj = CityCompResolution()
        self.lemmatizer = WordNetLemmatizer()
        self.decider_obj = Decider()
        self.comp_var_obj = CompanyVariationsGenerator()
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


    def displayTable(self, table_data):
        try:
            table = AsciiTable(table_data)
            print table.table.decode('utf-8')
            print ("-+- " * 50) + "\n"
        except Exception as e:
            print "\n Error in dispayTable : ", traceback.format_exc(), e

    def run(self, query):
        best_match_comp = {"focus_word":[]}
        try:
            query = query.replace("@sharepoint","").strip()
            query = re.sub(r"\s+", " ", query)
            # doc = self.nlp(unicode(query))
            table_data  = [["text", "dep_", "head", "tag_", "pos_"]]
            # query = query.lower()
            # print "Query for company identification Spacy Table: ", query
            focus_word_dict = self.gm_client.submit_job(str(self.worker_name_config["spacy_worker"]), json.dumps({"query" : unicode(query), "table_headings": table_data}))
            focus_word_dict = json.loads(focus_word_dict.result)

            focus_word_dict = focus_word_dict["output"]
            focus_word_dict[0] = ["Word", "Dep", "Head", "Pos", "Pos_t"]
            if focus_word_dict:
                # self.display(doc)
                table_data, focus_word = self.find_focus_words(focus_word_dict, query)
                # print json.dumps(focus_word_dict, indent=4)
                self.displayTable(table_data)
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
        key_with_and = filter(lambda x:re.search(r'\band\b',x),focus_word_dict.keys())
        key_with_and = list(itertools.chain.from_iterable(map(lambda x:[re.sub(r'\band\b','&',x),re.sub(r'\sand\s','&',x)],key_with_and)))
        query = query + " " + " ".join(key_with_and)

        query = self.comp_var_obj.cleaner(query.strip())
        query = self.cleaner_obj.synonymsMatch(query)
        query_grams = self.getGrams(query, 1,3)
        # query_grams = self.stripQueryGrams(query_grams)
        query_grams = sorted(query_grams, key=lambda x: len(x.split()), reverse=True)
        comp_res_dict = {}
        for focus_word, variations in focus_word_dict.iteritems():
            comp_res_dict[focus_word] = []
            abbr = "".join(focus_word.split()) if all(map(lambda x: len(x)==1, focus_word.split())) else focus_word
            if abbr in self.company_abbreviations:
                fullform = self.company_abbreviations[abbr]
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

    def stripQueryGrams(self, query_grams):
        stripped_grams = []
        for gram in query_grams:
            split_gram = gram.split()
            if split_gram[-1] in self.stopwords: split_gram = split_gram[:-1]
            if split_gram: stripped_grams.append(" ".join(split_gram))
        stripped_grams = filter(None,stripped_grams)
        return stripped_grams

    def modifyMatchedComp(self,comp, query):
        found_and_list = list(set(comp.split()).intersection(["and","&"]))
        if all(map(lambda x: len(x)==1, comp.split())):
            comp = "".join(comp.split())
        elif found_and_list and len(found_and_list) == 1 and len(comp.split()) == 3:
            and_str = found_and_list[0]
            if and_str in comp.split() and comp.split().index(and_str) == 1 and all(map(lambda x: len(x) <= 2, comp.split(" " + and_str + " "))):
                comp = comp.replace(" " + and_str + " ","&")
        comp.strip()
        return comp

    def modifyMatchedDict(self, matched_company_dict, query):
        final_matched_dict = {}
        for focus, complist in matched_company_dict.items():
            final_matched_dict[focus] = []
            for each_comp in complist:
                final_matched_dict[focus].append(self.modifyMatchedComp(each_comp, query))

        #to remove common company terms like pvt, limited ==> False is for not removing country names
        final_matched_dict = {k: filter(None,map(lambda x:self.cleaner_obj.synonymsMatch(x,True, False),v)) for k,v in final_matched_dict.items()}
        final_matched_dict = {k: filter(None,map(lambda x:self.cleanEndPrep(x),v)) for k,v in final_matched_dict.items()}
        for each in final_matched_dict.keys():
            if not final_matched_dict[each]:
                del final_matched_dict[each]
        return final_matched_dict

    def cleanEndPrep(self,name):
        prepositions = ["with", "at", "from", "into", "until", "among", "upon", "of", "to", "in", "for", "on", "by", "about", "through", "since", "without", "under", "within", "along", "across", "but", "up", "out", "around", "down", "off", "above", "near", "and", "the"]
        while re.search(r'\b(' + '|'.join(prepositions) + r')$',name) or re.search(r'&$',name) or re.search(r'^the\b',name):
            name = re.sub(r'\b(' + '|'.join(prepositions) + r')$',' ',name)
            name = re.sub(r'&$',' ', name)
            name = re.sub(r'^the\b', ' ', name)
            name = re.sub(r'\s+',' ',name).strip()
            self.cleanEndPrep(name)
        return name

    def handleAnd(self, compname, query):
        match = re.findall(r'\b\w{1,2}\sand\s\w{1,2}\b',compname)
        if "&" in query and match:
            to_replace = match[0]
            compname = re.sub(r'\b\w{1,2}\sand\s\w{1,2}\b',"&".join(to_replace.split(" and ")),compname)
        return compname

    def allStopwordQuery(self,query):
        flag = True
        stop_on = set(stopwords.words('english'))
        if filter(lambda word: word not in stop_on,word_tokenize(query.lower())):flag = False
        return flag

    def getCompany(self, query, channel):
        # to handle queries like "oracle corporation, redwood city, united states of america" more efficiently
        comma_splitted_query = map(lambda x:x.strip().lower(), query.split(","))
        if len(comma_splitted_query) in [2,3]:
            comp_search_city_country = map(lambda x:x.strip().lower(), self.company_search_collection.distinct("company_data_list.city") + self.company_search_collection.distinct("company_data_list.country"))
            comp_search_city_country = filter(None, comp_search_city_country)
            if set(comma_splitted_query[1:]) < set(comp_search_city_country):
                query = comma_splitted_query[0]

        original_query = query
        query = re.sub(r"\s+"," ", re.sub(r"[^A-Za-z0-9&\-\.' ]", " ", unidecode(query))).strip()
        # query = query.replace('&', ' & ').strip()
        matched_company_dict = {}
        lemmatize_query = [ self.lemmatizer.lemmatize(i) for i in query.lower().split() ]
        if set(lemmatize_query) <= set(self.blacklist) or " ".join(lemmatize_query) in self.blacklist:
            query = ""

        print "Query for company identification: ", query
        if query and not self.allStopwordQuery(query):
            direct_match_query = re.sub(r"\s+"," ", re.sub(r"[^A-Za-z0-9&\-\.'\(\) ]", " ", unidecode(original_query))).strip()
            direct_match_query = re.sub('\s+',' ',re.sub('(\(.+?\))',' ',direct_match_query))
            direct_match_query = re.sub("\'s", " ", direct_match_query).strip()
            # direct_match_query = self.comp_var_obj.cleaner(query)
            direct_match_query = self.cleaner_obj.synonymsMatch(direct_match_query)
            if self.comp_resolution_collection.find({"company_name":direct_match_query}).count():
                matched_company_dict[direct_match_query] = [direct_match_query]
                print "Direct match Tata_all_companies: ", direct_match_query
            if not matched_company_dict and self.decider_obj.main(query):
                matched_company_dict = self.run(query)
            if not matched_company_dict and channel == "ui":
                var_match = self.main(query)
                matched_company_dict = dict([var_match]) if var_match else {}

        matched_company_dict = self.modifyMatchedDict(matched_company_dict, query)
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
