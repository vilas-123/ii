import re
import os
import json
import gearman
import traceback
import many_stop_words
from nltk.corpus import stopwords
from nltk import ngrams
from helper.cleaner import Cleaner
from tatabot.extractor.focus_word import FocusWord
from tatabot.extractor.create_company_name_variations import CompanyVariationsGenerator

class ProductIdentifier():

    def __init__(self):
        self.focus_word_obj = FocusWord()
        self.cleaner_obj = Cleaner()
        self.manyStopWords = many_stop_words.get_stop_words()
        list(self.manyStopWords).extend(stopwords.words('english'))
        with open("./web/config.json","r") as config_file:
            self.config = json.load(config_file)
        with open("./common/worker_name.config","r") as config_file:
            self.worker_name_config = json.load(config_file)
        with open('./tatabot/extractor/blacklist.json', 'r') as f:
            self.blacklist = json.load(f)
        with open("tatabot/product_marketing/inputs/products_names.json", "r") as fr:
            self.products_names = json.load(fr)
        with open("./tatabot/product_marketing/inputs/existing references.json","r") as f:
            self.company_names = json.load(f)['Customer name']
        self.comp_var_list = self.getCompVarDict()
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])

    def getCompVarDict(self):
        var_list = []
        filepath = "./tatabot/product_marketing/inputs/product_comp_variations.json"
        if os.path.exists(filepath):
            var_list = json.load(open(filepath,"r"))
        else:
            for i, name in enumerate(self.company_names):
                name = name.strip().lower()
                comp_dict = dict(
                    key = name,
                    clean_name = self.cleaner_obj.synonymsMatch(name),
                    variations = CompanyVariationsGenerator().getVariations(name, self.blacklist))
                print comp_dict
                var_list.append(comp_dict)
            with open(filepath,"w") as f:
                json.dump(var_list,f,indent=4)
        return var_list

    def getProductComp(self, query):
        product_comp_name = ""
        try:
            company_names = []
            query = query.replace("@product","").strip()
            query = re.sub(r"\s+", " ", query)
            query = self.cleaner_obj.synonymsMatch(query)
            query_value_grams = self.getGrams(query, 1, len(query.split()))
            # print "query_value_grams", query_value_grams
            matched_comp = []
            for ngram in query_value_grams:
                matched_comp.extend(filter(lambda x:x["clean_name"] == ngram, self.comp_var_list))
                matched_comp.extend(filter(lambda x:ngram in x["variations"], self.comp_var_list))
            # print json.dumps(matched_comp,indent=4)
            company_names = list(set(filter(None,map(lambda x:x["key"], matched_comp))))
            if company_names: product_comp_name = company_names[0]
        except Exception as e:
            print "Error in getProductComp:\n", traceback.format_exc()
        return product_comp_name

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
        return list(sorted(list(set(filter_gram_list)), key=lambda x: len(x.split()), reverse=True))

    def getProductName(self,query):
        query = query.lower()
        q_grams = self.productQueryGrams(query)
        prods = []
        prod_name = ""
        ordered_keys = sorted(q_grams, key=lambda key: q_grams[key],reverse = True)
        for key in ordered_keys:
            for q_gram in q_grams[key]:
                prods = filter(lambda p : q_gram in [p] or q_gram in self.products_names[p],self.products_names.keys())
                if prods and not prod_name:
                    prod_name = prods[0]
                    break
        return prod_name

    def productQueryGrams(self,query):
        q_grams = {}
        words_num = len(query)
        g_limit = 4 if words_num > 4 else words_num
        q_grams = dict(map(lambda grams: (grams,map(lambda ngram : " ".join(ngram),ngrams(query.split(), grams))),range(1,g_limit,1)))
        return q_grams

if __name__ == '__main__':
    obj = ProductIdentifier()
    while True:
        print obj.getProductComp(raw_input("Q: "))
