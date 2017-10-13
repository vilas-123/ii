from pattern.en import singularize
from nltk.stem import PorterStemmer
from nltk import word_tokenize, pos_tag, ne_chunk
from tatabot.extract_person_name.person_name_classifier_query import ClassifierQueryPerson
# from tatabot.extract_company_name.company_org_regex import CompanyExtractor
import sys
# import spacy
import json, re
# sentence = "Exl Pvt Ltd this Year Analysis"
class Organisation(object):
    def __init__(self, comp_identifier):
        self.stm = PorterStemmer()
        self.debug = 1
        # self.prsn_org_regex_obj = CompanyExtractor()
        self.comp_identifier = comp_identifier
        self.person_class_obj = ClassifierQueryPerson(comp_identifier)
        # with open("extract_company_name/blacklist_file.json") as blacklistedfile:
        #     self.black_list = json.load(blacklistedfile)
        self.exclude_words = [ "key peoples","key people", "key executives", "reports", "analysis", "financial","information", "results", "strategy", "year", "data", "analytic", "analyse", "details", "ict", "spendings", "merger","acquisition", "expenditure", "expense", "budget", "income", "revenue", "profit", "swot", "strength", "weakness", "opportunity", "threat", "risk", "overview", "headquarter"]

    def findOrgPrsn(self, query, redis_data):
        print "\n\n","*-"*20, "\n", query, "\n", "*-"*20

        # exclude_phrases = [singularize(i) for i in self.exclude_words]
        # singularize_query = " ".join([singularize(i) for i in query.split()])
        # query = re.sub(r'\b('+'|'.join(exclude_phrases)+')\b',' ', singularize_query)
        # #patch.. need to remove this
        # query = re.sub(r'\b('+'|'.join(self.exclude_words)+')\b',' ', query)
        # query = re.sub(r'\s+', ' ', query)
        # 
        # print "!!==!!==>",query
        org_mapping = {}
        intermediate_org, intermediate_person = [],[]
        found_org, company_mapped, found_person = self.comp_identifier.getCompany(query, "SFB")

        if found_org:
            intermediate_org.append(found_org)
        if found_person:
            intermediate_person.append(found_person)

        if not intermediate_person:
            redis_data["current_comp_found"] = intermediate_org
            intermediate_person = self.person_class_obj.run(query, redis_data)
        if intermediate_org:
            org_mapping = {company_mapped:intermediate_org[0]}

        final_person, final_org = self.returnValidator(intermediate_person, org_mapping,query)
        print "final_person ------>", final_person
        print "final_org-------------->", final_org
        return final_person, final_org

    def returnValidator(self,name_list,org_mapping,query):
        comp_remove_list = []
        name_found = "".join(name_list)
        matched_from_mapping = False
        company_name = org_mapping.values()
        company_mapped = org_mapping.keys()
        if name_found and company_name:
            comp_remove_list = self.getCompNameToRemove(query, name_found, company_name)
        if name_found and not comp_remove_list and company_mapped:
            comp_remove_list = self.getCompNameToRemove(query, name_found, company_mapped)
            matched_from_mapping = True
        # elif company_name:
            # company_name = [val for val in company_name if not self.nameValidator(query, company_name[0])]
        elif name_found and self.nameValidator(query, name_found):
            name_list = []
        company_name = filter(lambda x: x not in comp_remove_list, company_name)
        if company_name and company_mapped and matched_from_mapping:
            company_name = filter(lambda x: x not in comp_remove_list, company_mapped)
            if company_name:
                company_name = [org_mapping[company_name[0]]]
            
        if not company_name: company_name = []
        if not name_found: name_list = []
        return name_list, company_name 

    def getCompNameToRemove(self, query, name_found, company_name):
        temp_remove_list = []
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
            elif company_name and name_found and company_name[0] == name_found:
                temp_remove_list.append(company_name[0])         
        return temp_remove_list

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

if __name__ == '__main__':
    obj = Organisation()
    # sentences = [
    #                 "want to know education details of mark zuckerberg from facebook",
    #                 "give me details of previous experience of mark zuckerberg from facebook",
    #                 "will you please give me info about mark zuckerberg of facebook",
    #                 "i want to know details of mark zuckerberg from facebook.",
    #                 "can you give me details about mark zuckerberg of facebook",
    #                 "who is mark zuckerberg from oracle",
    #                 "give me information of mark sunday of oracle",
    #                 "tell me info of mark sunday from oracle",
    #                 "show me detailed information of mark zuckerberg from oracle inc",
    #                 "tell me about mark zuckerberg from oracle inc",
    #                 "show me profile of mark sunday of oracle",
    #                 "what do you know about tata aig plans in 2017",
    #                 "i want to know about tata exlsi",
    #                 "Give me info about Sheryl Sandberg and Mark Zuckerberg of facebook?",
    #                 "give me description of microsoft corporation",
    #                 "what are the inmarsat india strategies this year",
    #                 "analysis report of inmarsat india",
    #                 "show the exl light systems results",
    #                 "Give me details of exl light systems",
    #                 "analysis of tata chemicals",
    #                 "Give me details of Mircosoft light systems",
    #                 "Give me detailed information for Mircosoft light systems",
    #                 "Show me detailed information for Oracle systems",
    #                 "Can you show me information for Oracle systems",
    #                 "show microsoft private ltd analysis report",
    #                 "Give me details of exl light systems",
    #                 "show the exl light systems results",
    #                 "Give me details of Mircosoft",
    #                 "Give me detailed information for Mircosoft",
    #                 "Show me detailed information for Oracle",
    #                 "Can you show me information for Oracle",
    #                 "show microsoft analysis report",
    #                 "microsoft analysis report",
    #                 "give the microsoft analysis report for this year",
    #                 "i want to see results for microsoft",
    #                 "results for microsoft",
    #                 "swot analysis for micosoft",
    #                 "swot analysis of microsoft",
    #                 "do you have information of genpact global",
    #                 "do you have information on strategies of genpact global"]
    # try:
    #     for sent in sentences[::-1]:

    obj.findOrgPrsn("tell me details of ratan tata from broadcom india pvt ltd")
    # except:
    #     pass
