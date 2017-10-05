import re,json
import time
import requests
import pymongo
import snowballstemmer
from nltk.corpus import stopwords
from nltk.stem.porter import PorterStemmer


class DBQuery(object):
    def __init__(self, ):
        self.debug = 1
        self.stop_words = stopwords.words('english')
        digits = range(0,10)
        digits = [str(i) for i in digits]
        self.stop_words.extend(digits)
        self.stemmer = PorterStemmer()
        self.snow_stemmer = snowballstemmer.stemmer('english')
        self.mongo_client = pymongo.MongoClient()
        self.mongo_db = self.mongo_client["tata_company_data"]
        self.collection = "sharepoint_feedback"
        self.max_ngram = 3
        self.base_score = 10
        self.threshold = -10

    def findNgrams(self, string, n):
       input_list = string.split()
       ngram_list = zip(*[input_list[i:] for i in range(n)])
       ngram_list = [' '.join(n) for n in ngram_list]
       return ngram_list

    def cleanGrams(self, string):
        flag = True
        str_list = string.split()
        if str_list[0] in self.stop_words or str_list[-1] in self.stop_words or string in self.stop_words:
            flag = False
        return flag

    def cleanText(self, string):
        # print "before : ",string
        string = re.sub(r'&', ' and ', string)
        string = re.sub(r'[^\w]', ' ', string)
        string = re.sub(r'\s+', ' ', string)
        string = string.split()
        string = self.keyword_obj.getSingular(string)
        string = " ".join(string)
        # print "after : ",string
        return string
    
    def generateScore(self,query_token,each_result):
        mongo_response = {}
        match_count = 0
        token_scores = 0
        calculated_score = 0
        try:
            if each_result : mongo_response = self.mongo_db[self.collection].find_one({"link":each_result[3]})
        except Exception:
            print "EXCEPTION IN GENERATE SCORE"
        if mongo_response and "1_gram" in mongo_response:
            for each in query_token:
                if each in mongo_response["1_gram"]:
                    match_count += 1
                    token_scores += mongo_response["1_gram"][each]
            else: calculated_score = token_scores/match_count
        print calculated_score," :::----SCORE FOR----:: ",each_result[3]
        return calculated_score
    

    def getNgrams(self, data):
        for item in data:
            curr_dict = {}
            curr_dict["_id"] = item["pptx"]
            curr_dict["link"] = item["link"]
            if "tokenz" in item:
                print "------YES--------",item["pptx"]
                all_tokenz = item["tokenz"]
                # answer = self.cleanText(answer)
                # for n in range(1, self.max_ngram+1):
                #     gram_val = str(n)+"_gram"
                #     # print gram_val
                #     curr_grams = []
                #     curr_dict[gram_val] = {}
                #     ngram_result = self.findNgrams(answer, n)
                #     curr_grams.extend(ngram_result)
                #     curr_grams = [gram for gram in curr_grams if self.cleanGrams(gram)]

                gram_val = "1_gram"
                curr_dict[gram_val] = {}
                for gram in all_tokenz:
                    # print self.snow_stemmer.stemWords(gram.split())
                    # raw_input("-------")
                    # gram = " ".join(self.snow_stemmer.stemWords(gram.split()))
                    curr_dict[gram_val][gram] = self.base_score
                # print json.dumps(curr_dict,indent =4)
                self.insert(curr_dict)
            else:
                print "------NO---------",item["pptx"]
    # def getNgramsOnFeedback(self, data):
    #     curr_dict = {}
    #     curr_dict["_id"] = item["id"]
    #     # answer = self.cleanText(answer)
    #     # for n in range(1, self.max_ngram+1):
    #     #     gram_val = str(n)+"_gram"
    #     #     # print gram_val
    #     #     curr_grams = []
    #     #     curr_dict[gram_val] = {}
    #     #     ngram_result = self.findNgrams(answer, n)
    #     #     curr_grams.extend(ngram_result)
    #     #     curr_grams = [gram for gram in curr_grams if self.cleanGrams(gram)]
    # 
    #     gram_val = "1_gram"
    #     curr_dict[gram_val] = {}
    #     for gram in all_tokenz:
    #         # print self.snow_stemmer.stemWords(gram.split())
    #         # raw_input("-------")
    #         # gram = " ".join(self.snow_stemmer.stemWords(gram.split()))
    #         curr_dict[gram_val][gram] = self.base_score
    #     # print json.dumps(curr_dict,indent =4)
    #     self.insert(curr_dict)
     
            
            
    def insert(self, data):
        try:
            self.mongo_db[self.collection].insert(data)
        except Exception as e:
            print e

    def update(self, cur_id, ngram_len, ngram, count):
        self.mongo_db[self.collection].update({"_id" : cur_id}, {'$set':{ngram_len+ '.' + ngram : count}})

    def fetchMongoData(self, curr_id):
        # print "id to be searched : ",curr_id
        cursor = self.mongo_db[self.collection].find({"_id" : curr_id})
        for result in cursor:
            return result

    def deleteData(self, list_of_ids):
        for curr_id in list_of_ids:
            self.mongo_db[self.collection].delete_one({"_id" : curr_id})

    def dropCollection(self):
        self.mongo_db[self.collection].drop()

    def run(self):
        self.dropCollection()
        data = self.fetchDataJson()
        self.getNgrams(data)

    def fetchDataJson(self):
        companies_list = json.load(open("companies_list.json"))
        return companies_list

if __name__ == '__main__':
    obj = DBQuery()
    obj.run()
