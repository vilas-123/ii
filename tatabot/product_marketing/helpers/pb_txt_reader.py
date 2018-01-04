####################################
from difflib import SequenceMatcher
from copy import deepcopy
from nltk import ngrams
import json
import re
####################################

class PbReader():
    def __init__(self):
        pass
    
    def readJson(self,prod_name):
        with open("data/"+prod_name + "_heading.json","r") as json_file:
            struct_json = json.load(json_file)
        with open("data/"+prod_name + "_text.json","r") as json_file:
            text_json = json.load(json_file)
        return struct_json,text_json
    
    def searchAlgo(self,q_grams):
        # import pdb; pdb.set_trace()
        matches = {}
        ordered_keys = sorted(q_grams, key = lambda key: q_grams[key],reverse = True)
        source_json = deepcopy(self.struct_json)
        for key in ordered_keys:
            for q_gram in q_grams[key]:
                path = self.stumbleOn(q_gram, source_json)
                if path:
                    matches[q_gram] = path
                    break#applied set operation on q_gram list so that avoid dub.
            # if matches: break
        return matches
    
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
        if key in [q_gram]:
            cnc_as = True
        elif self.similar(key,q_gram):
            cnc_as = True
        return cnc_as
    
    def stumbleOn(self,q_gram,source_json):    
        cur_path = ""
        # print "---------------->",q_gram
        # import pdb; pdb.set_trace()
        for key,value in source_json.items():
            if self.matchRules(key,q_gram):
                cur_path =  key
                #current path track
            elif value:
                m_h = filter(lambda h: self.matchRules(h,q_gram) , value)
                if m_h:
                    cur_path = str(key + "/@/" + m_h[0])
            if cur_path:
                break

                # print "<<<<<<------ ",cur_path,status
        return cur_path
                
    def grams(self,query):
        q_grams = {}
        words_num = len(query)
        g_limit = 7 if words_num > 7 else words_num
        q_grams = dict(map(lambda grams: (grams,map(lambda ngram : " ".join(ngram),ngrams(query.split(), grams))),range(1,g_limit,1)))
        return q_grams
    
    def itsGenealogy(self,text_json,path):
        response = ""
        t_d = {}
        if path and path[0] in text_json:
            t_d = text_json[path[0]]
        if len(path)>1 :
            if t_d and "structure" in t_d:
                if path[1] in t_d["structure"]:
                    response = t_d["structure"][path[1]]
                else: response = t_d["text"]
        elif t_d:
            response = t_d["text"]
            if not response:
                if "structure" in t_d and t_d["structure"]:
                    response = t_d["structure"]
            
        if isinstance(response,list):
            response = "\n\n".join(response)
        return response
        
    
    def iterOnJson(self,path):
        response = []
        text_json = deepcopy(self.text_json)
        dir_names = path.split("/@/")
        response = self.itsGenealogy(text_json, dir_names)
        # print response
        return response
    
    def resp_dr(self,resp,prod_name):
        p_resp = ""
        if resp:
            keys = resp.keys()
            e_k = filter(lambda k : not self.similar(k,prod_name),keys)
            if not e_k:
                e_k = filter(lambda k : self.similar(k,prod_name),keys)
            if e_k:
                e_k = e_k[0]
                p_resp = resp[e_k]
            elif keys:
                e_k = keys[0]
                p_resp = resp[e_k]
        return p_resp
    
    def botInterface(self,query,prod_name):
        query = query.lower()
        prod_name = prod_name.lower()
        response = {}
        # query = self.takeOff(query)
        if prod_name : self.struct_json,self.text_json = self.readJson(prod_name)
        else: self.struct_json,self.text_json = {},{}
        q_grams = self.grams(query)
        matches = self.searchAlgo(q_grams)
        print matches
        if matches:
            response.update(dict(map(lambda (key,path): (str(key),self.iterOnJson(path)),matches.items())))
            response = self.resp_dr(response,prod_name)
        print "PB READER : ",response
        return response
    
    
    
if __name__ == '__main__':
    while True:
        #"give me white paper on APAC "
        query = raw_input("QUERY : ").lower()
        prod = raw_input("PROD : ")
        # print "query : ",query
        PbReader().botInterface(query,prod)
        
        
    
    
    
    