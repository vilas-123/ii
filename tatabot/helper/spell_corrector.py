from nltk.tokenize import word_tokenize
from enchant.tokenize import EmailFilter, URLFilter
from enchant.checker import SpellChecker
# from helper.bing_spell import BingSpellChecker
import gearman
import string
import json
import re

class SpellCorrector():

    def __init__(self):
        self.config = json.load(open("./web/config.json"))
        self.identifier = SpellChecker("en_US",filters=[EmailFilter,URLFilter])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.swot_keys, self.finance_keys, self.ict_keys, self.people_keys, self.overview_keys, self.recent_dev_keys ,self.abb_keys,self.normalizer_keys, self.research_keys, self.region_mapping_keys, self.country_names_keys, self.heatmap_keys= self.keywords()
        self.keywords_dicts = [self.swot_keys, self.finance_keys, self.ict_keys, self.overview_keys, self.recent_dev_keys,self.people_keys,self.abb_keys,self.research_keys, self.region_mapping_keys, self.country_names_keys, self.heatmap_keys]

    def keywords(self):
        swot_keys = json.load(open("tatabot/helper/swot_spell_keys.json",'r'))
        finance_keys = json.load(open("tatabot/helper/finance_spell_keys.json",'r'))
        ict_keys = json.load(open("tatabot/helper/ict_spell_keys.json",'r'))
        people_keys = json.load(open("tatabot/helper/person_spell_keys.json", "r"))
        overview_keys = json.load(open("tatabot/helper/overview_spell_keys.json", "r"))
        recnt_dev_keys = json.load(open('tatabot/helper/recent_dev_spell_keys.json','r'))
        abb_keys = json.load(open('tatabot/helper/abb_spell_keys.json','r'))
        normalizer_keys = json.load(open('tatabot/helper/normalizer_keys.json','r'))
        research_keys = json.load(open('tatabot/helper/research_spell_keys.json','r'))
        region_mapping_keys = json.load(open('geographic/tata_region_mapping.json','r'))
        country_names_keys = json.load(open('geographic/country_db.json','r'))["country"]
        heatmap_keys = {"heatmap":["sfdc","ucc","iot","gsip","izo","wan","ucaas","ghcc","hosting","mss","move","mmx","ethernet","gvpn","internet"]}
        return swot_keys,finance_keys,ict_keys,people_keys,overview_keys,recnt_dev_keys,abb_keys,normalizer_keys,research_keys,region_mapping_keys,country_names_keys,heatmap_keys

    def map_keyword(self,word):
        possibilities = sum((list(filter(None,map(lambda keywords_dicts: (list(filter(None,(list(map(lambda key_value: word if word.strip().lower() == key_value[0].lower() or word.strip().lower() in key_value[1] else "",keywords_dicts.iteritems())))))) ,self.keywords_dicts)))),[])
        keyword = possibilities[0] if possibilities else self.suggestion(word)
        return (word,keyword)

    def suggestion(self,word):
        suggestions = self.identifier.suggest(word)
        possibilities = []
        for sgt_word in suggestions: possibilities.extend(sum((list(filter(None,map(lambda keywords_dicts: (list(filter(None,(list(map(lambda key_value: sgt_word if sgt_word.strip().lower() == key_value[0].lower() or sgt_word in key_value[1] else "",keywords_dicts.iteritems())))))) ,self.keywords_dicts)))),[]))
        suggested_word = possibilities[0] if possibilities else suggestions[0] if suggestions else word
        return suggested_word

    def swapper(self,misspelled,person_name,company_name):
        company_name = str(company_name).translate(None, string.punctuation).lower().strip()
        comp_name_token = word_tokenize(company_name)
        person_name = str(person_name).translate(None, string.punctuation).lower().strip()
        person_name_token = word_tokenize(person_name)
        swap_misspelled = set(sum([comp_name_token,person_name_token],[]))
        misspelled = (list(set(misspelled).difference(swap_misspelled)))
        return misspelled


    def master(self,query,company_name,person_name):
        # print "---inside spell master with --query--", query,"--comp_nane--", company_name,"--prsn_nane--", person_name
        bing_query = ""
        # query = str(query).replace("'s","").lower()
        try:
            # query = query.translate(None, string.punctuation).lower().strip()
            query = re.sub("\s+", " ",re.sub("[^A-Za-z0-9&\s]", " ",re.sub("\'s", " ", query))).strip()
            bing_request = self.gm_client.submit_job("target_being_spell_check",json.dumps({"query":query}), poll_timeout = 2)
            if bing_request.state == "COMPLETE" : bing_query = bing_request.result
            if not bing_query:
                # word_list = word_tokenize(query)
                word_list = query.split()
                word_list = map(lambda word : self.normalizer_keys[word.lower()] if word.lower() in self.normalizer_keys and self.normalizer_keys[word.lower()] else word, word_list)
                query = " ".join(word_list)
                self.identifier.set_text(query)
                misspelled = map(lambda x : x.word, self.identifier)
                misspelled = self.swapper(misspelled,company_name,person_name)
                suggested_list = map(lambda word: self.map_keyword(word),misspelled) if misspelled else []
                if suggested_list :
                    corct_query = map(lambda word: filter(lambda words_tuple: word == words_tuple[0],suggested_list)[0][-1] if word in misspelled else word , word_list)
                    query = " ".join(corct_query)
            else:
                print "------corrected by bing------"
                query = bing_query
            query = str(query).strip()
        except Exception:
            pass
        return query


if __name__ == '__main__':
    while(True):
        query = raw_input("-----------Query--------")
        print SpellCorrector().master(query,"carlsbergs oracle","Thomas kurian")
        # print SpellCorrector().swapper(["oracl","is","this"],"oracl coraporation","vishwvir, singh")
