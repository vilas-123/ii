#!/usr/bin/env python
# -*- coding: utf-8 -*-
import json
import gearman
from nltk import word_tokenize, Tree
from terminaltables import AsciiTable
from nltk.corpus import stopwords
from pymongo import MongoClient
import re
import itertools
import traceback
from helper.cleaner import Cleaner
from tatabot.extractor.company_name_matcher import CompanyNameFinder
from tatabot.worker.city_comp_resolution import CityCompResolution
from tatabot.extractor.create_company_name_variations import CompanyVariationsGenerator
from tatabot.extractor.add_new_sfdc_companies import AddResolution
from tatabot.extractor.focus_word import FocusWord
from nltk.stem import WordNetLemmatizer
from tatabot.extractor.query_decider import Decider
from common.mongo_get_store import MongoGetStore
from unidecode import unidecode

class CompanyIdentifier(FocusWord, CompanyNameFinder):
    def __init__(self):
        print "loading..."
        super(CompanyIdentifier, self).__init__()
        self.cleaner_obj = Cleaner()
        self.city_comp_obj = CityCompResolution()
        self.lemmatizer = WordNetLemmatizer()
        self.decider_obj = Decider()
        self.comp_var_obj = CompanyVariationsGenerator()
        self.resolution_obj = AddResolution()
        self.mongo_obj = MongoGetStore()
        with open("./web/config.json","r") as config_file:
            self.config = json.load(config_file)
        with open("common/worker_name.config","r") as config_file:
            self.worker_name_config = json.load(config_file)
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.stopwords = set(stopwords.words('english'))
        if self.config["mongo_security_flag"]:
            self.mongo_client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        else:
            self.mongo_client = MongoClient()
        self.company_search_collection = self.mongo_client["tata_company_data"]["tata_company_search"]
        self.comp_resolution_collection = self.mongo_client["tata_compname_resolution"]["tata_sfdc_companies"]
        self.sfaccounts_collection = self.mongo_client["tata_sfdc_data"]["SFAccounts"]
        self.sf_deals_collection = self.mongo_client["tata_sfdc_data"]["SFDeals"]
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
        matched_companies = {}
        try:
            query = query.replace("@sharepoint","").strip()
            query = re.sub(r"\s+", " ", query)
            # doc = self.nlp(unicode(query))
            table_data  = [["text", "dep_", "head", "tag_", "pos_"]]
            # query = query.lower()
            # print "Query for company identification Spacy Table: ", query
            spacy_job = self.gm_client.submit_job(str(self.worker_name_config["spacy_worker"]), json.dumps({"query" : unicode(query), "table_headings": table_data}))
            spacy_result = json.loads(spacy_job.result)

            spacy_result = spacy_result["output"]
            spacy_result[0] = ["Word", "Dep", "Head", "Pos", "Pos_t"]
            if spacy_result:
                # self.display(doc)
                table_data, focus_word = self.find_focus_words(spacy_result, query)
                # print json.dumps(focus_word_dict, indent=4)
                self.displayTable(table_data)
                matched_companies = dict(focus_word)
                # best_match_comp = self.getBestMatch(focus_word_dict, query)
                # best_match_comp = self.city_comp_obj.filterCities(doc, best_match_comp)
                # print "==>", matched_companies
        except Exception:
            print "Error in run:\n", traceback.format_exc(),e
        return matched_companies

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
            comp_res_dict[focus_word].extend(list(set(self.company_abbreviations.values()).intersection(variations)))
        for each in comp_res_dict.keys():
            comp_res_dict[each] = list(set(comp_res_dict[each]))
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

    # def getCompany(self, query, email_id):
    #     query, _, _ = self.city_comp_obj.remove_existing_city_country(query)
    #     original_query = query
    #     query = re.sub(r"\s+"," ", re.sub(r"[^A-Za-z0-9&\-\.' ]", " ", unidecode(query))).strip()
    #     matched_companies = {}
    # 
    #     # lemmatize_query = [ self.lemmatizer.lemmatize(i) for i in query.lower().split() ]
    #     # if (set(lemmatize_query) <= set(self.blacklist) or " ".join(lemmatize_query) in self.blacklist) and channel != "ui":
    #     #     query = ""
    # 
    #     print "Query for company identification: ", query
    #     cleaned_query, _ = self.resolution_obj.process_bracket_text(unidecode(original_query))
    #     cleaned_query = re.sub("\'s", " ", cleaned_query).strip()
    #     cleaned_query = self.cleaner_obj.synonymsMatch(cleaned_query)
    #     stripped_query = self.cleaner_obj.synonymsMatch(cleaned_query, True)
    #     direct_match = self.comp_resolution_collection.find({"SFAccounts_Name":{"$regex":"^" + re.escape(original_query) + "$", "$options":"i"}}, {"_id":0})
    # 
    #     if direct_match.count():
    #         matched_companies[original_query.strip().lower()] = list(direct_match)
    # 
    #     if not matched_companies and cleaned_query:
    #         cleaned_match = self.comp_resolution_collection.find({"company_name":cleaned_query}, {"_id":0})
    #         if cleaned_match.count():
    #             matched_companies[cleaned_query.strip().lower()] = list(cleaned_match)
    # 
    #     if not matched_companies and stripped_query:
    #         stripped_match = self.comp_resolution_collection.find({"stripped_name":stripped_query}, {"_id":0})
    #         if stripped_match.count():
    #             matched_companies[stripped_query.strip().lower()] = list(stripped_match)
    # 
    #     if not matched_companies and cleaned_query:
    #         variation_match = self.comp_resolution_collection.find({"variations": {"$in": [cleaned_query]}}, {"_id":0})
    #         if variation_match.count():
    #             matched_companies[cleaned_query.strip().lower()] = list(variation_match)
    # 
    #     if not matched_companies:
    #         matched_companies = self.run(query)
    # 
    # 
    #     from pprint import pprint
    #     matched_companies = self.filter_matched_companies(matched_companies, email_id)
    #     pprint(matched_companies)
    # 
    #     # if query and not self.allStopwordQuery(query):
    #     #
    #     #
    #     #     if self.comp_resolution_collection.find({"company_name":direct_match_query}).count():
    #     #         matched_company_dict[direct_match_query] = [direct_match_query]
    #     #         print "Direct match Tata_all_companies: ", direct_match_query
    #     #     if not matched_company_dict and self.decider_obj.main(query):
    #     #         matched_company_dict = self.run(query)
    #     #     if not matched_company_dict and channel == "ui":
    #     #         var_match = self.main(query)
    #     #         matched_company_dict = dict([var_match]) if var_match else {}
    # 
    #     # matched_company_dict = self.modifyMatchedDict(matched_company_dict, query)
    #     # print "Resolved Company ==>", matched_company_dict
    #     #
    #     # if channel == "ui":
    #     #     return list(itertools.chain.from_iterable(matched_company_dict.values()))
    #     # else:
    #     #     return matched_company_dict
    #     return matched_companies
    
    def getCompany(self, query, email_id):
        query, _, _ = self.city_comp_obj.remove_existing_city_country(query)
        original_query = query
        query = re.sub(r"\s+"," ", re.sub(r"[^A-Za-z0-9&\-\.' ]", " ", unidecode(query))).strip()
        matched_companies = {}
        print "Query for company identification: ", query
        cleaned_query, _ = self.resolution_obj.process_bracket_text(unidecode(original_query))
        cleaned_query = re.sub("\'s", " ", cleaned_query).strip()
        cleaned_query = self.cleaner_obj.synonymsMatch(cleaned_query)
        stripped_query = self.cleaner_obj.synonymsMatch(cleaned_query, True)
        possible_match = []
        if original_query:
            direct_match = self.comp_resolution_collection.find({"SFAccounts_Name":{"$regex":"^" + re.escape(original_query) + "$", "$options":"i"}}, {"_id":0})    
            if direct_match.count():
                # matched_companies["direct_match"] = list(direct_match)
                matched_companies.setdefault("variation_match",[]).extend(list(direct_match))
        if cleaned_query:
            cleaned_match = self.comp_resolution_collection.find({"company_name":cleaned_query}, {"_id":0})
            if cleaned_match.count():
                # matched_companies["cleaned_match"] = list(cleaned_match)
                matched_companies.setdefault("variation_match",[]).extend(list(cleaned_match))
            variation_match = self.comp_resolution_collection.find({"variations": {"$in": [cleaned_query]}}, {"_id":0})
            if variation_match.count():
                matched_companies.setdefault("variation_match",[]).extend(list(variation_match))
        if stripped_query:
            stripped_match = self.comp_resolution_collection.find({"stripped_name":stripped_query}, {"_id":0})
            if stripped_match.count():
                # matched_companies["stripped_match"] = list(stripped_match)
                matched_companies.setdefault("variation_match",[]).extend(list(stripped_match))
        if not matched_companies:
            possible_match = self.run(query)
            if possible_match:
                matched_companies = possible_match       
        print "1----------------->",json.dumps(matched_companies,indent = 2)
        matched_companies = self.filter_matched_companies(matched_companies, email_id)
        # print "2----------------->",json.dumps(matched_companies,indent = 2)
        # import pdb; pdb.set_trace()
        if original_query and not any(sum(matched_companies.values(),[])):
            direct_match = self.comp_resolution_collection.find({"SFAccounts_Name":{"$regex":"^" + re.escape(original_query) + "$", "$options":"i"}}, {"_id":0})    
            if direct_match.count():
                # matched_companies["direct_match"] = list(direct_match)
                matched_companies.setdefault("direct_match",[]).extend(list(direct_match))
            if matched_companies.get("direct_match"):
                matched_companies = self.filter_matched_companies(matched_companies, email_id)
        mapping = [
            ["direct_match", original_query.strip().lower()],
            ["cleaned_match" , cleaned_query.strip().lower()],
            ["stripped_match", stripped_query.strip().lower()],
            ["variation_match" , cleaned_query.strip().lower()]
        ]
        print "mapping : ",json.dumps(mapping,indent = 2)
        temp_matched_companies_ids = []
        if not possible_match:
            for each_ in mapping:
                if each_[0] in matched_companies and matched_companies[each_[0]]:    
                    companies = matched_companies.pop(each_[0])
                    for c in companies:
                        if c["SFAccounts_Id"] not in temp_matched_companies_ids:
                            temp_matched_companies_ids.append(c["SFAccounts_Id"])
                            matched_companies.setdefault(each_[1],[]).append(c)
        print "--------->",json.dumps(matched_companies,indent = 2)
        return matched_companies

    def filter_matched_companies(self,matched_companies, email_id):
        try:
            user_specific_stats = self.mongo_obj.get_landing_page_data(email_id)
            user_account_ids = map(lambda x:x["account_id"], user_specific_stats.get("companies",[]))
            for catched_name, company_list in matched_companies.items():
                valid_companies = []
                if len(company_list) > 1:
                    user_accounts = list(set(map(lambda x:x["SFAccounts_Id"], company_list)).intersection(set(user_account_ids)))
                    if user_accounts:
                        best_user_account = user_accounts[0]
                        if len(user_accounts) > 1:
                            priority_accounts = filter(lambda x:x["account_id"] in user_accounts, user_specific_stats.get("companies",[]))
                            priority_accounts = sorted(priority_accounts, key=lambda x: -x.get("opportunities_in_pipelines",0))
                            best_user_account = priority_accounts[0]["account_id"]
                        valid_companies.extend(filter(lambda x:x["SFAccounts_Id"] == best_user_account, company_list))
                    else:
                        valid_ids = self.sfdc_rule_validation(company_list)
                        valid_companies.extend(filter(lambda x:x["SFAccounts_Id"] in valid_ids, company_list))
                elif company_list:
                    company = company_list[0]
                    valid_companies.append(company)
                matched_companies[catched_name] = valid_companies

            matched_companies = dict(filter(lambda x:x[1], matched_companies.items()))
        except Exception as e:
            print "Error in filter_matched_companies:\n", traceback.format_exc(), e
        return matched_companies

    def sfdc_rule_validation(self, company_list):
        valid_ids = []
        try:
            company_id_list = map(lambda x:x["SFAccounts_Id"], company_list)
            invalid_companies = []
            valid_segments = ["Enterprise","Service Provider","MES","Next - Gen","GVS","Enterprise;SMB","GMS","Enterprise;Internal","Enterprise;MES","Next - Gen;MES","Mobile"]
            sfdc_info = list(self.sfaccounts_collection.find({
                "Id":{"$in":company_id_list}},
                {"Total_TCV_Closed__c":1,"Id":1,"Name":1,"Count_Opportunity__c":1, "Segment__c":1}
                ))
            for company in sfdc_info:
                if (company["Segment__c"] in valid_segments) and ((company["Total_TCV_Closed__c"] > 0) or company["Count_Opportunity__c"] > 3):
                    valid_ids.append(company["Id"])
                else:
                    invalid_companies.append(company)
            if not valid_ids and invalid_companies:
                invalid_companies = sorted(invalid_companies, key=lambda x:(x["Count_Opportunity__c"],x["Total_TCV_Closed__c"]), reverse=True)
                valid_ids.append(invalid_companies[0]["Id"])
                invalid_companies = invalid_companies[1:]
                print "\tadded out of rule company"
            for i in invalid_companies:
                print "\tRemoved: ", i["Id"], company["Name"]
        except Exception as e:
            print "Error in sfdc_rule_validation:\n", traceback.format_exc(), e
        return valid_ids

    #-=-=-=-=-=-=-=-=-=-=-=-- helper functions -=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
    def find_ngrams(self, input_list, n):
       return zip(*[input_list[i:] for i in range(n)])

    def getGrams(self, query, min_g, max_g):
        query = str(query).lower()
        filter_gram_list = []
        for i in range(min_g, (max_g+ 1)):
            ngrams_list = self.find_ngrams(query.split(), i)
            for _tuple in ngrams_list:
                if len(_tuple) == 1 and _tuple[0] in self.stopwords:
                    _tuple = ""
                if _tuple:
                    filter_gram_list.append(" ".join(_tuple))
        return list(set(sorted(filter_gram_list, key=lambda x: len(x.split()), reverse=True)))

    # Note: only used in tatabot/extract_person_name/person_name_classifier_query.py
    #       need to remove this function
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
