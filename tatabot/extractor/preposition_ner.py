from pattern.en import singularize
from nltk.stem import PorterStemmer
from nltk import word_tokenize, pos_tag, ne_chunk
import sys
import traceback
import re
from tatabot.extractor.search_company_name import check_company_name
from tatabot.extractor.person_name_classifier_query import ClassifierQueryPerson
import json

class PrepositionNer(object):

    def __init__(self):
        self.stemmer = PorterStemmer()
        self.debug = 1
        self.blacklist_prepositions = ["under", "above"]
        self.blacklist_attr = []
        swot_keys = self.getFeatureKeys("extractor/swotKeys.json", "both")
        finance_keys = self.getFeatureKeys("extractor/financeKeys.json", "both")
        overview_keys = ["founded", "created", "opened", "arrived", "foundation", "headquarter", "headoffice", "baseoffice", "mainoffice", "rootbranch", "mainbranch",
        "headbranch", "quarter", "head", "office", "main", "root", "base", "address", "location", "physical", "located", "situated",
        "portal", "site", "web", "url", "website", "internet"]
        strategy_keys = ["strategy", "research", "plan", "competition", "develop", "market", "distributor", "risk"]
        ict_keys = self.getFeatureKeys("extractor/ict_syn.json", "both")
        ict_keys.extend(self.getFeatureKeys("extractor/ict_syn_main.json", "both"))
        geography = ["continent", "countries", "area", "geography", "globe"]
        people_keys = ["study", "studied"]
        recent_dev_keys = ["acquisition"]
        country_keys = self.getFeatureKeys("extractor/country_db.json", "keys")
        tmp = [ "reports", "analysis", "information", "results", "strategy", "year", "data", "analytic", "analyse", "details", "zone",
        "expenses", "end", "end-user", "inventory", "last", "current", "previous", "till", "recent", "first", "variations", "profit",
        "news", "background", "cost", "gross", "professional"]
        self.blacklist_attr.extend(swot_keys)
        self.blacklist_attr.extend(finance_keys)
        self.blacklist_attr.extend(overview_keys)
        self.blacklist_attr.extend(strategy_keys)
        self.blacklist_attr.extend(people_keys)
        self.blacklist_attr.extend(ict_keys)
        self.blacklist_attr.extend(geography)
        self.blacklist_attr.extend(recent_dev_keys)
        self.blacklist_attr.extend(tmp)
        self.blacklist_attr.extend(country_keys)
        self.stemmer = PorterStemmer()
        self.blacklist_attr = map(lambda x : x.lower().strip(), self.blacklist_attr)
        self.blacklist_attr = map(lambda x : self.stemmer.stem(x), self.blacklist_attr)
        self.blacklist_attr = list(set(self.blacklist_attr))
        self.obj_person_company_classifier = ClassifierQueryPerson()

    def readJson(self, filename):
        try:
            di = {}
            with open(filename, "r") as rj:
                di = json.load(rj)
        except Exception as e:
            print "\n Error in readJson : ", traceback.format_exc()
        return di

    def getFeatureKeys(self, filename, status = ""):
        try:
            di = {}
            key_list = []
            di = self.readJson(filename)
            if filename == "extractor/country_db.json" and "country" in di:
                di = di["country"]
            for key in di:
                if status in ["keys", "both"] :
                    key_list.extend(key.lower().strip().split())
                if status in ["values", "both"] :
                    for val in di[key]:
                        key_list.extend(val.lower().strip().split())
            key_list = filter(lambda x : x.isalpha(), key_list)
        except Exception as e:
            print "\n Error in cleanQuery : ", traceback.format_exc()
        return key_list

    def cleanQuery(self, query):
        try:
            # query = re.sub(r'&', ' and ', query)
            query = re.sub(r'\'s', "", query)
            query = re.sub(r'[^a-zA-Z0-9 &]', '', query)
            query = re.sub(r'\s+', ' ', query)
            query = query.lower().strip()
        except Exception as e:
            print "\n Error in cleanQuery : ", traceback.format_exc()
        return query

    def checkDbpediaCompanyName(self,company = ""):
        try:
            flag = False
            output_list = []
            output_list = check_company_name(company, search_type = "Company")
            print "dbpedia : ", output_list
            if output_list:
                flag = True
        except Exception as e:
            print "\n Error in checkDbpediaCompanyName : ", traceback.format_exc()
        return flag

    def identifyCompanyPerson(self, attribute):
        try:
            #person 0
            #company 1
            flag = False
            attr = None
            attr_val = ""
            attr_tuple = ("", "")
            attr_tuple = self.obj_person_company_classifier.run("tell me about " + attribute)
            print "attr_tuple : ", attr_tuple
            if attr_tuple[0]:
                attr = "PERSON"
                attr_val = attr_tuple[0]
            elif attr_tuple[1]:
                attr = "COMPANY"
                attr_val = attr_tuple[1]

            elif not attr_tuple[0] and not attr_tuple[1]:
                flag = self.checkDbpediaCompanyName(attribute)
                if flag:
                    attr = "COMPANY"
                    attr_val = attribute.lower().strip()
        except Exception as e:
            print "\n Error in checkPersonName : ", traceback.format_exc()
        return attr, attr_val

    def getPersonCompany(self, query):
        try:
            person_comp = []
            output_dict = {}
            attr_tuple = ("", "")
            tagged_query_list = pos_tag(word_tokenize(query))
            for n,i in enumerate(tagged_query_list):
                if i[1] in ["IN"] and i[0] not in self.blacklist_prepositions:
                    new_query = map(lambda x: x[0].lower().strip(), tagged_query_list[n+1:])
                    new_query = " ".join(new_query)
                    print "\n new_query : ", new_query
                    print "\n new_query pos_tag : ", pos_tag(word_tokenize(new_query))
                    tmp = ""
                    for j in pos_tag(word_tokenize(new_query)):
                        # print j[0], j[1]
                        if j[1] in ["NN", "NNS", "JJ", "JJS", "NNP", "PRP$", "DT", "WDT", "CC"] :
                            if self.stemmer.stem(j[0]) in self.blacklist_attr:
                                # tmp = ""
                                break
                            if j[1] not in ["PRP$", "DT", "WDT"] and self.stemmer.stem(j[0]) not in self.blacklist_attr:
                                tmp += " " + j[0]
                                print "\n forming attr : ", tmp
                            # print "\n tmp : ", tmp
                            # raw_input("---")
                        else:
                            break
                    if tmp:
                        print "\n inserted attr : ", tmp
                        person_comp.append(tmp.lower().strip())

            print person_comp
            # raw_input("-=-=-=")
            # if person_comp:
            #     for attr in person_comp:
            #         attr, attr_val = self.identifyCompanyPerson(attr)
            #         if attr and attr_val:
            #             if attr.lower().strip() not in output_dict :
            #                 output_dict[attr.lower().strip()] = attr_val.lower().strip()
            #             if len(output_dict.keys()) == 2:
            #                 break
        except Exception as e:
            print "\n Error in getPersonCompany : ", traceback.format_exc()
        return output_dict

    def main(self, query):
        try:
            print "inside prep ner : ", query
            # raw_input("-=-=-=--=-=")
            query = self.cleanQuery(query)
            num_preposition = 0
            output_dict = {}
            print "\n pos_tag : ", pos_tag(word_tokenize(query))
            output_dict = self.getPersonCompany(query)
            print "\n query : ", query
            print "\n output : ", output_dict
        except Exception as e:
            print "\n Error in main : ", traceback.format_exc()
        return output_dict

