import re
import json
import redis
import gearman
import time
import pickle
import traceback
from bs4 import BeautifulSoup
from common.mongo_get_store import MongoGetStore
from common.network_IO_requests import Helper
from financial.finance_formater import FinanceFormater
from pandas import read_html
from common.get_proxy import GetProxyClass

class FinancialDetailsKable(Helper):
    
    def __init__(self):
        super(FinancialDetailsKable,self).__init__()
        self.i = 0
        self.kable_collection = "kable_finance_data"
        self.finance_formater = FinanceFormater()
        self.mongo_obj = MongoGetStore()
        with open("./web/config.json") as filename:self.config = json.load(filename)
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task("finance_kableCrawl", self.run)

    def kableFinanceBS(self, response_status, response_html, finance_json):
        annual = {}
        quarter = {}
        if response_status == 200 and response_html:
            try:
                # response_html = re.sub(re.compile("\n|\t|\r"), "", response_html)
                soup = BeautifulSoup(response_html, 'lxml')
    
                # fin_stmts_annual = soup.find('div', {'id': 'divFullAnnulayStatements'})
                fin_stmts = soup.find('div', {'id': 'tabsfinance'})
    
                # =================================================================
                if fin_stmts:
                    fin_stmts_annual = fin_stmts.find('div', {'id': 'tabs-1'})
                    if fin_stmts_annual:
                        fin_stmts_annual = fin_stmts_annual.find_all('table')[1]
                        fin_stmts_annual = self.create_json(fin_stmts_annual)
                        annual.update(fin_stmts_annual)
    
                fin_stmts_annual = soup.find('div', {'id': 'divFullAnnulayStatements'})
                if fin_stmts_annual:
                    fin_stmts_annual = fin_stmts_annual.find('table')
                    fin_stmts_annual = self.create_json(fin_stmts_annual)
                    annual.update(fin_stmts_annual)
                # xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
    
                # =================================================================
                if fin_stmts:
                    fin_stmts_qrt = fin_stmts.find('div', {'id': 'tabs-2'})
                    if fin_stmts_qrt:
                        fin_stmts_qrt = fin_stmts_qrt.find_all('table')[1]
                        fin_stmts_qrt = self.create_json(fin_stmts_qrt)
                        quarter.update(fin_stmts_qrt)
    
                fin_stmts_qrt = soup.find('div', {'id': 'divFullInterimStatements'})
                if fin_stmts_qrt:
                    fin_stmts_qrt = fin_stmts_qrt.find('table')
                    fin_stmts_qrt = self.create_json(fin_stmts_qrt)
                    quarter.update(fin_stmts_qrt)
                # xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
    
                fin_ratios_annual = soup.find('div', {'id': 'FinanceARL'})
                if fin_ratios_annual:
                    fin_ratios_annual = fin_ratios_annual.find('table')
                    fin_ratios_annual = self.create_json(fin_ratios_annual)
                    annual.update(fin_ratios_annual)
    
                fin_ratios_qrt = soup.find('div', {'id': 'FinanceIRL'})
                if fin_ratios_qrt:
                    fin_ratios_qrt = fin_ratios_qrt.find('table')
                    fin_ratios_qrt = self.create_json(fin_ratios_qrt)
                    quarter.update(fin_ratios_qrt)
    
                del soup
            except Exception:
                print traceback.format_exc()
        finance_json["yearly"] = annual
        finance_json["quarterly"] = quarter
        finance_json['format'] = "MILLION"

    def create_json(self, table_soup):
        table_json = {}
        currency = ''
        try:
            table_df = read_html(str(table_soup))
            table = table_df[0].to_json(orient='values')
            table = json.loads(table)
            headers = table[0]
            headers[1] = 'Currency'
            headers = [str(int(head)) if type(head) == float else head for head in headers]
            for i in table[1:]:
                if any(i[1:]):
                    table_json[i[0]] = dict(zip(headers[1:], [str(j) for j in i[1:]]))
                    if not currency and table_json[i[0]]['Currency'] not in ['None', '%', 'Absolute']:
                        currency = table_json[i[0]]['Currency']
        except Exception:
            print traceback.format_exc()
        table_json['Currency'] = currency
        return table_json

    def listToJson(self,list_of_list):
        list_to_json = {}
        headings = []
        for ld in list_of_list:
            if not headings and ("Currency" in ld or "currency" in ld):
                headings = ld
            elif headings and ld and len(headings) == len(ld): # and ld[0] in required_key :
                list_to_json[ld[0]] = dict( [ e for e in zip(headings[1:],map(lambda le: le.strip(),ld[1:]))])
                if "Currency" in list_to_json[ld[0]]:
                    if list_to_json[ld[0]]["Currency"].strip() and not list_to_json.get("Currency",""): list_to_json["Currency"] = list_to_json[ld[0]]["Currency"]
                    del list_to_json[ld[0]]["Currency"]
        return list_to_json
            
    def kableFinanceExtractor(self,tables_soup):
        crawled_data = {}
        try:
            map(lambda T:
                crawled_data.update(
                    self.listToJson(
                        filter(
                            None,
                            map(
                                lambda (eI,eT): map(lambda txt: txt.text,eT.findAll("td") if eI else eT.findAll("th")),
                                enumerate(filter(lambda t: str(t).strip().startswith("<tr>"),T.contents))
                            )
                        )
                    )
                ), tables_soup.findAll('table'))
        except Exception:
            print traceback.format_exc()
        return crawled_data
    
    def getKableData(self, company_json,company_name,company_id):
        print "in getFinancialDetail"
        finance_json = {}
        try:
            finance_url = "https://technology.globaldata.com/Company/Financials/" + company_json['kable_url']
            _,response_status,response_html = self.requestHandler("kable",finance_url,15,{},False,True) if  company_json['kable_url'] else ("",500,"")
            finance_json['source_link'] = [finance_url] if response_html else []
            finance_json['crawled_timestamp'] = self.current_milli_time()
            finance_json['source_name'] = 'kable'
            self.kableFinanceBS(response_status,response_html,finance_json)
            self.dumpJson(finance_json, self.kable_collection,company_name,company_id)
            if "Currency" in finance_json['yearly'] and finance_json['yearly']["Currency"]:
                finance_json["currency"] = finance_json['yearly']["Currency"]
            elif"Currency" in finance_json['quarterly'] and finance_json['quarterly']["Currency"]:
                finance_json["currency"] = finance_json['quarterly']["Currency"]
            else:finance_json["currency"] = "USD"
            self.finance_formater.insights("kable",finance_json)
            self.finance_formater.kable(finance_json)                                    #Important
            finance_json['yearly'] = self.changeKeys(finance_json['yearly'])             #adding feedback
            finance_json['quarterly'] = self.changeKeys(finance_json['quarterly'])       #adding feedback
            finance_json['insights'] = self.changeKeys(finance_json['insights'])       #adding feedback
        except Exception as e:
            print "Exception in getKableData: ", e
            print traceback.format_exc()
        return finance_json

    def dumpJson(self, financial_json, collection_name, company_name, company_id):
        temp_dict = {}
        data_exists = False
        temp_dict["company_name"] = company_name
        temp_dict["company_id"] = company_id
        temp_dict["source_name"] = "kable"
        for key, value in financial_json.items():
            key = key.replace(".", "")
            temp_dict[key] = {}
            if value and isinstance(value, dict):
                for k, v in value.items():
                    k = k.replace(".", "")
                    temp_dict[key][k] = v
                    if key in ["yearly","quarterly"] and not data_exists and v and v not in ["","None","none","NULL","Null","null"]:
                        data_exists = True
            else:
                temp_dict[key] = value
        if data_exists : self.mongo_obj.storeFinanceData(temp_dict, collection_name)
        else : print "Blank Data Found"
        del temp_dict

    def changeKeys(self, dictionary):
        new_dict = {}
        if dictionary:
            timestamp = self.current_milli_time()
            for key, value in dictionary.items():
                key = key + "@#@upvote:0@#@downvote:0@#@net_result:0@#@id:" + str(timestamp) + "_" + str(self.i) + "_kable"
                new_dict[key] = value
                self.i = self.i + 1
        return new_dict

    def run(self, gearman_job, gearman_data):
        print "in kable run"
        data_dict =  json.loads(gearman_data.data)
        data_dict["crawler_type"] = "finance"
        data_dict["crawler_name"] = "kable"
        company_json = data_dict["company_json"]
        company_name = company_id = ""
        company_dict = data_dict["company_data"]
        data_dict["module_name"] = "finance"
        if company_dict:
            company_id = company_dict[0]["id"]
            company_name = company_dict[0]["company_name"]
        data_dict["data"] = self.getKableData(company_json,company_name,company_id)
        del company_dict
        del company_json
        print "call sent to accumulator... "
        self.gm_client.submit_job("finance_accumulator", data=json.dumps(data_dict), background = True, wait_until_complete=False)
        return ""

if __name__ == '__main__':
    try:
        obj = FinancialDetailsKable()
        print "waiting..."
        obj.gm_worker.work()
    except Exception as e:
        print e
        pass
