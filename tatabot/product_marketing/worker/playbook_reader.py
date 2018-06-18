################# ###################################################
import re
import json
import random
import gearman
import traceback
from nltk import ngrams
from copy import deepcopy
from unidecode import unidecode
from difflib import SequenceMatcher
################# ##################################################

#***************************************************************************************************************#

class Helper(object):
    def __init__(self):
        try:
            super(Helper,self).__init__()
            with open("./web/config.json") as filename: self.config = json.load(filename)
            with open("./common/worker_name.config") as worker_names: self.worker_names = json.load(worker_names)
            with open("./tatabot/product_marketing/inputs/products_names.json") as product_names: self.product_names = json.load(product_names).keys()
            self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
            self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
            self.gm_worker.register_task(str(self.worker_names["product_playbook"]), self.interface)
            self.readHeading()
            print "HELPER LOADED"
        except Exception:
            print "EXCEPTION : ",traceback.format_exc()

    #################################### FILE READER ###########################################

    def readProd(self,prod_name):
        struct_json,text_json = {}, {}
        if prod_name:
            with open("tatabot/product_marketing/data/"+prod_name + "_heading.json","r") as json_file:
                struct_json = json.load(json_file)
            with open("tatabot/product_marketing/data/"+prod_name + "_text.json","r") as json_file:
                text_json = json.load(json_file)
        return struct_json,text_json

    def readHeading(self):
        with open("tatabot/product_marketing/data/heading_synonyms.json","r") as json_file: self.sys_json = json.load(json_file)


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
        return '''<input class= 'company_list'  id= ' ''' +question+ ''' ' comp-data= ' ''' +question+ ''' ' selection-type= 'product_playbook_productive'  comp-name= ' ''' +question+ ''' ' type="button" value = ' ''' +question+ ''' ' /><br>'''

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

    def careTaker(self,instant):
       try:
           if not instant["customer_name"] and (("playbook" in instant["query"].lower() and not instant["product_name"]) or (instant["product_name"] and "all playbook" in instant["query"].lower())):
               instant["response"]["chat_panel"] = "<b>Please select a playbook :</b><br>" + self.htmlGen(self.product_names,"")
       except Exception:
           print traceback.format_exc()

    def negotiator(self,resp,prod_name):
        # import pdb; pdb.set_trace()
        response = {}.fromkeys(["chat_panel","panel","prefix"],"");
        k = self.selectKey(resp,prod_name)
        print "SELECTED KEY : ",k
        if k:
            try:
                if "table" in resp[k] and resp[k]["table"]:
                    response["panel"] = "<br><b>"+k.upper()+"&nbsp;:</b><br>"+self.htmlTable(resp[k]["table"],resp[k]["sequence"]) #self.htmlGen(resp[k]["table"],prod_name)
                if "text" in resp[k] and resp[k]["text"]:
                    response["panel"] = "<br><b>"+k.upper()+"&nbsp;:</b><br>"+self.htmlGen(resp[k]["text"],prod_name)
                if "suggestions" in resp[k] and resp[k]["suggestions"]:
                    response["chat_panel"] = "<b>Have Some Suggestions From "+ prod_name.title() +" :</b><br>" + self.htmlGen(resp[k]["suggestions"],prod_name)
                if response["panel"] and response["prefix"] in resp[k] and resp[k]["prefix"]:
                    response["prefix"] = resp[k]["prefix"] + "<br>"
            except Exception as e:
                print "Exception In Merchant : ",e
        map(lambda k:  response.update({k:str(unidecode(response[k]))}) if isinstance(response[k],unicode) else "",response.keys())
        return response


    def merchant(self,instant):
        try:
            instant["source_name"] = "product_playbook"
            self.gm_client.submit_job(str(self.worker_names["product_accumulator"]),json.dumps(instant),background = True)
        except Exception:
            print "EXCEPTION DURING BUSINESS"
        print "REQUEST SENT"


#***************************************************************************************************************#

class Playbook(Helper):
    def __init__(self):
        try:
            super(Playbook,self).__init__()
            print "Waiting for requests on {} ........".format(str(self.worker_names["product_playbook"]))

        except Exception:
            print "EXCEPTION :", traceback.format_exc()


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
                    # print "---- IGNORED ----",mg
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

    #################################### TEXT EXTRACTION ##############################################

    def itsGenealogy(self,text_json,key,values,asked,sel_keys):
        # import pdb; pdb.set_trace()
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

    ######################################## INTERFACE ################################################


    def interface(self,g_j,g_d):
        response = {}
        instant = json.loads(g_d.data)
        # import pdb; pdb.set_trace()
        q_grams = deepcopy(instant["diary"]["ngrams"])#self.grams(instant["query"])
        playbook_productive = instant["replica"]["playbook_productive"]
        struct_json,text_json = self.readProd(instant["product_name"])
        cluster, matches = self.searchAlgo(q_grams,struct_json)
        # print "*+*"*10
        # print matches
        # print "*+*"*10
        # print cluster
        sel_keys = cluster.keys()
        response.update(dict(map(lambda (k,v): (str(k),self.itsGenealogy(text_json,k,v,playbook_productive,sel_keys)),cluster.items())))
        instant["response"] = self.negotiator(response,instant["product_name"])
        if not response: self.careTaker(instant)
        print "PB READER : ",json.dumps(instant["response"],indent = 4)
        self.merchant(instant)
        return ""





#***************************************************************************************************************#

if __name__ == '__main__':
    Playbook().gm_worker.work()

 #***************************************************************************************************************#
