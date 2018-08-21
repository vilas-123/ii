import json
import re
import gearman
import requests
import traceback

from common.network_IO_requests import Helper
from common.mongo_get_store import MongoGetStore
from financial.finance_formater import FinanceFormater

class GetCraftData(Helper):
    """docstring fo GetCraftData."""
    def __init__(self):
        super(GetCraftData,self).__init__()
        self.i = 0
        self.craft_path = "craft_finance_data"
        self.headers = {
                    'accept': "*/*",
                    'accept-encoding': "gzip, deflate",
                    'accept-language': "en-US,en;q=0.8,mr;q=0.6",
                    'connection': "keep-alive",
                    'content-type': "application/json; charset=UTF-8",
                    'user-agent':"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/60.0.3112.113 Safari/537.36",
                    'x-requested-with': "XMLHttpRequest",
                    'cache-control': "no-cache",
                    'postman-token': "da29b90b-9e1d-3dda-c68b-7f6085f91c0d"
                    }
        self.referencer = FinanceFormater()
        self.mongo_obj = MongoGetStore()
        with open("./web/config.json") as filename:self.config = json.load(filename)
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task("finance_craftCrawl", self.run )

    def dumpJson(self, finance_json,company_name,company_id):
        temp_dict = {}
        temp_dict["company_name"] = company_name
        temp_dict["company_id"] = company_id
        data_exists = False
        for key, value in finance_json.items():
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
        if data_exists : self.mongo_obj.storeFinanceData(temp_dict, self.craft_path)
        else : print "Blank Data Found"
        del temp_dict

    def changeKeys(self, dictionary):
        new_dict = {}
        if dictionary:
            timestamp = self.current_milli_time()
            for key, value in dictionary.items():
                key = key + "@#@upvote:0@#@downvote:0@#@net_result:0@#@id:" + str(timestamp) + "_" + str(self.i) + "_craft"
                new_dict[key] = value
                self.i = self.i + 1
        return new_dict

    def get_fiscal_period(self, data_dict):
        period = {}
        key = data_dict.get('period', {}).get('periodType', '')
        value = data_dict.get('period', {}).get('displayValue', '')
        if key:
            period = {key: value}
        return period

    def getData(self, company_name):
        json_yearly = {}
        json_quarterly = {}

        try:
            url = "https://craft.co/" +  "-".join(company_name.split())+"/metrics#income-statement"
            _,status_code,response_from_craft = self.requestHandler("craft",url,15,self.headers,False,False)
            try:
                craft_json = re.search(r'\s*__NEXT_DATA__\s+=\s+(\{.*\})', response_from_craft)
                craft_json = json.loads(craft_json.groups()[0]) 
            except Exception:
                craft_json = {}
            data = craft_json.get('props',{}).get('initialState', {}).get('company', {})
            income_statement_list = data.get('incomeStatements', [])
            balance_sheets_list = data.get('balanceSheets', [])
            income_statement_list = income_statement_list + balance_sheets_list
            #divide by 1000000.0 to bring in million format
            currency = ""
            for each_dict in income_statement_list:
                found_period = self.get_fiscal_period(each_dict)
                currency = each_dict['currency'] if not currency else currency
                if 'fiscal_year' in found_period:
                    for parameter in each_dict.keys():
                        if not (isinstance(each_dict[parameter], dict) or parameter == 'currency') and each_dict[parameter]:
                            modified_para = re.sub(r'([a-z])([A-Z])', r'\1 \2', parameter).title()
                            if modified_para and modified_para in json_yearly:
                                json_yearly[modified_para][found_period['fiscal_year']] = str(each_dict[parameter]/1000000.0)
                            elif modified_para:
                                json_yearly[modified_para] = {}
                                json_yearly[modified_para][found_period['fiscal_year']] = str(each_dict[parameter]/1000000.0)
                elif found_period:
                    for parameter in each_dict.keys():
                        if not (isinstance(each_dict[parameter], dict) or parameter == 'currency') and each_dict[parameter]:
                            modified_para = re.sub(r'([a-z])([A-Z])', r'\1 \2', parameter).title()
                            if modified_para and modified_para in json_quarterly:
                                json_quarterly[modified_para][found_period.values()[0]] = str(each_dict[parameter]/1000000.0)
                            elif modified_para:
                                json_quarterly[modified_para] = {}
                                json_quarterly[modified_para][found_period.values()[0]] = str(each_dict[parameter]/1000000.0)

        except Exception as e:
            url = ""
            print traceback.format_exc()
        return json_quarterly, json_yearly, url, currency

    def getFinancialdata(self,search_company_name,company_id,company_name):
        print "in Financial Data"
        finance_json = {}
        craft_data_quarterly, craft_data_yearly, url, currency = self.getData(search_company_name) if search_company_name else ({},{},"","")
        try:
            finance_json["yearly"] = craft_data_yearly
            finance_json["quarterly"] = craft_data_quarterly
            finance_json["source_link"] = [url] if url else []
            finance_json['currency'] = currency if currency else "USD"
            finance_json['format'] = "MILLION"
            finance_json['source_name'] = 'craft'
            finance_json['crawled_timestamp'] = self.current_milli_time()
            self.dumpJson(finance_json,company_name,company_id)
            self.referencer.insights("craft",finance_json)
            self.referencer.craft(finance_json)
            finance_json['yearly'] = self.changeKeys(finance_json['yearly'])
            finance_json['quarterly'] = self.changeKeys(finance_json['quarterly'])
            finance_json['insights'] = self.changeKeys(finance_json['insights'])

        except Exception :
            print traceback.format_exc()
        return finance_json

    def run(self, gearman_job, gearman_data):
        print "in craft crawler run"
        data_dict =  json.loads(gearman_data.data)
        data_dict["crawler_type"] = "finance"
        data_dict["crawler_name"] = "craft"
        data_dict["module_name"] = "finance"
        company_name = data_dict["company_data"][0]["stripped_name"]
        company_id = data_dict["company_data"][0]["id"]
        search_company_name = data_dict["company_data"][0]["site_link"]["craft"]["slug"] if "craft" in data_dict["company_data"][0]["site_link"] and "slug" in data_dict["company_data"][0]["site_link"]["craft"] else ""
        data_dict["data"] = {}
        data_dict["data"] = self.getFinancialdata(search_company_name, company_id, company_name)
        print "call sent to accumulator... "
        self.gm_client.submit_job("finance_accumulator", data=json.dumps(data_dict), background = True, wait_until_complete=False)
        return ""

if __name__ == "__main__":
    try:
        obj = GetCraftData()
        print "waiting..."
        obj.gm_worker.work()
    except Exception as e:
        print e
