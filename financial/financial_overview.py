import yahoo_finance
import re, time, os, json
from bs4 import BeautifulSoup
from cleanDataOfKableInsideYahoo import cleanDataOfKableInsideYahoo
from selenium import webdriver
from selenium.webdriver.common.keys import Keys
import selenium.webdriver.support.ui as ui
import pickle
from pyvirtualdisplay import Display
from common.get_proxy import GetProxyClass
import traceback
from copy import deepcopy
from common.mongo_get_store import MongoGetStore

class FinancialDetails(object):
    
    def __init__(self, req_obj_iv , req_obj_kable, proxy_dict):
        self.i = 0
        self.proxy_dict = GetProxyClass().getProxy()
        with open("./financial/financial_config.json") as filename:  #change this file path
            self.config = json.load(filename)
        # self.gm_client = GearmanClient([ str(self.config["gearmanip_selenium"]) + ":" + str(self.config["gearmanport_selenium"]) ])
        self.thread_dict_finance = { "kable": {}, "insideview" : {}, "yahoo" : {}}
        self.original_keys = { "kable": {}, "insideview" : {}, "yahoo" : {}}
        # self.yahoo_path = "./financial/yahoo_finance_data.json"
        # self.kable_path = "./financial/kable_finance_data.json"
        # self.inside_view_path = "./financial/insideView_finance_data.json"
        self.yahoo_path = "yahoo_finance_data"
        self.kable_path = "kable_finance_data"
        self.inside_view_path = "insideView_finance_data"
        self.req_obj_inside_view = ""
        self.req_obj_kable = ""
        if req_obj_iv:
            self.req_obj_inside_view = pickle.loads(req_obj_iv)
        if req_obj_kable:
            self.req_obj_kable = pickle.loads(req_obj_kable)
        self.kable_currency = ''
        self.referencer = cleanDataOfKableInsideYahoo()
        self.mongo_obj = MongoGetStore()
        
    def getYahooTableData(self, soup):
        print "in getYahooTableData"
        try:
            table = soup.find_all('table',{'data-reactid':'29'})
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
        currency = str(soup.find('span',{'data-reactid':'10'}).text).split(".")[-1].split()[-1].strip()
        for span in soup.findAll('span'):
            #print span.text
            if "all numbers" in (span.text).lower():
                format1= str(span.text).split()[-1].strip().upper()
                break
        if not format1:
            format1="THOUSANDS"
        return str(currency).upper(),format1

    def getYahooFinancials(self, company_json, mongo_company_name):
        print "in getYahooFinancials"
        flag = False
        company_finance_data = {}
        company_id = company_json['ticker']
        for tick in company_json["ticker"]:
            company_id = tick.strip()
            if not company_id:
                #search in file
                flag = True
            if not flag:
                company_name = company_json["company_name"]
                company_url = "https://in.finance.yahoo.com/quote/" + company_id + "/financials?p=" + company_id
                # print company_url
                try:
                    data = yahoo_finance.yql.urlopen(company_url)
                    soup = BeautifulSoup(data.read(), "lxml")
                    #company_finance_data['currency'] = soup.find('span',{'data-reactid':'10'}).text.split(".")[-1].split()[-1].strip()
                    company_finance_data['currency'],company_finance_data['format'] = self.yahooCurrencyFormat(soup)
                    company_finance_data["yearly"] = self.getYahooTableData(soup)
                    if company_finance_data["yearly"]:
                        try:
                            # job_request = self.gm_client.submit_job("SELENIUM_YAHOO", company_url)
                            # if job_request and job_request.complete:
                            #     result = job_request.result

                            display = Display(visible=0, size=(800, 600))
                            display.start()
                            driver = webdriver.Chrome()
                            driver.get(company_url)
                            wait = ui.WebDriverWait(driver,10)
                            wait.until(lambda driver: driver.find_element_by_xpath('//*[@id="quote-leaf-comp"]/section/div[1]/div[2]/button'))
                            driver.find_element_by_xpath('//*[@id="quote-leaf-comp"]/section/div[1]/div[2]/button').click()
                            time.sleep(2)
                            html = (driver.page_source).encode('utf-8')
                            driver.quit()
                            display.stop()

                            soup = BeautifulSoup(html, "lxml")
                            # soup = BeautifulSoup(result, "lxml")
                            company_finance_data["quarterly"] = self.getYahooTableData(soup)
                            if company_finance_data:
                                company_finance_data["company_name"] = mongo_company_name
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
                                self.thread_dict_finance["yahoo"] = company_finance_data
                                # print company_finance_data
                                break
                        except Exception as e:
                            print "Exception Selenium in getYahooFinance: " , e
                            print traceback.format_exc()
                except Exception as e:
                    print "No financial data in Yahoo" , e
                    print traceback.format_exc()
        # return company_finance_data

    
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
    
    def getKableFinancialDetails(self, company_json, mongo_company_name):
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
                company_financial_json['company_name'] = mongo_company_name
                for class_id in class_ids:
                    company_financial_json[class_id] = self.getKableTableData(soup,class_id)
                company_financial_json['currency'] = self.kable_currency
                company_financial_json['format'] = "MILLION"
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
                self.thread_dict_finance["kable"] = company_financial_json
            except Exception as e:
                print "Exception in getKableFinancialDetails: ", e
                print traceback.format_exc()
        except Exception as e:
            print "Exception in getKableFinancialDetails: ", e
            print traceback.format_exc()
        
        
        
        # return company_financial_json
    
    def insideviewCurrencyFormat(self,soup):
        currency=""
        format1=""
        for span in soup.findAll('span'):
            if "all numbers in" in (span.text).lower():
                format1= str(span.find("b").text).split()[0].strip().upper()
                currency= str(span.find("b").text).split()[-1].strip().upper()
                break
        #currency = (soup.find_all('span',{'class':"float_left"})[1].find("b"))#.content)#.split()[-1]
        #format = (soup.find_all('span',{'class':"float_left"})[1].find("b"))#.text).split()[1]
        if not format1:
            format1="MILLIONS"
        print str(currency).upper(),format1
        
    def getInsideViewFinancialDetails(self, company_json, mongo_company_name):
        print "in getInsideViewFinancialDetails"
        company_financial_json = {}
        company_id = re.findall(r'\&id\=(\d+)\&',company_json['inside_view_url'])
        insideView_url = "https://my.insideview.com/iv/companyinfo.do?methodToCall=getFinancialDetails&id=" + company_id[0]
        try:
            response = self.req_obj_inside_view.get(insideView_url, proxies = self.proxy_dict)
            soup = BeautifulSoup(response.content,'lxml')
            # company_financial_json['currency'] = (soup.find_all('span',{'class':"float_left"})[1].find("b").text).split()[-1]
            company_financial_json['currency'] ,company_financial_json['format']= self.insideviewCurrencyFormat(soup)

            dataCol35 = [value.text.strip() for value in soup.find_all('div',{'class':'dataCol35'})]
            dataCol35 = dataCol35[:len(dataCol35)/2]
            dataCol10 = [value.text.strip() for value in soup.find_all('div',{'class':'dataCol10'})]
            dataCol12 = [value.text.strip() for value in soup.find_all('div',{'class':'dataCol12'})]
            number_of_col_annual = len(dataCol10)/len(dataCol35)
            number_of_col_quarterly = len(dataCol12)/len(dataCol35)
            annual_headers = dataCol10[:number_of_col_annual]
            quarterly_headers = dataCol12[:number_of_col_quarterly]
            yearly_dict = {}
            quarterly_dict = {}
            count = 1
            for value in dataCol35[1:]:
                value_list1 = []
                value_list2 = []
                for val1 in dataCol10[count*number_of_col_annual:(count+1)*number_of_col_annual]:
                    value_list1.append(val1)
                for val2 in dataCol12[count*number_of_col_quarterly:(count+1)*number_of_col_quarterly]:
                    value_list2.append(val2)
                count += 1
                yearly_dict[value] = dict(zip(annual_headers,value_list1))
                quarterly_dict[value] = dict(zip(quarterly_headers,value_list2))
            company_financial_json["company_name"] = mongo_company_name
            self.dumpJson(company_financial_json , self.inside_view_path)
            company_financial_json=self.referencer.insideview(company_financial_json)
            company_financial_json['source_link'] = [insideView_url]
            company_financial_json['source_name'] = ['insideview']
            company_financial_json['crawled_timestamp'] = str(time.time())
            self.original_keys['insideview'] = deepcopy(company_financial_json)
            if 'yearly' in company_financial_json and company_financial_json['yearly']:
                company_financial_json['yearly'] = self.changeKeys(company_financial_json['yearly'])
            if 'quarterly' in company_financial_json and company_financial_json['quarterly']:
                company_financial_json['quarterly'] = self.changeKeys(company_financial_json['quarterly'])
            self.thread_dict_finance["insideview"] = company_financial_json
        except Exception,e:
            print "Exception in insideView : : ", e
            print traceback.format_exc()
        # return company_financial_json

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
        
    
        # print "in dumpJson"
        # if not os.path.exists(file_path):
        #     with open(file_path,'w') as file_obj:
        #         json.dump([company_financial_json],file_obj,indent = 4)
        # else:
        #     with open(file_path,'r') as file_obj:
        #         json_data = json.load(file_obj)
        #         json_data.append(company_financial_json)
        #     with open(file_path,'w') as file_obj:
        #         json.dump(json_data,file_obj)
                
    def changeKeys(self, dictionary):
       new_dict = {}
       if dictionary:
        timestamp = str(time.time()).split(".")[0]
        for key, value in dictionary.items():
            key = key + "@#@upvote:0@#@downvote:0@#@net_result:0@#@id:" + timestamp + "_" + str(self.i)
            new_dict[key] = value
            self.i = self.i + 1
       return new_dict
    

if __name__ == '__main__':
    FinancialDetails()
    
    
   
# https://my.insideview.com/iv/companyinfo.do?methodToCall=getFinancialDetails&id=1750717    
# https://my.insideview.com/iv/companyinfo.do?methodToCall=overview&id=724468&searchString=apple&searchIndex=0&pageIndex=0
# import re, requests
# from bs4 import BeautifulSoup
# url = 'https://finance.yahoo.com/q/is?s=AAPL&annual'
# r = requests.get(url)
# soup = BeautifulSoup(r.text, 'html.parser')
# pattern = re.compile('Net Income')
# title = soup.find('strong', text=pattern)
# row = title.parent.parent
# cells = row.find_all('td')[1:]
# values = [ c.text.strip() for c in cells ]
