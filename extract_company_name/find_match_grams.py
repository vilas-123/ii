import json
from nltk.corpus import stopwords
from collections import Counter
import many_stop_words

class FindMatchGrams(object):
    def __init__(self):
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
    
    def getMatchedList(self, string, query_grams):
        gram_list = self.getGrams(string, 1, len(string.split()))
        try:
            # print gram_list, query_grams
            return list(set(gram_list) & set(query_grams))[0]
        except:
            return ""
        # for gram in gram_list:
        #     if gram in query_grams:
        #         value = gram
        #         break
    
    def matchedVal(self, abbreviation_dict, sentence):
         
        query_key_grams = self.getGrams(sentence, 1, len(max(abbreviation_dict.keys(), key=len).split()))
        rcvd_value = ""

        for abvr_k, abvr_v in abbreviation_dict.iteritems():
            rcvd_value = self.getMatchedList(abvr_k, query_key_grams)

            if not rcvd_value:
                query_value_grams = self.getGrams(sentence, 1, len(max(abbreviation_dict.values(), key=len).split()))
                rcvd_value = self.getMatchedList(abvr_v, query_value_grams)
                if rcvd_value: break
            else: break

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
    