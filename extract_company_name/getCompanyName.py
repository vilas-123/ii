import json
from collections import Counter
from nltk_fetch_name import Organisation
from company_regex import CompanyExtractor
import sys
class CompanyName(object):
    def __init__(self):
        self.org_nltk_obj = Organisation()
        self.org_regex_obj = CompanyExtractor()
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
                print "Org using REGEX", org_name["org_nlk"]
            # res = self.org_spacy_obj.findOrg(query)
            # if res:
            #     org_name["org_spacy"]  = res
            #     print "Org using SPACY", org_name["org_nlk"]
        if org_name:
            results = Counter(org_name)
            if results:
                key = max(results, key=results.get)
                if key:
                    org = org_name[key]
        return org
    

if __name__ == '__main__':
    obj = CompanyName()
    print obj.getName(sys.argv[1])