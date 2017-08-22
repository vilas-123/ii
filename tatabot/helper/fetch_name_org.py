from pattern.en import singularize
from nltk.stem import PorterStemmer
from nltk import word_tokenize, pos_tag, ne_chunk
from helper.pai_api import extractPersonOrgFromPAI
from helper.person_name_classifier_query import ClassifierQueryPerson
from extract_company_name.company_org_regex import CompanyExtractor
import sys
# import spacy
import json
# sentence = "Exl Pvt Ltd this Year Analysis"
class Organisation(object):
    def __init__(self):
        self.stm = PorterStemmer()
        self.debug = 1
        self.person_class_obj = ClassifierQueryPerson()
        self.prsn_org_regex_obj = CompanyExtractor()
        with open("extract_company_name/blacklist_file.json") as blacklistedfile:
            self.black_list = json.load(blacklistedfile)
        with open("helper/companies_dict.json") as check_company_file:
            self.check_company_dict = json.load(check_company_file)
        with open("helper/companylist.json") as check_company_file2:
            self.check_company_uk = json.load(check_company_file2)


    def personalArtificialIntelligenceAPI(self, chunks):
        chunk_list = []
        for chunk in chunks:
            if chunk[1] not in ["NNP", "NNS", "JJ"]:
                chunk_list.append(chunk[0])
            else:
                chunk_list.append(chunk[0].title())

        person_name_pai, org_name_pai = extractPersonOrgFromPAI(" ".join(chunk_list))
        # person_name_pai, org_name_pai = [] ,[]
        print "person_name_list: ", person_name_pai
        print "org_name_pai: ", org_name_pai
        main_classifier_list = ["recent developments","client relations","geographic presence","key people","swot","overview",
                                "recent development", "recent news","news","client relationship","client relationships"]
        if org_name_pai and org_name_pai[0].lower() in main_classifier_list:
            org_name_pai = []
        return person_name_pai, org_name_pai

    def dataMerger(self, person_list1, person_list2, org_list1, org_list2):

        final_person = []
        final_org = []
        if person_list1 and person_list2:
            for person1 in person_list1:
                final_person.extend([max([person1, person2], key =len) for person2 in person_list2 if (person1.lower() in person2.lower() or person2.lower() in person1.lower()) ])
        else:
            prsn_out = max(person_list1, person_list2)
            if any(prsn_out): final_person.extend(prsn_out)


        if org_list1 and org_list2:
            for org1 in org_list1:
                final_org.extend([max([org1, org2], key =len) for org2 in org_list2 if org1.lower() in org2.lower() or org2.lower() in org1.lower() ])
        else:
            org_out = max(org_list1, org_list2)
            if any(org_out): final_org.extend(org_out)


        return final_person, final_org

    def extractOrgPrsnRegex(self, query):
        dict_obj = {'person': 'mark zuckerberg', 'company': 'facebook'}
        dict_obj = self.prsn_org_regex_obj.run(query)
        person_name = [dict_obj.get("person", "")]
        org_name = [dict_obj.get("company", "")]


        return person_name, org_name


    def findOrgPrsn(self, query):
        print "\n\n","*-"*20, "\n", query, "\n", "*-"*20
        # name_found , company_name = self.person_class_obj.run(query)
        intermediate_person, intermediate_org = self.person_class_obj.run(query)
        # print "name_found xl: ", intermediate_person
        # print "company_name  xl: ", intermediate_org
        # print "__"*30

        # person_name_regex, org_name_regex = self.extractOrgPrsnRegex(query)
        # print "person_name_regex: ", person_name_regex
        # print "org_name_regex : ", org_name_regex
        # print "__"*30
        # raw_input('====')
        # 
        # intermediate_person, intermediate_org = self.dataMerger([str(name_found)], person_name_regex, [str(company_name)], org_name_regex)
        # print "__"*30
        # print "\t\tintermediate_person", intermediate_person
        # print "\t\tintermediate_org", intermediate_org
        # print "__"*30

        tmp_sent= []
        exclude_nouns = [self.stm.stem(singularize(i)) for i in [ "reports", "analysis", "financial","information", "results", "strategy", "year", "data", "analytic", "analyse", "details", "ict", "spendings", "merger","acquisition", "expenditure", "expense", "budget", "income", "revenue", "profit", "swot", "strength", "weakness", "opportunity", "threat", "risk", "overview", "headquarter"]]
        for i in pos_tag(word_tokenize(query)):

            if self.stm.stem(singularize(i[0])) not in exclude_nouns:
                tmp_sent.append(i[0])

        chunk_pos_tagged = pos_tag(word_tokenize(" ".join(tmp_sent)))
        # print "chunk_pos_tagged",chunk_pos_tagged
        person_name_pai, org_name_pai = self.personalArtificialIntelligenceAPI(chunk_pos_tagged)
        print "from personal_AI_API --------->>>>>> ",person_name_pai, org_name_pai
        final_person, final_org = self.dataMerger(intermediate_person, person_name_pai, intermediate_org, org_name_pai)
        print "__"*30
        print "\t\tfinal_person", final_person
        print "\t\tfinal_org", final_org
        print "__"*30
        # final_person, final_org = intermediate_person, intermediate_org
        new_org = final_org[:]
        for each in new_org:
            if each in self.black_list:
                try:
                    final_org.remove(each)
                except ValueError:
                    continue
        if not final_org:
            final_org.extend(self.inSpecialCaseCompany(query))
        if not isinstance(final_person, list):
            final_person = [str(final_person).strip()]
        # print "final_person, final_org-------------->", final_person, final_org
        return final_person, final_org

    def inSpecialCaseCompany(self, query):
        print "inSpecialCase",
        company_list = filter(lambda x:x.lower() in query.lower(), self.check_company_uk)
        if not company_list:
            alpha_list = map(lambda x:x[0],query.split())
            print alpha_list
            if alpha_list :
                alpha_list = filter(lambda x:x in self.check_company_dict, alpha_list)
                print alpha_list
            if alpha_list :
                company_list = sum(map(lambda x:self.check_company_dict[x], alpha_list), [])
                print company_list
                company_list = filter(lambda x:x.lower() in query.lower(), company_list)
                print company_list
        print company_list
        print "leaving inSpecialCase"
        return company_list

