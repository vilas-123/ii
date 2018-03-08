############# #################################################
import re
import json
import gearman
import itertools
import many_stop_words
from copy import deepcopy
from difflib import SequenceMatcher

############ ###################################################

#***************************************************************************************************************#

class Helper (object):
    def __init__(self):
        super(Helper,self).__init__()
        with open("./web/config.json") as filename: self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names: self.worker_names = json.load(worker_names)
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["product_customer"]), self.interface)
        self.st_words = many_stop_words.get_stop_words()
        self.ref_json = self.readJson()
        print "Waiting for requests on {} ........".format(str(self.worker_names["product_responder"]))
        
    def readJson(self):
        with open("tatabot/product_marketing/inputs/existing references.json","r") as json_file:
            existing_references = json.load(json_file)
        return existing_references
 
#####################################################################        
    def nobleRules(self,p_name,split_more = False):
        # if p_name.lower() == "sports":import pdb; pdb.set_trace()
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
    
    def similar(self,a, b):
        cnc_as = False
        if SequenceMatcher(None, a, b).ratio() > 0.92:
            cnc_as = True
        return  cnc_as
    
    def matchRules(self,key,q_gram,direct = False):
        cnc_as = False
        key = key.lower()
        q_gram = q_gram.lower()
        if not direct:
            key = re.sub('[^A-Za-z0-9& ]+', '', key)
            q_gram = re.sub('[^A-Za-z0-9& ]+', '', q_gram)
        key,q_gram = key.strip(),q_gram.strip()
        if key in [q_gram]: cnc_as = True
        elif self.similar(key,q_gram) and not direct: cnc_as = True
        return cnc_as

#####################################################################    
    def BOTFormator(self,raw):
        data = raw["data"]
        html_format = ""
        if isinstance(data,list):
            for tmp in data:
                t_resp = ""
                for k,v in tmp.items():
                    t_resp += "<br><b>" +k+"</b>&nbsp;:&nbsp;"+v
                if t_resp:
                    html_format += t_resp + "<br><hr>"
        elif isinstance(data,dict):
            t_resp = ""
            for k,v in data.items():
                t_resp += "<br>&nbsp<b>" +k+"</b>&nbsp;:&nbsp;"+v
            if t_resp:
                html_format = t_resp
        elif data: html_format = data
        
        if html_format: 
            html_format += ("<br><b>*Please Reach Out To The Customer Reference Team For Permission To Use The Document.</b>")
        return html_format
    
    def BOTButtons(self,raw):
        idustries = set(filter(None,map(lambda x: x["Industry"],raw["data"])))
        return "&nbsp;&nbsp;" + "&nbsp;&nbsp;".join(map(lambda v: self.htmlButton(v),idustries))
        
    def htmlButton(self,x):
        return '''<input class= 'company_list'  id= ' ''' +x+ ''' ' comp-data= ' ''' +x+ ''' ' selection-type= 'product_industry'  comp-name= ' ''' +x+ ''' ' type="button" value = ' ''' +x+ ''' ' /><br>'''

#####################################################################            
    def responser(self,instant,raw):
        response = {}.fromkeys(["chat_panel","panel","prefix"],"")
        response.update({"redis_changes":{}})
        self.negotiator(instant,raw,response)
        print "*+*"*100
        print json.dumps(response,indent = 4)
        print "*+*"*100
        return response
    
    def negotiator(self,instant,raw,response):
        # import pdb; pdb.set_trace()
        if len(set(map(lambda x: x["Industry"],raw["data"]))) >= 2:
            response["chat_panel"] = self.BOTButtons(raw)
            response["prefix"] = "Please select an Industry : "
            response["redis_changes"] = {"latest_product_customer_raw" : raw}
        else:
            response["chat_panel"] = self.BOTFormator(raw)

#####################################################################       
    def merchant(self,instant):
        try:
            instant["source_name"] = "product_customer"
            self.gm_client.submit_job(str(self.worker_names["product_accumulator"]),json.dumps(instant),background = True)
        except Exception:
            print "EXCEPTION DURING BUSINESS"
        print "REQUEST SENT"


#***************************************************************************************************************#

class CustomerReference(Helper):
    def __init__(self):
        self.sections_handling = ["acquire_cust_names","acquire_gtm_theme","acquire_industry","acquire_product_names"]
        super(CustomerReference,self).__init__()
        self.mapper = {
            "acquire_cust_names":["Customer name"],
            "acquire_gtm_theme":["GTM theme"],
            "acquire_industry":["Industry"],
            "acquire_product_names":["Product / solution category","Product / solution sub-category"]
            }
    
