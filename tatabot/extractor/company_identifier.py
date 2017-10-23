import json
import os
from nltk.corpus import stopwords
from collections import Counter
from pymongo import MongoClient
import many_stop_words
from copy import deepcopy
import time
import re
import nltk
import itertools
import traceback
from nltk.stem import PorterStemmer
from pattern.en import singularize
from nltk import word_tokenize, pos_tag, ne_chunk
from tatabot.extractor.pai_api import extractPersonOrgFromPAI
# from tatabot.extractor.person_name_classifier_query import ClassifierQueryPerson
# from tatabot.extractor.company_org_regex import CompanyExtractor
from tatabot.extractor.nltk_fetch_name import Organisation
from tatabot.extractor.company_regex import CompanyExtractor
from tatabot.helper.cleaner import Cleaner
from tatabot.extractor.search_company_name import check_company_name
from textblob_aptagger import PerceptronTagger
from nltk.stem import WordNetLemmatizer
from collections import Counter


class CompanyIdentifier(object):
    
    def __init__(self):
        print "loading..."
        self.stm = PorterStemmer()
        self.org_nltk_obj = Organisation()
        self.org_regex_obj = CompanyExtractor()
        self.cleaner_obj = Cleaner()
        self.perceptron_tagger = PerceptronTagger()
        self.lemmatizer = WordNetLemmatizer()
        self.mongo_client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        self.company_search_collection = self.mongo_client["tata_company_data"]["tata_company_search"]
        self.comp_resolution_collection = self.mongo_client["tata_company_data"]["tata_all_companies"]
        self.manyStopWords = many_stop_words.get_stop_words()
        list(self.manyStopWords).extend(stopwords.words('english'))
        self.freqent_words_thres = 5000
        self.black_list = self.blacklistFile()
        with open("helper/companies_dict.json") as check_company_file:
            self.check_company_dict = json.load(check_company_file)
        with open("helper/companylist.json") as check_company_file2:
            self.check_company_uk = json.load(check_company_file2)
        self.exclude_nouns = list(set([ self.lemmatizer.lemmatize(i) for word in self.black_list for i in word.split()]))
        # self.abbreviation_dict = self.getAbbreviationDict()
        # self.abbreviation_values_list = list(set(itertools.chain.from_iterable(self.abbreviation_dict.values())))
        
    
    def fillter_stop_words(self,value):
        # print value
        # stop_words = set([i.encode('utf-8') for i in stopwords.words('english') if len(i)>1])
        stop_words = set(stopwords.words('english'))
        start_filtered_sentence = []
        filtered_sentence = []
        # a=0
        # value = [i.encode('utf-8') for i in value.split(' ')]
        value = value.split(' ')
        for w in value:
            # if value.index(w)== 0 and any(re.search(r'\b'+re.escape(w)+r'\b',i) for i in stop_words) : a=1
            if start_filtered_sentence or not any(re.search(r'\b'+re.escape(w)+r'\b',i) for i in stop_words):
               start_filtered_sentence.append(w) 
                                        
        for w in reversed(start_filtered_sentence):
            # if value.index(w) == len(value)-1 and any(re.search(r'\b'+re.escape(w)+r'\b',i) for i in stop_words) : a=1
            if filtered_sentence or not any(re.search(r'\b'+re.escape(w)+r'\b',i) for i in stop_words):
               filtered_sentence.append(w)         
        # if a==1: print raw_input((' ').join(reversed(filtered_sentence)))
        return(' ').join(reversed(filtered_sentence))
    
    def getAbbreviationDict(self):
        if os.path.isfile("helper/tata_final_abbr_comp.json"):
            with open("helper/tata_final_abbr_comp.json", "r") as abbr_comp:
                abbreviation_dict = json.load(abbr_comp)
        else:
            with open("./tata_n_abbr_comp.json", "r") as data:
                abbreviation_dict = json.load(data)
            abbreviation_dict = self.readFile(abbreviation_dict)
            print "time consuming for-loop of length ", len(abbreviation_dict)
            regex_escaped_blacklist = [ re.escape(word) for word in self.black_list if word]
            count = 0            
            for key, value in abbreviation_dict.items():
                count+=1
                print count
                original_name = value
                cleaned_name = self.cleaner_obj.synonymsMatch(value, True).strip().lower()
                fillter_stop_words = self.fillter_stop_words(cleaned_name)
                regex_escaped_blacklist = sorted(regex_escaped_blacklist, key=lambda x: len(x))[::-1]
                regx = ('|').join(regex_escaped_blacklist)                
                # print raw_input(regx)
                fillter_stop_words = re.sub(r'^\b('+regx+r')\b(?![\.-])','', fillter_stop_words) #(?![\.-])
                fillter_stop_words = re.sub(r'(?<![\.-])\b('+regx+r')\b$','', fillter_stop_words.strip())    
                keywords_cleaned_name = self.fillter_stop_words(fillter_stop_words).strip().lower()
                # if len(fillter_stop_words.strip()) != len(value) :print raw_input(keywords_cleaned_name)
                # keywords_cleaned_name = re.sub('\s+',' ',re.sub(r'\b('+'|'.join(regex_escaped_blacklist) + r')\b', ' ', value))
                # keywords_cleaned_name = keywords_cleaned_name.strip().lower()
                total_clean_name = self.cleaner_obj.synonymsMatch(keywords_cleaned_name, True).strip().lower()
                company_variations = list(set([original_name, cleaned_name, keywords_cleaned_name, total_clean_name, key]))
                company_variations = [i for i in company_variations if len(i)>1]
                abbreviation_dict[key] = company_variations
                
            with open("helper/tata_final_abbr_comp.json", "w") as fw:
                json.dump(abbreviation_dict, fw, indent=4)
        return abbreviation_dict

    def blacklistFile(self):
        blacklist_keywords = json.load(open("tatabot/helper/blacklist_keywords.json",'r'))
        blacklist = list(itertools.chain.from_iterable(blacklist_keywords.values()))
        # blacklist = ["analysis","outcomes","insights", "news", "total","contact","details","tell","company","companies", "subsidiary", "subsidiaries","strategy", "research", "plan", "competition", "develop", "market", "distributor", "risk","branch", "total"]
        swot_keys =  json.load(open("tatabot/helper/swot_spell_keys.json",'r'))
        finance_keys = json.load(open("tatabot/helper/finance_spell_keys.json",'r'))
        ict_keys = json.load(open("tatabot/helper/ict_spell_keys.json",'r'))
        people_keys =  json.load(open("tatabot/helper/person_spell_keys.json", "r"))
        overview_keys = json.load(open("tatabot/helper/overview_spell_keys.json", "r"))
        recnt_dev_keys = json.load(open('tatabot/helper/recent_dev_spell_keys.json','r'))
        key_peopel_values = json.load(open('tatabot/helper/key_people_variations.json','r'))
        total_keys = swot_keys.keys() + finance_keys.keys() + ict_keys.keys() + people_keys.keys() + overview_keys.keys() + recnt_dev_keys.keys()
        total_values = []
        total_values.extend(swot_keys.values())
        total_values.extend(finance_keys.values())
        total_values.extend(ict_keys.values())
        total_values.extend(people_keys.values())
        total_values.extend(overview_keys.values())
        total_values.extend(recnt_dev_keys.values())
        total_values.append(key_peopel_values)
        new_values = []
        for elem in total_values:
            new_values.extend(elem)
        # frequent_words = self.getFrequentWords()
        frequent_words = []
        blacklist.extend(total_keys + new_values + frequent_words)
        return blacklist

    def readFile(self, abbreviation_dict):
        file_paths = ["helper/companieslist.json", "helper/companylist.json", "helper/excel_companies.json","helper/company_name_url.json", "helper/zauba_companies_list.json", "helper/pivotal_list.json"]
        company_dict = {}
        try:
            for path in file_paths:
                with open(path, "r") as fp:
                    data_list = json.load(fp)
                try:
                    for company in data_list:
                        # print "-=-=-", company
                        if company not in company_dict and company.lower() not in self.black_list:
                            company_dict[company.strip().lower()] = company.strip().lower()
                except Exception as er1:
                        continue
                    
        except Exception as e:
            pass
        
        try:
            with open("companies_list.json", "r") as fp2:
                data_dict = json.load(fp2)
            for dct in data_dict:
                try:
                    if "account_name" in dct and dct["account_name"] and dct["account_name"].lower() not in self.black_list:
                        # print "=====",dct["account_name"]
                        if dct["account_name"] not in company_dict:
                            company_dict[dct["account_name"].strip().lower()] = dct["account_name"].strip().lower()
                except Exception as er2:
                    continue
                        
        except Exception as er:
            passperceptron_tagger
        
        abbreviation_dict.update(company_dict)
        return abbreviation_dict
            
    def allStopwordQuery(self,query):
        flag = True
        stop_on = set(stopwords.words('english'))
        if filter(lambda word: word not in stop_on,word_tokenize(query.lower())):flag = False
        return flag
    
    def getCompany(self, query, channel):
        query = re.sub('\s+',' ',query.lower().strip())
        original_query = query
        
        lemmatize_query = [ self.lemmatizer.lemmatize(i) for i in query.split() ]

        if set(lemmatize_query) <= set(self.exclude_nouns):
            query = ""
        
        # tmp_sent= []
        # exclude_nouns = list(set([ self.stm.stem(singularize(i)) for word in self.black_list for i in word.split()]))
        # for i in word_tokenize(query):
        #     if self.stm.stem(singularize(i)) not in exclude_nouns:
        #         tmp_sent.append(i)
        # query = " ".join(tmp_sent)

        print "Query for company identification: ", query
        company_name = ""
        person_name = ""
        company_mapped = ""
        if query and not self.allStopwordQuery(query):
            regex_focus_keywords = self.regexCompany(query)
            nltk_focus_keywords = self.nltkCompany(query)
            print "REGEX: ", regex_focus_keywords
            print "NLTK: ",nltk_focus_keywords
            if regex_focus_keywords:
                company_mapped, company_name = self.checkDBComp(regex_focus_keywords)
            
            if not company_name and nltk_focus_keywords:
                company_mapped, company_name = self.checkDBComp(nltk_focus_keywords)

            if not company_name:
                if len(query.split()) > 2:
                    query_noun_chunks = self.getNouns(query)
                    print "Noun chunks: ", query_noun_chunks
                    for query in query_noun_chunks:
                        company_mapped, company_name = self.checkDBComp(query)
                        if company_name:
                            break
                else:
                    cleaned_query = self.removeBlacklistWords(query)
                    print "Less than 2 words: ", cleaned_query
                    company_mapped, company_name = self.checkDBComp(cleaned_query)
            if not company_name:
                if regex_focus_keywords:
                    company_name = self.checkSparql(regex_focus_keywords)
                    print "\nSparql check sql_company_name: ", company_name
                elif nltk_focus_keywords:
                    company_name = self.checkSparql(nltk_focus_keywords)
                    print "\nSparql check sql_company_name: ", company_name
            
            if not company_name:
                if self.comp_resolution_collection.find({"company_name":original_query}).count():
                    company_name = original_query
                    print "Direct match Tata_all_companies: ", company_name
        
        if channel == "ui":
            return company_name
        else:
            return company_name , company_mapped, person_name


    def checkDBComp(self, query_keywords):
        mapper = self.checkJson(query_keywords)
        company_mapped = " ".join(mapper.keys())
        company_name = " ".join(mapper.values())
        print "\nResolution DB company_name: ", mapper
        
        # if not company_name:
        #     mapper = self.checkDb(query_keywords)
        #     company_mapped = " ".join(mapper.keys())
        #     company_name = " ".join(mapper.values())
        #     print "\nMongo DB company_name: ", mapper
        if not company_name:
            company_name = self.inSpecialCase(query_keywords)
        return company_mapped, company_name

    """
    company name check from Mongo search results
    """
    
    def checkDb(self, sentence):
        mapper = {}
        company_name = ""
        try:
            learned_list = self.getCompanyListMongo()
            if sentence in learned_list:
                company_name = sentence
                mapper[sentence] = sentence
            
            if not company_name:
                sentence = sentence.strip().lower()
                cleaned_sentence = re.sub(r'\s+',' ',re.sub('[^a-z0-9 ]',' ',sentence.strip().lower()))
                to_check_names = {}
                for name in learned_list:
                    name = name.strip().lower()
                    clean_name = re.sub(r'\s+',' ',re.sub('[^a-z0-9 ]',' ',name))
                    clean_name = clean_name.strip().lower()
                    to_check_names[name] = name
                    if clean_name and name != clean_name:
                        to_check_names[clean_name] = name
        
                sorted_check_names_list = to_check_names.keys()
                sorted_check_names_list = list(set([i for i in sorted_check_names_list if i]))
                sorted_check_names_list.sort(key=lambda x:len(x.split()), reverse= True)

                for db_name in sorted_check_names_list:
                    if db_name and re.findall(r'\b' + re.escape(db_name) + r'\b',sentence):
                        company_name = to_check_names[db_name]
                        mapper[sentence] = company_name
                        break
                    elif db_name and re.findall(r'\b' + re.escape(db_name) + r'\b',cleaned_sentence):
                        company_name = to_check_names[db_name]
                        mapper[sentence] = company_name
                        break
    
            # learned_list.sort(key=len, reverse = True)
            # if not company_name:
            #     for x in learned_list:
            #         if bool(re.search(r"\b"+ x +r"\b", sentence)):
            #             company_name = x
            #             mapper[sentence] = x
        except Exception, e:
            print "Error in CheckDb:\n", traceback.format_exc()
        return mapper
    
    
    """
    company name check from abbrevation dictionary
    """
    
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
            print "query_value_grams", query_value_grams
            
            query_value_grams.append(new_sent)
            query_value_grams.sort(key=len, reverse=True)
            for each_gram in query_value_grams:
                matched_values = list(set([each_gram]) & set(self.abbreviation_values_list))
                if matched_values:
                    mapped_gram = each_gram
                    break
    
            print "matched_values json", matched_values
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
            
            print "best_matched_values json", best_matched_values
            if best_matched_values:
                if count > 1:
                    best_matched_values.sort(key=len)
                    
                mapper[mapped_gram] = best_matched_values[0]
            print mapper
        except Exception as e:
            print "Exception in check json ", e, traceback.format_exc()
        return mapper

    # def checkJsonOld(self, sentence):
    #     mapper = {}
    #     query_key_grams = sentence.lower().split()
    #     abbreviation_dict_values = list(set(itertools.chain.from_iterable(self.abbreviation_dict.values())))
    #     query_value_grams = self.getGrams(sentence, 1, len(max(abbreviation_dict_values, key=len).split()))
    #     
    #     matched_values = list(set(query_value_grams) & set(abbreviation_dict_values))
    # 
    #     print "matched_values:", json.dumps(matched_values, indent=4)
    #     new_sent = re.sub(" +", " ", sentence.lower())
    #     matched_values.append(new_sent)
    #     rcvd_value = [k for k,v in self.abbreviation_dict.items() if set(matched_values).intersection(v)]
    #     if rcvd_value:
    #         print rcvd_value
    #         rcvd_value.sort(key=len)
    #         rcvd_value = rcvd_value[0]
    #     else:
    #         rcvd_value = ""
    #         matched_value = list(set(query_key_grams) & set(self.abbreviation_dict.keys()))
    #         if matched_value:
    #             matched_value.sort(key=len, reverse=True)
    #             rcvd_value = matched_value[0]
    #     # query_key_grams = self.getGrams(sentence, 1, len(max(self.abbreviation_dict.keys(), key=len).split()))
    #     if rcvd_value in self.abbreviation_dict:
    #         rcvd_value_temp = self.abbreviation_dict[rcvd_value]
    #         if rcvd_value_temp:
    #             rcvd_value_temp.sort(key=len, reverse=True)
    #             rcvd_value_temp = rcvd_value_temp[0]
    #             mapper[rcvd_value] = rcvd_value_temp
    #             rcvd_value = rcvd_value_temp
    #     return mapper

    """
    company name check from ENER api
    """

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

        # print "chunk_pos_tagged ", chunk_pos_tagged
        # print "chunk_list ", chunk_list
        person_name_pai, org_name_pai = extractPersonOrgFromPAI(" ".join(chunk_list).lower())
        print person_name_pai, org_name_pai
        main_classifier_list = ["recent developments","client relations","geographic presence","key people","swot","overview",
                                "recent development", "recent news","news","client relationship","client relationships"]
        
        if org_name_pai and org_name_pai[0].lower() in main_classifier_list:
            org_name_pai = []
            
        if org_name_pai: company_name = org_name_pai[0]
        if person_name_pai: person_name = person_name_pai[0]
        return company_name, person_name
    
    
    """
    extract company from query using nltk
    """
    
    def nltkCompany(self, query):
        res = self.org_nltk_obj.findOrg(query)
        res = self.removeBlacklistWords(res)
        return res
    
    """
    extract company from query using regex
    """
    
    def regexCompany(self, query):
        res = self.org_regex_obj.run(query)
        res = self.removeBlacklistWords(res)
        return res

    """
    extract company from query using sparql
    """
    def checkSparql(self,query, search_type = "Company"):
        company_name = ""
        filter_dbpedia = []
        query = re.sub(r" +", " ", query.lower())
        query_grams = self.getGrams(query, 1, len(query.split()))
        print  "query_grams: ", query_grams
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

    def removeBlacklistWords(self,query):
        query = re.sub(r'\s+', ' ', re.sub(r'[^A-Za-z ]', ' ',query))
        query_list = query.lower().strip().split()
        mofified_query = []
        for word in query_list:
            if self.lemmatizer.lemmatize(word) not in self.exclude_nouns:
                mofified_query.append(word)
            else:
                break
        return " ".join(mofified_query)

    def getNouns(self, query):
        print query
        final_chunk = []
        noun_chunks = []
        tag_res = self.perceptron_tagger.tag(query)
        noun_str = ""
        print tag_res
        for word, tag in tag_res:
            if re.findall(r"[a-z]",word):
                if tag in ["NN","NNS","NNP","NNPS   ","JJ"]:
                    noun_str += word + " "
                else:
                    noun_chunks.append(noun_str)
                    noun_str = ""
        noun_chunks.append(noun_str)
        noun_chunks = list(filter(None,noun_chunks))
        
        # noun_query = " ".join(noun_chunks)
        for noun_query in noun_chunks:
            tmp_sent= []
            # exclude_nouns = list(set([ self.stm.stem(singularize(i)) for word in self.black_list for i in word.split()]))
            
            for i in word_tokenize(noun_query):
                # if self.stm.stem(singularize(i)) not in exclude_nouns:
                if self.lemmatizer.lemmatize(i) not in self.exclude_nouns:
                    tmp_sent.append(i)
            final_chunk.append(" ".join(tmp_sent))
        final_chunk = filter(None, final_chunk)
        final_chunk = sorted(final_chunk, key=(lambda x:len(x.split())), reverse=True)
        return final_chunk

    def getFrequentWords(self):
        all_comp_obj = self.comp_resolution_collection.find({},{"company_name":1})
        all_names = (each["company_name"].split() for each in all_comp_obj)
        count_dict = dict(Counter(list(itertools.chain.from_iterable(all_names))))
        freq_words = [word for word, count in count_dict.items() if count > self.freqent_words_thres]
        return freq_words

