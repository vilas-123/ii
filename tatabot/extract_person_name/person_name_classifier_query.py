from pymongo import MongoClient
from nltk import word_tokenize, pos_tag
import traceback
import json
import nltk
from nltk.corpus import stopwords
from collections import Counter
from tatabot.extract_person_name.get_person import PersonFinder
# from tatabot.extractor.company_identifier import CompanyIdentifier
import many_stop_words
import time
import re

class ClassifierQueryPerson(object):

    def __init__(self, comp_identifier_obj):
    	with open("./web/config.json") as filename:
            self.config = json.load(filename)
        if self.config["mongo_security_flag"]:
            self.client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        else:
            self.client = MongoClient()
        # self.client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        self.source_db = self.client["tata_company_data"]
        self.manyStopWords = many_stop_words.get_stop_words()
        list(self.manyStopWords).extend(stopwords.words('english'))
        self.company_dict = self.getCompanyData()
        self.get_person_obj = PersonFinder(comp_identifier_obj)
        self.comp_identifier = comp_identifier_obj
        with open("tatabot/extractor/blacklist.json", "r") as fr:
            self.blacklist = json.load(fr)
        self.blacklist.extend(["international","national"])

    def getCompanyData(self):
        company_data = {}
        with open("tatabot/helper/tata_n_abbr_comp.json", "r") as data:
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
        try:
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
        except Exception as e:
            print "Error in matchedVal:\n", traceback.format_exc()
        return return_val

    def run(self, query, redis_data):
        person_name = []
        name_dict = self.getPeopleData()
        person_from_ppl_db = self.get_person_obj.getPersonName(query, redis_data)
        if person_from_ppl_db.strip():
            person_name.append(person_from_ppl_db)
        if not person_name and name_dict:
            person_name = self.matchedVal(name_dict, query)
        if not person_name:
            person_name = self.nameMatchfromJson(query, redis_data.get("current_comp_found",[]))
        if person_name and set(person_name).intersection(self.comp_identifier.getCompanyListMongo()):
            person_name = []
        return person_name

    def nameMatchfromJson(self, query, company_name):
        set_of_names = set(json.load(open('tatabot/helper/names_all.json','r'))['names'])
        return_value = []
        try:
            tmpstr = ""
            to_check_comp = ""
            remove_person_flag = False
            pos_tag_query = self.getSpacyTags(query)
            # query_tokens = [tok for tok in nltk.word_tokenize(query.lower()) if tok not in self.manyStopWords]
            query_tokens = [tok[0].lower() for tok in pos_tag_query if tok[0].lower() not in self.manyStopWords and tok[1].startswith("NN")]
            names_found = filter(lambda x: x in query_tokens, set_of_names)
            if names_found:
                # pos_tag_query = nltk.pos_tag(query.split())
                tmpstr = ""
                for each in pos_tag_query:
                    if each[1].startswith("NN") or each[1].startswith("JJ"):
                        if each[0].strip().lower() in self.blacklist:
                            to_check_comp += each[0] + " "
                            remove_person_flag = True
                            break
                        else:
                            tmpstr += each[0] + " "
                            to_check_comp += each[0] + " "
                    elif tmpstr:
                        vz = filter(lambda x: x in tmpstr, names_found)
                        if vz:
                            return_value.append(tmpstr.strip().lower())
                            tmpstr = ""
                            break
                        else:
                            tmpstr = ""
            if tmpstr:
                return_value.append(tmpstr.strip().lower())

            if (remove_person_flag and any(map(lambda x: bool(re.search(r'\b'+ to_check_comp.lower().strip() +r'\b', x.lower().strip())), company_name))) or set(return_value).intersection(company_name):
                return_value = []

        except Exception as e:
            print "Error in nameMatchfromJson:\n", traceback.format_exc()
        return return_value

    def getSpacyTags(self, query):
        spacy_tags = []
        try:
            table_data = [["text", "dep_", "head", "tag_", "pos_"]]
            spacy_job = self.comp_identifier.gm_client.submit_job(str(self.comp_identifier.worker_name_config["spacy_worker"]), json.dumps({"query": unicode(query), "table_headings": table_data}))
            spacy_output = json.loads(spacy_job.result)
            spacy_table = spacy_output["output"]
            spacy_tags = [(i[0],i[3]) for i in spacy_table[1:]]
        except Exception as e:
            print "\n Error in getSpacyTable : ", traceback.format_exc(), e
        return spacy_tags

if __name__ == '__main__':
    from tatabot.extractor.company_identifier import CompanyIdentifier
    obj = ClassifierQueryPerson(CompanyIdentifier())
    # print obj.nameMatchfromJson("who is mark sunday of oracle systems")
    # while True:
    #     print obj.run(raw_input("Q: "),{})
    # obj.getCompanyData()
