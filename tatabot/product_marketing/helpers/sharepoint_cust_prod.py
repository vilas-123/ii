import json
import gearman
from nltk import ngrams
from copy import deepcopy
from helpers.pb_txt_reader import PbReader
from helpers.product_marketing import ProdMarketing
from helpers.references_and_assets import Ref_Assets
#################################

class ShrCustProd():

    def __init__(self):
        self.ref_json =  self.readJson()
        self.pd_reader = PbReader()
        self.prod_market = ProdMarketing()
        self.ref_assets = Ref_Assets()
        self.gm_worker = gearman.GearmanWorker(['localhost:4730'])
        self.gm_worker.register_task("product_sharepoint", self.product_interface)
        self.gm_client = gearman.GearmanClient(['localhost:4730'])
        print "waiting for call"

    def readJson(self):
        with open("inputs/products_names.json","r") as json_file:
            products_names = json.load(json_file)
        return products_names

    def grams(self,query):
        q_grams = {}
        words_num = len(query)
        g_limit = 4 if words_num > 4 else words_num
        q_grams = dict(map(lambda grams: (grams,map(lambda ngram : " ".join(ngram),ngrams(query.split(), grams))),range(1,g_limit,1)))
        return q_grams

    def lsi_merchant(self,query,product):
        raw_resp,frmt_resp = {},""
        data_to_send = {"query" : query, "product":product}
        job_request = self.gm_client.submit_job(str("lsi_wmd_prod_sharepoint"), json.dumps(data_to_send))
        if job_request.complete:
            raw_resp = json.loads(job_request.result)
        # print raw_resp
        return raw_resp

    def prod_mark_merchant(self,query):
        raw_resp,frmt_resp = {},""
        raw_resp = self.prod_market.botInterface(query)
        # import pdb; pdb.set_trace()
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
        # print frmt_resp
        return frmt_resp


    def cust_ref_asset_merchant(self,query,cust_name):
        raw_resp,frmt_resp = {},""
        raw_resp = self.ref_assets.ref_interface(query,cust_name)
        if raw_resp:
            frmt_resp = self.frmt_resp(raw_resp)
        # print frmt_resp
        return frmt_resp

    def playbook_merchant(self,query,prod_name):
        raw_resp,frmt_resp = {},""
        raw_resp = self.pd_reader.botInterface(query,prod_name)
        if raw_resp:
            frmt_resp = self.frmt_resp(raw_resp)
        return frmt_resp


    def indProd(self,q_grams):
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

    def frmt_resp(self,raw):
        resp = ""
        # import pdb; pdb.set_trace()
        if isinstance(raw,list):
            resp = ""
            for tmp in raw:
                t_resp = ""
                for k,v in tmp.items():
                # resp += "<hr>" + str(json2html.convert(json = tmp,table_attributes='border="0"')) + "<hr>"
                    t_resp += "<br><b>" +k+"</b>&nbsp;:&nbsp;"+v
                if t_resp:
                    resp += t_resp + "<br><hr>"
        elif isinstance(raw,dict):
            t_resp = ""
            for k,v in raw.items():
                t_resp += "<br>&nbsp<b>" +k+"</b>&nbsp;:&nbsp;"+v
            if t_resp:
                resp = t_resp
            # resp = "<hr>" + str(json2html.convert(json = raw,table_attributes='border="0"')) + "<hr>"
        elif raw: resp = raw
        return resp


    def product_interface(self,gearman_job, gearman_data):
        print "call received"
        json_data = json.loads(gearman_data.data)
        json_data["channel"] = "product"
        json_data["source_caller"] =  json_data["channel"]

        query = json_data.get("query","").lower()
        cust_name = json_data.get("company_name","").lower()
        print "Query: ", query
        print "Customer name: ", cust_name

        q_grams = self.grams(query)
        prod_name = self.indProd(q_grams)
        # import pdb; pdb.set_trace()
        resp_text  = ""
        pbm=lm=pmm=cram=""
        # raw_input("ALGO PLAYBOOK ---->")
        pbm = self.playbook_merchant(query,prod_name)
        # raw_input("LSI WMD ON PLAYBOOK ---->")
        lm = self.lsi_merchant(query,prod_name)
        # raw_input("PRODUCT MARKETING DIRS ---->")
        pmm = self.prod_mark_merchant(query)
        # raw_input("CUSTOMER REF & ASSETS  ---->")
        cram = self.cust_ref_asset_merchant(query,cust_name)

        if pbm:
            resp_text += "<br><b> --- SOURCE PLAYBOOK --- </b><br>"+pbm+"<br><br>"
        elif lm:
            resp_text += "<br><b> --- SOURCE PLAYBOOK --- </b><br>"+lm+"<br><br>"
        if pmm:
            resp_text += "<br><b> --- SOURCE PRODUCT MARKETING --- </b><br>"+pmm+"<br><br>"
        if cram:
            resp_text += "<br><b> --- SOURCE CUSTOMER REF & ASSETS --- </b><br>"+cram

        json_data["response_text"] = resp_text
        self.gm_client.submit_job("tatabot_response_decider", json.dumps(json_data), background = True)
        print "Forwarded data to decider..!!"
        return json.dumps({})

if __name__ == '__main__':
    ShrCustProd().gm_worker.work()

    # while True: ShrCustProd().product_interface(raw_input("query : "),raw_input("cust_name : "))
