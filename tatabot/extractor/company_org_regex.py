import re,json
from nltk.corpus import stopwords
import traceback
from tatabot.extractor.person_name_classifier_query import ClassifierQueryPerson
from tatabot.extractor.search_company_name import check_company_name
from nltk.stem.porter import *
from tatabot.extractor.preposition_ner import PrepositionNer

class CompanyExtractor(object):
    def __init__(self):
        self.stopwords = stopwords.words("english")

        remove_words = ['supply', 'revenue', 'doing', 'overview', 'results', 'spending, performing', 'result', 'spendings',
                        'earning', 'information', 'expenditures', 'provide', 'give', 'strategy', 'earnings', 'income',
                        'performance', 'ict', 'plans', 'expenditure', 'plan', 'report', 'swot', 'info', 'show',
                        'analysis', 'display', 'reports', 'planning', 'strategies', 'fetch']

        remove_words.extend(self.stopwords)
        self.preposition_ner_obj = PrepositionNer()
        self.stopwords_with_space = [i + ' ' for i in remove_words]
        self.obj_person_company_classifier = ClassifierQueryPerson()
        self.debug = 0
        money = "income|earnings?|revenue|expenditures?|spendings?|expenditures?"
        performance = "performing|performance|doing"
        report_unigrams = "details?|analysis|reports?|results?|information|info|strategy|strategies|swot|plans?|planning|overview|strengths?|weakness|threats?" + "|" + money
        report_bigrams = "analysis reports?|swot analysis|swot reports?|data analysis|company overview|financial overview|financial report|ict spendings?|ict expenditures?"
        show = "give|fetch|provide|supply|show|display|brief|send"
        implement = "decided|implemented"
        about = "of|about|for|on|regarding"
        detailed = "detaile?d?|details?|complete|full|comprehensive|thorough|exhaustive"
        person_info_unigrams = "skills?|achievements?|qualifications?|achievements|biography|information|details|info|profile|news"
        person_info_bigrams = "family details?|latest news|previous experience|personal details?|professional background|profile info|profile information|profile details|detailed info|detailed information|educationa?l? info|educationa?l? information|educationa?l? details?|educationa?l? profile"
        person_info_trigrams = "skills? and achievements?|social media presence|detailed profile info|detailed profile information|educationa?l? profile info|educationa?l? profile information"
        location_info_trigrams = "continents? and countries|countries and continents?|major operational cities|major operational countries|major operational continents"
        location_info_bigrams = "geographical locations?|geographic locations?|geographic areas?|geographical areas?|major continents|operational countries|operational cities|operational continents|major countries|major cities|the locations?|work locations?|office locations?|locations? details?|presence details?|countrywise presence|continentwise presence|geograhical presence|geograhic presence|active countries"
        location_info_unigrams = "locations?|offices?|branches?|presence|areas?|countries|continents?"

        #black list------------
        self.blacklist_attr = ["know", "verify", "suggest"]
        #-------
        swot_keys = self.getFeatureKeys("extractor/swotKeys.json", "both")
        finance_keys = self.getFeatureKeys("extractor/financeKeys.json", "both")
        geography = ["continent", "countries", "area", "geography", "globe"]
        people_keys = ["study", "studied"]
        recent_dev_keys = ["acquisition"]
        country_keys = self.getFeatureKeys("extractor/country_db.json", "keys")
        overview_keys = ["founded", "created", "opened", "arrived", "foundation", "headquarter", "headoffice", "baseoffice", "mainoffice", "rootbranch", "mainbranch",
        "headbranch", "quarter", "head", "office", "main", "root", "base", "address", "location", "physical", "located", "situated",
        "portal", "site", "web", "url", "website", "internet"]
        strategy_keys = ["strategy", "research", "plan", "competition", "develop", "market", "distributor", "risk"]
        tmp = [ "reports", "analysis", "information", "results", "strategy", "year", "data", "analytic", "analyse", "details", "zone",
        "expenses", "end", "end-user", "inventory", "last", "current", "previous", "till", "recent", "first", "variations", "profit",
        "news", "background", "cost", "gross", "professional"]
        ict_keys = self.getFeatureKeys("extractor/ict_syn.json", "both")
        ict_keys.extend(self.getFeatureKeys("extractor/ict_syn_main.json", "both"))
        self.blacklist_attr.extend(swot_keys)
        self.blacklist_attr.extend(finance_keys)
        self.blacklist_attr.extend(overview_keys)
        self.blacklist_attr.extend(strategy_keys)
        self.blacklist_attr.extend(people_keys)
        self.blacklist_attr.extend(ict_keys)
        self.blacklist_attr.extend(people_keys)
        self.blacklist_attr.extend(recent_dev_keys)
        self.blacklist_attr.extend(country_keys)
        self.blacklist_attr.extend(tmp)
        self.stemmer = PorterStemmer()
        self.blacklist_attr = map(lambda x : x.lower().strip(), self.blacklist_attr)
        self.blacklist_attr = map(lambda x : self.stemmer.stem(x), self.blacklist_attr)
        #black list-------------------
        # x = money.split('|') + performance.split('|') + report_unigrams.split('|') + show.split('|')
        # print x
        # raw_input("---")
        person_designation = "directors?|chairman|vice president|key people|it contacts"
        self.company_patterns = [
            r'(?:who) ?(?:is|are) ?(?:the|) ?(?:' + person_designation + ') (?:from|of|in) ?([a-z0-9\s&]+)',
            r'(?:what|tell|list|provide|need|want|give|which|suggest|show|share) ?.*?(?:strategies|strategy|tactics) .*?(?:of the|by the|for the|to the|to br|of|by|for) ?([a-z0-9\s&]+)',
            r'(?:what|tell|list|provide|need|want|give|which|suggest|show|share) ?.*?(?:strategies|strategy|tactics) .*?(?:of the|by the|for the|to the|to be|of|by|for) ?([a-z0-9\s&]+) ?(?:for|of|to be).*',
            r'(?:what) ?(?:was the|is the) ?(?:total revenue|total net income|net income|total operating income|operating income|total gross profit|gross profit|cost of revenue|income before tax|income after tax) ?(?:of) ?([a-z0-9\s&]+) ?(?:in) ?(?:(?:last|past|previous|this) year|\d{4})',
            r'(?:what) ?(?:was the|is the) ?(?:current) ?(?:total revenue|total net income|total operating income|total gross profit|net income|operating income|gross profit|cost of revenue|income after tax|income before tax) ?(?:of) ?([a-z0-9\s&]+)',
            r'(?:what) ?(?:was the|is the|was|is) ?(?:growth rate|rate of growth) ?(?:in|of) ?(?:total revenue|total net income|total operating income|total gross profit|net income|operating income|gross profit|cost of revenue|income before tax|income after tax) ?(?:of|for) ?([a-z0-9\s&]+) ?(?:from) ?(?:last year|2015|past year|previous year|\d{4} to \d{4}|\d{4})',
            r'(?:what) ?(?:was the|is the|was|is) ?(?:growth rate|rate of growth) ?(?:in|of) ?([a-z0-9\s&]+) ?(?:total revenue|net income|operating income|cost of revenue|income after tax|income before tax|gross profit) ?(?:from) ?(?:last year|2015|previous year|\d{4} to \d{4}|past year|\d{4})',
            r'(?:what) ?(?:was the|is the) ?(?:maximum total revenue|total revenue|maximum net income|net income|maximum operating income|operating income|maximum gross profit|gross profit|maximum cost of revenue|cost of revenue|maximum income before tax|income before tax|maximum income after tax|income after tax) ?(?:of) ?([a-z0-9\s&]+) ?(?:till now)',
            r'(?:what) ?(?:was the|is the) ?(?:maximum total revenue|total revenue|maximum net income|net income|maximum operating income|operating income|maximum gross profit|gross profit|maximum cost of revenue|cost of revenue|maximum income before tax|income before tax|maximum income after tax|income after tax) ?(?:value|changes) ?(?:of|for) ?([a-z0-9\s&]+) ?(?:for|in) ?(?:past|last|previous) ?(?:\d|) ?(?:years?)',
            r'(?:what) ?(?:rate) ?(?:was the|is the|did the|did|) ?(?:maximum total revenue|total revenue|maximum net income|net income) ?(?:of|for) ?([a-z0-9\s&]+) ?(?:value|changes?d?) ?(?:for the|in the|for|in) ?(?:past|last|previous) ?(?:\d|) ?(?:years?)',
            r'(?:what) ?(?:was the|was) ?(?:total revenue|net income|operating income|gross profit|cost of revenue|income before tax|income after tax) ?(?:of|for) ?([a-z0-9\s&]+) ?(?:in the|in) ?(?:(?:first|1st|second|2nd|third|3rd|forth|4th|recent|q1|q2|q3|q4|\d) ?quarters?|q1|q2|q3|q4) ?(?:of|) ?(?:2015|last year|previous year|\d{4}|)',
            r'(?:what) ?(?:was the|was) ?(?:total revenue|net income|operating income|gross profit|cost of revenue|income before tax|income after tax) ?(?:of|for) ?([a-z0-9\s&]+) ?(?:in the|in) ?(?:past|last) ?(?:(?:first|1st|second|2nd|third|3rd|forth|4th|recent|q1|q2|q3|q4|\d) ?quarters?|q1|q2|q3|q4) ?(?:of|) ?(?:2015|last year|previous year|\d{4}|)',
            r'(?:show|give|tell|provide|what) ?(?:are the|is the|are|is|) ?(?:quarters?l?y? (?:changes?|variations?)) ?(?:for|in) ?(?:total revenue|net income|operating income|gross profit|cost of revenue|income before tax|income after tax) ?(?:of|for) ?([a-z0-9\s&]+) ?(?:(?:of|for) (?:this|previous|past|last)|of|for) ?(?:years?|\d{4})',
            r'(?:show|give|tell|provide|what) ?(?:are the|is the|are|is|the|) ?(?:rate of (?:variations?|changes?)|change in rate of (?:variations?)) ?(?:of|for) ?(?:total revenue|net income|operating income|gross profit|cost of revenue|income before tax|income after tax) ?(?:of|for) ?([a-z0-9\s&]+) ?(?:of|for|in) ?(?:(?:each|every|all) ?quarters?) ?(?:of|in|for) ?(?:this|previous|past|) ?(?:years?|\d{4})',
            r'(?:show|give|provide|list) ?(?:the|me|) ?(?:(?:detailed|) ?swot (?:analysis|reports?|details?)|financial (?:analysis|reports?|details?)|(?:detailed) ?analysis reports?|detailed informations?|details|reports|results|informations?) ?(?:of|for) ?([a-z0-9\s&]+)',
            r'(?:details?e?d?) ?(?:in|) ?(?:regardi?n?g?) ?(?:with|for|of|) ?([a-z0-9 &]+)',
            r'(?:details?e?d?|prepare) ?(?:financial (?:analysis|report)|annual (?:analysis|report)|overview) ?(?:with|for|of|) ?([a-z0-9\s&]+)',
            r'(?:details|annual report|financial (?:report|details?|)|overview|strategy) ?(?:of|for) ?([a-z0-9\s&]+)',
            r'(?:how) ?(?:is the|was the|is|was) ?(?:performance) ?(?:of) ?([a-z0-9\s&]+) ?(?:in |for|of) ?(?:\d{2,4}|)',
            r'(?:how) ?(?:is|) ?([a-z0-9\s&]+) ?(?:is performing|doing)',
            r'(?:how much|how) ?(?:is the|was the|is|was) ?(?:(?:detailed|) ?swot (?:analysis|reports?|details?)|financial (?:analysis|reports?|details?)|(?:detailed) ?analysis reports?|detailed informations?|details|reports|results|informations?|strategies|global spendings?|ict spendings?|revenue) ?(?:of|for) ?([a-z0-9\s&]+) ?(?:of|for|) ?(?:(?:this|previous|past|last to last|last) ?years?|\d{4})',
            r'(?:what) ?(?:are the|is the|are|is) ?(?:(?:detailed|) ?swot (?:analysis|reports?|details?)|financial (?:analysis|reports?|details?)|(?:detailed) ?analysis reports?|detailed informations?|details|reports|results|informations?|strategies|global spendings?|ict spendings?) ?(?:of|for|) ?([a-z0-9\s&]+) ?(?:(?:this|previous|past|) ?year|) ?(?:\d{4}|)',
            r'(?:what) ?(?:are the|is the|are|is) ?([a-z0-9\s&]+) ?(?:(?:detailed|) ?swot (?:analysis|reports?|details?)|financial (?:analysis|reports?|details?)|(?:detailed) ?analysis reports?|detailed informations?|details|reports|results|informations?|strategies|global spendings?|ict spendings?) ?(?:of|for|) ?(?:(?:this|previous|past|) ?year) ?(?:\d{4}|)',
            r'(?:give|show|tell|list|provide) ?(?:the) ?([a-z0-9\s&]+) ?(?:(?:detailed) ?swot (?:analysis|reports?|details?)|financial (?:analysis|reports?|details?)|(?:detailed|) ?analysis reports?|detailed informations?|details|reports|results|informations?) ?(?:for) ?(?:(?:this|last|previous) year)',
            r'(?:can you) ?(?:show|give|provide|list) ?(?:the|me|) ?(?:(?:detailed|) ?swot (?:analysis|reports?|details?)|financial (?:analysis|reports?|details?)|(?:detailed) ?analysis reports?|detailed informations?|details|reports|results|informations?) ?(?:of|for|on) ?([a-z0-9\s&]+)',
            r'(?:do you have) ?(?:(?:detailed|) ?swot (?:analysis|reports?|details?)|financial (?:analysis|reports?|details?)|(?:detailed) ?analysis reports?|detailed informations?|details|reports|results|informations?) ?(?:of|for|on) ?([a-z0-9\s&]+)',


            r'(?:please|plz|) ?(?:give|show|list|provide|tell|define) ?(?:me|me the|the|) ?(?:' + location_info_trigrams + ') ?(?:' + about + ') ?(?:your|the|) ?([a-z0-9\s&]+) ?(?:offices?|branches?) ?(?:worldwide|countrywise|continentwise|worldwide)',
            r'(?:please|plz|) ?(?:give|show|list|provide|tell|define) ?(?:me|me the|the|) ?(?:' + location_info_bigrams + ') ?(?:' + about + ') ?(?:your|the|) ?([a-z0-9\s&]+) ?(?:offices?|branches?) ?(?:worldwide|countrywise|continentwise|worldwide)',
            r'(?:please|plz|) ?(?:give|show|list|provide|tell|define) ?(?:me|me the|the|) ?(?:' + location_info_unigrams + ') ?(?:' + about + ') ?(?:your|the|) ?([a-z0-9\s&]+) ?(?:offices?|branches?) ?(?:worldwide|countrywise|continentwise|worldwide)',
            r'(?:please|plz|) ?(?:give|show|list|provide|tell) ?(?:me|me the|the|me a|a) ?([a-z0-9\s&]+) ?(?:' + location_info_trigrams + ') ?(?:worldwide|countrywise|continentwise|worldwise)',
            r'(?:please|plz|) ?(?:give|show|list|provide|tell) ?(?:me|me the|the|me a|a) ?([a-z0-9\s&]+) ?(?:' + location_info_bigrams + ') ?(?:worldwide|countrywise|continentwise|worldwise)',
            r'(?:please|plz|) ?(?:give|show|list|provide|tell) ?(?:me|me the|the|me a|a) ?([a-z0-9\s&]+) ?(?:' + location_info_unigrams + ') ?(?:worldwide|countrywise|continentwise|worldwise)',
            r'(?:please|plz|) ?(?:give|show|list|provide|tell) ?(?:me|me the|the|me a|a) ?(?:continents?|locations?|areas?|countries) ?(?:list|) ?(?:' + about + ') ?(?:your|the|) ?([a-z0-9\s&]+) ?(?:offices?|branches?|operations?)',
            r'(?:please|plz|) ?(?:give|show|list|provide|tell) ?(?:me|me the|the|me a|a) ?(?:continents?|locations?|areas?|countries) ?(?:list|) ?(?:' + about + ') ?(?:your|the|) ?([a-z0-9\s&]+) ?(?:offices?|branches?|operations?)',
            r'(?:please|plz|) ?(?:give|show|list|provide|tell) ?(?:me|me the|the|me a|a) ?(?:list) ?(?:' + about + ') ?(?:' + location_info_trigrams + ') ?(?:' + about + ') ?(?:your|the|) ?([a-z0-9\s&]+) ?(?:offices?|branches?|operations?)',
            r'(?:please|plz|) ?(?:give|show|list|provide|tell) ?(?:me|me the|the|me a|a) ?(?:list) ?(?:' + about + ') ?(?:' + location_info_bigrams + ') ?(?:' + about + ') ?(?:your|the|) ?([a-z0-9\s&]+) ?(?:offices?|branches?|operations?)',
            r'(?:please|plz|) ?(?:give|show|list|provide|tell) ?(?:me|me the|the|me a|a) ?(?:list) ?(?:' + about + ') ?(?:' + location_info_unigrams + ') ?(?:' + about + ') ?(?:your|the|) ?([a-z0-9\s&]+) ?(?:offices?|branches?|operations?)',
            r'(?:please|plz|) ?(?:give|show|list|provide|tell|define) ?(?:me|me the|the|) ?(?:' + location_info_bigrams + ') ?(?:' + about + ') ?(?:your|the|) ?([a-z0-9\s&]+) ?(?:operations?)',
            r'(?:please|plz|) ?(?:give|show|list|provide|tell|define) ?(?:me|me the|the|) ?(?:' + location_info_unigrams + ') ?(?:' + about + ') ?(?:your|the|) ?([a-z0-9\s&]+) ?(?:operations?)',
            r'(?:please|plz|) ?(?:give|show|list|provide|tell|define) ?(?:me|me the|the|) ?(?:' + location_info_bigrams + ') ?(?:' + about + ') ?(?:your|the|) ?([a-z0-9\s&]+)',
            r'(?:please|plz|) ?(?:give|show|list|provide|tell|define) ?(?:me|me the|the|) ?(?:' + location_info_unigrams + ') ?(?:' + about + ') ?(?:your|the|) ?([a-z0-9\s&]+)',
            r'(?:please|plz|) ?(?:give|show|list|provide|tell|define) ?(?:me|me the|) ?(?:' + about + ') ?(?:different|the|) ?(?:' + location_info_trigrams + ') ?(?:' + about + ') ?(?:your|the|) ?([a-z0-9\s&]+) ?(?:worldwide|countrywise|continentwise|worldwise)',
            r'(?:please|plz|) ?(?:give|show|list|provide|tell|define) ?(?:me|me the|) ?(?:' + about + ') ?(?:different|the|) ?(?:' + location_info_bigrams + ') ?(?:' + about + ') ?(?:your|the|) ?([a-z0-9\s&]+) ?(?:worldwide|countrywise|continentwise|worldwise)',
            r'(?:please|plz|) ?(?:give|show|list|provide|tell|define) ?(?:me|me the|) ?(?:' + about + ') ?(?:different|the|) ?(?:' + location_info_unigrams + ') ?(?:' + about + ') ?(?:your|the|) ?([a-z0-9\s&]+) ?(?:worldwide|countrywise|continentwise|worldwise)',
            r'(?:please|plz|) ?(?:tell) ?(?:me|me the|) ?(?:different|) ?(?:' + location_info_trigrams + ') ?(?:' + about + ') ?(?:your|the|) ?([a-z0-9\s&]+) ?(?:worldwide|countrywise|continentwise|worldwise)',
            r'(?:please|plz|) ?(?:tell) ?(?:me|me the|) ?(?:different|) ?(?:' + location_info_bigrams + ') ?(?:' + about + ') ?(?:your|the|) ?([a-z0-9\s&]+) ?(?:worldwide|countrywise|continentwise|worldwise)',
            r'(?:please|plz|) ?(?:tell) ?(?:me|me the|) ?(?:different|) ?(?:' + location_info_unigrams + ') ?(?:' + about + ') ?(?:your|the|) ?([a-z0-9\s&]+) ?(?:worldwide|countrywise|continentwise|worldwise)'
            r'(?:please|plz|) ?(?:tell) ?(?:me|me the|) ?(?:different|) ?(?:' + location_info_trigrams + ') ?(?:' + about + ') ?(?:your|the|) ?([a-z0-9\s&]+)',
            r'(?:please|plz|) ?(?:tell) ?(?:me|me the|) ?(?:different|) ?(?:' + location_info_bigrams + ') ?(?:' + about + ') ?(?:your|the|) ?([a-z0-9\s&]+)',
            r'(?:please|plz|) ?(?:tell) ?(?:me|me the|) ?(?:different|) ?(?:' + location_info_unigrams + ') ?(?:' + about + ') ?(?:your|the|) ?([a-z0-9\s&]+)',

            r'(?:please|plz|) ?(?:give|show|list|provide|tell|define) ?(?:me|me the|the|) ?(?:' + location_info_trigrams + ') ?(?:served by|operated by|of|worldwide by) ?(?:your|the|) ?([a-z0-9\s&]+) ?(?:worldwide|countrywise|continentwise|worldwise)',
            r'(?:please|plz|) ?(?:give|show|list|provide|tell|define) ?(?:me|me the|the|) ?(?:' + location_info_bigrams + ') ?(?:served by|operated by|of|worldwide by) ?(?:your|the|) ?([a-z0-9\s&]+) ?(?:worldwide|countrywise|continentwise|worldwise)',
            r'(?:please|plz|) ?(?:give|show|list|provide|tell|define) ?(?:me|me the|the|) ?(?:' + location_info_unigrams + ') ?(?:served by|operated by|of|worldwide by) ?(?:your|the|) ?([a-z0-9\s&]+) ?(?:worldwide|countrywise|continentwise|worldwise)',

            r'(?:please|plz|) ?(?:give|show|list|provide|tell|define) ?(?:me|me the|the|) ?(?:' + location_info_trigrams + ') ?(?:served by|operated by|of|worldwide by) ?(?:your|the|) ?([a-z0-9\s&]+)',
            r'(?:please|plz|) ?(?:give|show|list|provide|tell|define) ?(?:me|me the|the|) ?(?:' + location_info_bigrams + ') ?(?:served by|operated by|of|worldwide by) ?(?:your|the|) ?([a-z0-9\s&]+)',
            r'(?:please|plz|) ?(?:give|show|list|provide|tell|define) ?(?:me|me the|the|) ?(?:' + location_info_unigrams + ') ?(?:served by|operated by|of|worldwide by) ?(?:your|the|) ?([a-z0-9\s&]+)',
            r'(?:what) ?(?:are|were) ?(?:the|) ?(?:different|major|major operational|) ?(?:' + location_info_trigrams + ') ?(?:served by|operated by|of|worldwide by) ?(?:your|the|) ?([a-z0-9\s&]+) ?(?:worldwide|countrywise|continentwise|worldwise)',
            r'(?:what) ?(?:are|were) ?(?:the|) ?(?:different|major|major operational|) ?(?:' + location_info_bigrams + ') ?(?:served by|operated by|of|worldwide by) ?(?:your|the|) ?([a-z0-9\s&]+) ?(?:worldwide|countrywise|continentwise|worldwise)',
            r'(?:what) ?(?:are|were) ?(?:the|) ?(?:different|major|major operational|) ?(?:' + location_info_unigrams + ') ?(?:served by|operated by|of|worldwide by) ?(?:your|the|) ?([a-z0-9\s&]+) ?(?:worldwide|countrywise|continentwise|worldwise)',
            r'(?:what) ?(?:are|were) ?(?:the|) ?(?:different|major|major operational|) ?(?:' + location_info_trigrams + ') ?(?:served by|operated by|of|worldwide by) ?(?:your|the|) ?([a-z0-9\s&]+)',
            r'(?:what) ?(?:are|were) ?(?:the|) ?(?:different|major|major operational|) ?(?:' + location_info_bigrams + ') ?(?:served by|operated by|of|worldwide by) ?(?:your|the|) ?([a-z0-9\s&]+)',
            r'(?:what) ?(?:are|were) ?(?:the|) ?(?:different|major|major operational|) ?(?:' + location_info_unigrams + ') ?(?:served by|operated by|of|worldwide by) ?(?:your|the|) ?([a-z0-9\s&]+)',
            r'(?:what) ?(?:is|was|are|were) ?(?:the|) ?([a-z0-9\s&]+) ?(?:presence) ?(?:over the globe|worldwide)',
            r'(?:where) ?(?:was|is|are|were) ?(?:the|) ?([a-z0-9\s&]+) ?(?:located|location|offices worldwide|situated worldwide|situated)',
            r'(?:where) ?(?:the|) ?([a-z0-9\s&]+) ?(?:was|is|are) ?(?:located|location|offices worldwide|situated worldwide|situated)',
            r'(?:in which) ?(?:other|) ?(?:' + location_info_trigrams + ') ?(?:your|the|do the|) ?([a-z0-9\s&]+) ?(?:served|serves?|operates?|works?)',
            r'(?:in which) ?(?:other|) ?(?:' + location_info_bigrams + ') ?(?:your|the|do the|) ?([a-z0-9\s&]+) ?(?:served|serves?|operates?|works?)',
            r'(?:in which) ?(?:other|) ?(?:' + location_info_unigrams + ') ?(?:your|the|do the|) ?([a-z0-9\s&]+) ?(?:served|serves?|operates?|works?)',
            r'(?:give|show|list|provide|tell|define|state) ?(?:the|) ?(?:' + location_info_trigrams + ') ?(?:in which) ?(?:your|the|) ?([a-z0-9\s&]+) ?(?:served|serves|operates?|works?)',
            r'(?:give|show|list|provide|tell|define|state) ?(?:the|) ?(?:' + location_info_bigrams + ') ?(?:in which) ?(?:your|the|) ?([a-z0-9\s&]+) ?(?:served|serves|operates?|works?)',
            r'(?:give|show|list|provide|tell|define|state) ?(?:the|) ?(?:' + location_info_unigrams + ') ?(?:in which) ?(?:your|the|) ?([a-z0-9\s&]+) ?(?:served|serves|operates?|works?)',
            r'(?:which) ?(?:' + location_info_trigrams + ') ?(?:are|were|is|was) ?(?:served by|operated by) ?(?:your|the) ?([a-z0-9\s&]+)',
            r'(?:which) ?(?:' + location_info_bigrams + ') ?(?:are|were|is|was) ?(?:served by|operated by) ?(?:your|the) ?([a-z0-9\s&]+)',
            r'(?:which) ?(?:' + location_info_unigrams + ') ?(?:are|were|is|was) ?(?:served by|operated by) ?(?:your|the) ?([a-z0-9\s&]+)',
            r'(?:please|plz|) ?(?:give|show|list|provide|tell) ?(?:me|me the|the|me a|a) ?([a-z0-9\s&]+) ?(?:' + location_info_trigrams + ')',
            r'(?:please|plz|) ?(?:give|show|list|provide|tell) ?(?:me|me the|the|me a|a) ?([a-z0-9\s&]+) ?(?:' + location_info_bigrams + ')',
            r'(?:please|plz|) ?(?:give|show|list|provide|tell) ?(?:me|me the|the|me a|a) ?([a-z0-9\s&]+) ?(?:' + location_info_unigrams + ')',
            r'(?:' + location_info_trigrams + ') ?(?:list of) ?(?:the|your|) ?([a-z0-9\s&]+) ?(?:offices?|branches?|operations?)',
            r'(?:' + location_info_bigrams + ') ?(?:list of) ?(?:the|your|) ?([a-z0-9\s&]+) ?(?:offices?|branches?|operations?)',
            r'(?:' + location_info_unigrams + ') ?(?:list of) ?(?:the|your|) ?([a-z0-9\s&]+) ?(?:offices?|branches?|operations?)',

            r'(?:show me the|show the|show|give me the|list|provide me the|tell me the|give|provide|give the|provide the) ?(?:internal budget|external budget) ?(?:of the|for the|of|for) ?([a-z0-9\s&]+) (?:for the|for) ?(?:(?:current|last|previous) year)',
            r'(?:show me the|show the|show|give me the|list|provide me the|tell me the|give|provide|give the|provide the) ?(?:details|ict details?|ict spendings?|ict expenditures?) ?(?:about|of|for) ?(?:internal budget|external budget|hardware|network and communications?|security under hardware|servers|desktop laptop thin client) ?(?:of the|for the|of|for) ?([a-z0-9\s&]+) ?(?:for the|for) ?(?:this year|\d{4})',
            r'(?:show me the|show the|show|give me the|list|provide me the|tell me the|give|provide|give the|provide the) ?(?:details|ict details?|ict spendings?|ict expenditures?) ?(?:about|of|for) ?(?:internal budget|external budget|hardware|network and communications?|security under hardware|servers|desktop laptop thin client) ?(?:of the|for the|of|for) ?([a-z0-9\s&]+) ?(?:for the year|for the|for) ?(?:last year|previous year|current year|\d{4})',
            r'(?:show me the|show the|show|give me the|list|provide me the|tell me the|give|provide|give the|provide the) ?(?:details|ict details?|ict spendings?|ict expenditures?) ?(?:about|of|for) ?(?:internal budget|external budget|hardware|network and communications?|security under hardware|servers|desktop laptop thin client) ?(?:of hte|for the|of|for) ?([a-z0-9\s&]+)',
            r'(?:show me the|show the|show|give me the|list|provide me the|tell me the|give|provide|give the|provide the) ?(?:details|ict details|ict spendings?|ict expenditures?) ?(?:about|of|for) ?(?:internal budget|external budget|hardware|network and communications?|security under hardware|servers|desktop laptop thin client) ?(?:of the|for the|of|for) ?([a-z0-9\s&]+)',
            r'(?:show me the|show the|show|give me the|list|provide me the|tell me the|give|provide|give the|provide the) ?(?:internal budget|external budget) ?(?:for the|for) ?(?:(?:current|last|previous) year) ?(?:of the|for the|of|for) ?([a-z0-9\s&]+)',
            r'(?:show me the|show the|show|give me the|list|provide me the|tell me the|give|provide|give the|provide the) ?(?:internal budget|external budget|hardware|network and communications?|security under hardware|servers|desktop laptop thin client) ?(?:of hte|for the|of|for) ?([a-z0-9\s&]+)',
            r'(?:please|plz|) ?(?:give|show|list|provide|tell) ?(?:me|me the|the|me a|a|) ?(?:short|brief|something|basics?|some info|some information|) ?(?:about|regarding) ?([a-z0-9\s&]+)',
            r'(?:show|give|provide|list) ?(?:the|me|) ?([a-z0-9\s&]+) ?(?:swot (?:analysis|reports?|details?)|financial (?:analysis|reports?|details?)|analysis reports?|details|reports|results)',
        ]
        # self.company_patterns =[
        #
        #     r'(?:what|how) ?(?:the|) ?(?:' + report_unigrams + ') ?(?:is|are) ?(?:' + implement + ') ?(?:in|with|) ?([a-z0-9\s&]+)',
        #     r'(?:what|how) ?(?:is|are) ?(?:the|) ?([a-z0-9\s&]+) ?(?:' + report_unigrams + ')',
        #     r'(?:what|how) ?(?:much|big|huge|) ?(?:is|was|are) ?(?:the|) ?(?:' + money + ') ?(?:of) ?([a-z0-9\s&]+) ?(?:in|this|coming|past|previous|last)',
        #     r'(?:what|how) ?(?:is|are) ?(?:the|) ?([a-z0-9\s&]+) ?(?:performing|performance|doing)',
        #     r'(?:what|how) ?(?:the|) ?([a-z0-9\s&]+) ?(?:is|are) ?(?:performing|performance|doing)',
        #     r'(?:what|how) ?(?:is|are) ?(?:the|) ?(?:performing|performance|doing) ?(?:' + about + ') ?([a-z0-9\s&]+) ?',
        #
        #     r'(?:' + show + ') ?(?:me the|the|me|) ?(?:in|with|) ?(?:' + detailed + '|) ?([a-z0-9\s&]+) ?(?:swot analysis reports?)',
        #     r'(?:' + show + ') ?(?:me the|the|me|) ?(?:in|with|) ?(?:' + detailed + '|) ?([a-z0-9\s&]+) ?(?:' + report_bigrams + ')',
        #
        #     r'(?:' + show + ') ?(?:me the|the|me|) ?(?:in|with|) ?(?:' + detailed + '|) ?(?:' + report_unigrams + ') ?(?:' + about + ') ?([a-z0-9\s&]+)',
        #
        #     r'(?:' + show + ') ?(?:me the|the|me) ?(?:details?) ?(?:' + about + ') ?([a-z0-9\s&]+)',
        #     r'(?:' + show + ') ?(?:me the|the|me|) ?(?:in|with|) ?(?:' + detailed + '|) ?(?:analysis reports?|swot analysis) ?(?:' + about + ') ?([a-z0-9\s&]+)',
        #     r'(?:' + show + ') ?(?:me the|the|me|) ?(?:in|with|) ?(?:' + detailed + '|) ?([a-z0-9\s&]+) ?(?:' + report_unigrams + ')',
        #     r'(?:' + show + ') ?(?:me the|the|me) ?(?:' + detailed + '|) ?(?:' + report_unigrams + ') ?(?:' + about + ') ([a-z0-9\s&]+)',
        #     r'(?:' + show + ') ?(?:me the|the|me|) ?([a-z0-9\s&]+) ?(?:' + report_bigrams + ')',
        #     r'(?:' + show + ') ?(?:me the|the|me|) ?([a-z0-9\s&]+) ?(?:' + report_unigrams + ')',
        #     r'(?:do) ?(?:you) ?(?:have) ?(?:information|details|info) ?(?:' + about + ') ?(?:' + report_unigrams + '|) ?(?:' + about + '|) ?([a-z0-9\s&]+)',
        #
        #     r'(?:' + detailed + '|) ?(?:' + report_unigrams + ') ?(?:' + about + ') ([a-z0-9\s&]+)',
        #     r'(?: ' + report_bigrams + ') ?(?:' + about + ') ?([a-z0-9\s&]+)',
        #
        #     r'([a-z0-9\s&]+) ?(?:' + detailed + '|) ?(?:' + report_bigrams + ')',
        #     r'([a-z0-9\s&]+) ?(?:' + detailed + '|) ?(?:' + report_unigrams + ')',
        #     r'([a-z0-9\s&]+) ?(?:' + report_bigrams + ')',
        #     r'(?:' + report_unigrams + ') ?(?:' + about + '|) ?([a-z0-9\s&]+)'

        # ]
        self.person_patterns = [
            r'(?:i heard something) ?(?:about|regarding) ?([a-z0-9\s&]+) ?(?:in news) ?(?:can you|will you|will you please|please) ?(?:' + show + ') ?(?:me|me the|) ?(?:' + person_info_trigrams + ')',
            r'(?:i heard something) ?(?:about|regarding) ?([a-z0-9\s&]+) ?(?:in news) ?(?:can you|will you|will you please|please) ?(?:' + show + ') ?(?:me|me the|) ?(?:' + person_info_bigrams + ')',
            r'(?:i heard something) ?(?:about|regarding) ?([a-z0-9\s&]+) ?(?:in news) ?(?:can you|will you|will you please|please) ?(?:' + show + ') ?(?:me|me the|) ?(?:' + person_info_unigrams + ')',
            r'(?:what) ?(?:are|was|is) ([a-z0-9\s&]+) (?:greatest|basic) ?(?:' + person_info_trigrams + ')',
            r'(?:what) ?(?:are|was|is) ([a-z0-9\s&]+) (?:greatest|basic) ?(?:' + person_info_bigrams + ')',
            r'(?:what) ?(?:are|was|is) ([a-z0-9\s&]+) (?:greatest|basic) ?(?:' + person_info_unigrams + ')',
            r'(?:what) ?(?:are|was|is) ([a-z0-9\s&]+) (?:' + person_info_trigrams + ')',
            r'(?:what) ?(?:are|was|is) ([a-z0-9\s&]+) (?:' + person_info_bigrams + ')',
            r'(?:what) ?(?:are|was|is) ([a-z0-9\s&]+) (?:' + person_info_unigrams + ')',
            r'(?:i want to know|i want|want to know|i want to look at|i want to see|i need) ?([a-z0-9\s&]+) (?:' + person_info_trigrams + ')',
            r'(?:i want to know|i want|want to know|i want to look at|i want to see|i need) ?([a-z0-9\s&]+) (?:' + person_info_bigrams + ')',
            r'(?:i want to know|i want|want to know|i want to look at|i want to see|i need) ?([a-z0-9\s&]+) (?:' + person_info_unigrams + ')',
            r'(?:can you|will you|will you please|please|) ?(?:tell|' + show + ') ?(?:me|me the) ?(?:short|brief|some|a|) (?:' + person_info_trigrams + ') (?:' + about + ') ?([a-z0-9\s&]+)',
            r'(?:can you|will you|will you please|please|) ?(?:tell|' + show + ') ?(?:me|me the) ?(?:short|brief|some|a|) (?:' + person_info_bigrams + ') (?:' + about + ') ?([a-z0-9\s&]+)',
            r'(?:can you|will you|will you please|please|) ?(?:tell|' + show + ') ?(?:me|me the) ?(?:short|brief|some|a|) (?:' + person_info_unigrams + ') (?:' + about + ') ?([a-z0-9\s&]+)',
            r'(?:can you|will you|will you please|please|) ?(?:tell|' + show + ') ?(?:me|me the) ?(?:short|brief|some|a|) ?([a-z0-9\s&]+) (?:' + person_info_trigrams + ')',
            r'(?:can you|will you|will you please|please|) ?(?:tell|' + show + ') ?(?:me|me the) ?(?:short|brief|some|a|) ?([a-z0-9\s&]+) (?:' + person_info_bigrams + ')',
            r'(?:can you|will you|will you please|please|) ?(?:tell|' + show + ') ?(?:me|me the) ?(?:short|brief|some|a|) ?([a-z0-9\s&]+) (?:' + person_info_unigrams + ')',
            r'(?:please|) ?(?:give|show|list|provide|tell) ?(?:me|me the|the|me a|a|) ?(?:short|brief|something|basic|some info|some information|) ?(?:about|regarding) ?([a-z0-9\s&]+)',
            r'(?:do you have) ?(?:' + detailed + '|) (?:' + person_info_trigrams + ') ?(?:' + about + ') ?([a-z0-9\s&]+)'
        ]
        self.person1_company2_patterns = [
            r'(?:i want to know|i want|want to know|i want to look at|i want to see|i need) ?(?:short|brief|) ?(?:' + person_info_trigrams + ') ?(?:of previous experience|) (?:' + about + ') ?([a-z0-9\s&]+) (?:of|from) ?([a-z0-9\s&]+)',
            r'(?:i want to know|i want|want to know|i want to look at|i want to see|i need) ?(?:short|brief|) ?(?:' + person_info_bigrams + ') ?(?:of previous experience|) (?:' + about + ') ?([a-z0-9\s&]+) (?:of|from) ?([a-z0-9\s&]+)',
            r'(?:i want to know|i want|want to know|i want to look at|i want to see|i need) ?(?:short|brief|) ?(?:' + person_info_unigrams + ') ?(?:of previous experience|) (?:' + about + ') ?([a-z0-9\s&]+) (?:of|from) ?([a-z0-9\s&]+)',
            r'(?:can you|will you|will you please|please|) ?(?:tell|' + show + ') ?(?:me|me the) ?(?:short|brief|some|a|) ?(?:' + person_info_trigrams + ') (?:' + about + ') ?(?:previous experience of|) ?([a-z0-9\s&]+) (?:of|from) ?([a-z0-9\s&]+)',
            r'(?:can you|will you|will you please|please|) ?(?:tell|' + show + ') ?(?:me|me the) ?(?:short|brief|some|a|) ?(?:' + person_info_bigrams + ') (?:' + about + ') ?(?:previous experience of|) ?([a-z0-9\s&]+) (?:of|from) ?([a-z0-9\s&]+)',
            r'(?:can you|will you|will you please|please|) ?(?:tell|' + show + ') ?(?:me|me the) ?(?:short|brief|some|a|) ?(?:' + person_info_unigrams + ') (?:' + about + ') ?(?:previous experience of|) ?([a-z0-9\s&]+) (?:of|from) ?([a-z0-9\s&]+)',
            r'(?:can you|will you|will you please|please|) ?(?:tell|' + show + ') ?(?:me|me the) ?(?:' + about + ') ?([a-z0-9\s&]+) (?:of|from) ?([a-z0-9\s&]+)',
            r'(?:' + show + ') ?(?:short|brief|) ?(?:' + person_info_trigrams + ') (?:' + about + ') ?([a-z0-9\s&]+) (?:of|from) ?([a-z0-9\s&]+)',
            r'(?:' + show + ') ?(?:short|brief|) ?(?:' + person_info_unigrams + ') (?:' + about + ') ?([a-z0-9\s&]+) (?:of|from) ?([a-z0-9\s&]+)',
            r'(?:' + show + ') ?(?:short|brief|) ?(?:' + person_info_bigrams + ') (?:' + about + ') ?([a-z0-9\s&]+) (?:of|from) ?([a-z0-9\s&]+)',
            r'(?:who) ?(?:is) ?([a-z0-9\s&]+) (?:from) ?([a-z0-9\s&]+)',
            r'(?:where|how) ?(?:long|) ?([a-z0-9\s&]+) ?(?:is|was) ?(?:working before joining|working|before joining) ?(?:to|for|at) ?([a-z0-9\s&]+)',
            r'(?:where|how) ?(?:is|was) ?([a-z0-9\s&]+) ?(?:working before joining|working|before joining) ?(?:to|for|at) ?([a-z0-9\s&]+)',
            r'(?:at|) ?(?:which|what) ?(position|designation) ?([a-z0-9\s&]+) ?(?:is|was) ?(?:working before joining|working|before joining) ?(?:to|for|at) ?([a-z0-9\s&]+)'
            ]
        self.company1_person2_patterns = []
        self.patterns = []
        self.patterns.extend(self.person1_company2_patterns)
        self.patterns.extend(self.company_patterns)
        self.patterns.extend(self.person_patterns)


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

    # def checkMatch(self, match):
    #     try:
    #         flag = True
    #         match = match.strip()
    #         match = match + ' '
    #         if match.startswith(tuple(self.stopwords_with_space)):
    #             flag = False
    #     except Exception as e:
    #         print "\n Error in checkMatch : ", traceback.format_exc()
    #     return flag

    # def postProcessing(self, match):
    #     try:
    #         output = ""
    #         output = match
    #         match = match.strip()
    #         match = match.split()
    #         if match and match[-1] in self.stopwords:
    #             output = " ".join(match[:-1])
    #     except Exception as e:
    #         print "\n Error in postProcessing : ", traceback.format_exc()
    #     return output

    def checkPersonName(self, person = ""):
        try:
            tmp_list = []
            tmp_list = person.split()
            if tmp_list and len(tmp_list) > 3:
                person = ""
        except Exception as e:
            print "\n Error in checkPersonName : ", traceback.format_exc()
        return person

    def checkDbpediaCompanyName(self,output_dict, company = ""):
        try:
            flag = False
            output_list = []
            output_list = check_company_name(company, search_type = "Company")
            if output_list:
                output_dict["company"] = company.lower().strip()
                # if output_dict and "company" in output_dict and output_dict["company"]:
                flag = True
        except Exception as e:
            print "\n Error in checkDbpediaCompanyName : ", traceback.format_exc()
        return flag, output_dict

    def checkBlacklist(self, name = ""):
        try:
            if self.stemmer.stem(name) in self.blacklist_attr:
                name = ""
        except Exception as e:
            print "\n Error in checkBlacklist : ", traceback.format_exc()
        return name

    def run(self, query):
        try:
            mapper = {}
            
            person_comp = ("", "")
            company = ""
            person = ""
            print "\n query : ", query
            output_dict = {}
            output_list = []
            query = self.cleanQuery(query)
            match = ""
            for pattern in self.patterns:
                if self.debug:
                    print "="*50
                    print pattern
                    print "="*50
                match = re.search(pattern, query)
                # if pattern == "(?:what) ?(?:was the|was) ?(?:total revenue|net income|operating income|gross profit|cost of revenue|income before tax|income after tax) ?(?:of|for) ?([a-z0-9\s&]+) ?(?:in the|in) ?(?:past|last) ?(?:(?:first|1st|second|2nd|third|3rd|forth|4th|recent|q1|q2|q3|q4|\d) ?quarters?|q1|q2|q3|q4) ?(?:of|) ?(?:2015|last year|previous year|\d{4}|)":
                    # print "\n query : ", query
                    # print "\n matched items : ", match.group()
                # raw_input("######")
                if match:
                    # print match.group(1)
                    # raw_input("-----")
                    if pattern in self.company_patterns:
                        print "\n inside company_patterns : "
                        company = match.group(1).strip()
                        print "\n match 1: ", match.group(1)
                        # break #<------
                        company = self.checkBlacklist(company)
                        if company:
                            person_comp = self.obj_person_company_classifier.run("tell me about " + company) #<----
                            if person_comp and person_comp[1]:
                                output_dict["company"] = person_comp[1].lower().strip()
                                break
                            # else:
                            #     flag, output_dict = self.checkDbpediaCompanyName(output_dict, company.lower().strip())
                            #     if flag:
                            #         break
                        else:
                            continue
                    elif pattern in self.person1_company2_patterns:
                        print "\n inside person1_company2_patterns : "
                        person = match.group(1).strip()
                        person = self.checkBlacklist(person)
                        company = match.group(2).strip()
                        company = self.checkBlacklist(company)
                        if person and company:
                            print "matched pattern : ", pattern
                            print "\n match 1: ", match.group(1)
                            print "\n match 1: ", match.group(2)
                            person_comp = self.obj_person_company_classifier.run("tell me about " + person + " of " + company) #<----
                            if person_comp and person_comp[0]:
                                output_dict["person"] = person_comp[0].lower().strip()
                                if person_comp[1]:
                                    output_dict["company"] = person_comp[1].lower().strip()
                                    break
                                # else:
                                #     flag, output_dict = self.checkDbpediaCompanyName(output_dict, company.lower().strip())
                                #     if flag:
                                #         break
                        else:
                            continue
                    elif pattern in self.company1_person2_patterns:
                        print "\n inside company1_person2_patterns : "
                        company = match.group(1).strip()
                        person = match.group(2).strip()
                        person = self.checkBlacklist(person)
                        company = self.checkBlacklist(company)
                        if person and company:
                            print "\n match 1: ", match.group(2)
                            print "\n match 1: ", match.group(1)
                            person_comp = self.obj_person_company_classifier.run("tell me about " + person + " of " + company)
                            if person_comp and person_comp[0]:
                                output_dict["person"] = person_comp[0].lower().strip()
                                if person_comp[1]:
                                    output_dict["company"] = person_comp[1].lower().strip()
                                    break
                                # else:
                                #     flag, output_dict = self.checkDbpediaCompanyName(output_dict, company.lower().strip())
                                #     if flag:
                                #         break
                        else:
                            continue
                    elif pattern in self.person_patterns:
                        print "\n inside person_patterns : "
                        print "\n match 1: ", match.group(1)
                        person = match.group(1).strip()
                        person = self.checkBlacklist(person)
                        if person:
                            person_comp = self.obj_person_company_classifier.run("tell me about " + person)
                            print "person_comp : ",person_comp
                            if person_comp and person_comp[0]:
                                output_dict["person"] = person_comp[0].lower().strip()
                                break
                        else:
                            continue
            # if not send_flag or not match:
                # output_dict = {}
            if not match:
                output_dict = {}

            output_dict = dict((k, v) for k, v in output_dict.iteritems() if v)
            if not output_dict:
                output_dict = self.preposition_ner_obj.main(query)
                output_dict = dict((k, v) for k, v in output_dict.iteritems() if v)
                print "\n output dict from prep ner : ", output_dict
                #call preposition
        except Exception as e:
            print "\n Error in run : ", traceback.format_exc()
        print "\n final output dict : ", output_dict
        return output_dict

