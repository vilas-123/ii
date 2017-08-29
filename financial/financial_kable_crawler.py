import re
import time
import os
import json
from bs4 import BeautifulSoup
from financial.cleanDataOfKableInsideYahoo import cleanDataOfKableInsideYahoo
import pickle
from common.get_proxy import GetProxyClass
import traceback
from copy import deepcopy
from common.mongo_get_store import MongoGetStore
import gearman

class FinancialDetailsKable(object):
    
    def __init__(self):
        self.i = 0
        self.proxy_dict = GetProxyClass().getProxy()
        with open("./financial/financial_config.json") as filename:  #change this file path
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        # self.gm_client = GearmanClient([ str(self.config["gearmanip_selenium"]) + ":" + str(self.config["gearmanport_selenium"]) ])
        self.original_keys = { "kable": {}, "insideview" : {}, "yahoo" : {}}
        # self.kable_path = "./financial/kable_finance_data.json"
        self.kable_path = "kable_finance_data"
        self.req_obj_kable = ""
        self.kable_currency = ''
        self.referencer = cleanDataOfKableInsideYahoo()
        self.mongo_obj = MongoGetStore()
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["kableCrawl"]), self.run )


    def getKableTableData(self, soup , class_id):
        print "in getKableTableData"
        check=True
        div = soup.find('div',{'id' :  class_id})
        div = BeautifulSoup(str(div),'lxml')
        table = div.find('table')
        table = BeautifulSoup(str(table), "lxml")
        if class_id in ["FinanceSISL","FinanceDISL"]:
            headers_tr = table.find('tr')
            headers_tr = BeautifulSoup(str(headers_tr),'lxml')
            headers = [th.text for th in headers_tr.find_all('th')]
        else:
            headers = [th.text for th in table.find_all('th')]
        table_data = [td for td in table.find_all('tr')]
        row_dict = {}
        for doc in table_data:
            doc_soup = BeautifulSoup(str(doc) , "lxml")
            key_val_list = [td.text.strip() for td in doc_soup.find_all("td")]
            if len(key_val_list) == len(headers):
                if class_id == "FinanceCMRL":
                    row_dict[key_val_list[0]] = dict(zip(headers[1:],key_val_list[1:]))
                else:
                    if check:
                        if class_id == "FinanceSSL":
                            self.kable_currency = key_val_list[1]
                            check = False
                    row_dict[key_val_list[0]] = dict(zip(headers[2:],key_val_list[2:]))
        return row_dict
    
    def getKableFinancialDetails(self, company_json, mongo_company_name, company_id, original_company_name):
        print "in getKableFinancialDetails"
        company_financial_json = {}
        try:
            url_finance = 'https://technology.globaldata.com/Company/Summary/' + company_json['kable_url'] + '#Finance'
            # print url_finance
            summary_url_resp = self.req_obj_kable.get(url_finance, proxies = self.proxy_dict)
            html = summary_url_resp.content
            url_id = re.findall(r'/Company/FinancialData/\d*/(\w*)',html)
            if url_id:
                url_id = url_id[-1]
            else:
                url_id = ""
            self.financial_kable_url = "https://technology.globaldata.com/Company/FinancialData/" + company_json["pid"] + "/" + url_id
            # print self.financial_kable_url
            try:
                res = self.req_obj_kable.get(self.financial_kable_url, proxies = self.proxy_dict)
                html = res.content
                soup = BeautifulSoup(html,'lxml')
                class_ids = ["FinanceSSL","FinanceDSL","FinanceSISL","FinanceDISL","FinanceCMRL","FinanceARL","FinanceIR"]
                company_financial_json['company_name'] = original_company_name
                for class_id in class_ids:
                    company_financial_json[class_id] = self.getKableTableData(soup,class_id)
                company_financial_json['currency'] = self.kable_currency
                company_financial_json['format'] = "MILLION"
                company_financial_json["company_id"] = company_id
                # company_financial_json["original_company_name"] = original_company_name
                self.dumpJson(company_financial_json, self.kable_path)
                company_financial_json=self.referencer.kable(company_financial_json)
                company_financial_json['source_link'] = [url_finance]
                company_financial_json['source_name'] = ['kable']
                company_financial_json['crawled_timestamp'] = str(time.time())
                self.original_keys['kable'] = deepcopy(company_financial_json)
                if 'yearly' in company_financial_json and company_financial_json['yearly']:
                    company_financial_json['yearly'] = self.changeKeys(company_financial_json['yearly'])
                if 'quarterly' in company_financial_json and company_financial_json['quarterly']:
                    company_financial_json['quarterly'] = self.changeKeys(company_financial_json['quarterly'])
            except Exception as e:
                print "Exception in getKableFinancialDetails: ", e
                print traceback.format_exc()
        except Exception as e:
            print "Exception in getKableFinancialDetails: ", e
            print traceback.format_exc()
        return company_financial_json

    def dumpJson(self, company_financial_json , collection_name):
        temp_dict = {}
        # print "company_financial_json \n\n", company_financial_json
        for key, value in company_financial_json.items():
            key = key.replace(".","")
            temp_dict[key] = {}
            if value and isinstance(value, dict):
                for k , v in value.items():
                    k = k.replace(".","")
                    temp_dict[key][k] = v
            else:
                temp_dict[key] = value
        # print "cleaned : : \n", temp_dict        
        self.mongo_obj.storeFinanceData(temp_dict, collection_name)

    def changeKeys(self, dictionary):
       new_dict = {}
       if dictionary:
        timestamp = str(time.time()).split(".")[0]
        for key, value in dictionary.items():
            key = key + "@#@upvote:0@#@downvote:0@#@net_result:0@#@id:" + timestamp + "_" + str(self.i)
            new_dict[key] = value
            self.i = self.i + 1
       return new_dict

    def run(self, gearman_job, gearman_data):
        print "in kable run"
        data_dict =  json.loads(gearman_data.data)
        data_dict["data"] = {}
        data_dict["crawler_type"] = "finance"
        data_dict["crawler_name"] = "kable"
        data_dict["fresh_data"] = False
        req_obj_kable = data_dict["req_obj_kable_pkl"]
        company_json = data_dict["company_json"]
        mongo_company_name = data_dict["mongo_company_name"]
        original_company_name = data_dict["original_company_name"]
        company_id = data_dict["company_id"]
        if not data_dict["mongo_data"] or data_dict["recrawling"]:
            data_dict["fresh_data"] = True
            if req_obj_kable:
                self.req_obj_kable = pickle.loads(req_obj_kable)
            kable_data = self.getKableFinancialDetails(company_json, mongo_company_name, company_id, original_company_name)
            data_dict["data"] = kable_data
        
        else: data_dict["data"] = data_dict["mongo_data"]
        # print data_dict
        self.gm_client.submit_job(str(self.worker_names["finance_accumulator"]), data=json.dumps(data_dict), background = True, wait_until_complete=False)
        return ""

if __name__ == '__main__':
    
    try:
        # SocketConnection().connect()
        obj = FinancialDetailsKable()
        print "waiting..."
        obj.gm_worker.work()
    except Exception as e:
        print e
        pass
