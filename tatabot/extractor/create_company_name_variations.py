import os
from pymongo import MongoClient
from sklearn.feature_extraction.text import CountVectorizer
import traceback
from nltk import word_tokenize
import re
import json
import codecs
import operator
# import enchant
from nltk.corpus import words
import time
import itertools
# from nltk import stem
from nltk.stem import WordNetLemmatizer
from pattern.en import singularize

class CompanyVariationsGenerator(object):

    def __init__(self):
        self.client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        self.source_db = self.client[str("tata_compname_resolution")]
        self.company_collection = self.source_db[str("tata_modified_companies_AND")]
        self.company_collection_with_new_vars = self.source_db[str("tata_modified_companies_with_new_vars")]
        self.count_threshold = 100
        self.starts_with_thershold = 0.20
        self.lower_gram_count = 1
        self.higher_gram_count = 1
        self.wn = WordNetLemmatizer()
        # self.lemmatized_english_corpus = enchant.Dict("en_US")
        # self.lemmatizer = WordNetLemmatizer()

        self.lemmatized_english_corpus = map(lambda x : self.lemmatization(x), words.words())

    def lemmatization(self, word):
        gramslist = word.lower().split()
        return " ".join([self.wn.lemmatize(g, "n").lower() for g in gramslist if len(g) > 2])


    def getNgramFreqCount(self, lemmatized_list_of_sentences = []):
        try:
            print "in getNgramFreqCount"
            ngram_freq_dict = {}
            stemmed_word_dict = {}

            print "-- 1 --"
            vect = CountVectorizer(ngram_range=(self.lower_gram_count, self.higher_gram_count))
            print "-- 2 --"
            x_train_counts = vect.fit_transform(lemmatized_list_of_sentences)
            print "-- 3 --"
            terms = vect.get_feature_names()
            print "-- 4 --"
            freqs = x_train_counts.sum(axis=0).A1
            print "-- 5 --"
            ngram_freq_dict = dict(zip(terms, freqs))

        except Exception as e:
            print "\n Error in getNgramFreqCount : ", traceback.format_exc(), e
        return ngram_freq_dict

    def cleaner(self, company_name):
        company_name = company_name.lower().strip()
        company_name = company_name.replace('&', ' & ')
        company_name = re.sub("\'s", " ", company_name)
        company_name = re.sub("[^A-Za-z0-9&\s\.]", " ", company_name)
        company_name = re.sub("\s+", " ", company_name)
        return company_name.lower().strip()

    def getBlackListNGrams(self, firstgram_freq_dict):
        try:
            print "getting data for preparing blacklist words\n"
            blacklist_keywords = json.load(open("tatabot/helper/blacklist_keywords.json",'r'))
            blacklist = list(itertools.chain.from_iterable(blacklist_keywords.values()))
            # blacklist = ["analysis","outcomes","insights", "news", "total","contact","details","tell","company","companies", "subsidiary", "subsidiaries","strategy", "research", "plan", "competition", "develop", "market", "distributor", "risk","branch", "total"]
            swot_keys =  json.load(open("tatabot/helper/swot_spell_keys.json",'r'))
            finance_keys = json.load(open("tatabot/helper/finance_spell_keys.json",'r'))
            ict_keys = json.load(open("tatabot/helper/ict_spell_keys.json",'r'))
            people_keys =  json.load(open("tatabot/helper/person_spell_keys.json", "r"))
            overview_keys = json.load(open("tatabot/helper/overview_spell_keys.json", "r"))
            recnt_dev_keys = json.load(open('tatabot/helper/recent_dev_spell_keys.json','r'))
            key_peopel_values = json.load(open('tatabot/helper/key_people_requirements.json','r')).get('key_people_queries',[])
            person_keys = json.load(open('tatabot/helper/syn2.json', 'r'))
            mannual_blacklist_vals = json.load(open('tatabot/helper/mannual_blacklist.json', 'r'))
            research_keys = json.load(open('tatabot/helper/research_spell_keys.json','r'))
            with open('geographic/countries.json') as f:
                countries_list = json.load(f)

            with codecs.open('geographic/country_city.json', "r",encoding='utf-8', errors='ignore') as f:
                cities = json.load(f)
            all_city_data = cities.keys()
            for city_list in cities.values():
                all_city_data.extend(city_list)
            # all_city_data = [i.lower().strip() for i in all_city_data]
            # all_city_data = list(set(all_city_data))
            city_unigrams = []
            city_unigram_mapping = {}
            for city in all_city_data:
                city = city.lower().strip()

                unigrams = city.split()
                unigrams = [self.lemmatization(i.strip()) for i in unigrams]
                city_unigram_mapping[city] = unigrams
                if unigrams:
                    city_unigrams.extend(unigrams)
            city_unigrams = list(set(city_unigrams))
            json.dump(city_unigram_mapping, open('city_unigram_mapping.json','w'), indent = 4)
            #------to remove cities named as - 'tata','reliance' ... etc-------
            print "removing bad city names"

            city_company_common_lmmetized_unigram = []
            # all_city_data = list(set(all_city_data) - set(firstgram_freq_dict.keys())) # wont work coz needs splitting
            for word in firstgram_freq_dict.iterkeys():
                if word in city_unigrams:
                    city_company_common_lmmetized_unigram.append(word)
                    city_unigrams.remove(word)


            json.dump(city_company_common_lmmetized_unigram, open('city_company_common_lmmetized_unigram.json','w'), indent = 4)
            #------------------------------------------------------------------
            with open('geographic/Continent.json') as f:
                continents = json.load(f)


            total_keys = swot_keys.keys() + finance_keys.keys() + ict_keys.keys() + people_keys.keys() + overview_keys.keys() + recnt_dev_keys.keys() + person_keys.keys()
            total_values = []
            total_values.extend(swot_keys.values())
            total_values.extend(finance_keys.values())
            total_values.extend(ict_keys.values())
            total_values.extend(people_keys.values())
            total_values.extend(overview_keys.values())
            total_values.extend(recnt_dev_keys.values())
            total_values.extend(research_keys.values())
            total_values.append(key_peopel_values)
            total_values.append(countries_list)
            total_values.append(city_unigrams)
            total_values.append(mannual_blacklist_vals)
            total_values.append(continents.keys())
            new_values = []
            print "looping in getBlackListNGrams"
            for elem in total_values:
                new_values.extend(elem)
            # frequent_words = self.getFrequentWords()
            frequent_words = []
            blacklist.extend(total_keys + new_values + frequent_words)
        except Exception as e:
            print "\n Error in extendBlackList : ", traceback.format_exc(), e
        return blacklist

    # def getNgramFreqCount(self, list_of_sentences):
    #     try:
    #         lemmatized_list_of_sentences = []
    #         ngram_freq_dict = {}
    #
    #         for sentence in list_of_sentences:
    #             sentence = " ".join(map(lambda x : self.lemmatizer.lemmatize(x), word_tokenize(sentence)))
    #             lemmatized_list_of_sentences.append(sentence)
    #
    #         for company_name in lemmatized_list_of_sentences:
    #             company_name = self.cleaner(company_name.lower())
    #             for company_word in company_words:
    #                 company_word = company_word.lower()
    #                 if company_word not in ngram_freq_dict:
    #                     ngram_freq_dict[company_word] = 0
    #                 ngram_freq_dict[company_word] += 1
    #     except Exception as e:
    #         print "\n Error in getNgramFreqCount : ", traceback.format_exc(), e
    #     return ngram_freq_dict

    def modifyCompanyNameList(self):
        try:
            print "\n modifying the company name list "
            modified_company_name_list = []
            first_name_list = []
            counter = 0
            for index, doc in enumerate(self.company_collection.find()):

                if "company_name" in doc and doc["company_name"]:
                    company_name_word_list = []
                    company_name_word_list = word_tokenize(self.cleaner(doc["company_name"].lower()))

                    if company_name_word_list and len(company_name_word_list) <= 2:
                        fcompany_name = " ".join(company_name_word_list[0]).lower().strip()
                        if fcompany_name:
                            lemmatized_fcompany_name = " ".join(map(lambda x : self.lemmatization(x), word_tokenize(fcompany_name)))
                            first_name_list.append(lemmatized_fcompany_name)

                    if len(company_name_word_list) == 2:
                        company_name = " ".join(company_name_word_list[-1:])
                        if company_name:
                            lemmatized_company_name = " ".join(map(lambda x : self.lemmatization(x), word_tokenize(company_name)))
                            modified_company_name_list.append(lemmatized_company_name)

                    elif len(company_name_word_list) > 2:
                        count = int((len(company_name_word_list)/2) + 1)

                        fcompany_name = " ".join(company_name_word_list[:-count]).lower().strip()
                        if fcompany_name:
                            lemmatized_fcompany_name = " ".join(map(lambda x : self.lemmatization(x), word_tokenize(fcompany_name)))
                            first_name_list.append(lemmatized_fcompany_name)

                        company_name = " ".join(company_name_word_list[-count:])
                        if company_name:
                            lemmatized_company_name = " ".join(map(lambda x : self.lemmatization(x), word_tokenize(company_name)))
                            modified_company_name_list.append(lemmatized_company_name)
                            # break
                            # if index == 50:
                            #     break
                counter += 1
                if counter%100000 == 0:
                    print "company_count : ", counter
        except Exception as e:
            print "\n Error in modifyCompanyName : ", traceback.format_exc(), e
        return modified_company_name_list, first_name_list

    def getVariations(self,company_name, blacklist):
        variations = []
        company_name = self.cleaner(company_name.lower())
        company_word_list = word_tokenize(company_name)
        blacklisted_found_flag = False
        if company_word_list:
            for index, word in enumerate(company_word_list):
                if self.lemmatization(word) in blacklist:
                    blacklisted_found_flag = True
                    variation = " ".join(company_word_list[:index])
                    variation = variation.strip()
                    if variation:
                        variations.append(variation)
                    break

            if (not blacklisted_found_flag) and (not variations):
                variations.append(company_name.strip())
            #---- to handle single letters ----
            single_letter_flag = False
            if variations:
                if all(map(lambda x:len(x)==1, variations[0].split())) and len(variations[0].split()) == 1:
                    single_letter_flag = True
            if variations and len(variations[0]) == 1 or single_letter_flag:
                new_var = []
                for w in company_word_list:
                    new_var.append(w)
                    if len(w) >1:
                        break
                variations = [" ".join(new_var)]
            if variations and variations[0].split()[-1] in ["&","and"]:
                and_index = company_word_list.index(variations[0].split()[-1])
                variations = [" ".join(company_word_list[:and_index+2])]

            if variations and "&" in variations[0]:
                without_space_var = ""
                if len(variations[0].split()) == 3 and variations[0].split().index("&") == 1 and all(map(lambda x: len(x)<=2, variations[0].split(" & "))):
                    without_space_var = "&".join(variations[0].split(" & "))
                and_var = re.sub(r'\s+',' ',re.sub(r'&',' and ',variations[0]))
                variations.append(and_var)
                if without_space_var: variations.append(without_space_var)
        return variations

    def generateCompanyVariations(self, blacklist):
        try:
            print "\n generating Company Variations "
            modified_company_db = []
            counter = 0
            # test_list = [
            #     {"company_name" : "tamata mobile makedonija ad (t mobile macedonia)"},
            #     {"company_name" : "a and s environment technology private limited"},
            #     {"company_name" : "t mobile polska"},
            #     {"company_name" : "t mobile (uk) limited (fka one2one)"},
            #     {"company_name" : "r.u.granites private limited"}
            #
            # ]
            for index, doc in enumerate(self.company_collection.find()):
            # for index, doc in enumerate(test_list):
                # if "_id" in doc:
                #     del doc["_id"]
                doc["variations"] = []
                all_comp_names = []
                all_comp_names.append(doc["company_name"])
                all_comp_names.extend(doc.get("other_names",[]))
                all_comp_names = filter(None, all_comp_names)

                company_variations = []
                for company_name in all_comp_names:
                    company_variations.extend(self.getVariations(company_name, blacklist))

                doc["variations"] = filter(None,list(set(company_variations)))
                doc["variations"].sort(key=len)
                # if index == 50:
                #     break
                # print "*"*30
                # print json.dumps(doc,indent=4)
                # print "*"*30
                # raw_input("---")

                ### update db ###
                try:
                    self.company_collection.update({"_id":doc["_id"]},doc)
                    # self.company_collection_with_new_vars.insert(doc)
                except Exception as e:
                    if "duplicate key error" not in str(e):
                        print "Error: ", traceback.format_exc(), e
                ### update db ends ###

                # modified_company_db.append(doc)
                counter += 1
                if counter%1000 == 0:
                    print "company_count : ", counter
        except Exception as e:
            print "\n Error in generateCompanyVariations : ", traceback.format_exc(), e
        return modified_company_db

    def generateBlacklist(self, ngram_freq_dict, firstgram_freq_dict):
        try:
            print "in generate blacklist ... \n"

            blacklist = []
            for gram, count in ngram_freq_dict.iteritems():
                if (((len(gram) > 4 and gram in self.lemmatized_english_corpus) or len(gram) <= 4) and count >= self.count_threshold) and float(firstgram_freq_dict.get(gram, 0))/(float(count) + float(firstgram_freq_dict.get(gram, 0))) < self.starts_with_thershold:
                    blacklist.append(self.lemmatization(gram))


            blacklist.extend(self.black_list_unigrams)
            blacklist = [i for i in blacklist if i] # to remove blank entry


            with open("blacklist.json", "w") as wj:
                json.dump(blacklist, wj, indent = 4)
                # elif count >= self.count_threshold and gram in self.lemmatized_english_corpus:
                    # blacklist.append(gram)
        except Exception as e:
            print "\n Error in generateBlacklist : ", traceback.format_exc(), e
        return blacklist

    def writeJson(self, filename, di):
        try:
            with open(filename, "w") as wj:
                json.dump(di, wj, indent = 4)
        except Exception as e:
            print "\n Error in writeJson : ", traceback.format_exc(), e


    def main(self):
        try:
            start_time = time.time()
            # modified_company_db = {}
            # ngram_freq_dict = {}
            # company_name_list = []
            # modified_company_name_list = []
            # blacklist = []
            # a = time.time()
            # modified_company_name_list, first_name_list = self.modifyCompanyNameList()
            # print "time taken : ",time.time() - a
            # print "finding all frequency"
            # a = time.time()
            # ngram_freq_dict = self.getNgramFreqCount(modified_company_name_list)
            # self.writeJson("ngram_freq_dict.json", ngram_freq_dict)
            #
            # print "time taken : ",time.time() - a
            # print "finding first word frequency"
            # a = time.time()
            # firstgram_freq_dict = self.getNgramFreqCount(first_name_list)
            # self.writeJson("firstgram_freq_dict.json", firstgram_freq_dict)
            #
            # print "time taken : ",time.time() - a

            # firstgram_freq_dict = json.load(open("firstgram_freq_dict.json"))
            # self.black_list_ngrams = self.getBlackListNGrams(firstgram_freq_dict)
            # self.black_list_unigrams = list(set([ self.lemmatization(word) for ngram in self.black_list_ngrams for word in ngram.split()]))
            # a = time.time()
            # print "sorting top 500 ngrams ..."
            # sorted_x = sorted(ngram_freq_dict.items(), key=operator.itemgetter(1), reverse = True)
            # self.writeJson("top_500.json", sorted_x[:500])
            # print "time taken : ",time.time() - a
            # a = time.time()
            #
            # blacklist = self.generateBlacklist(ngram_freq_dict, firstgram_freq_dict)
            # print "time taken : ",time.time() - a
            #------temporary------
            # ngram_freq_dict = json.load(open("ngram_freq_dict.json"))
            # firstgram_freq_dict = json.load(open("firstgram_freq_dict.json"))
            with open('blacklist.json', 'r') as f:
                blacklist = json.load(f)
            #---------------------
            a = time.time()
            modified_company_db = self.generateCompanyVariations(blacklist)
            print "time taken : ",time.time() - a
            a = time.time()
            print "writing variations to file ..."
            # self.writeJson("modified_company_db.json", modified_company_db)
            print "time taken : ",time.time() - a
            # modified_company_collection = self.source_db[str("company_resolution")]
            # modified_company_collection.insert_many(modified_company_db)
            print("--- %s execution time ---" % (time.time() - start_time))
        except Exception as e:
            print "\n error in main : ", traceback.format_exc()

if __name__ == "__main__":
    obj = CompanyVariationsGenerator()
    obj.main()
