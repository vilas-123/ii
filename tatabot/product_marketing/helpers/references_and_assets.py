############# IMPORTS #############
import re
import json
import itertools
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
    
    def nobleRules(self,p_name,split_more = False):
        mp_name, p_name = self.polishIt(p_name,split_more)
        if "," in p_name: p_name = p_name.split(",")
        if not isinstance(p_name,list): p_name = [p_name]
        empat = [(i,x) for i,x in enumerate(p_name) if any([True for c in ["&","and"] if c in x.strip()])]
        for (i,x) in empat:
            x = x.lower()
            s_x = x.split(" & ")
            if any([True for l in ["services","service"] if l in s_x[-1]]):
                m_x, suffix = [], ""
                if len(s_x[-1].split())>1 : suffix = str(" ".join(s_x[-1].split()[1:])).strip()
                if suffix: m_x = map(lambda v: str(v +" "+ suffix).lower().strip() ,s_x[:-1])
                m_x.append(s_x[-1].lower())
                s_x = m_x
            if s_x: p_name[i] = s_x
        for name in p_name:
            if isinstance(name, list): mp_name.extend(name)
            else: mp_name.append(name)
        mp_name = filter(None, map(lambda v:v.lower().strip(),mp_name))    
        return mp_name
    
    def polishIt(self,name,split_more = False):
        name = re.sub(r'\(.*?\)',"",name)
        m_name = [name.lower()]
        
        if "&" in name: m_name.append(name.replace(" & " ," and ").lower())
        if "/" in name: m_name.append(name.replace(" / " ," and ").lower())
        if "+" in name: m_name.append(name.replace(" + " ," and ").lower())
        
        name = name.replace(" and " ," & ").lower()
        name = name.replace(" / " ," & ").lower()
        name = name.replace(" + " ," & ").lower()
        name = name.replace("-" ,",").lower()
        name = name.replace("|" ,",").lower()
        if split_more: name = re.sub(r'\s+',',',name)
        
        return m_name,name
    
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
    
    def jammer(self,hwmkv,q_gram,key):
        if int(key) < 4: 
            m_gram = filter(lambda g: q_gram in g ,hwmkv)
            # print map(lambda e: self.nobleRules(e,True),m_gram)
            if m_gram and filter(lambda e: q_gram in self.nobleRules(e,True),m_gram):
                print "---------#@#@#@#@#@#------------",q_gram
                return False
        return True
    
    def similar(self,a, b):
        cnc_as = False
        if SequenceMatcher(None, a, b).ratio() > 0.92:
            cnc_as = True
        return  cnc_as
    
    def matchRules(self,key,q_gram):
        cnc_as = False
        key = key.lower()
        q_gram = q_gram.lower()
        key = re.sub('[^A-Za-z0-9& ]+', '', key)
        q_gram = re.sub('[^A-Za-z0-9& ]+', '', q_gram)
        key,q_gram = key.strip(),q_gram.strip()
        if key in [q_gram]: cnc_as = True
        elif self.similar(key,q_gram): cnc_as = True
        return cnc_as    
    
    
    def grams(self,query):
        q_grams = {}
        words_num = len(query)
        g_limit = 4 if words_num > 4 else words_num     #if changing then changes required in jammer too
        q_grams = dict(map(lambda grams: (grams,map(lambda ngram : " ".join(ngram),ngrams(query.split(), grams))),range(1,g_limit,1)))
        return q_grams
    
    def acquire(self,head,src,dep_src,q_gram,resp,hwmk):
        attain = {}
        attain = dict(filter(lambda (i,v) : q_gram in self.nobleRules(v), enumerate(src)))
        if head in ["prod"] and not attain:
            attain = dict(filter(lambda (i,p) : q_gram in self.nobleRules(p), enumerate(dep_src)))
        if attain:
            resp.update(attain)
            hwmk[head].append(q_gram)
        return resp, hwmk

    def searchAlgo(self,q_grams,cust_name):
        scn, spn, sgtm, sind = {}, {}, {}, {}
        hwmk = {"gtm":[],"ind":[],"prod":[]}    #heading wise matched keys
        ordered_keys = sorted(q_grams, key=lambda key: q_grams[key],reverse = True)
        
        g_themes = deepcopy(self.ref_json["GTM theme"])
        cust_names = deepcopy(self.ref_json["Customer name"])
        prod_names = deepcopy(self.ref_json["Product / solution category"])
        s_prod_names = deepcopy(self.ref_json["Product / solution sub-category"])
        ind_names = deepcopy(self.ref_json["Industry"])
        
        if cust_name : scn = dict(filter(lambda (index,name): self.matchRules(cust_name,name) , enumerate(cust_names)))
        if not scn: scn = self.costRules(q_grams)

        for key in ordered_keys:
            for q_gram in q_grams[key]:
                if filter(lambda w: w not in self.st_words,q_gram.split()):
                    if self.jammer(hwmk["gtm"],q_gram,key): #For GTM Theme
                        sgtm, hwmk = self.acquire("gtm",g_themes,[],q_gram,sgtm,hwmk)
                    if self.jammer(hwmk["ind"],q_gram,key): #For Industry
                        sind, hwmk = self.acquire("ind",ind_names,[],q_gram,sind,hwmk)
                    if self.jammer(hwmk["prod"],q_gram,key): #For product name
                        spn, hwmk = self.acquire("prod",prod_names,s_prod_names,q_gram,spn,hwmk)

        # print json.dumps(spn,indent = 4)
        # print json.dumps(scn,indent = 4)
        # print json.dumps(sgtm,indent = 4)
        # print json.dumps(sind,indent = 4)
        print "*+*"*100
        print json.dumps(hwmk,indent = 4)
        print "*+*"*100
        return scn,spn,sgtm,sind
    
    def search_apparatus(self,cust_dict,prod_dict,gtm_dict,ind_dict):
        abstract = ""
        c_keys = []
        ck,pk,gk,ik = cust_dict.keys(),prod_dict.keys(),gtm_dict.keys(),ind_dict.keys()
        miss, acquire = "", ""
        for pair in range(5,0,-1):
            for comb,heads in  zip(list(itertools.combinations([pk,ck,ik,gk],pair)),list(itertools.combinations(["Product Name","Customer name","Industry","GTM Theme"],pair))):
                # print pair , combinations
                if all(comb):
                    c_keys = set(comb[0]).intersection(*comb)
                    if not c_keys:
                        print "MISS ---------",heads
                        if not miss: miss = ", ".join(heads[:-1]) + " and " + heads[-1] if len(heads)>1 else heads[0]
                        # abstract = "No Exact Match Was Found Under " + miss +" Headings. "
                    else:
                        print "ACQUIRE ---------",heads
                        acquire = ", ".join(heads[:-1]) + " and " + heads[-1] if len(heads)>1 else heads[0]
                        # abstract = (abstract + "But " if abstract else "") + "Following Are The Results Based on " +acquire + " For You:"
                        return c_keys,abstract
        return c_keys,abstract
    
    def rep_gen(self,c_keys):
        r_asset, c_names, g_theme = [], [], []
        resp = []
        if c_keys:
            r_asset = map(lambda ind: self.ref_json["Asset URL"][ind] if self.ref_json["Asset URL"][ind] else "Please Contact Customer Reference Team",c_keys)
            p_names = map(lambda ind: self.ref_json["Product / solution category"][ind],c_keys)
            c_names = map(lambda ind: self.ref_json["Customer name"][ind],c_keys)
            g_theme = map(lambda ind: self.ref_json["GTM theme"][ind],c_keys)
            am_names = map(lambda ind: self.ref_json["Account manager"][ind],c_keys)
            id_names = map(lambda ind: self.ref_json["Industry"][ind],c_keys)
            resp = [{"Customer name":x[0],"Product / solution category":x[1],"GTM theme":x[2],"Asset URL":x[3],"Account manager":x[4],"Industry":x[5]} for x in zip(*[c_names,p_names,g_theme,r_asset,am_names,id_names])]
            # resp = [x for x in zip(*[c_names,p_names,g_theme,r_asset])]
        # print "REF ASSETS : ",json.dumps(resp,indent = 4)
        return resp
        
    def ref_interface(self,query,cust_name):
        r_asset = {}
        q_grams = self.grams(query)
        scn, spn, sgtm, sind = self.searchAlgo(q_grams,cust_name)
        indexs,abstract = self.search_apparatus(scn, spn, sgtm, sind)
        # print indexs
        r_asset = self.rep_gen(indexs)
        # print abstract,raw_input("----")
        return r_asset,abstract


if __name__ == '__main__':
    r_a_o = Ref_Assets()
    while True :
        r_a_o.ref_interface(raw_input("QUERY : " ).lower(),raw_input("customer_name : " ).lower())
        # r_a_o.nobleRules(raw_input("Product : "))

    