#####################################################################        
    def acquire(self,heading,q_gram,response,hwmk,direct = False):
        columns_data = map(lambda mapper: deepcopy(self.ref_json[mapper]),self.mapper[heading])
        for column_data in columns_data:
            attain = {}
            attain = dict(filter(lambda (i,v) : (q_gram in self.nobleRules(v),self.matchRules(q_gram,v,direct))[bool(heading in ["acquire_cust_names"] or direct)], enumerate(column_data)))
            if attain:
                response[heading].update(attain)
                hwmk[heading].append(q_gram)
                break
        return True

    def jammer(self,heading,q_gram,gram_len,hwmk):
        if int(gram_len) < 7: 
            m_gram = filter(lambda g: q_gram in g ,hwmk[heading])
            if m_gram and filter(lambda e: q_gram in self.nobleRules(e,True),m_gram):
                print "---------#@#@#@#@#@#------------",q_gram
                return False
        return True

    def searchAlgo(self,instant):
        # import pdb; pdb.set_trace()
        diary = deepcopy(instant["diary"])
        q_grams = diary["ngrams"]
        response = dict(map(lambda k: (k,{}),self.sections_handling))
        hwmk = dict(map(lambda k: (k,[]),self.sections_handling)) #heading wise matched keys
        recieved = {
            "acquire_cust_names":diary["customer_name"],
            "acquire_gtm_theme":"",
            "acquire_industry":diary["industry_name"],
            "acquire_product_names":""
        }
        ordered_keys = sorted(q_grams, key=lambda key: q_grams[key],reverse = True)
        headers_to_check = filter(lambda head : not recieved[head], self.sections_handling)
        headers_to_direct_check = filter(lambda head : head not in headers_to_check, self.sections_handling)
        if headers_to_direct_check:
            map(lambda heading : ((),self.acquire(heading,recieved[heading],response,hwmk,True))[bool(self.jammer(heading,recieved[heading],len(recieved[heading]),hwmk))],headers_to_direct_check)
        if headers_to_check:
            for index,i_q_grams in map(lambda index :(index,q_grams[index]), ordered_keys):
                s_q_grams = filter(lambda q_gram:filter(lambda w: w not in self.st_words,q_gram.split()),i_q_grams)
                filter(lambda q_gram: map(lambda heading : ((),self.acquire(heading,q_gram,response,hwmk))[bool(self.jammer(heading,q_gram,index,hwmk))],headers_to_check),s_q_grams)       
        if instant["selection_type"] in ["product_industry"]:   #To Handle user choice flow
            replica_raw = instant["replica"]["latest_product_customer_raw"]
            headers_to_merge = filter(lambda head : replica_raw["raw"][head] and not recieved[head], self.sections_handling)
            map(lambda k:  self.updateResponse(k,replica_raw,response), headers_to_merge)
        # print json.dumps(response,indent = 4)
        # print "*+*"*100
        # print json.dumps(hwmk,indent = 4)
        # print "*+*"*100
        return response

#####################################################################        
    def updateResponse(self, head,replica_raw,response):
        try:
            update_by = dict(map(lambda (k,v): (int(k.encode('utf-8')),v.encode('utf-8')), replica_raw["raw"][head].items()))
            
            response[head].update(update_by)
        except Exception as e:
            print "EXCEPTION IN UPDATERESPONSE : ",e

#####################################################################            
    def rawResponse(self,raw):
        indexs = raw["indexs"]
        if indexs:
            r_asset = map(lambda ind: self.ref_json["Asset URL"][ind] if self.ref_json["Asset URL"][ind] else "Please Contact Customer Reference Team",indexs)
            p_names = map(lambda ind: self.ref_json["Product / solution category"][ind],indexs)
            c_names = map(lambda ind: self.ref_json["Customer name"][ind],indexs)
            g_theme = map(lambda ind: self.ref_json["GTM theme"][ind],indexs)
            am_names = map(lambda ind: self.ref_json["Account manager"][ind],indexs)
            id_names = map(lambda ind: self.ref_json["Industry"][ind],indexs)
            raw["data"] = [{"Customer name":x[0],"Product / solution category":x[1],"GTM theme":x[2],"Asset URL":x[3],"Account manager":x[4],"Industry":x[5]} for x in zip(*[c_names,p_names,g_theme,r_asset,am_names,id_names])]
        return raw
    
#####################################################################    
    def searchAapparatus(self,instant,raw):
        # import pdb; pdb.set_trace()
        response = {"prefix":"","indexs":[],"raw":raw,"data":[]}
        ck,pk,gk,ik = raw["acquire_cust_names"].keys(), raw["acquire_product_names"].keys(), raw["acquire_gtm_theme"].keys(), raw["acquire_industry"].keys() 
        miss, acquire = "", ""
        for pair in range(5,0,-1):
            for comb,heads in  zip(list(itertools.combinations([pk,ck,ik,gk],pair)),list(itertools.combinations(["Product Name","Customer name","Industry","GTM Theme"],pair))):
                if all(comb):
                    response["indexs"] = list(set(comb[0]).intersection(*comb))
                    if not response["indexs"]:
                        print "MISS ---------",heads
                        if not miss:
                            miss = ", ".join(heads[:-1]) + " and " + heads[-1] if len(heads)>1 else heads[0]
                            response["prefix"] = "No Exact Match Was Found Under " + miss +" Headings. "
                    else:
                        print "ACQUIRE ---------",heads
                        acquire = ", ".join(heads[:-1]) + " and " + heads[-1] if len(heads)>1 else heads[0]
                        response["prefix"] = (response["prefix"] + "But " if response["prefix"] else "") + "Following Are The Results Based on " +acquire + " For You:"
                        return response
        return response

#####################################################################        
    def interface(self,g_j,g_d):
        response = {}
        # import pdb; pdb.set_trace()
        instant = json.loads(g_d.data)
        raw = self.searchAlgo(instant)
        raw = self.searchAapparatus(instant,raw)                             #return  {"prefix":"","indexs":[],"raw":raw,"data":[]}
        self.rawResponse(raw)                                                #assign results to data
        instant["response"] = self.responser(instant,raw)                    #return {}.fromkeys(["chat_panel","panel","prefix"],"")
        self.merchant(instant)
        return ""

#***************************************************************************************************************#

if __name__ == '__main__':
    CustomerReference().gm_worker.work()

#***************************************************************************************************************#
    