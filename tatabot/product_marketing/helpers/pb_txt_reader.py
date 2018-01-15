####################################
from difflib import SequenceMatcher
from copy import deepcopy
from nltk import ngrams
import random
import json
import re
####################################

class PbReader():
    def __init__(self):
        with open("data/heading_synonyms.json","r") as json_file:
            self.sys_json = json.load(json_file)
    
    #################################### FILE READER ###########################################

    def readJson(self,prod_name):
        with open("data/"+prod_name + "_heading.json","r") as json_file:
            struct_json = json.load(json_file)
        with open("data/"+prod_name + "_text.json","r") as json_file:
            text_json = json.load(json_file)
        return struct_json,text_json
    
    ###################################################################################################


    #################################### SIMILARITIES MATCH ###########################################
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
        if key in [q_gram]: cnc_as = True
        elif self.similar(key,q_gram): cnc_as = True
        return cnc_as

    def sysnonymsMatch(self,key,q_gram):
        if key in self.sys_json and any(filter(lambda sys: self.matchRules(sys,q_gram),self.sys_json[key])): return True
        return False

    ###################################################################################################
    
    #################################### FORMATING ####################################################
    
    def stringify(self,guest):
        if isinstance(guest,dict):
            guest = dict(map(lambda (k,v): (k,self.stringify(v)),guest.items()))
        elif isinstance(guest,list):
            guest = "&nbsp;&nbsp;&nbsp;&#9679;&nbsp;" + reduce(lambda a,b: a+"<br>&nbsp;&nbsp;&nbsp;&#9679;&nbsp; "+b,guest)
        return guest
    
    def htmlTable(self,json_frmt,o_k):
        try:
            o_k = o_k if o_k else json_frmt.keys()
            resp= "<div class='table-responsive table_fixed_height'><table class='table table-bordered'> <tr><th>&nbsp;"+"<th>&nbsp;".join(map(lambda r : " ".join(r.splitlines()).upper(),o_k))+ "</tr>"
            v = map(lambda key:json_frmt[key],o_k)
            for row in zip(*v):
                resp += "<tr><td>"+"<td>".join(map(lambda r : " ".join(r.splitlines()),row))+ "</tr>"
            resp += "</table></div>"
        except Exception as e:
            print "Exception in HtmlTable : ",e
        return resp
    
    def htmlButton(self,question,prod_name):
        user_question = "@product "+question#+" "+prod_name
        return '''<input class= 'company_list'  id= ' ''' +question+ ''' ' comp-data= ' ''' +question+ ''' ' selection-type= 'product_question'  comp-name= ' ''' +user_question+ ''' ' type="button" value = ' ''' +question+ ''' ' /><br>'''
    
    def htmlQuest(self,iv):
        resp = ""
        if isinstance(iv,dict):
            for k,v in iv.items(): resp += "&nbsp;&nbsp;&nbsp;<b>Question&nbsp;:&nbsp;</b>"+k+"<br>"+ "&nbsp;&nbsp;&nbsp;<b>Answer&nbsp;:&nbsp;</b>"+v+"<br>"
        else: resp = "&nbsp;&nbsp;"+iv+"<br>"        
        return resp 
    
    def htmlGen(self,resp,prod_name):
        try:
            f_resp = ""
            if isinstance(resp,list):
                f_resp = "&nbsp;&nbsp;" + "&nbsp;&nbsp;".join(map(lambda v: self.htmlButton(v,prod_name),resp))
            elif isinstance(resp,dict):
                for k,v in resp.items(): f_resp += "&nbsp;&nbsp;<b>"+k.upper()+"&nbsp;&nbsp;:</b><br>"+ self.htmlQuest(v)
            else :f_resp = "<br>&nbsp;&nbsp;"+resp
        except Exception as e:
            print "Exception ",e
        return f_resp
    
    def merchant(self,resp,prod_name):
        plyBook = pBSuggest = prefix = ""
        k = self.selectKey(resp,prod_name)
        print "SELECTED KEY : ",k
        if not k: return prefix,plyBook,pBSuggest
        try:
            if "table" in resp[k] and resp[k]["table"]:
                plyBook = "<br><b>"+k.upper()+"&nbsp;:</b><br>"+self.htmlTable(resp[k]["table"],resp[k]["sequence"]) #self.htmlGen(resp[k]["table"],prod_name)
            if "text" in resp[k] and resp[k]["text"]:
                plyBook = "<br><b>"+k.upper()+"&nbsp;:</b><br>"+self.htmlGen(resp[k]["text"],prod_name)
            if "suggestions" in resp[k] and resp[k]["suggestions"]:
                pBSuggest = "<b>Have Some Suggestions From "+ prod_name.title() +" :</b><br>" + self.htmlGen(resp[k]["suggestions"],prod_name)
            if plyBook and "prefix" in resp[k] and resp[k]["prefix"]:
                prefix = resp[k]["prefix"] + "<br>"
        except Exception as e:
            print "Exception In Merchant : ",e
        return prefix,plyBook,pBSuggest        

    ###################################################################################################

    #################################### SEARCH ALGORITHMS ############################################
    
    def predSuggest(self,text_json,values,asked,sel_keys):
        # resp = filter(lambda s : not filter(lambda k:self.matchRules(k,s),catchs),suggest)
        # if resp and len(resp) >3 : resp = random.sample(resp,3)
        suggest =  sum(map(lambda (k,v): v["suggestions"] if "suggestions" in v else [], text_json.items()),[])
        r_sug = sum([asked,values,sel_keys],[])
        suggest = filter(lambda s: not filter(lambda r: self.matchRules(r,s),r_sug) ,suggest)
        if len(suggest)>3: suggest = random.sample(suggest,3)
        return suggest
    
    def selectKey(self,resp,prod_name):
        s_k = ""
        keys = resp.keys()
        n_p = filter(lambda k: (not self.matchRules(k,prod_name)) or (resp[k]["values"]) ,keys)
        if n_p:s_k= sorted(n_p,key=lambda k: not self.matchRules(k,prod_name))[0]
        elif keys: s_k = random.choice(keys)
        return s_k
    
    def grams(self,query):
        q_grams = {}
        words_num = len(query)
        g_limit = words_num if words_num > 7 else words_num
        q_grams = dict(map(lambda grams: (grams,map(lambda ngram : " ".join(ngram),ngrams(query.split(), grams))),range(1,g_limit,1)))
        return q_grams

    def stumbleOn(self,q_gram,source_json):    
        cur_path = ""
        for key,value in source_json.items():
            # import pdb; pdb.set_trace()
            key = key.strip()
            if self.matchRules(key,q_gram) or self.sysnonymsMatch(key,q_gram): cur_path =  key
            elif value:
                m_h = filter(lambda h: self.matchRules(h,q_gram) or self.sysnonymsMatch(h.strip(),q_gram) , value)
                if m_h:cur_path = str(key + "/@/" + m_h[0])
            if cur_path:return cur_path
        return cur_path

    def acquireIt(self,mg,matches,struct_json):
        paths = matches.values()
        for path in paths:
            sj = deepcopy(struct_json)
            for hd in path.split("/@/"):
                if self.matchRules(hd,mg):  #or (hd in sj and filter(lambda x: self.similar(x,mg),sj[hd]))):
                    print "---- IGNORED ----",mg
                    return False
        return True

    def cluster(self,matches):
        paths, cluster = matches.values(), {}
        for path in paths:
            spath = path.split("/@/")
            k = spath[0]
            v = spath[1] if len(spath)>1 else ""
            if k not in cluster: cluster[k] = []
            if v:cluster[k].append(v)
        return cluster

    def searchAlgo(self,q_grams,struct_json):
        matches, cluster = {}, {}
        ordered_keys = sorted(q_grams, key = lambda key: q_grams[key],reverse = True)
        for key in ordered_keys:
            for q_gram in q_grams[key]:
                path = self.stumbleOn(q_gram, struct_json)
                if path:
                    mg = path.split("/@/")[-1]
                    if self.acquireIt(mg,matches,struct_json): matches[q_gram] = path
        cluster = self.cluster(matches)
        return cluster,matches

    ###################################################################################################

    #################################### TEXT EXTRACTION ##############################################

    def itsGenealogy(self,text_json,key,values,asked,sel_keys):
        prefix, response, t_d = "", {}, {}
        if key in text_json: t_d = text_json[key]
        if t_d and values:
            for value in values:
                if "structure" in t_d and len(values)>1 and all(map(lambda v : filter(lambda k : self.matchRules(v,k),t_d["structure"].keys()),values)):
                    response["table"] = deepcopy(t_d["structure"])
                    response["sequence"] = deepcopy(t_d["sequence"])
                    break
                elif "structure" in t_d and (value in t_d["structure"] or filter(lambda k : self.matchRules(value,k),t_d["structure"].keys())):
                    if value not in t_d["structure"]: value = filter(lambda k : self.matchRules(value,k),t_d["structure"].keys())[0]
                    if "text" not in response: response["text"] = {}
                    response["text"][value] = self.stringify(deepcopy(t_d["structure"][value]))
                elif "text" in t_d and ( value in t_d["text"] or filter(lambda k : self.matchRules(value,k),t_d["text"].keys())):
                    if value not in t_d["text"]: value = filter(lambda k : self.matchRules(value,k),t_d["text"].keys())[0]
                    if "text" not in response: response["text"] = {}
                    response["text"][value] = t_d["text"][value]
            if not response: prefix = "No Exact Match Was Found."
        elif "description" in t_d and t_d["description"]:  ##if t_d and description in t_d
            response["text"] = t_d["description"]
        if not response or not filter(lambda v: v, response.values()):
            if "structure" in t_d and t_d["structure"]:
                prefix +=  (" Though, " if prefix else "") + "We Found Following Results For You : "
                response["table"] = deepcopy(t_d["structure"])
                response["sequence"] = deepcopy(t_d["sequence"])
            elif "text" in t_d and t_d["text"] and not ("suggestions" in t_d and t_d["suggestions"]):
                prefix +=  (" Though, " if prefix else "") + "We Found Following Results For You : "
                response["text"] = t_d["text"]
        # if "suggestions" in t_d and t_d["suggestions"]:
        #     if "suggestions" not in response: response["suggestions"] = []
        response["suggestions"] = self.predSuggest(text_json,values,asked,sel_keys)
        response["values"] = values
        response["prefix"] = prefix if response else "" 
        return response
    
    ###################################################################################################
    
    ################################### INTERFACE #####################################################
    
    def botInterface(self,query,prod_name,asked=[]):
        query = query.lower()
        prod_name = prod_name.lower()
        response = {}
        if prod_name : struct_json,text_json = self.readJson(prod_name)
        else: struct_json,text_json = {},{}
        q_grams = self.grams(query)
        cluster, matches = self.searchAlgo(q_grams,struct_json)
        # print matches
        print "*+*"*10
        print cluster
        print "*+*"*10
        sel_keys = cluster.keys()
        response.update(dict(map(lambda (k,v): (str(k),self.itsGenealogy(text_json,k,v,asked,sel_keys)),cluster.items())))
        print "PB READER : ",json.dumps(response,indent = 4)
        prefix,response,suggest = self.merchant(response,prod_name)
        # print "-----------------",type(prefix),type(response),type(suggest)
        # prefix,response,suggest = str(prefix),str(response),str(suggest)
        return prefix,response,suggest
    
    ###################################################################################################
    
if __name__ == '__main__':
    while True:
        query = raw_input("QUERY : ").lower()
        prod = raw_input("PROD : ").lower()
        PbReader().botInterface(query,prod)
        
        
    
    
    
    
