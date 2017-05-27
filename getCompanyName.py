import json
from collections import Counter
from extract_company_name.nltk_fetch_name import Organisation
from extract_company_name.company_regex import CompanyExtractor
import sys
from extract_company_name.question_identifier import QuestionIdentifier
from helper.cleaner import Cleaner
from extract_company_name.search_company_name import check_company_name
from extract_company_name.find_match_grams import FindMatchGrams
from common.mongo_get_store import MongoGetStore

class CompanyName(object):
    def __init__(self, path=""):
        path = path.replace("getCompanyName.py","")
        self.debug = 0
        self.org_nltk_obj = Organisation()
        self.org_regex_obj = CompanyExtractor()
        self.org_spacy_obj = QuestionIdentifier()
        self.obj_abbr = FindMatchGrams()
        self.cleaner_obj = Cleaner()
        self.abbreviation_dict= {}
        with open(path + "web/config.json") as filename:
            self.config = json.load(filename)
        self.mongo_obj = MongoGetStore(path)
        with open(path+"extract_company_name/tata_n_abbr_comp.json") as abbr_file:
            self.abbreviation_dict = json.load(abbr_file)

    def checkSparql(self,org, search_type = "Company"):
        sparql_check = []
        for name in org.split():
            sparql_check.extend(check_company_name(name,search_type = search_type))
            if sparql_check:
                if self.debug: print sparql_check
                return True
        return False
    
    def getName(self, query, search_type = "Company"):
        org = ""
        org_name = {}
        org_name_count = {}
        if query:
            if search_type == "Company":org = self.obj_abbr.matchedVal(self.abbreviation_dict, query)
            elif search_type == "Person" :
                people_abbreviation_dict = self.mongo_obj.getPeopleData({ "collection_name" : self.config["people_collection"]})
                org = self.obj_abbr.matchedVal(people_abbreviation_dict, query)
            if not org:
                res = self.org_nltk_obj.findOrg(query)
                if res:
                    org_name["org_nlk"]  = res
                    if res not in org_name_count:
                        org_name_count[res] = 1
                    else:
                        org_name_count[res] += 1
                    print "Org using NLTK", org_name["org_nlk"]
                res = self.org_regex_obj.run(query)
                if res:
                    org_name["org_regex"]  = res
                    if res not in org_name_count:
                        org_name_count[res] = 1
                    else:
                        org_name_count[res] += 1
                    print "Org using REGEX", res
                res = self.org_spacy_obj.main(query)
                if res and res["focus_word"]:
                    org_name["org_spacy"]  = res["focus_word"][0]
                    if res["focus_word"][0] not in org_name_count:
                        org_name_count[res["focus_word"][0]] = 1
                    else:
                        org_name_count[res["focus_word"][0]] += 1
                    print "Org using SPACY", org_name["org_spacy"]
                if org_name:
                    results = Counter(org_name_count)
                    if results:
                        print dict(results)
                        org = max(results, key=results.get)
                        print org
                        if "org_spacy" in org_name and org_name_count[org_name["org_spacy"]] == org_name_count[org]:
                            org = org_name["org_spacy"]
                print "before sparql - ", org
                if org:
                    org = self.cleaner_obj.synonymsMatch(org, True)
                    isCompanyName = self.checkSparql(org, search_type)
                    if self.debug: print "isCompanyName - ", isCompanyName
                    if not isCompanyName:
                        org = ""
        print "ORG - ", org
        return org
    

if __name__ == '__main__':
    obj = CompanyName()
    print obj.getName(sys.argv[1], "Person")