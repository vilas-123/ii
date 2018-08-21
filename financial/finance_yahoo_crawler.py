import json
import re
import traceback
from concurrent.futures import ThreadPoolExecutor, as_completed
import gearman
from bs4 import BeautifulSoup
from helper.cleaner import Cleaner
from common.mongo_get_store import MongoGetStore
from common.network_IO_requests import Helper
from financial.finance_formater import FinanceFormater



class FinancialYahoo(Helper):
    def __init__(self):
        
        super(FinancialYahoo,self).__init__()
        self.i = 0
        self.cleaner_obj = Cleaner()
        self.mongo_obj = MongoGetStore()
        self.referencer = FinanceFormater()
        self.yahoo_path = "yahoo_finance_data"
        with open("./web/config.json") as filename:self.config = json.load(filename)
        self.gm_client = gearman.GearmanClient([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker = gearman.GearmanWorker([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker.register_task("finance_yahooCrawl", self.run)

    def dumpJson(self, company_financial_json, company_name, company_id):
        temp_dict = {}
        data_exists = False
        for key, value in company_financial_json.items():
            key = key.replace(".", "")
            temp_dict[key] = {}
            if value and isinstance(value, dict):
                for k, v in value.items():
                    k = k.replace(".", "")
                    temp_dict[key][k] = v
                    if key in ["yearly","quarterly","profile","analysis"] and not data_exists and v and v not in ["","None","none","NULL","Null","null"]:
                        data_exists = True
            else:
                temp_dict[key] = value
        temp_dict["company_name"] = company_name
        temp_dict["company_id"] = company_id
        if data_exists : self.mongo_obj.storeFinanceData(temp_dict, self.yahoo_path)
        else : print "Blank Data Found"
        del temp_dict

    def changeKeys(self, dictionary):
        new_dict = {}
        if dictionary:
            timestamp = str(self.current_milli_time())
            for key, value in dictionary.items():
                key = key + "@#@upvote:0@#@downvote:0@#@net_result:0@#@id:" + timestamp + "_" + str(self.i)  + "_yahoo"
                new_dict[key] = value
                self.i = self.i + 1
        return new_dict

    def make_year_quart_data(self, data_json, finance_json, finance_json_key):
        finance_json[finance_json_key] = {}
        try:
            for data_list in data_json:
                data_list.pop('maxAge')
                date = data_list['endDate']['fmt']
                data_list.pop('endDate')
                for key in data_list:
                    if key == 'ebit':
                        _key = 'Earnings before interest and taxes'
                    elif key == 'operatingIncome':
                        _key = 'Operating income or loss'
                    else:
                        _key = re.sub(r'([a-z])([A-Z])', r'\1 \2', key).capitalize()
                    if _key not in finance_json[finance_json_key]:
                        finance_json[finance_json_key][_key] = {}
                    finance_json[finance_json_key][_key][date] = data_list[key].get('longFmt', '')
        except Exception:
            print traceback.format_exc()

    def make_fin_json(self, json_list, finance_json):
        truth_table = []
        for ind, res in enumerate(json_list):
            fin_url, res_json = res
            _truth_table = []
            _truth_table.append(1) if res_json['yearly'] else _truth_table.append(0)
            _truth_table.append(1) if res_json['quarterly'] else _truth_table.append(0)
            _truth_table.append(1) if res_json['analysis']['earningsTrend'] else _truth_table.append(0)
            _truth_table.append(1) if res_json['analysis']['earningsHistory'] else _truth_table.append(0)
            _truth_table.append(1) if res_json['profile'] else _truth_table.append(0)
            truth_table.append((ind, _truth_table))
        truth_table.sort(key=lambda x: sum(x[1]), reverse=True)

        dict_map = {0: 'yearly', 1: 'quarterly', 2: 'analysis.earningsTrend', 3: 'analysis.earningsHistory', 4: 'profile'}
        base_dict_ind = truth_table[0][0]
        base_dict = json_list[base_dict_ind][1]
        finance_json['source_link'] = {json_list[base_dict_ind][0]}
        finance_json['currency'] = base_dict['currency']
        finance_json['format'] = base_dict['format']
        for ind, val in enumerate(truth_table[0][1]):
            key = dict_map[ind]
            if val:
                if 'analysis' in key:
                    key1, key2 = key.split('.')
                    finance_json[key1][key2] = base_dict[key1][key2]
                elif key in ['yearly', 'quarterly']:
                    self.make_year_quart_data(base_dict[key], finance_json, key)
                else:
                    finance_json[key] = base_dict[key]
            else:
                for i in truth_table:
                    if i[1][ind]:
                        finance_json['source_link'].add(json_list[i[0]][0])
                        if 'analysis' in key:
                            key1, key2 = key.split('.')
                            finance_json[key1][key2] = json_list[i[0]][key1][key2]
                        elif key in ['yearly', 'quarterly']:
                            self.make_year_quart_data(base_dict[key], finance_json, key)
                        else:
                            finance_json[key] = json_list[i[0]][1][key]
        finance_json['source_link'] = list(finance_json['source_link'])

    def get_json(self, tick):
        response_json = {
            'company_name': '',
            'yearly': {}, 'quarterly': {},
            'analysis': {'earningsTrend': {}, 'earningsHistory': {}},
            'profile': {},
            'currency': '',
            'format': ''
        }
        tick = tick.strip()
        finance_url = "https://in.finance.yahoo.com/quote/{}/financials?p={}".format(tick, tick)
        profile_url = "https://in.finance.yahoo.com/quote/{}/profile?p={}".format(tick, tick)
        analysis_url = 'https://finance.yahoo.com/quote/{}/analysis?p={}'.format(tick, tick)
        try:
            _, response_status, req = self.requestHandler("yahoo", finance_url, 20, {}, False, False)
            if response_status == 200:
                soup = BeautifulSoup(req, 'html.parser')
                quote_header = soup.find('div', {'id': 'quote-header-info'})
                if quote_header:

                    # ============================================================
                    # finance
                    # ============================================================
                    financial_table = soup.find('section', {'data-test': 'qsp-financial'})
                    _spans = financial_table.findAll('span')
                    for span in _spans:
                        if "all numbers" in (span.text).lower():
                            format1 = str(span.text).split()[-1].strip().upper()
                            break
                    if not format1:
                        format1 = "THOUSANDS"

                    fin_json = json.loads(re.search(r'root.App.main\s+=\s+(\{.*\})', req).groups()[0])
                    fin_json = fin_json['context']['dispatcher']['stores']['QuoteSummaryStore']

                    response_json['currency'] = fin_json['summaryDetail'].get('currency',"USD")
                    response_json['format'] = format1
                    response_json['company_name'] = fin_json['quoteType']['shortName']
                    response_json['quarterly'] = fin_json['incomeStatementHistoryQuarterly'].get('incomeStatementHistory', {})
                    response_json['yearly'] = fin_json['incomeStatementHistory'].get('incomeStatementHistory', {})
                    # xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
                    #

                    #
                    # ============================================================
                    # profile
                    # ============================================================
                    _, response_status, req = self.requestHandler("yahoo", profile_url, 20, {}, False, False)
                    profile_json = json.loads(re.search(r'root.App.main\s+=\s+(\{.*\})', req).groups()[0])
                    profile_json = profile_json['context']['dispatcher']['stores']['QuoteSummaryStore']['assetProfile']
                    err = profile_json.get('err', {})
                    if err.get('status', 200) != 400:
                        response_json['profile'] = profile_json
                        if 'maxAge' in response_json['profile']:
                            response_json['profile'].pop('maxAge')
                        for doc in response_json['profile'].get('companyOfficers', []):
                            if 'maxAge' in doc: doc.pop('maxAge')
                    # xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
                    #

                    #
                    # ============================================================
                    # analysis
                    # ============================================================
                    _, response_status, req = self.requestHandler("yahoo", analysis_url, 20, {}, False, False)
                    analysis_json = json.loads(re.search(r'root.App.main\s+=\s+(\{.*\})', req).groups()[0])
                    analysis_json = analysis_json['context']['dispatcher']['stores']['QuoteSummaryStore']
                    response_json['analysis']['earningsTrend'] = analysis_json['earningsTrend']

                    if 'maxAge' in response_json['analysis']['earningsTrend']:
                        response_json['analysis']['earningsTrend'].pop('maxAge')
                    for doc in response_json['analysis']['earningsTrend'].get('trend', []):
                        if 'maxAge' in doc: doc.pop('maxAge')
                    response_json['analysis']['earningsHistory'] = analysis_json['earningsHistory']

                    if 'maxAge' in response_json['analysis']['earningsHistory']:
                        response_json['analysis']['earningsHistory'].pop('maxAge')
                    for doc in response_json['analysis']['earningsHistory'].get('history', []):
                        if 'maxAge' in doc: doc.pop('maxAge')
                    # xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
        except Exception:
            print traceback.format_exc()
        return finance_url, response_json

    def getYahooData(self, company_json, company_name, company_id):
        finance_json = {}
        results = []
        try:
            finance_json['yearly'] = {}
            finance_json['quarterly'] = {}
            finance_json['profile'] = {}
            finance_json['analysis'] = {}
            try:
                with ThreadPoolExecutor(16) as pool:
                    futures = [pool.submit(self.get_json, tick) for tick in company_json['ticker']]
                    results = [r.result() for r in as_completed(futures)]
                    results = [(url, res) for url, res in results if res['yearly'] or res['quarterly']]
            except Exception:
                results = []
                print traceback.format_exc()
            if results:
                _results = []
                for fin_url, res_json in results:
                    if self.cleaner_obj.synonymsMatch(res_json['company_name']) == self.cleaner_obj.synonymsMatch(company_json['company_name']):
                        _results.append((fin_url, res_json))
                if _results:
                    results = _results
                    self.make_fin_json(results, finance_json)
                else:
                    self.make_fin_json(results, finance_json)

            finance_json['crawled_timestamp'] = self.current_milli_time()
            finance_json['source_name'] = 'yahoo'
            self.dumpJson(finance_json, company_name, company_id)
            if 'profile' in finance_json: del finance_json["profile"]
            if "analysis" in finance_json: del finance_json["analysis"]
            if "currency" not in finance_json : finance_json['currency'] = "USD"
            finance_json['format'] = "MILLION"
            self.referencer.insights("yahoo",finance_json)
            self.referencer.yahooFinance(finance_json)
            finance_json['yearly'] = self.changeKeys(finance_json['yearly'])
            finance_json['quarterly'] = self.changeKeys(finance_json['quarterly'])
            finance_json['insights'] = self.changeKeys(finance_json['insights'])
            if "source_link" not in finance_json : finance_json['source_link'] = []
        except Exception:
            print traceback.format_exc()
        return finance_json

    def run(self, gearman_job, gearman_data):
        print "in yahoo run"
        data_dict = json.loads(gearman_data.data)
        data_dict["crawler_type"] = "finance"
        data_dict["crawler_name"] = "yahoo"
        data_dict["module_name"] = "finance"
        company_json = data_dict["company_json"]
        company_name = company_id = ""
        company_dict = data_dict["company_data"]
        if company_dict:
            company_id = company_dict[0]["id"]
            company_name = company_dict[0]["company_name"]
        data_dict["data"] = self.getYahooData(company_json, company_name, company_id)
        del company_dict
        del company_json
        print "call sent to accumulator... "
        self.gm_client.submit_job("finance_accumulator", data=json.dumps(data_dict), background=True, wait_until_complete=False)

        return ""


if __name__ == '__main__':
    try:
        obj = FinancialYahoo()
        print "waiting..."
        obj.gm_worker.work()
    except Exception:
        print traceback.format_exc()
