import json
from collections import Counter
from extract_company_name.nltk_fetch_name import Organisation
from extract_company_name.company_regex import CompanyExtractor
import sys
from extract_company_name.question_identifier import QuestionIdentifier
from helper.cleaner import Cleaner
from extract_company_name.search_company_name import check_company_name
class CompanyName(object):
    def __init__(self):
        self.debug = 0
        self.org_nltk_obj = Organisation()
        self.org_regex_obj = CompanyExtractor()
        self.org_spacy_obj = QuestionIdentifier()
        self.cleaner_obj = Cleaner()

    def checkSparql(self,org):
        sparql_check = []
        for name in org.split():
            sparql_check.extend(check_company_name(name))
            if sparql_check:
                if self.debug: print sparql_check
                return True
        return False
    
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
        if org:
            org = self.cleaner_obj.synonymsMatch(org, True)
            isCompanyName = self.checkSparql(org)
            if self.debug: print "isCompanyName - ", isCompanyName
            if not isCompanyName:
                org = ""
        print "ORG - ", org
        return org
    

if __name__ == '__main__':
    obj = CompanyName()
    print obj.getName(sys.argv[1])