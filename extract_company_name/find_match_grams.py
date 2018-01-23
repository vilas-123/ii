import json
from nltk.corpus import stopwords
from collections import Counter
from pymongo import MongoClient
import many_stop_words
import time
import itertools
import traceback

class FindMatchGrams(object):
    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        if self.config["mongo_security_flag"]:
            self.mongo_client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        else:
            self.mongo_client = MongoClient()
        # self.mongo_client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        self.company_search_collection = self.mongo_client["tata_company_data"]["tata_company_search"]
        self.manyStopWords = many_stop_words.get_stop_words()
        list(self.manyStopWords).extend(stopwords.words('english'))

    def find_ngrams(self, input_list, n):
       return zip(*[input_list[i:] for i in range(n)])

    def getGrams(self, query, min_g, max_g):
        query = str(query).lower()
        filter_gram_list = []
        for i in range(min_g, (max_g+ 1)):
            ngrams_list = self.find_ngrams(query.split(), i)
            for _tuple in ngrams_list:
                if _tuple[0] not in self.manyStopWords and _tuple[-1] not in self.manyStopWords:
                    filter_gram_list.append(" ".join(_tuple))

        return list(set(sorted(filter_gram_list, key=lambda x: len(x.split()), reverse=True)))

    # def getMatchedList(self, string, query_grams):
    #     # gram_list = self.getGrams(string, 1, len(string.split()))
    #     try:
    #         # print gram_list, query_grams
    #         return string
    #     # for gram in gram_list:
    #     #     if gram in query_grams:
    #     #         value = gram
    #     #         break

    def getCompanyList(self):
        company_list = []
        try:
            company_search_data = self.company_search_collection.find({})
            for each_comp in company_search_data:
                company_list.append(each_comp.get("company_name",""))
                company_names = [[i.get("company_name",""),i.get("stripped_name","")] for i in each_comp["company_data_list"]]
                company_names = list(set(itertools.chain.from_iterable(company_names)))
                company_list.extend(company_names)
            company_list = list(set(company_list))
            company_list = [name for name in company_list if name]
        except Exception, e:
            print "Error in getCompanyList:\n", traceback.format_exc()
        return company_list

    def matchedVal(self, abbreviation_dict, sentence):
        # # with open("extract_company_name/learning_company_name.json") as learned_file:
        # #     learned_dict = json.load(learned_file)
        # if sentence in learned_dict:
        #     return sentence
        # filtered_learned = filter(lambda x:x in sentence,learned_dict)
        # if filtered_learned:
        #     return filtered_learned[0]
        query_key_grams = sentence.lower().split()
        rcvd_value = list(set(query_key_grams) & set(abbreviation_dict.keys()))
        print rcvd_value
        if not rcvd_value:
            query_value_grams = self.getGrams(sentence, 1, len(max(abbreviation_dict.values(), key=len).split()))
            rcvd_value = list(set(query_value_grams) & set(abbreviation_dict.values()))
        if rcvd_value:
            rcvd_value = rcvd_value[0]
        else:
            rcvd_value = ""
        query_key_grams = self.getGrams(sentence, 1, len(max(abbreviation_dict.keys(), key=len).split()))
        if rcvd_value in abbreviation_dict:
            rcvd_value = abbreviation_dict[rcvd_value]

        if not rcvd_value:
            learned_dict = self.getCompanyList()

            if sentence in learned_dict:
                return sentence
            filtered_learned = filter(lambda x:x in sentence,learned_dict)
            if filtered_learned:
                return filtered_learned[0]
        return rcvd_value

if __name__ == '__main__':
    obj = FindMatchGrams()
    abbreviation_dict = {
                            "Luce" : "Lucentwe Technologiewerwer ",
                            "L&td" : "Lucent Technologies ",
                            "Level 3 Communications" : "Level 3 Communications"
                        }
    sentence = "i want to know about full form of l&t Larsen & Toubro Lucent Technologies"
    print obj.matchedVal(abbreviation_dict, sentence)
    # print obj.getGrams(sentence, 1, 4)