if __name__ == "__main__":
    obj = PrepositionNer()
    sentence_list = [
                    # "tell me about oracle india",
                    # "tell me about india",
                    # "tell me about carlsberg",
                    # "tell about carlsberg",
                    # "do you have information of carlsberg",
                    # "tell me something about carlsberg",
                    # "tell me about mark zuckerberg",
                    # "tell about mark zuckerberg",
                    # "do you have information of carlsberg",
                    # "tell me something about mark zuckerberg",
                    # "can you give me family details of mark zuckerberg from carlsberg",
                    # "show ict details about hardware of oracle.",
                    # "show details about network and communications of oracle.",
                    # "show details about security under hardware of oracle.",
                    # "show details about servers of oracle.",
                    # "show details about desktop laptop thin client of oracle",
                    # #
                    # "show internal budget of oracle",
                    # "show external budget of oracle",
                    # "show details about hardware of oracle for last year.",
                    # "show details about hardware of oracle for this year.",
                    # "show details about hardware of oracle for 2019.",
                    #
                    # "show details about hardware of oracle.",
                    # "show details about network and communications of oracle.",
                    # "show details about security under hardware of oracle.",
                    # "show details about servers of oracle.",
                    # "show details about desktop laptop thin client of oracle.",
                    #
                    # "show internal budget of oracle for the current year.",
                    # "show internal budget of oracle for the last year.",
                    # "show internal budget of oracle for the previous year.",
                    # "show external budget of oracle for previous year.",
                    # "show external budget of oracle for last year.",
                    # "show external budget of oracle for current year.",
                    # "show me the external budget of oracle for the current year",
                    #
                    # "show internal budget for the current year of oracle.",
                    # "show internal budget for the last year of oracle.",
                    # "show internal budget for the previous year of oracle.",
                    # "show external budget for previous year of oracle.",
                    # "show external budget for last year of oracle.",
                    # "show external budget for current year of oracle.",
                    # "show me the external budget for the current year of oracle.",
                    #
                    # "please list the oracle's locations",
                    # "list the oracle offices worldwide.",
                    # "give the continent list of the oracle operations.",
                    # "list the continent of the oracle operations.",
                    # "please list the oracle's locations.",
                    # "list the oracle offices worldwide.",
                    # "give the continent list of the oracle operations.",
                    # "list the continent of the oracle operations.",
                    # "give a list of countries and continent of your oracle operations.",
                    # "continent list of the oracle operations.",
                    # "List the major operational cities of the oracle worldwide.",
                    #
                    # "in which countries your oracle operates.",
                    # "in which continent do the oracle works.",
                    # "in which other countries your oracle operates.",
                    # "which countries are served by your oracle.",
                    # "list the countries in which your oracle served.",
                    # "list the countries in which your oracle operates.",
                    # "in which countries your oracle operates.",
                    # "In which continent do the oracle works.",
                    # "in which other countries your oracle operates.",
                    # "which countries are served by your oracle.",
                    # "list the countries in which your oracle served.",
                    # "list the countries in which your oracle operates.",
                    #
                    # "where the oracle is located",
                    # "where is the oracle located",
                    # "where is oracle location",
                    # "where is the oracle's offices worldwide.",
                    # "where the oracle is located",
                    # "where are the oracle's offices worldwide.",
                    # "Where is oracle situated worldwide.",
                    #
                    # "what are the different geographical area served by your oracle.",
                    # "what are the different countries served by your oracle.",
                    # "what is the oracle presence over the globe.",
                    # "what are the different geographical area served by your oracle.",
                    # "what are the different countries served by your oracle.",
                    # "What are the major locations of the oracle worldwide.",
                    # "What are the major operational cities worldwide by the oracle",
                    #
                    # "please tell about the locations of your oracle worldwide.",
                    # "tell me different work locations of the oracle.",
                    # "tell me the different work locations of your oracle worldwide.",
                    # "please tell the area served by your oracle.",
                    # "tell me the active countries of oracle operations.",
                    # "please tell about the locations of your oracle worldwide.",
                    # "tell me different work location of the oracle.",
                    # "tell me the different work locations of your oracle worldwide.",
                    # "please tell the area served by your oof the oracle worldwide.",
                    #
                    # "give the location of your oracle offices countrywise.",
                    # "give the oracle presence details worldwide.",
                    # "give the continent list of the oracle operations.",
                    # "give a list of countries and continent of your oracle operations.",
                    # "give the countrywise presence of oracle.",
                    # "give the location of your oracle offices country-wise.",
                    # "give the oracle presence details worldwide.",
                    # "give the continent list of the oracle operations.",
                    # "give a list of countries and continent of your oracle operations.",
                    #
                    # "give the continent list of the oracle operations.",
                    # "list the oracle offices worldwide",            "please list the oracle's locations.",
                    # "list the oracle offices worldwide.",
                    # "give the continent list of the oracle operations.",
                    # "list the continent of the oracle operations.",
                    # "give a list of countries and continent of your oracle operations.",
                    # "continent list of the oracle operations.",
                    # "List the major operational cities of the oracle worldwide.",
                    #
                    # "in which countries your oracle operates.",
                    # "in which continent do the oracle works.",
                    # "in which other countries your oracle operates.",
                    # "which countries are served by your oracle.",
                    "list the countries in which your oracle served.",
                    "list the countries in which your oracle operates.",
                    "in which countries your oracle operates.",
                    "In which continent do the oracle works.",
                    "in which other countries your oracle operates.",
                    "which countries are served by your oracle.",
                    "list the countries in which your oracle served.",
                    "list the countries in which your oracle operates.",

                    "where the oracle is located",
                    "where is the oracle located",
                    "where is oracle location",
                    "where is the oracle's offices worldwide.",
                    "where the oracle is located",
                    "where are the oracle's offices worldwide.",
                    "Where is oracle situated worldwide.",
                #
                    "what are the different geographical area served by your oracle.",
                    "what are the different countries served by your oracle.",
                    "what is the oracle presence over the globe.",
                    "what are the different geographical area served by your oracle.",
                    "what are the different countries served by your oracle.",
                    "What are the major locations of the oracle worldwide.",
                    "What are the major operational cities worldwide by the oracle",
                #
                    "please tell about the locations of your oracle worldwide.",
                    "tell me different work locations of the oracle.",
                    "tell me the different work locations of your oracle worldwide.",
                    "please tell the area served by your oracle.",
                    "tell me the active countries of oracle operations.",
                    "please tell about the locations of your oracle worldwide.",
                    "tell me different work location of the oracle.",
                    "tell me the different work locations of your oracle worldwide.",
                    "please tell the area served by your oracle.",
                    "tell me the active countries of oracle operations.",
                    "Tell me the major operational cities of the oracle worldwide.",
                #
                    "give the location of your oracle offices countrywise.",
                    "give the oracle presence details worldwide.",
                    "give the continent list of the oracle operations.",
                    "give a list of countries and continent of your oracle operations.",
                    "give the countrywise presence of oracle.",
                    "give the location of your oracle offices country-wise.",
                    "give the oracle presence details worldwide.",
                    "give the continent list of the oracle operations.",
                    "give a list of countries and continent of your oracle operations.",
#                 #
                    "give the continent list of the oracle operations.",
                    "list the oracle offices worldwide",
                 "different geographical area served by your oracle",
                    "list the countries in which your oracle operates.",
                    "list the countries in which your oracle served",
                    "please tell the area served by your oracle",
                    "tell me the different work locations of your oracle worldwide.",
                    "what are the different geographical area served by your oracle",
                    "define locations of your oracle",
                    "in which other countries your oracle operates",
                    "give the oracle presence details worldwise",
                    "give location of your oracle offices countrywise",
                    "in which continent do the oracle works.",
                    "where are the oracle's offices worldwide.",
                    "please list the oracle's locations.",
                    "where oracle is located",
                    "in which countries your oracle operates.",
                    "tell me different work location of the oracle.",
                    "please tell about the locations of your oracle worldwide.",

                "give me information on the ICT spends of oracle",
                    "what was the gross profit of oracle in the 1st quarter",
                    "show quarterly changes in income after tax of oracle of year.",
                    "what was the net income of oracle in last year.",
                    "what was the net income of oracle in 2017.",
                    "what was the total revenue of oracle in 2015.",
                    "what was the total revenue of oracle in 2015.",
                    "what was the operating income of oracle in 2015.",
                    "what was the operating income of oracle in 2015.",
                    "what was the gross profit of oracle in 2015.",
                    "what was the gross profit of oracle in 2015.",
                    "what was the cost of revenue of oracle in 2015.",
                    "what was the cost of revenue of oracle in 2015.",
                    "what was the income before tax of oracle in 2015.",
                    "what was the income after tax of oracle in 2015.",
                    "what was the income before tax of oracle in 2015.",
                    "what was the income after tax of oracle in 2015.",
    #
                    "what is the current total revenue of oracle.",
                    "what is the current net income of oracle.",
                    "what is the current operating income of oracle.",
                    "what is the current gross profit of oracle.",
                    "what is the current income before tax of oracle.",
                    "what is the current cost of revenue of oracle.",
                    "what is the current income after tax of oracle.",
    #
                    "what was the growth rate in cost of revenue of oracle from 2015 to 2016.",
                    "what was the growth rate in income before tax of oracle from 2015 to 2016.",
                    "what was the growth rate in income after tax of oracle from 2015 to 2016.",
                    "what was the growth rate in total revenue of oracle from 2015 to 2016.",
                    "what was the growth rate in net income of oracle from 2015 to 2016.",
                    "what was the growth rate in operating income of oracle from 2015 to 2016.",
                    "what was the growth rate in gross profit of oracle from 2015 to 2016.",
                    "what was the growth rate in oracle gross profit from 2015 to 2016.",
    #
                    "what is the maximum total revenue of oracle till now.",
                    "what is the maximum net income of oracle till now.",
                    "what is the maximum operating income of oracle till now.",
                    "what is the maximum gross profit of oracle till now.",
                    "what is the maximum cost of revenue of oracle till now.",
                    "what is the maximum income before tax of oracle till now.",
                    "what is the maximum income after tax of oracle till now.",
# #
                "what was the total revenue of oracle in the recent quarter.",
                "what was the total revenue of oracle in the first quarter of 2015.",
                "what was the total revenue of oracle in the 1st quarter of 2015.",
                "what was the total revenue of oracle in the q1 of 2015.",
                "what was the net income of oracle in the first quarter of 2015.",
                "what was the net income of oracle in the recent quarter.",
                "what was the net income of oracle in the 1st quarter of 2015.",
                "what was the net incomeof oracle in the q1 of 2015.",
                "what was the operating income of oracle in the first quarter of 2015.",
                "what was the operating income of oracle in the recent quarter.",
                "what was the operating income of oracle in the 1st quarter of 2015.",
                "what was the operating income of oracle in the q1 of 2015.",
                "what was the gross profit of oracle in the first quarter of 2015.",
                "what was the gross profit of oracle in the recent quarter.",
                "what was the gross profit of oracle in the 1st quarter of 2015.",
                "what was the gross profit of oracle in the q1 of 2015.",
                "what was the cost of revenue of oracle in the first quarter of 2015.",
                "what was the cost of revenue of oracle in the recent quarter.",
                "what was the cost of revenue of oracle in the past 3 quarters.",
                "what was the cost of revenue of oracle in the 1st quarter of 2015.",
                "what was the cost of revenue of oracle in the q1 of 2015.",
                "what was the income before tax of oracle in the first quarter of 2015.",
                "what was the income before tax of oracle in the recent quarter.",
                "what was the income before tax of oracle in the 1st quarter of 2015.",
                "what was the income before tax of oracle in the q1 of 2015.",
                "what was the income after tax of oracle in the first quarter of 2015.",
                "what was the income after taxof oracle in the recent quarter.",
                "what was the income after tax of oracle in the 1st quarter of 2015.",
                "what was the income after tax of oracle in the q1 of 2015.",

                "what was the total revenue of oracle in the past 3 quarters.",
                "what was the net income of oracle in the past 3 quarters.",
                "what was the operating income of oracle in the past 3 quarters.",
                "what was the income before tax of oracle in the past 3 quarters.",
                "what was the income after tax of oracle in the past 3 quarters.",
                "what was the gross profit of oracle in the past 3 quarters.",

                "show the rate of variations of operating income of oracle in each quarter in year.",
                "show the rate of variations of gross profit of oracle in each quarter of previous year",
#
               "can u tell me about vice president of oracle",
                "who is vice president of oracle",
                "Can you give me a profile for mark zuckerberg from oracle",
                "Who are the IT contacts in oracle",
                "who is the chairman of oracle",
                "who is the director of oracle",
                "i want to know educational info of mark zuckerberg from oracle",
                "where was mark zuckerberg before joining to oracle",
                "how long mark zuckerberg is working for oracle",
                "give me some latest news about mark zuckerberg.",
                "what are mark zuckerberg skills",
                "provide me professional background of mark zuckerberg from oracle.",
                "give me mark zuckerberg educational details.",
                "i want to know mark zuckerberg personal details",
                "tell me about mark zuckerberg from oracle",
                "what is mark zuckerberg basic qualification",
                "i heard something about mark zuckerberg in news, can you give me details",
                "what was mark zuckerberg greatest achievement",
          "can you give me family details of mark zuckerberg from facebook",
                "what are mark zuckerberg skills and achievements",
                "where mark zuckerberg was working before joining to facebook",
                "give me brief info about mark zuckerberg from facebook",
                "i want to see social media presence of mark zuckerberg from facebook.",
                "can you send me latest news about mark zuckerberg of facebook",
                "i want to know personal details of mark zuckerberg of facebook",
                "brief me previous experience of mark zuckerberg from facebook.",
                "can you tell me achievements of mark zuckerberg from facebook",
                "provide me short biography of mark zuckerberg from facebook",
                "give me personal details of mark zuckerberg of facebook",
                "please give me educational info of mark zuckerberg from facebook",
                "i want to look at professional background of mark zuckerberg from facebook",
               "please provide me details of mark zuckerberg from facebook.",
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

                "what is their business strategy",
                "can you please tell me the total revenue of last year quarterly",

                "what are the strengths of postman",
                "details regarding flipkart",
                "details in regard with flipkart",
                "detailed financial analysis of flipkart",
                "details of flipkart",
                "prepare financial report for volkswagon",
                "annual report of capita",
                "how is the performance of exl india in 2017",
                "overview of tata motors",
                "how the strategy is decided in tata motors",
                "would you please show the exl light systems swot analysis",
                "what are the ict spendings of batata corporation",
                "show me details information on inmarsat",
                "how much was the revenue of fis global 2015",
                "how is state bank of india doing",
                "how is the performance of state bank of india",
                "how state bank of india is performing",

                "what are the inmarsat global spendings for year 2016",
                "show the tata aig results",
                "show me information for exl",
                "what are the inmarsat india strategies 2015",

                "show the exl light systems results",
                "Show me detailed information for Oracle systems",
                "show microsoft light systems analysis report",
                "show the exl light systems results",
                "Show me detailed information for Oracle",
                "Show me detailed analysis report for Oracle",
                "show microsoft analysis report",

                "Give me details of exl light systems",
                "Give me details of Mircosoft light systems",
                "Give me detailed information for Mircosoft light systems",
                "Give me details of exl light systems",
                "Give me details of Mircosoft",
                "Give me detailed information for Mircosoft",
                "give the microsoft analysis report for 2015",

                "Can you provide me information on Oracle systems",
                "Can you show me information for Oracle systems",
                "Can you show me information for Oracle",

                "do you have information of genpact global",
                "do you have information on strategies of genpact global"
                ]
    for sentence in sentence_list:
        output_dict = obj.main(sentence.lower().strip())
        print json.dumps(output_dict, indent = 4)
        raw_input("-=-=-=")
