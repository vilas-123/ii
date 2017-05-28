import re,json
from nltk.corpus import stopwords
import traceback

class CompanyExtractor(object):
    def __init__(self):
        self.stopwords = stopwords.words("english")

        remove_words = ['supply', 'revenue', 'doing', 'overview', 'results', 'spending, performing', 'result', 'spendings',
                        'earning', 'information', 'expenditures', 'provide', 'give', 'strategy', 'earnings', 'income',
                        'performance', 'ict', 'plans', 'expenditure', 'plan', 'report', 'swot', 'info', 'show',
                        'analysis', 'display', 'reports', 'planning', 'strategies', 'fetch']

        remove_words.extend(self.stopwords)
        self.stopwords_with_space = [i + ' ' for i in remove_words]


        self.debug = 0

        money = "income|earnings?|revenue|expenditures?|spendings?|expenditures?"
        performance = "performing|performance|doing"
        report_unigrams = "details?|analysis|reports?|results?|information|info|strategy|strategies|swot|plans?|planning|overview|strengths?|weakness|threats?" + "|" + money
        report_bigrams = "analysis reports?|swot analysis|swot reports?|data analysis|company overview|financial overview|financial report|ict spendings?|ict expenditures?"
        show = "give|fetch|provide|supply|show|display"
        implement = "decided|implemented"
        about = "of|about|for|on|regarding"
        detailed = "detaile?d?|details?|complete|full|comprehensive|thorough|exhaustive"
        person_info = "information|details|info|profile|profile info|profile information|profile details|detailed info|detailed information|detailed profile info|detailed profile information"
        # x = money.split('|') + performance.split('|') + report_unigrams.split('|') + show.split('|')
        # print x
        # raw_input("---")

        self.company_patterns =[

            r'(?:what|how) ?(?:the|) ?(?:' + report_unigrams + ') ?(?:is|are) ?(?:' + implement + ') ?(?:in|with|) ?([a-zA-z\s]+)',
            r'(?:what|how) ?(?:is|are) ?(?:the|) ?([a-zA-z\s]+) ?(?:' + report_unigrams + ')',
            r'(?:what|how) ?(?:much|big|huge|) ?(?:is|was|are) ?(?:the|) ?(?:' + money + ') ?(?:of) ?([a-zA-z\s]+) ?(?:in|this|coming|past|previous|last)',
            r'(?:what|how) ?(?:is|are) ?(?:the|) ?([a-zA-z\s]+) ?(?:performing|performance|doing)',
            r'(?:what|how) ?(?:the|) ?([a-zA-z\s]+) ?(?:is|are) ?(?:performing|performance|doing)',
            r'(?:what|how) ?(?:is|are) ?(?:the|) ?(?:performing|performance|doing) ?(?:' + about + ') ?([a-zA-z\s]+) ?',

            r'(?:' + show + ') ?(?:me the|the|me|) ?(?:in|with|) ?(?:' + detailed + '|) ?([a-zA-z\s]+) ?(?:swot analysis reports?)',
            r'(?:' + show + ') ?(?:me the|the|me|) ?(?:in|with|) ?(?:' + detailed + '|) ?([a-zA-z\s]+) ?(?:' + report_bigrams + ')',

            r'(?:' + show + ') ?(?:me the|the|me|) ?(?:in|with|) ?(?:' + detailed + '|) ?(?:' + report_unigrams + ') ?(?:' + about + ') ?([a-zA-z\s]+)',

            r'(?:' + show + ') ?(?:me the|the|me) ?(?:details?) ?(?:' + about + ') ?([a-zA-z\s]+)',
            r'(?:' + show + ') ?(?:me the|the|me|) ?(?:in|with|) ?(?:' + detailed + '|) ?(?:analysis reports?|swot analysis) ?(?:' + about + ') ?([a-zA-z\s]+)',
            r'(?:' + show + ') ?(?:me the|the|me|) ?(?:in|with|) ?(?:' + detailed + '|) ?([a-zA-z\s]+) ?(?:' + report_unigrams + ')',
            r'(?:' + show + ') ?(?:me the|the|me) ?(?:' + detailed + '|) ?(?:' + report_unigrams + ') ?(?:' + about + ') ([a-zA-z\s]+)',
            r'(?:' + show + ') ?(?:me the|the|me|) ?([a-zA-z\s]+) ?(?:' + report_bigrams + ')',
            r'(?:' + show + ') ?(?:me the|the|me|) ?([a-zA-z\s]+) ?(?:' + report_unigrams + ')',
            r'(?:do) ?(?:you) ?(?:have) ?(?:information|details|info) ?(?:' + about + ') ?(?:' + report_unigrams + '|) ?(?:' + about + '|) ?([a-zA-z\s]+)',

            r'(?:' + detailed + '|) ?(?:' + report_unigrams + ') ?(?:' + about + ') ([a-zA-z\s]+)',
            r'(?: ' + report_bigrams + ') ?(?:' + about + ') ?([a-zA-z\s]+)',

            r'([a-zA-z\s]+) ?(?:' + detailed + '|) ?(?:' + report_bigrams + ')',
            r'([a-zA-z\s]+) ?(?:' + detailed + '|) ?(?:' + report_unigrams + ')',
            r'([a-zA-z\s]+) ?(?:' + report_bigrams + ')',
            r'(?:' + report_unigrams + ') ?(?:' + about + '|) ?([a-zA-z\s]+)'
        ]
        self.person1_company2 = [
            r'(?:i want to know|i want) ?(?:' + person_info + ') (?:' + about + ') ?([a-zA-z\s]+) (?:of|from) ?([a-zA-z\s]+)',
            r'(?:can you|will you|will you please|) ?(?:tell|' + show + ') ?(?:me|me the) ?(?:' + person_info + ') (?:' + about + ') ?([a-zA-z\s]+) (?:of|from) ?([a-zA-z\s]+)',
            r'(?:' + show + ') ?(?:' + person_info + ') (?:' + about + ') ?([a-zA-z\s]+) (?:of|from) ?([a-zA-z\s]+)',
            r'(?:who) ?(?:is) ?([a-zA-z\s]+) (?:of|from) ?([a-zA-z\s]+)'
        ]
        self.patterns = []
        self.patterns.extend(self.person1_company2)
        self.patterns.extend(self.company_patterns)
        # self.patterns.extend(self.person_patterns)

    def cleanQuery(self, query):
        try:
            query = re.sub(r'&', ' and ', query)
            query = re.sub(r'[^a-zA-Z ]', '', query)
            query = re.sub(r'\s+', ' ', query)
            query = query.lower()
        except Exception as e:
            print "\n Error in cleanQuery : ", traceback.format_exc()
        return query

    def checkMatch(self, match):
        try:
            flag = True
            match = match.strip()
            match = match + ' '
            if match.startswith(tuple(self.stopwords_with_space)):
                flag = False
        except Exception as e:
            print "\n Error in checkMatch : ", traceback.format_exc()
        return flag

    def postProcessing(self, match):
        try:
            output = ""
            output = match
            match = match.strip()
            match = match.split()
            if match and match[-1] in self.stopwords:
                output = " ".join(match[:-1])
        except Exception as e:
            print "\n Error in postProcessing : ", traceback.format_exc()
        return output

    def checkPersonName(self, person = ""):
        try:
            tmp_list = []
            tmp_list = person.split()
            if tmp_list and len(tmp_list) > 3:
                person = ""
        except Exception as e:
            print "\n Error in postProcessing : ", traceback.format_exc()
        return person


    def run(self, query):
        try:
            print "\n query : ", query
            output_dict = {}
            query = self.cleanQuery(query)
            match = ""
            for pattern in self.patterns:
                if self.debug:
                    print "="*50
                    print pattern
                    print "="*50
                match = re.search(pattern, query)
                if match:
                    if pattern in self.company_patterns:
                        print "\n match 1: ", match.group(1)
                        match = match.group(1)
                        match = match.strip() #coz sometimes it may match a space
                        if match and len(match) > 1:
                            # print pattern
                            send_flag = self.checkMatch(match)
                            if send_flag:
                                match = self.postProcessing(match)
                                output_dict["company"] = match
                                break
                        if not send_flag:
                            output_dict = {}
                    elif pattern in self.person1_company2:
                        print "\n match 1: ", match.group(1)
                        person = match.group(1).strip()
                        print "\n match 1: ", match.group(2)
                        company = match.group(2).strip()
                        output_dict["company"] = company
                        person = self.checkPersonName(person)
                        output_dict["person"] = person
                        break
                    elif pattern in self.company1_person2:
                        print "\n match 1: ", match.group(2)
                        person = match.group(2).strip()
                        print "\n match 1: ", match.group(1)
                        company = match.group(1).strip()
                        output_dict["company"] = company
                        person = self.checkPersonName(person)
                        output_dict["person"] = person
                        break
            # if not send_flag or not match:
                # output_dict = {}
            if not match:
                output_dict = {}
        except Exception as e:
            print "\n Error in run : ", traceback.format_exc()
        print "\n output dict : ", output_dict
        return output_dict