if __name__ == '__main__':
    obj = CompanyIdentifier()
    # ob.getAbbreviationDict()
    # while True:
    #     ob.checkJson(raw_input("Query: "))
    queries = [
                    "tell me about dolce & gabbana",
                    "what can you tell me about dolce & gabbana",
                    "tell me about carlsberg",
                    "tell about carlsberg",
                    "do you have information of carlsberg",
                    "tell me something about carlsberg",
                    "tell me about mark zuckerberg",
                    "tell about mark zuckerberg",
                    "do you have information of carlsberg",
                    "tell me something about mark zuckerberg",
                    "can you give me family details of mark zuckerberg from carlsberg",
                    "show ict details about hardware of oracle.",
                    "show details about network and communications of oracle.",
                    "show details about security under hardware of oracle.",
                    "show details about servers of oracle.",
                    "show details about desktop laptop thin client of oracle",
                    #
                    "show internal budget of oracle",
                    "show external budget of oracle",
                    "show details about hardware of oracle for last year.",
                    "show details about hardware of oracle for this year.",
                    "show details about hardware of oracle for 2019.",

                    "show details about hardware of oracle.",
                    "show details about network and communications of oracle.",
                    "show details about security under hardware of oracle.",
                    "show details about servers of oracle.",
                    "show details about desktop laptop thin client of oracle.",

                    "show internal budget of oracle for the current year.",
                    "show internal budget of oracle for the last year.",
                    "show internal budget of oracle for the previous year.",
                    "show external budget of oracle for previous year.",
                    "show external budget of oracle for last year.",
                    "show external budget of oracle for current year.",
                    "show me the external budget of oracle for the current year",

                    "show internal budget for the current year of oracle.",
                    "show internal budget for the last year of oracle.",
                    "show internal budget for the previous year of oracle.",
                    "show external budget for previous year of oracle.",
                    "show external budget for last year of oracle.",
                    "show external budget for current year of oracle.",
                    "show me the external budget for the current year of oracle.",

                    "please list the oracle's locations",
                    "list the oracle offices worldwide.",
                    "give the continent list of the oracle operations.",
                    "list the continent of the oracle operations.",
                    "please list the oracle's locations.",
                    "list the oracle offices worldwide.",
                    "give the continent list of the oracle operations.",
                    "list the continent of the oracle operations.",
                    "give a list of countries and continent of your oracle operations.",
                    "continent list of the oracle operations.",
                    "List the major operational cities of the oracle worldwide.",

                    "in which countries your oracle operates.",
                    "in which continent do the oracle works.",
                    "in which other countries your oracle operates.",
                    "which countries are served by your oracle.",
                    "list the countries in which your oracle served.",
                    "list the countries in which your oracle operates.",
                    "in which countries your oracle operates.",
                    "In which continent do the oracle works.",
                    "in which other countries your oracle operates.",
                    "which countries are served by your oracle.",
                    "list the countries in which your oracle served.",
                    "list the countries in which your oracle operates.",

                    "where the oracle is located",
                    "where is the oracle located",
                    "where is oracle location",
                    "where is the oracle's offices worldwide.",
                    "where the oracle is located",
                    "where are the oracle's offices worldwide.",
                    "Where is oracle situated worldwide.",

                    "what are the different geographical area served by your oracle.",
                    "what are the different countries served by your oracle.",
                    "what is the oracle presence over the globe.",
                    "what are the different geographical area served by your oracle.",
                    "what are the different countries served by your oracle.",
                    "What are the major locations of the oracle worldwide.",
                    "What are the major operational cities worldwide by the oracle",

                    "please tell about the locations of your oracle worldwide.",
                    "tell me different work locations of the oracle.",
                    "tell me the different work locations of your oracle worldwide.",
                    "please tell the area served by your oracle.",
                    "tell me the active countries of oracle operations.",
                    "please tell about the locations of your oracle worldwide.",
                    "tell me different work location of the oracle.",
                    "tell me the different work locations of your oracle worldwide.",
                    "please tell the area served by your oracle.",
                    "tell me the active countries of oracle operations.",
                    "Tell me the major operational cities of the oracle worldwide.",

                    "give the location of your oracle offices countrywise.",
                    "give the oracle presence details worldwide.",
                    "give the continent list of the oracle operations.",
                    "give a list of countries and continent of your oracle operations.",
                    "give the countrywise presence of oracle.",
                    "give the location of your oracle offices country-wise.",
                    "give the oracle presence details worldwide.",
                    "give the continent list of the oracle operations.",
                    "give a list of countries and continent of your oracle operations.",

                    "give the continent list of the oracle operations.",
                    "list the oracle offices worldwide",
                    "please list the oracle's locations.",
                    "list the oracle offices worldwide.",
                    "give the continent list of the oracle operations.",
                    "list the continent of the oracle operations.",
                    "give a list of countries and continent of your oracle operations.",
                    "continent list of the oracle operations.",
                    "List the major operational cities of the oracle worldwide.",

                    "in which countries your oracle operates.",
                    "in which continent do the oracle works.",
                    "in which other countries your oracle operates.",
                    "which countries are served by your oracle.",
                    "list the countries in which your oracle served.",
                    "list the countries in which your oracle operates.",
                    "in which countries your oracle operates.",
                    "In which continent do the oracle works.",
                    "in which other countries your oracle operates.",
                    "which countries are served by your oracle.",
                    "list the countries in which your oracle served.",
                    "list the countries in which your oracle operates.",

                    "where the oracle is located",
                    "where is the oracle located",
                    "where is oracle location",
                    "where is the oracle's offices worldwide.",
                    "where the oracle is located",
                    "where are the oracle's offices worldwide.",
                    "Where is oracle situated worldwide.",
                #
                    "what are the different geographical area served by your oracle.",
                    "what are the different countries served by your oracle.",
                    "what is the oracle presence over the globe.",
                    "what are the different geographical area served by your oracle.",
                    "what are the different countries served by your oracle.",
                    "What are the major locations of the oracle worldwide.",
                    "What are the major operational cities worldwide by the oracle",
                #
                    "please tell about the locations of your oracle worldwide.",
                    "tell me different work locations of the oracle.",
                    "tell me the different work locations of your oracle worldwide.",
                    "please tell the area served by your oracle.",
                    "tell me the active countries of oracle operations.",
                    "please tell about the locations of your oracle worldwide.",
                    "tell me different work location of the oracle.",
                    "tell me the different work locations of your oracle worldwide.",
                    "please tell the area served by your oracle.",
                    "tell me the active countries of oracle operations.",
                    "Tell me the major operational cities of the oracle worldwide.",
                #
                    "give the location of your oracle offices countrywise.",
                    "give the oracle presence details worldwide.",
                    "give the continent list of the oracle operations.",
                    "give a list of countries and continent of your oracle operations.",
                    "give the countrywise presence of oracle.",
                    "give the location of your oracle offices country-wise.",
                    "give the oracle presence details worldwide.",
                    "give the continent list of the oracle operations.",
                    "give a list of countries and continent of your oracle operations.",
#                 #
                    "give the continent list of the oracle operations.",
                    "list the oracle offices worldwide",
                 "different geographical area served by your oracle",
                    "list the countries in which your oracle operates.",
                    "list the countries in which your oracle served",
                    "please tell the area served by your oracle",
                    "tell me the different work locations of your oracle worldwide.",
                    "what are the different geographical area served by your oracle",
                    "define locations of your oracle",
                    "in which other countries your oracle operates",
                    "give the oracle presence details worldwise",
                    "give location of your oracle offices countrywise",
                    "in which continent do the oracle works.",
                    "where are the oracle's offices worldwide.",
                    "please list the oracle's locations.",
                    "where oracle is located",
                    "in which countries your oracle operates.",
                    "tell me different work location of the oracle.",
                    "please tell about the locations of your oracle worldwide.",

                "give me information on the ICT spends of oracle",
                    "what was the gross profit of oracle in the 1st quarter",
                    "show quarterly changes in income after tax of oracle of year.",
                    "what was the net income of oracle in last year.",
                    "what was the net income of oracle in 2017.",
                    "what was the total revenue of oracle in 2015.",
                    "what was the total revenue of oracle in 2015.",
                    "what was the operating income of oracle in 2015.",
                    "what was the operating income of oracle in 2015.",
                    "what was the gross profit of oracle in 2015.",
                    "what was the gross profit of oracle in 2015.",
                    "what was the cost of revenue of oracle in 2015.",
                    "what was the cost of revenue of oracle in 2015.",
                    "what was the income before tax of oracle in 2015.",
                    "what was the income after tax of oracle in 2015.",
                    "what was the income before tax of oracle in 2015.",
                    "what was the income after tax of oracle in 2015.",
    #
                    "what is the current total revenue of oracle.",
                    "what is the current net income of oracle.",
                    "what is the current operating income of oracle.",
                    "what is the current gross profit of oracle.",
                    "what is the current income before tax of oracle.",
                    "what is the current cost of revenue of oracle.",
                    "what is the current income after tax of oracle.",
    #
                    "what was the growth rate in cost of revenue of oracle from 2015 to 2016.",
                    "what was the growth rate in income before tax of oracle from 2015 to 2016.",
                    "what was the growth rate in income after tax of oracle from 2015 to 2016.",
                    "what was the growth rate in total revenue of oracle from 2015 to 2016.",
                    "what was the growth rate in net income of oracle from 2015 to 2016.",
                    "what was the growth rate in operating income of oracle from 2015 to 2016.",
                    "what was the growth rate in gross profit of oracle from 2015 to 2016.",
                    "what was the growth rate in oracle gross profit from 2015 to 2016.",
    #
                    "what is the maximum total revenue of oracle till now.",
                    "what is the maximum net income of oracle till now.",
                    "what is the maximum operating income of oracle till now.",
                    "what is the maximum gross profit of oracle till now.",
                    "what is the maximum cost of revenue of oracle till now.",
                    "what is the maximum income before tax of oracle till now.",
                    "what is the maximum income after tax of oracle till now.",
# #
                "what was the total revenue of oracle in the recent quarter.",
                "what was the total revenue of oracle in the first quarter of 2015.",
                "what was the total revenue of oracle in the 1st quarter of 2015.",
                "what was the total revenue of oracle in the q1 of 2015.",
                "what was the net income of oracle in the first quarter of 2015.",
                "what was the net income of oracle in the recent quarter.",
                "what was the net income of oracle in the 1st quarter of 2015.",
                "what was the net incomeof oracle in the q1 of 2015.",
                "what was the operating income of oracle in the first quarter of 2015.",
                "what was the operating income of oracle in the recent quarter.",
                "what was the operating income of oracle in the 1st quarter of 2015.",
                "what was the operating income of oracle in the q1 of 2015.",
                "what was the gross profit of oracle in the first quarter of 2015.",
                "what was the gross profit of oracle in the recent quarter.",
                "what was the gross profit of oracle in the 1st quarter of 2015.",
                "what was the gross profit of oracle in the q1 of 2015.",
                "what was the cost of revenue of oracle in the first quarter of 2015.",
                "what was the cost of revenue of oracle in the recent quarter.",
                "what was the cost of revenue of oracle in the past 3 quarters.",
                "what was the cost of revenue of oracle in the 1st quarter of 2015.",
                "what was the cost of revenue of oracle in the q1 of 2015.",
                "what was the income before tax of oracle in the first quarter of 2015.",
                "what was the income before tax of oracle in the recent quarter.",
                "what was the income before tax of oracle in the 1st quarter of 2015.",
                "what was the income before tax of oracle in the q1 of 2015.",
                "what was the income after tax of oracle in the first quarter of 2015.",
                "what was the income after taxof oracle in the recent quarter.",
                "what was the income after tax of oracle in the 1st quarter of 2015.",
                "what was the income after tax of oracle in the q1 of 2015.",

                "what was the total revenue of oracle in the past 3 quarters.",
                "what was the net income of oracle in the past 3 quarters.",
                "what was the operating income of oracle in the past 3 quarters.",
                "what was the income before tax of oracle in the past 3 quarters.",
                "what was the income after tax of oracle in the past 3 quarters.",
                "what was the gross profit of oracle in the past 3 quarters.",

                "show the rate of variations of operating income of oracle in each quarter in year.",
                "show the rate of variations of gross profit of oracle in each quarter of previous year",
#
               "can u tell me about vice president of oracle",
                "who is vice president of oracle",
                "Can you give me a profile for mark zuckerberg from oracle",
                "Who are the IT contacts in oracle",
                "who is the chairman of oracle",
                "who is the director of oracle",
                "i want to know educational info of mark zuckerberg from oracle",
                "where was mark zuckerberg before joining to oracle",
                "how long mark zuckerberg is working for oracle",
                "give me some latest news about mark zuckerberg.",
                "what are mark zuckerberg skills",
                "provide me professional background of mark zuckerberg from oracle.",
                "give me mark zuckerberg educational details.",
                "i want to know mark zuckerberg personal details",
                "tell me about mark zuckerberg from oracle",
                "what is mark zuckerberg basic qualification",
                "i heard something about mark zuckerberg in news, can you give me details",
                "what was mark zuckerberg greatest achievement",
          "can you give me family details of mark zuckerberg from facebook",
                "what are mark zuckerberg skills and achievements",
                "where mark zuckerberg was working before joining to facebook",
                "give me brief info about mark zuckerberg from facebook",
                "i want to see social media presence of mark zuckerberg from facebook.",
                "can you send me latest news about mark zuckerberg of facebook",
                "i want to know personal details of mark zuckerberg of facebook",
                "brief me previous experience of mark zuckerberg from facebook.",
                "can you tell me achievements of mark zuckerberg from facebook",
                "provide me short biography of mark zuckerberg from facebook",
                "give me personal details of mark zuckerberg of facebook",
                "please give me educational info of mark zuckerberg from facebook",
                "i want to look at professional background of mark zuckerberg from facebook",
               "please provide me details of mark zuckerberg from facebook.",
                "want to know education details of mark zuckerberg from facebook",
                "give me details of previous experience of mark zuckerberg from facebook",
                "will you please give me info about mark zuckerberg of facebook",
                "i want to know details of mark zuckerberg from facebook.",
                "can you give me details about mark zuckerberg of facebook",
                "who is mark zuckerberg from oracle",
               "give me information of mark sunday of oracle",
                "tell me info of mark sunday from oracle",
               "show me detailed information of mark zuckerberg from oracle inc",
                "tell me about mark zuckerberg from oracle inc",
                "show me profile of mark sunday of oracle",

                

                "what are the inmarsat global spendings for year 2016",
                "show the tata aig results",
                "show me information for exl",
                "what are the inmarsat india strategies 2015",

                "show the exl light systems results",
                "Show me detailed information for Oracle systems",
                "show microsoft light systems analysis report",
                "show the exl light systems results",
                "Show me detailed information for Oracle",
                "Show me detailed analysis report for Oracle",
                "show microsoft analysis report",

                "Give me details of exl light systems",
                "Give me details of Mircosoft light systems",
                "Give me detailed information for Mircosoft light systems",
                "Give me details of exl light systems",
                "Give me details of Mircosoft",
                "Give me detailed information for Mircosoft",
                "give the microsoft analysis report for 2015",

                "Can you provide me information on Oracle systems",
                # "Can you show me information for Oracle systems",
                # "Can you show me information for Oracle",

                # "do you have information of genpact global",
                "what is their business strategy",
                "can you please tell me the total revenue of last year quarterly",

                "what are the strengths of postman",
                "details regarding flipkart",
                "details in regard with flipkart",
                "detailed financial analysis of flipkart",
                "details of flipkart",
                "prepare financial report for volkswagon",
                "annual report of capita",
                "how is the performance of exl india in 2017",
                "overview of tata motors",
                "how the strategy is decided in tata motors",
                "would you please show the exl light systems swot analysis",
                "what are the ict spendings of batata corporation",
                "show me details information on inmarsat",
                "how much was the revenue of fis global 2015",
                "how is state bank of india doing",
                "how is the performance of state bank of india",
                "how state bank of india is performing",
                "do you have information on strategies of genpact global",
                "carlsberg iot"
            ]
    
    # for query in queries[::-1]:
    # while True:
    #     query = raw_input("Query: ")
    #     print "==>", obj.getCompany(query, "ui")
    #     raw_input("--------")
        
    # print obj.getCompany(q, "ui")
    # print "\n query: >> ", query
    # while True:
        # query = raw_input("\n\nEnter Company-=-=-= ")
        # CompanyIdentifier().getCompany(query, "ui")
        # CompanyIdentifier().checkSparql(query)
        # raw_input("-=-=-=-=>>> press enter")