if __name__ == '__main__':
    obj = Organisation()
    sentences = [
                    "want to know education details of mark zuckerberg from facebook",
                    "give me details of previous experience of mark zuckerberg from facebook",
                    "will you please give me info about mark zuckerberg of facebook",
                    "i want to know details of mark zuckerberg from facebook.",
                    "can you give me details about mark zuckerberg of facebook",
                    "who is mark zuckerberg from oracle",
                    "give me information of mark sunday of oracle",
                    "tell me info of mark sunday from oracle",
                    "show me detailed information of mark zuckerberg from oracle inc",
                    "tell me about mark zuckerberg from oracle inc",
                    "show me profile of mark sunday of oracle",
                    "what do you know about tata aig plans in 2017",
                    "i want to know about tata exlsi",
                    "Give me info about Sheryl Sandberg and Mark Zuckerberg of facebook?",
                    "give me description of microsoft corporation",
                    "what are the inmarsat india strategies this year",
                    "analysis report of inmarsat india",
                    "show the exl light systems results",
                    "Give me details of exl light systems",
                    "analysis of tata chemicals",
                    "Give me details of Mircosoft light systems",
                    "Give me detailed information for Mircosoft light systems",
                    "Show me detailed information for Oracle systems",
                    "Can you show me information for Oracle systems",
                    "show microsoft private ltd analysis report",
                    "Give me details of exl light systems",
                    "show the exl light systems results",
                    "Give me details of Mircosoft",
                    "Give me detailed information for Mircosoft",
                    "Show me detailed information for Oracle",
                    "Can you show me information for Oracle",
                    "show microsoft analysis report",
                    "microsoft analysis report",
                    "give the microsoft analysis report for this year",
                    "i want to see results for microsoft",
                    "results for microsoft",
                    "swot analysis for micosoft",
                    "swot analysis of microsoft",
                    "do you have information of genpact global",
                    "do you have information on strategies of genpact global"]
    try:
        for sent in sentences[::-1]:

            obj.findOrgPrsn(sent)
    except:
        pass
