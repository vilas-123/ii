import json
import gearman
from nltk import ngrams
from copy import deepcopy
from unidecode import unidecode
from helpers.pb_txt_reader import PbReader
from helpers.product_marketing import ProdMarketing
from helpers.references_and_assets import Ref_Assets
#################################

class ShrCustProd():

    ############################## INIT ###############################################################

    def __init__(self):
        self.ref_json =  self.readJson()
        self.pd_reader = PbReader()
        self.prod_market = ProdMarketing()
        self.ref_assets = Ref_Assets()
        self.gm_worker = gearman.GearmanWorker(['localhost:4730'])
        self.gm_worker.register_task("product_sharepoint", self.product_interface)
        self.gm_client = gearman.GearmanClient(['localhost:4730'])
        print "waiting for call"

    ############################# READ JSON ########################################################

    def readJson(self):
        with open("inputs/products_names.json","r") as json_file:
            products_names = json.load(json_file)
        return products_names
    ############################# GRAMS #############################################################

    def grams(self,query):
        q_grams = {}
        words_num = len(query)
        g_limit = 4 if words_num > 4 else words_num
        q_grams = dict(map(lambda grams: (grams,map(lambda ngram : " ".join(ngram),ngrams(query.split(), grams))),range(1,g_limit,1)))
        return q_grams

    ############################# SOURCES CALL #####################################################

    def lsi_merchant(self,json_data):
        #import pdb; pdb.set_trace()
        raw_resp,frmt_resp = {},""
        data_to_send = deepcopy(json_data)
        job_request = self.gm_client.submit_job(str("lsi_wmd_worker_sharepoint"), json.dumps(data_to_send),poll_timeout=3)
        try:
            if job_request.complete and job_request.result:
                raw_resp = json.loads(job_request.result)
                raw_resp = raw_resp["response_text"]
        except Exception as e:
            print "Exception While Calling LSI : ",e
        #print "========================================================================"
        #print "LSI Response : ",raw_resp
        #print "========================================================================"
        return raw_resp

    def prod_mark_merchant(self,query):
        raw_resp,frmt_resp = {},""
        raw_resp = self.prod_market.botInterface(query)
        for k,v in raw_resp.items():
            if v:
                t_resp = ""
                for i_v in v:
                    in_hd = i_v["predecessor"] if "predecessor" in i_v and i_v["predecessor"] else ""
                    if "documents" in i_v and i_v["documents"] :
                        if in_hd: t_resp += "&nbsp;<b>" + in_hd + " :</b><br>&nbsp;&nbsp;"
                        t_resp += "<br>&nbsp;&nbsp;".join(i_v["documents"]) + "<br>"
                if t_resp:
                    frmt_resp += "<br><b>"+str(k).upper()+" :</b><br>"
                    frmt_resp += t_resp
        return frmt_resp


    def cust_ref_asset_merchant(self,query,cust_name):
        raw_resp,frmt_resp = {},""
        raw_resp,abstract = self.ref_assets.ref_interface(query,cust_name)
        if raw_resp:
            frmt_resp = self.frmt_resp(raw_resp)
        # if abstract:
        #     frmt_resp = "<br>" +  abstract + "<br>" + frmt_resp + ("<br><b>*Please Reach Out To The Customer Reference Team For Permission To Use The Document.</b>" if frmt_resp else "")
        if frmt_resp:
            frmt_resp += ("<br><b>*Please Reach Out To The Customer Reference Team For Permission To Use The Document.</b>")
        # print "========================================================================"
        # print "CUST_REF_ASSET Response : ",frmt_resp
        # print "========================================================================"
        return frmt_resp

    def playbook_merchant(self,query,prod_name,quest_ask):
        #import pdb; pdb.set_trace()
        prefix,response,suggest = self.pd_reader.botInterface(query,prod_name,quest_ask)
        # print "========================================================================"
        # print "PlayBook Response : ", str(response)
        # print "PlayBook Suggestion : ", str(suggest)
        # print "========================================================================"
        if isinstance(response,unicode): response = unidecode(response)
        if isinstance(suggest,unicode): suggest = unidecode(suggest)
        return str(prefix),str(response),str(suggest)

    #################################### PRODUCT NAME #################################################

    def indProd(self,query):
        q_grams = self.grams(query)
        prods = []
        prod_name = ""
        ordered_keys = sorted(q_grams, key=lambda key: q_grams[key],reverse = True)
        for key in ordered_keys:
            for q_gram in q_grams[key]:
                prods = filter(lambda p : q_gram in [p] or q_gram in self.ref_json[p],self.ref_json.keys())
                if prods and not prod_name:
                    prod_name = prods[0]
                    break
        return prod_name

    #################################### FORMATING #####################################################

    def frmt_resp(self,raw):
        resp = ""
        if isinstance(raw,list):
            resp = ""
            for tmp in raw:
                t_resp = ""
                for k,v in tmp.items():
                    t_resp += "<br><b>" +k+"</b>&nbsp;:&nbsp;"+v
                if t_resp:
                    resp += t_resp + "<br><hr>"
        elif isinstance(raw,dict):
            t_resp = ""
            for k,v in raw.items():
                t_resp += "<br>&nbsp<b>" +k+"</b>&nbsp;:&nbsp;"+v
            if t_resp:
                resp = t_resp
        elif raw: resp = raw
        return resp

    #################################### INTERFACE ###################################################

    def product_interface(self,gearman_job, gearman_data):
        print "call received"
        attributes = {
            "json_type": "",
            "attributes_data": {
                "inner_keys": []
                }
        }
        json_data = json.loads(gearman_data.data)
        json_data["channel"] = "product"
        json_data["source_caller"] =  json_data["channel"]
        query = json_data.get("query","").lower().strip()
        cust_name = json_data.get("company_name","").lower()
        quest_ask = json_data.get("product_proactive_questions",[])
        prod_name = json_data["product_name"]
        print "Query: ", query
        print "Customer Name: ", cust_name
        print "Product Name: ",prod_name
        print "Asked Questions: ",quest_ask
        resp_text  = ""
        pbm=lm=pmm=cram=pbs=pbp=""
        pbp,pbm,pbs = self.playbook_merchant(query,prod_name,quest_ask)
        lm = self.lsi_merchant(json_data)
        # pmm = self.prod_mark_merchant(query)
        cram = self.cust_ref_asset_merchant(query,cust_name)
        if pbm: resp_text = "<br>"+pbm+"<br><br>"
        elif cram: resp_text = "<b>Look At These : </b><br>" + cram
        if pbm:
            attributes["json_type"] = "product"
            json_data["attributes"] = attributes
            json_data["data_json"] = {"product_html_response": resp_text}
            resp_text = ("<b>"+pbp+"</b>" if pbp else "<b>Look At These :</b><br>") + (lm+"<br>" if lm else "")
        if not pbp and not resp_text and lm:resp_text = "<b>Look At These : </b><br>"+lm+"<br>"
        if pbs: resp_text += pbs
        # if not pbm and not lm and cram: resp_text += "<br> Following Are The Results From Customer Reference :"  
        json_data["response_text"] = resp_text
        # print "LEFT HAND SIDE: ",resp_text
        self.gm_client.submit_job("tatabot_response_decider", json.dumps(json_data), background = True)
        print "Forwarded data to decider..!!"
        return json.dumps({})

if __name__ == '__main__':
    ShrCustProd().gm_worker.work()
    # while True: ShrCustProd().product_interface(raw_input("query : "),raw_input("cust_name : "))
