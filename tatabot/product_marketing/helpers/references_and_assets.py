############# IMPORTS #############
import re
import json
import numpy as np
import many_stop_words
from nltk import ngrams
from copy import deepcopy
from difflib import SequenceMatcher
##################################


class Ref_Assets():
    
    def __init__(self):
        self.st_words = many_stop_words.get_stop_words()
        self.ref_json = self.readJson()
    
    def readJson(self):
        with open("inputs/existing references.json","r") as json_file:
            existing_references = json.load(json_file)
        return existing_references
    
    def prodRules(self,p_name):
        p_name = re.sub(r'\(.*?\)',"",p_name)
        mp_name = [p_name.lower()]
        
        if "&" in p_name: mp_name.append(p_name.replace(" & " ," and ").lower())
        if "/" in p_name: mp_name.append(p_name.replace(" / " ," and ").lower())
        if "+" in p_name: mp_name.append(p_name.replace(" + " ," and ").lower())
        
        p_name = p_name.replace(" and " ," & ").lower()
        p_name = p_name.replace(" / " ," & ").lower()
        p_name = p_name.replace(" + " ," & ").lower()
        p_name = p_name.replace("-" ,",").lower()
        
        if "," in p_name: p_name = p_name.split(",")
        if not isinstance(p_name,list): p_name = [p_name]
        empat = [(i,x) for i,x in enumerate(p_name) if any([True for c in ["&","and"] if c in x])]
        for (i,x) in empat:
            x = x.lower()
            s_x = x.split(" & ")
            if any([True for l in ["services","service"] if l in s_x[-1]]):
                m_x, suffix = [], ""
                if len(s_x[-1].split())>1 : suffix = str(" ".join(s_x[-1].split()[1:])).strip()
                if suffix:
                    m_x = map(lambda v: str(v +" "+ suffix).lower().strip() ,s_x[:-1])
                m_x.append(s_x[-1].lower())
                s_x = m_x
            if s_x:
                p_name[i] = s_x
        for name in p_name:
            if isinstance(name, list):
                mp_name.extend(name)
            else: mp_name.append(name)
        mp_name = filter(None, map(lambda v:v.lower().strip(),mp_name))    
        # print mp_name
        return mp_name
    
    def costRules(self,q_grams):
        ordered_keys = sorted(q_grams, key=lambda key: q_grams[key],reverse = True)
        cust_names = deepcopy(self.ref_json["Customer name"])
        scn = {}
        for key in ordered_keys:
            for q_gram in q_grams[key]:
                scn = dict(filter(lambda (index,name): self.matchRules(q_gram,name) , enumerate(cust_names)))
                if scn: break
            if scn: break
        return scn
    
    def similar(self,a, b):
        cnc_as = False
        if SequenceMatcher(None, a, b).ratio() > 0.92:
            cnc_as = True
        return  cnc_as
    
    def matchRules(self,key,q_gram):
        cnc_as = False
        key = key.lower()
        # print key,q_gram
        q_gram = q_gram.lower()
        key = re.sub('[^A-Za-z0-9& ]+', '', key)
        q_gram = re.sub('[^A-Za-z0-9& ]+', '', q_gram)
        key,q_gram = key.strip(),q_gram.strip()
        # print key,q_gram
        if key in [q_gram]:
            cnc_as = True
        elif self.similar(key,q_gram):
            cnc_as = True
        return cnc_as    
    
    
    def grams(self,query):
        q_grams = {}
        words_num = len(query)
        g_limit = 4 if words_num > 4 else words_num
        q_grams = dict(map(lambda grams: (grams,map(lambda ngram : " ".join(ngram),ngrams(query.split(), grams))),range(1,g_limit,1)))
        return q_grams

    def searchAlgo(self,q_grams,cust_name):
        ordered_keys = sorted(q_grams, key=lambda key: q_grams[key],reverse = True)
        scn, spn = {}, {}
        cust_names = deepcopy(self.ref_json["Customer name"])
        prod_names = deepcopy(self.ref_json["Product / solution category"])
        s_prod_names = deepcopy(self.ref_json["Product / solution sub-category"])
        
        if cust_name : scn = dict(filter(lambda (index,name): self.matchRules(cust_name,name) , enumerate(self.ref_json["Customer name"])))
        if not scn: scn = self.costRules(q_grams)
        for key in ordered_keys:
            for q_gram in q_grams[key]:
                if filter(lambda w: w not in self.st_words,q_gram.split()):
                    p_ns = dict(filter(lambda (i,p) : q_gram in self.prodRules(p), enumerate(prod_names)))
                    if not p_ns:
                        p_ns = dict(filter(lambda (i,p) : q_gram in self.prodRules(p), enumerate(s_prod_names)))
                    if p_ns and not spn:
                        spn.update(p_ns)
        # print json.dumps(spn,indent =4)
        # print json.dumps(scn,indent =4)
        return scn,spn
    
    def search_apparatus(self,cust_dict,prod_dict):
        c_keys = []
        if all([cust_dict,prod_dict]):
            c_keys = list(set(cust_dict.keys()).intersection(prod_dict.keys()))
        elif cust_dict: c_keys = cust_dict.keys()
        elif prod_dict: c_keys = prod_dict.keys()
        # print c_keys
        return c_keys
    
    def rep_gen(self,c_keys):
        r_asset, c_names, g_theme = [], [], []
        resp = []
        if c_keys:
            r_asset = map(lambda ind: self.ref_json["Asset URL"][ind] if self.ref_json["Asset URL"][ind] else "Check on Company Site",c_keys)
            p_names = map(lambda ind: self.ref_json["Product / solution category"][ind] if self.ref_json["Product / solution category"][ind] else "Check on Company Site",c_keys)
            c_names = map(lambda ind: self.ref_json["Customer name"][ind],c_keys)
            g_theme = map(lambda ind: self.ref_json["GTM theme"][ind],c_keys)
            resp = [{"Customer name":x[0],"Product / solution category":x[1],"GTM theme":x[2],"Asset URL":x[3]} for x in zip(*[c_names,p_names,g_theme,r_asset])]
            # resp = [x for x in zip(*[c_names,p_names,g_theme,r_asset])]

        print "REF ASSETS : ",json.dumps(resp,indent = 4)
        return resp
        
    def ref_interface(self,query,cust_name):
        r_asset = {}
        q_grams = self.grams(query)
        scn,spn = self.searchAlgo(q_grams,cust_name)
        indexs = self.search_apparatus(scn,spn)
        # print indexs
        r_asset = self.rep_gen(indexs)
        return r_asset


if __name__ == '__main__':
    r_a_o = Ref_Assets()
    while True :
        r_a_o.ref_interface(raw_input("QUERY : " ).lower(),raw_input("customer_name : " ).lower())
        # r_a_o.prodRules(raw_input("Product : "))

    