if __name__ == '__main__':
    queries = [
                    "tell me about dolce & gabbana",
                    "what can you tell me about dolce & gabbana",
                    "tell me about carlsberg",
                    "tell about carlsberg",
                    "do you have information of carlsberg",
                    "tell me something about carlsberg",
                    "tell me about mark zuckerberg",
                    "tell about mark zuckerberg",
                    "do you have information of carlsberg",
                    "tell me something about mark zuckerberg",
                    "can you give me family details of mark zuckerberg from carlsberg",
                    "show ict details about hardware of oracle.",
                    "show details about network and communications of oracle.",
                    "show details about security under hardware of oracle.",
                    "show details about servers of oracle.",
                    "show details about desktop laptop thin client of oracle",
                    #
                    "show internal budget of oracle",
                    "show external budget of oracle",
                    "show details about hardware of oracle for last year.",
                    "show details about hardware of oracle for this year.",
                    "show details about hardware of oracle for 2019.",

                    "show details about hardware of oracle.",
                    "show details about network and communications of oracle.",
                    "show details about security under hardware of oracle.",
                    "show details about servers of oracle.",
                    "show details about desktop laptop thin client of oracle.",

                    "show internal budget of oracle for the current year.",
                    "show internal budget of oracle for the last year.",
                    "show internal budget of oracle for the previous year.",
                    "show external budget of oracle for previous year.",
                    "show external budget of oracle for last year.",
                    "show external budget of oracle for current year.",
                    "show me the external budget of oracle for the current year",

                    "show internal budget for the current year of oracle.",
                    "show internal budget for the last year of oracle.",
                    "show internal budget for the previous year of oracle.",
                    "show external budget for previous year of oracle.",
                    "show external budget for last year of oracle.",
                    "show external budget for current year of oracle.",
                    "show me the external budget for the current year of oracle.",

                    "please list the oracle's locations",
                    "list the oracle offices worldwide.",
                    "give the continent list of the oracle operations.",
                    "list the continent of the oracle operations.",
                    "please list the oracle's locations.",
                    "list the oracle offices worldwide.",
                    "give the continent list of the oracle operations.",
                    "list the continent of the oracle operations.",
                    "give a list of countries and continent of your oracle operations.",
                    "continent list of the oracle operations.",
                    "List the major operational cities of the oracle worldwide.",

                    "in which countries your oracle operates.",
                    "in which continent do the oracle works.",
                    "in which other countries your oracle operates.",
                    "which countries are served by your oracle.",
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

                    "what are the different geographical area served by your oracle.",
                    "what are the different countries served by your oracle.",
                    "what is the oracle presence over the globe.",
                    "what are the different geographical area served by your oracle.",
                    "what are the different countries served by your oracle.",
                    "What are the major locations of the oracle worldwide.",
                    "What are the major operational cities worldwide by the oracle",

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

                    "give the location of your oracle offices countrywise.",
                    "give the oracle presence details worldwide.",
                    "give the continent list of the oracle operations.",
                    "give a list of countries and continent of your oracle operations.",
                    "give the countrywise presence of oracle.",
                    "give the location of your oracle offices country-wise.",
                    "give the oracle presence details worldwide.",
                    "give the continent list of the oracle operations.",
                    "give a list of countries and continent of your oracle operations.",

                    "give the continent list of the oracle operations.",
                    "list the oracle offices worldwide",            "please list the oracle's locations.",
                    "list the oracle offices worldwide.",
                    "give the continent list of the oracle operations.",
                    "list the continent of the oracle operations.",
                    "give a list of countries and continent of your oracle operations.",
                    "continent list of the oracle operations.",
                    "List the major operational cities of the oracle worldwide.",

                    "in which countries your oracle operates.",
                    "in which continent do the oracle works.",
                    "in which other countries your oracle operates.",
                    "which countries are served by your oracle.",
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
                "do you have information on strategies of genpact global",
# #------
#                 "show the exl light systems swot analysis",
#                 "Show me detailed swot analysis for Oracle systems",
#                 "show microsoft light systems swot analysis",
#                 "show the exl light systems swot analysis",
#                 "Show me swot analysis for Oracle",
#                 "show microsoft analysis swot analysis",
#
#                 "Give me swot analysis of exl light systems",
#                 "Give me swot analysis of Mircosoft light systems",
#                 "Give me detailed swot analysis for Mircosoft light systems",
#                 "Give me swot analysis of exl light systems",
#                 "Give me swot analysis of Mircosoft",
#                 "Give me exhaustive swot analysis for Mircosoft",
#                 "give the microsoft swot analysis report for 2015",
#
#                 "show the exl light systems swot",
#                 "Show me detailed swot for Oracle systems",
#                 "show microsoft light systems swot",
#                 "show the exl light systems swot",
#                 "Show me swot for Oracle",
#                 "show microsoft analysis swot",
#
#                 "Give me swot of exl light systems",
#                 "Give me swot of Mircosoft light systems",
#                 "Give me detailed swot for Mircosoft light systems",
#                 "Give me swot of exl light systems",
#                 "Give me swot of Mircosoft",
#                 "Give me exhaustive swot for Mircosoft",
#                 "give the microsoft swot report for 2015",
#
#                 "Can you show me information for Oracle systems",
#                 "Can you show me information for Oracle",
#
#                 "do you have information of genpact global",
#                 "do you have information on strategies of genpact global",
#
#                 "swot analysis for micosoft",
#                 "swot analysis of microsoft",
#
#                 "microsoft light systems analysis report",
#                 "analysis report of inmarsat india",
#                 "microsoft analysis report",
#
#                 "i want to see results for microsoft",
#                 "results for microsoft",
            ]
    obj = CompanyExtractor()
    query_no = 0
    for query in queries:
        query_no += 1
        print "query : ",query_no,". ",query
        result = obj.run(query)
        print "result name : ",result
        # if not result:
            # print query
        print "query : ",query_no,". ",query
        raw_input("---")

# swot_keys = ["swot", "strength", "security", "threat", "opportunity", "weaknesses", "weak", "deficiency"]
# finance_keys = ["financial", "finance", "year", "annual", "annually", "quarter", "quarterly", "IAT", "Revenue", "IBT", "Net", "Overall", "Income", "earning"]
# ict_keys = ["ict", "spendings", "expenditure"]
# tmp = [ "reports", "analysis", "information", "results", "strategy", "year", "data", "analytic", "analyse", "details"]
# people_keys = []
