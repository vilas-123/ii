import yahoo_finance
import re
import time
import os
import json
from bs4 import BeautifulSoup
from financial.cleanDataOfKableInsideYahoo import cleanDataOfKableInsideYahoo
from selenium import webdriver
from selenium.webdriver.common.keys import Keys
import selenium.webdriver.support.ui as ui
import pickle
from pyvirtualdisplay import Display
from common.get_proxy import GetProxyClass
import traceback
from copy import deepcopy
from common.mongo_get_store import MongoGetStore
import gearman

class FinancialDetailsYahoo(object):
    def __init__(self):
        self.i = 0
        self.proxy_dict = GetProxyClass().getProxy()
        with open("./financial/financial_config.json") as filename:  #change this file path
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        # self.gm_client = GearmanClient([ str(self.config["gearmanip_selenium"]) + ":" + str(self.config["gearmanport_selenium"]) ])
        self.original_keys = { "kable": {}, "insideview" : {}, "yahoo" : {}}
        # self.yahoo_path = "./financial/yahoo_finance_data.json"
        self.yahoo_path = "yahoo_finance_data"
        self.referencer = cleanDataOfKableInsideYahoo()
        self.mongo_obj = MongoGetStore()
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["yahooCrawl"]), self.run )

    def getYahooTableData(self, soup, page_type):
        print "in getYahooTableData"
        reactid = "25"
        if page_type == "quaterly":
            reactid = "28"
        try:
            table = soup.find_all('table',{'data-reactid': reactid})
            table = BeautifulSoup(str(table), "lxml")
            table_data = [td for td in table.find_all('tr')]
            headers = []
            count = 1
            row_dict = {}
            for doc in table_data:
                doc_soup = BeautifulSoup(str(doc) , "lxml")
                key_val_list = [td.text for td in doc_soup.find_all("td")]
                if count == 1:
                    headers = key_val_list[1:]
                elif len(key_val_list) == len(headers)+1:
                    row_dict[key_val_list[0]] = dict(zip(headers,key_val_list[1:]))
                count += 1
        except Exception as e:
            row_dict = {}
            print "ERROR in getYahooTableData", e
        return row_dict

    def yahooCurrencyFormat(self,soup):
        currency=""
        format1=""
        #print soup
        currency = soup.find('span',{'data-reactid':'9'}).getText()
        currency = currency.split(".")[-1].split()[-1].split()[-1].strip()

        for span in soup.findAll('span'):
            #print span.text
            if "all numbers" in (span.text).lower():
                format1= str(span.text).split()[-1].strip().upper()
                break
        if not format1:
            format1="MILLION"
        # print ">>>>>>>>>>>>>>>>>>>>>",currency.upper(),format1
        return currency.upper(),format1

    def getYahooFinancials(self, company_json, mongo_company_name, org_company_id, original_company_name):
        print "in getYahooFinancials"
        flag = False
        company_finance_data = {
            "crawled_timestamp" : str(time.time()),
            "source_name" : ["yahoo"]
        }
        company_id = company_json['ticker']
        for tick in company_json["ticker"]:
            company_id = tick.strip()
            if not company_id:
                #search in file
                flag = True
            if not flag:
                company_name = original_company_name
                company_url = "https://in.finance.yahoo.com/quote/" + company_id + "/financials?p=" + company_id
                # # print "******************",company_url
                try:
                    data = yahoo_finance.yql.urlopen(company_url)
                    soup = BeautifulSoup(data.read(), "lxml")
                    #company_finance_data['currency'] = soup.find('span',{'data-reactid':'10'}).text.split(".")[-1].split()[-1].strip()
                    company_finance_data['currency'],company_finance_data['format'] = self.yahooCurrencyFormat(soup)
                    if company_finance_data['currency'] == "STATEMENT":
                        company_finance_data["currency"] = ""
                    company_finance_data["yearly"] = self.getYahooTableData(soup, "yearly")
                    if company_finance_data["yearly"]:
                        try:
                            # job_request = self.gm_client.submit_job("SELENIUM_YAHOO", company_url)
                            # if job_request and job_request.complete:
                            #     result = job_request.result

                            display = Display(visible=0, size=(800, 600))
                            display.start()
                            chrome_options = webdriver.ChromeOptions()
                            chrome_options.add_argument('--no-sandbox')
                            driver = webdriver.Chrome("/usr/local/bin/chromedriver", chrome_options = chrome_options)
                            driver.get(company_url)
                            wait = ui.WebDriverWait(driver,10)
                            wait.until(lambda driver: driver.find_element_by_xpath('//*[@id="Col1-1-Financials-Proxy"]/section/div[1]/div[2]/button'))
                            driver.find_element_by_xpath('//*[@id="Col1-1-Financials-Proxy"]/section/div[1]/div[2]/button/div/span').click()
                            time.sleep(2)
                            html = (driver.page_source).encode('utf-8')
                            driver.quit()
                            display.stop()

                            soup = BeautifulSoup(html, "lxml")
                            # soup = BeautifulSoup(result, "lxml")
                            company_finance_data["quarterly"] = self.getYahooTableData(soup, "quaterly")
                            if company_finance_data:
                                company_finance_data["company_name"] = original_company_name
                                company_finance_data["company_id"] = org_company_id
                                # company_finance_data["original_company_name"] = original_company_name
                                self.dumpJson(company_finance_data, self.yahoo_path)
                                company_finance_data=self.referencer.yahooFinance(company_finance_data)
                                company_finance_data['source_link'] = [company_url]
                                company_finance_data['source_name'] = ['yahoo']
                                company_finance_data['crawled_timestamp'] = str(time.time())
                                self.original_keys['yahoo'] = deepcopy(company_finance_data)
                                if 'yearly' in company_finance_data and company_finance_data['yearly']:
                                    company_finance_data['yearly'] = self.changeKeys(company_finance_data['yearly'])
                                if 'quarterly' in company_finance_data and company_finance_data['quarterly']:
                                    company_finance_data['quarterly'] = self.changeKeys(company_finance_data['quarterly'])
                                # print company_finance_data
                                break
                        except Exception as e:
                            print "Exception Selenium in getYahooFinance: " , e
                            print traceback.format_exc()
                except Exception as e:
                    print "No financial data in Yahoo" , e
                    print traceback.format_exc()
        return company_finance_data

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
        print "yahoo run"
        data_dict =  json.loads(gearman_data.data)
        data_dict["data"] = {}
        data_dict["crawler_type"] = "finance"
        data_dict["crawler_name"] = "yahoo"
        data_dict["fresh_data"] = False
        req_obj_kable = data_dict["req_obj_kable_pkl"]
        company_json = data_dict["company_json"]
        mongo_company_name = data_dict["mongo_company_name"]
        original_company_name = data_dict["original_company_name"]
        company_id = data_dict["company_id"]
        if not data_dict["mongo_data"] or data_dict["recrawling"]:
            data_dict["fresh_data"] = True
            data_dict["data"] = self.getYahooFinancials(company_json, mongo_company_name, company_id, original_company_name)

        else : data_dict["data"] = data_dict["mongo_data"]
        # print data_dict
        self.gm_client.submit_job(str(self.worker_names["finance_accumulator"]), data=json.dumps(data_dict), background = True)
        return ""


if __name__ == '__main__':

    try:
        # SocketConnection().connect()
        obj = FinancialDetailsYahoo()
        print "waiting..."
        obj.gm_worker.work()
    except Exception as e:
        print e
        pass
