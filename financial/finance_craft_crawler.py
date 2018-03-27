import json
import requests
import os
from bs4 import BeautifulSoup
import pandas as pd
from pymongo import MongoClient
import re
from copy import deepcopy
from common.get_proxy import GetProxyClass
from common.mongo_get_store import MongoGetStore
import gearman
import time
from time import sleep
from nltk.stem.wordnet import WordNetLemmatizer
from datetime import datetime, timedelta
from financial.cleanDataOfKableInsideYahoo import cleanDataOfKableInsideYahoo

class GetCraftData(object):
    """docstring fo GetCraftData."""
    def __init__(self):
        self.i = 0
        self.stop_list = []
        self.lemma = WordNetLemmatizer()
        with open("./financial/stop_list2", "r") as stoplistFile:
           for word in stoplistFile.readlines():
               self.stop_list.append(word.strip())
        with open("./web/craft_config.json", "r") as filename:
            self.craft_config = json.load(filename)
        self.craft_config['craft_session_create_time'] = 0

        self.referencer = cleanDataOfKableInsideYahoo()
        self.SEARCH_URL = 'https://craft.co/frontend/api/search_companies/list?q={}&tags=&cities=&countries=&investors=&companies=apple&locationType=&order=&page=0&companyList=&jobCategories=&locations=&company=&bsizes=&egrowthes=&tcompanies=&fundings=&lastFundings=&revenues=&marketCaps=&layout=&type=companies'
        self.UNIVERSAL_SEARCH_URL = 'https://craft.co/frontend/api/universal-search?q={}'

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
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        if self.config["mongo_security_flag"]:
            self.mongo_rawdata_craft_obj  = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        else:
            self.mongo_rawdata_craft_obj = MongoClient()
        self.proxy_dict = GetProxyClass().getProxy()
        with open("./financial/financial_config.json") as filename:  #change this file path
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.original_keys = { "kable": {}, "craft" : {}, "yahoo" : {}, "pivotal": {}}
        # self.mongo_obj = MongoGetStore()
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["craftCrawl"]), self.run )

    def htmlParser(self, table):

        n_columns = 0
        n_rows=0
        column_names = []
        # json_dict = {}
        for row in table.find_all('tr'):
            # Determine the number of rows in the table
            td_tags = row.find_all('td')
            if len(td_tags) > 0:
                n_rows+=1
                if n_columns == 0:
                    # Set the number of columns for our table
                    n_columns = len(td_tags)
            # Handle column names if we find them
            th_tags = row.find_all('th')
            if len(th_tags) > 0 and len(column_names) == 0:
                for th in th_tags:
                    column_names.append(th.get_text())
        # Safeguard on Column Titles
        if len(column_names) > 0 and len(column_names) != n_columns:
            raise Exception("Column titles do not match the number of columns")

        columns = column_names if len(column_names) > 0 else range(0,n_columns)
        df = pd.DataFrame(columns = columns,
                          index= range(0,n_rows))
        row_marker = 0
        for row in table.find_all('tr'):
            column_marker = 0
            columns = row.find_all('td')
            for column in columns:
                df.iat[row_marker,column_marker] = column.get_text()
                column_marker += 1
            if len(columns) > 0:
                row_marker += 1
        json_string = df.to_json(orient='records')

        return json_string

    def getData(self, company_name):
        key_people = {}
        capital_summary = {}
        competitors = {}
        finance_table = {}
        json_yearly = {}
        json_quarterly = {}

        url = "https://craft.co/" +  "-".join(company_name.split())+"/metrics#income-statement"
        response_from_ask = requests.get(url,headers = self.headers)
        soup = BeautifulSoup(response_from_ask.content, 'html.parser')
        print "\n","**********"*10
        # raw_input()
        # with open("../soup.txt","w") as soup_file:
        #     soup_file.write(soup)

        # print "soup written in file", soup
        # raw_input()
        soup_content = soup.find_all('div',{'class':'company-metrics'})
        # capital_summary_data = soup.find_all('div', {'class': 'row cp-stats-block'})
        # summary = soup_content[0].text
        # key_people_list = soup.find_all('div', {'class':'key-people__list'})
        # competitors_list = soup.find_all('div', {'class':'cp-similar-companies'})
        table_contents = soup.find_all('table', {'class': 'table table-striped metrics-table'})

        # for name, position in zip(key_people_list[0].find_all('h3',{'class': 'key-people__name'}), key_people_list[0].find_all('div',{'class': 'key-people__position'})):
        #     key_people[position.text] = name.text
        # for tag, value in zip(capital_summary_data[0].find_all('div',{'class':'cp-stats-block__title'}), capital_summary_data[0].find_all('div',{'class':'cp-stats-block__value'})):
        #     capital_summary[tag.text] = value.text
        #
        # for competitor_name, domain in zip(competitors_list[0].find_all('div',{'class':'cp-similar-companies__name'}), competitors_list[0].find_all('div',{'class':'cp-similar-companies__tags'})):
        #     if domain.text in competitors:
        #         competitors[domain.text].append(competitor_name.text)
        #     else:
        #         competitors[domain.text] = [competitor_name.text]
        for each_table in table_contents:
            json_string = self.htmlParser(each_table)
            # print "json_string :: ",json_string,"\n","*"*50

            for each in json.loads(json_string):
                if each.get("","") and 'FY' in " ".join(each.keys()):
                    key = each[""]
                    key = key.strip()
                    key = re.sub(r"[^0-9a-zA-Z()* ]", " ", key)
                    key = key.strip()
                    del each[""]
                    json_yearly[key] = each

                elif each.get("",""):
                    key = each[""]
                    key = key.strip()
                    print ">>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>"
                    key = re.sub(r"[^0-9a-zA-Z()* ]", " ", key)
                    key = key.strip()
                    del each[""]
                    json_quarterly[key] = each

                if each.get("0","") and 'FY' in " ".join(each.keys()):
                    key = each["0"]
                    value = each["1"]
                    key = key.strip()
                    key = re.sub(r"[^0-9a-zA-Z()* ]", " ", key)
                    key = key.strip()
                    json_yearly[key] = value

                elif each.get("0",""):
                    key = each["0"]
                    value = each["1"]
                    key = key.strip()
                    key = re.sub(r"[^0-9a-zA-Z()* ]", " ", key)
                    key = key.strip()
                    json_quarterly[key] = value

                if each.get("USD", "") and 'FY' in " ".join(each.keys()):
                    key = each["USD"]
                    key = key.strip()
                    key = re.sub(r"[^A-Za-z0-9()* ]", " ", key)
                    key = key.strip()
                    del each["USD"]
                    json_yearly[key] = each

                elif each.get("USD", "") :
                    key = each["USD"]
                    key = key.strip()
                    key = re.sub(r"[^A-Za-z0-9()* ]", "", key)
                    key = key.strip()
                    del each["USD"]
                    json_quarterly[key] = each
        for key, value in json_quarterly.iteritems():
            # print "json_quarterly_key :: ", key,"\n","*"*50
            if isinstance(value, dict):
                for val_key, val_value in value.iteritems():
                    val_value = re.sub(r'[^\x00-\x7F]','', val_value)
                    value[val_key] = re.sub(r'[\$]','', val_value)
                    # val_value = re.sub(r'[\$]','', val_value)
                    val_value = re.sub(r'[\$\(\)]','', val_value)

                    if 'b' in str(val_value):
                        value[val_key] = str(float(re.sub('b','',str(val_value)))*1000)
                    if 'm' in str(val_value):
                        value[val_key] = str(float(re.sub('m','',str(val_value)))*1)
            if isinstance(value, unicode):
                value = re.sub(r'[^\x00-\x7F]','', value)
                value = re.sub(r'[\$\(\)]','', value)

                if 'b' in str(value):
                    value = str(float(re.sub('b','',str(val_value)))*1000)
                if 'm' in str(value):
                    value = str(float(re.sub('m','',str(val_value)))*1)
            json_quarterly[key] = value
            # print "json_quarterly :: ", json_quarterly[key] ,"\n","*"*50

        for key, value in json_yearly.iteritems():
            # print "json_yearly_key :: ", key, "\n", "*"*50
            if isinstance(value, dict):
                for val_key, val_value in value.iteritems():
                    val_value = re.sub(r'[^\x00-\x7F]','', val_value)
                    value[val_key] = re.sub(r'[\$]','', val_value)
                    val_value = re.sub(r'[\$\(\)]','', val_value)
                    if 'b' in str(val_value):
                        value[val_key] = str(float(re.sub('b','',str(val_value)))*1000)
                    if 'm' in str(val_value):
                        value[val_key] = str(float(re.sub('m','',str(val_value)))*1)
            if isinstance(value, unicode):
                value = re.sub(r'[^\x00-\x7F]','', value)
                value = re.sub(r'[\$\(\)]','', value)
                if 'b' in str(value):
                    value = str(float(re.sub('b','',str(val_value)))*1000)
                if 'm' in str(value):
                    value = str(float(re.sub('m','',str(val_value)))*1)
            json_yearly[key] = value
            # print "json_yearly :: ", json_yearly[key], "\n", "*"*50
        # print json_quarterly,"*********"*10, "\n", json_yearly
        return json_quarterly, json_yearly, url

    def create_store(self):
        default_dict = {
            'craft_id': '',
            'site_link': {
                'craft': ''
            }
        }

        return default_dict

    def checkSessionValidty(self):

        if self.craft_config["craft_session_create_time"] > int(datetime.now().strftime("%s")):
            session = self.session
        else:
            self.session = requests.Session()
            session = self.session
            self.craft_config["craft_session_create_time"] = int((datetime.now()+timedelta(minutes=30)).strftime("%s"))
            if isinstance(self.craft_config, dict):
                print "writing new timestamp"
                with open("./web/craft_config.json", "w") as filename:
                    filename.write(json.dumps(self.craft_config))
        return session

    def get_search_json(self, session, query):
        session.headers.update(self.headers)
        req = session.get(query)
        print req.status_code
        info_dict = req.json()
        return info_dict

    def company_name_norm(self, company_name):
        company_name = re.sub('\(.*?\)', '', company_name)
        company_name = company_name.replace('-', ' ')
        # company_name = [''.join([char for char in word if char.isalpha()]).lower()
                        # for word in word_tokenize(company_name)]
        company_name = [''.join([char for char in word if char.isalpha()]).lower()
                        for word in company_name.split()]
        company_name = [self.lemma.lemmatize(word) for word in company_name]
        company_name = [word.lower() for word in company_name if word.lower() not in self.stop_list]
        company_name = ' '.join(company_name)
        return str(company_name.encode('utf-8'))

    def process_craft_json(self, session, company):
        company_store = {}
        company_store['company_name'] = company.strip().lower()
        company_store['company_data_list'] = []

        info_dict = self.get_search_json(session, self.SEARCH_URL.format(company.strip()))
        info_dict = [i for i in info_dict['items'] if 'company_type' in i.keys()]
        items = [
                        i for i in info_dict
                        if
                        re.match(company.strip().lower(), i['name'].lower())
                    ]
        if not items:
            # Second Pass -- using stop-word list
            if self.stop_list:
                print 'Second search for company ', company, ':....'
                company_norm = self.company_name_norm(company)
                items = [i for i in info_dict if re.match(company_norm.strip().lower(),  self.company_name_norm(i['name'].lower()))]

            if not items:
                # Third pass -- using universal search
                print 'Third search for company ', company_norm, ':....'
                string = ''
                for char in company_norm:
                    string = string + char
                    u_info_dict = self.get_search_json(session, self.UNIVERSAL_SEARCH_URL.format(string))
                    sleep(1)
                    if not u_info_dict:
                        break
                    temp = u_info_dict

                u_info_dict = temp

                if u_info_dict:
                    items = []
                    cmp_split = company_norm.strip().lower().split()
                    for i in u_info_dict:
                        truth_table = [
                         word in self.company_name_norm(i['name'].lower()).split()
                         for word in cmp_split
                         ]
                        print truth_table

                        prob = truth_table.count(True) / float(len(truth_table))
                        print 'probability : ', prob
                        if prob >= 0.5:
                            items.append(i)

                    for item in items:
                        store = self.create_store()
                        site_link = item['payload']['url'][1:]
                        store['site_link']['craft'] = site_link if site_link else None

                        image_url = item['payload']['image_url']
                        craft_id = image_url.split('/')[-2]
                        store['craft_id'] = craft_id if craft_id.isdigit else None
                        company_store['company_data_list'].append(store)
                        print store

                    if items:
                        return company_store
        if items:
            for item in items:
                store = self.create_store()

                store['site_link']['craft'] = item['slug']

                store['craft_id'] = item['id']
                company_store['company_data_list'].append(store)

            return company_store
        else:
            print company.title(), 'not found!', '='*70
            return ""

    def getFinancialdata(self, company_json, company_id, company_name, original_company_name):
        print "in Financial Data"
        session = self.checkSessionValidty()
        company_financial_json = {}

        company_store = self.process_craft_json(session, company_name)
        print "company store >>>>>>>>>>", company_store
        if company_store:
            company_name = company_store['company_data_list'][0]['site_link']['craft']
        db = "tata_company_data"
        craft_collection = "craft_finance_data"
        craft_data_quarterly, craft_data_yearly, url = self.getData(company_name)

        company_financial_json = {"yearly":craft_data_yearly, "quarterly":craft_data_quarterly, "company_name":company_name}
        try:
            if not self.mongo_rawdata_craft_obj[db][craft_collection].find({"company_id" : company_id}).count():
                self.mongo_rawdata_craft_obj[db][craft_collection].insert({"company_name":company_name,"company_id":company_id, "yearly":craft_data_yearly, "quarterly":craft_data_quarterly, "currency":"USD", "format":"MILLION"})
            company_financial_json['currency'] = 'USD'
            company_financial_json['format'] = "MILLION"
            company_financial_json = self.referencer.craftFinance(company_financial_json)

            company_financial_json["company_id"] = company_id
            company_financial_json["original_company_name"] = original_company_name
            company_financial_json['source_link'] = [url]
            company_financial_json['source_name'] = ['craft']
            company_financial_json['crawled_timestamp'] = str(time.time())
            self.original_keys['craft'] = deepcopy(company_financial_json)
            if 'yearly' in company_financial_json and company_financial_json['yearly']:
                company_financial_json['yearly'] = self.changeKeys(company_financial_json['yearly'])
            if 'quarterly' in company_financial_json and company_financial_json['quarterly']:
                company_financial_json['quarterly'] = self.changeKeys(company_financial_json['quarterly'])
        except Exception as e:
            print e
        return company_financial_json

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
        print "in craft crawler run"
        # print data_dict,"\n","*"*50
        data_dict =  deepcopy(json.loads(gearman_data.data))
        data_dict["crawler_type"] = "finance"
        data_dict["crawler_name"] = "craft"
        data_dict["fresh_data"] = False
        data_dict["data"] = {}
        company_name = data_dict["company_data"][0]["stripped_name"]
        company_json = data_dict["company_json"]
        mongo_company_name = data_dict["mongo_company_name"]
        original_company_name = data_dict["original_company_name"]
        company_id = data_dict["company_id"]
        data_dict['format'] = "MILLION"
        craft_data = {}

        if not data_dict["mongo_data"] or data_dict["recrawling"]:
            data_dict["fresh_data"] = True
            craft_data = self.getFinancialdata(company_json, company_id, company_name, original_company_name)
            data_dict["data"] = craft_data

        else: data_dict["data"] = data_dict["mongo_data"]
        # print data_dict
        self.gm_client.submit_job(str(self.worker_names["finance_accumulator"]), data=json.dumps(data_dict), background = True, wait_until_complete=False)

        return ""


if __name__ == "__main__":
    # company = raw_input("Enter company name \n")
    # print GetCraftData().run(company)

    try:
        # SocketConnection().connect()
        obj = GetCraftData()
        print "waiting..."
        obj.gm_worker.work()
    except Exception as e:
        print e
