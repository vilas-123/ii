from pymongo import MongoClient
from nltk import word_tokenize, pos_tag
import traceback
import json
import nltk
from nltk.corpus import stopwords
from collections import Counter
import many_stop_words
import time
import re

class ClassifierQueryPerson(object):

    def __init__(self):
        self.client = MongoClient()
        self.source_db = self.client["tata_company_data"]
        self.manyStopWords = many_stop_words.get_stop_words()
        list(self.manyStopWords).extend(stopwords.words('english'))
        self.company_dict = self.getCompanyData()

    def getCompanyData(self):
        company_data = {}
        with open("helper/tata_n_abbr_comp.json", "r") as data:
            company_data = json.load(data)
        return company_data

    def getPeopleData(self):
        result = {}
        collection_name = "tata_people_name_collection"
        try:
            source_collection = self.source_db[collection_name]
            records = source_collection.find()
            for record  in records:
                if record["people_name"] not in result:
                    name = str(record["people_name"]).lower()
                    result[name] = name
        except:
            print "\t\t Exception in getPeopleData: ", traceback.format_exc()
        # print "result", result
        return result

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

    def matchedVal(self, abbreviation_dict, sentence):
        rcvd_value = []
        return_val = []
        query_key_grams = sentence.lower().split()
        rcvd_value = list(set(query_key_grams) & set(abbreviation_dict.keys()))
        if not rcvd_value:
            query_value_grams = self.getGrams(sentence, 1, len(max(abbreviation_dict.values(), key=len).split()))
            rcvd_value = list(set(query_value_grams) & set(abbreviation_dict.values()))
        # if rcvd_value:
        #     rcvd_value = rcvd_value[0]
        query_key_grams = self.getGrams(sentence, 1, len(max(abbreviation_dict.keys(), key=len).split()))
        for value in rcvd_value:
            if value in abbreviation_dict:
                return_val.append(abbreviation_dict[value])
        return return_val

    def run(self, query):
        name_found = []
        name_dict = self.getPeopleData()
        company_name = self.matchedVal(self.company_dict, query)
        # if company_name:
        #     query = re.sub(r"\b"+company_name+r"\b","",query)
        if name_dict:
            name_found = self.matchedVal(name_dict, query)
        if not name_found:
            name_found = self.nameMatchfromJson(query)
        # if isinstance(name_found, list):
        #     name_found = "".join(name_found)
        name_found , company_name = self.returnValidator(name_found,company_name,query)
        
        if not isinstance(name_found, list):
            name_found = [name_found]
        if not isinstance(company_name, list):
            company_name = [company_name]
        print "Company Name: ", company_name
        print "Person Name: ", name_found
        return name_found , company_name
    
    def returnValidator(self,name_list,company_name,query):
        temp_remove_list = []
        name_found = "".join(name_list)
        if name_found and company_name:
            if len(company_name) > 1:
                for val in company_name:
                    if val in name_found or (val not in name_found and self.nameValidator(query, val)):
                        temp_remove_list.append(val)
            else:
                if company_name[0] in name_found and query.split().count(company_name[0]) > 1:
                    pass
                elif company_name[0] in name_found and len(name_found.split()) == 1:
                    name_list = []
                    if self.nameValidator(query, company_name[0]):
                        company_name = []
                elif company_name[0] not in name_found and len(name_found.split()) == 1:
                    if self.nameValidator(query, company_name[0]):
                        company_name = []
                    if self.nameValidator(query, name_found):
                        name_list = []
                elif company_name[0] in name_found and query.split().count(company_name[0]) == 1:    
                    temp_remove_list.append(company_name[0])
        elif company_name:
            company_name = [val for val in company_name if not self.nameValidator(query, company_name[0])]
        elif name_found and self.nameValidator(query, name_found):
            name_list = []
        company_name = filter(lambda x: x not in temp_remove_list, company_name)
        if not company_name: company_name = []
        if not name_found: name_list = []
        # print "from returnValidator--------->>>>>>  name:", name_found, "company:  ",company_name, "name list", name_list
        return name_list, company_name 
    
    def nameValidator(self, query, to_check_name):
        return_flag = False
        tagged_list = pos_tag(word_tokenize(query))
        words = [each[0] for each in tagged_list]
        if to_check_name:
            check_name = to_check_name.strip().split()[0]
            if check_name in words and to_check_name.strip() in query and len(query.split())>1:
                i = words.index(check_name)
                if i != 0:
                    for val in tagged_list[i-1::-1]:
                        if val[1] in [ "NN", "NNS", "NNP", "JJ"]:
                            return_flag = True
                            break
                        else:
                            break
                # for val in tagged_list[i+1:]:
                #     if val[1] in [ "NN", "NNS", "NNP" , "JJ"]:
                #         right_temp_list.append(val[0])
                #     else:
                #         break
        return return_flag
    
    def nameMatchfromJson(self, query):
        set_of_names = set(json.load(open('helper/names_all.json','r'))['names'])
        return_value = ""
        tmpstr = ""
        query_tokens = nltk.word_tokenize(query)
        query_tokens_set = set(nltk.word_tokenize(query))
        names_found = filter(lambda x : x in query_tokens, set_of_names)
        if names_found:
            pos_tag_query = nltk.pos_tag(query.split())
            tmpstr = ""
            for each in pos_tag_query:
                if each[1].startswith("NN") or each[1].startswith("JJ"):
                    tmpstr += each[0] + " "
                elif tmpstr:
                    vz= filter(lambda x: x in tmpstr, names_found)
                    if vz:
                        return_value = tmpstr
                        tmpstr = ""
                        break
                    else:
                        tmpstr = ""
        else:
            return_value = ""
        if tmpstr:
            return_value = tmpstr
        return return_value


if __name__ == '__main__':
    obj = ClassifierQueryPerson()
    # print obj.nameMatchfromJson("who is mark sunday of oracle systems")
    print obj.run("tell me about mark zuckerberg of oracle")
    # obj.getCompanyData()