# swot_keys = ["swot", "strength", "security", "threat", "opportunity", "weaknesses", "weak", "deficiency"]
# finance_keys = ["financial", "finance", "year", "annual", "annually", "quarter", "quarterly", "IAT", "Revenue", "IBT", "Net", "Overall", "Income", "earning"]
# ict_keys = ["ict", "spendings", "expenditure", "hardware", "software", "communication", "data", "warehouse",
# "centre", "applications", "apps", "total", "management", "network", "user", "end", "end-user", "support", "service",
# "desk", "consultation", "consult", "systems", "design", "planning", "disaster", "recovery", "crisis", "business", "continuity",
# "training", "education", "other", "iaas", "infrastructure", "security", "desktops", "thin", "clients", "laptops", "servers",
# "mobile", "devices", "storage", "it", "integration", "hosting", "privacy", "broadband", "net", "networking", "fixed", "voice",
# "conferencing", "conference", "sd", "wan", "sd-wan", "cell", "ip", "pbx", "managed", "hosted", "architecture",
# "enterprise", "mgmt", "firms", "resellers", "technology", "local", "product", "Telcos", "telecommunications", "maintenance",
# "internal", "development", "maintenance", "vendors", "integrators", "specialist", "outsourcers", "outsourcing" ]
                        #     if query.endswith(tmp) and tmp:
                        #         person_comp.append(tmp.lower().strip())
                        #         break
                        # elif tmp:
                        #     print "\n inside tmp : ", tmp
                        #     person_comp.append(tmp.lower().strip())
                        #     break

            # if person_comp == 2:
                # attr_tuple = self.obj_person_company_classifier.run("tell me about " + person_comp[0])
                # if attr_tuple and attr_tuple[0]:
                    # output_dict["person"] = person_comp[0]

            # for i in pos_tag(word_tokenize(query)):
            #     if i[1] in ["IN"]:
            #         num_preposition += 1
            # print "\n num_preposition : ", num_preposition
            # if num_preposition:
