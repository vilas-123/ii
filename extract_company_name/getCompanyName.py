import json
from collections import Counter
from nltk_fetch_name import Organisation
from company_regex import CompanyExtractor
import sys
from question_identifier import QuestionIdentifier

class CompanyName(object):
    def __init__(self):
        self.org_nltk_obj = Organisation()
        self.org_regex_obj = CompanyExtractor()
        self.org_spacy_obj = QuestionIdentifier()
    def getName(self, query):
        org = ""
        org_name = {}
        if query:
            res = self.org_nltk_obj.findOrg(query)
            if res:
                org_name["org_nlk"]  = res
                print "Org using NLTK", org_name["org_nlk"]
            res = self.org_regex_obj.run(query)
            if res:
                org_name["org_regex"]  = res
                print "Org using REGEX", res
            # res = self.org_spacy_obj.main(query)
            # if res and res["focus_word"]:
            #     org_name["org_spacy"]  = res["focus_word"][0]
            #     print "Org using SPACY", org_name["org_nlk"]
        if org_name:
            results = Counter(org_name)
            if results:
                key = max(results, key=results.get)
                if key:
                    org = org_name[key]
        print "ORG - ", org
        return org
    

if __name__ == '__main__':
    obj = CompanyName()
    print obj.getName(sys.argv[1])