if __name__ == '__main__':
    queries = [
                # "give me details of previous experience of person from company",
                "will you please give me info about mark zuckerberg of facebook",
                "i want to know details of mark zuckerberg from facebook.",
                "can you give me details about mark zuckerberg of facebook",
                "who is mark zuckerberg from oracle",
                "give me information of mark sunday of oracle",
                "tell me info of mark sunday from oracle",
                "show me detailed information of mark zuckerberg from oracle inc",
                "tell me about mark zuckerberg from oracle inc"
                "show me profile of mark sunday of oracle",
                # "what are the strengths of postman",
                # "details regarding flipkart",
                # # "details in regard with flipkart",
                # "detailed financial analysis of flipkart",
                # "details of flipkart",
                # "prepare financial report for volkswagon",
                # "annual report of capita",
                # "how is the performance of exl india in 2017",
                # "overview of tata motors",
                # "how the strategy is decided in tata motors",
                # "would you please show the exl light systems swot analysis",
                # "what are the ict spendings of batata corporation",
                # "show me details information on inmarsat",
                # "how much was the revenue of fis global this year",
                # "how is state bank of india doing",
                # "how is the performance of state bank of india",
                # "how state bank of india is performing",
                #
                # "what are the inmarsat global spendings for year 2016",
                # "show the tata aig results",
                # "show me information for exl",
                # "what are the inmarsat india strategies this year",
                #
                # "show the exl light systems results",
                # "Show me detailed information for Oracle systems",
                # "show microsoft light systems analysis report",
                # "show the exl light systems results",
                # "Show me detailed information for Oracle",
                # "Show me detailed analysis report for Oracle",
                # "show microsoft analysis report",
                #
                # "Give me details of exl light systems",
                # "Give me details of Mircosoft light systems",
                # "Give me detailed information for Mircosoft light systems",
                # "Give me details of exl light systems",
                # "Give me details of Mircosoft",
                # "Give me detailed information for Mircosoft",
                # "give the microsoft analysis report for this year",
                #
                # "Can you provide me information on Oracle systems",
                # "Can you show me information for Oracle systems",
                # "Can you show me information for Oracle",
                #
                # "do you have information of genpact global",
                # "do you have information on strategies of genpact global"
                # "------",
                # "show the exl light systems swot analysis",
                # "Show me detailed swot analysis for Oracle systems",
                # "show microsoft light systems swot analysis",
                # "show the exl light systems swot analysis",
                # "Show me swot analysis for Oracle",
                # "show microsoft analysis swot analysis",
                #
                # "Give me swot analysis of exl light systems",
                # "Give me swot analysis of Mircosoft light systems",
                # "Give me detailed swot analysis for Mircosoft light systems",
                # "Give me swot analysis of exl light systems",
                # "Give me swot analysis of Mircosoft",
                # "Give me exhaustive swot analysis for Mircosoft",
                # "give the microsoft swot analysis report for this year",
                #
                # "show the exl light systems swot",
                # "Show me detailed swot for Oracle systems",
                # "show microsoft light systems swot",
                # "show the exl light systems swot",
                # "Show me swot for Oracle",
                # "show microsoft analysis swot",
                #
                # "Give me swot of exl light systems",
                # "Give me swot of Mircosoft light systems",
                # "Give me detailed swot for Mircosoft light systems",
                # "Give me swot of exl light systems",
                # "Give me swot of Mircosoft",
                # "Give me exhaustive swot for Mircosoft",
                # "give the microsoft swot report for this year",
                #
                # "Can you show me information for Oracle systems",
                # "Can you show me information for Oracle",
                #
                # "do you have information of genpact global",
                # "do you have information on strategies of genpact global",
                #
                # "swot analysis for micosoft",
                # "swot analysis of microsoft",
                # "------",
                # "microsoft light systems analysis report",
                # "analysis report of inmarsat india",
                # "microsoft analysis report",
                #
                # "i want to see results for microsoft",
                # "results for microsoft",


            ]
    obj = CompanyExtractor()
    query_no = 0
    for query in queries:
        query_no += 1
        print "query : ",query_no,". ",query
        result = obj.run(query)
        print "company name : ",result
        raw_input("---")
