import re
import json
import time
import datetime
import traceback
from dateutil import parser

import gearman
from pymongo import MongoClient
from dateutil.parser import parse
from bs4 import BeautifulSoup, NavigableString, Tag
from common.network_IO_requests import Helper
from common.get_proxy import GetProxyClass
from common.mongo_get_store import MongoGetStore
from recent_development.keymodification import KeyModification
from recent_development.news_heading_relevancy import NewsHeadingRelevancy


class MoneyControlCrawler(Helper):
    def __init__(self):
        super(MoneyControlCrawler, self).__init__()
        print "\n Inside MoneyControlCrawler "
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        self.proxy_dict = GetProxyClass().getProxy()
        self.mongo_obj = MongoGetStore()
        self.keymodification = KeyModification()
        self.gm_client = gearman.GearmanClient([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker = gearman.GearmanWorker([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker.register_task("tata_recent_development_money_control", self.main)
        self.reqd_keys = ["ANNUAL REPORT", "Shareholding Pattern", "Finished Products", "FINANCIALS"]
        self.functionCaller = {
                                     "All News": self.getCompanyNews
                              }

    def make_news_dict(self, soup):
        try:
            date = soup.span.text
            date = parser.parse(date).date()
            data = {
                    'date': date.strftime("%d/%m/%Y"),
                    'heading': re.sub(r'\s+', ' ', soup.h2.text).strip().capitalize(),
                    'link': soup.a['href'],
                    'snippet': re.sub(r'\s+', ' ', soup.p.text).strip()
                    }
        except Exception:
            data = {}
            print(traceback.format_exc())

        return data

    def getCompanyNews(self, company_name):
        data_list = []
        try:
            url = "https://www.moneycontrol.com/news/tags/{}.html".format(company_name)
            hostname, status_code, link_content = self.requestHandler("moneycontrol", url, timeout=5)
            if status_code == 200:
                soup = BeautifulSoup(link_content, 'html.parser')
                soup = soup.find('ul', {'id': 'cagetory'})
                if soup:
                    data_list = soup.find_all('li', {'class': 'clearfix'})
                    data_list = [self.make_news_dict(i) for i in data_list]
        except Exception:
            data_list = []
            print(traceback.format_exc())

        return data_list

    def getDataFromMongo(self, company_id):
        company_data = ""
        if self.config["mongo_security_flag"]:
            mongo_data_yahoo_obj = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        else:
            mongo_data_yahoo_obj = MongoClient()
        db = "tata_company_data"
        yahoo_collection = "yahoo_finance_data"
        company_data_mongo = mongo_data_yahoo_obj[db][yahoo_collection].find({"company_id": str(company_id)})
        for data in company_data_mongo:
            company_data = data
        return company_data

    def getCompanyProducts(self, link, sId):
        all_products_list = []
        try:
            all_tables = []
            columns = []
            row_values = []
            hostname, status_code, products_response = self.requestHandler("moneycontrol", link, timeout=5)
            # products_response = requests.get(link,proxies = self.proxy_dict,timeout = 5)
            if status_code == 200:
                soup = BeautifulSoup(products_response, "lxml")
                all_tables = soup.find_all("table", {"class": "table4"})
            if all_tables:
                for each_table in all_tables:
                    first_td = each_table.find("td")
                    if first_td.get("class") == ['detb']:
                        columns = each_table.find_all("td", {"class": "hed"})
                        columns = [each.text for each in columns]
                        for each in each_table:
                            if isinstance(each, NavigableString):
                                continue
                            elif isinstance(each, Tag):
                                temp_raw_values = each.find_all("td", {"class": "det brdB"})
                                if temp_raw_values:
                                    row_values.append([each.text for each in temp_raw_values])
            if columns and row_values:
                all_products_list.append(columns)
                all_products_list.extend(row_values)
                data_to_send = {"product": {"table_list": all_products_list}, "sId": sId, "source": "moneycontrol"}
                # socketIO.emit("company_details_accenture", json.dumps(data_to_send))
            # print json.dumps(data_to_send, indent=4)
        except Exception as e:
            print "\nError in getCompanyProducts", traceback.format_exc(), e

    def extractTable(self, table_div, div_type):
        try:
            # table = table_div.find_all("table")
            new_table = []
            tr = table_div.find_all("tr")
            table_dict = {}
            bghdr = ""
            bglgt = ""
            for row in tr:
                if "bghdr" in str(row):
                    bghdr = row.text.strip()
                    new_table.append(("bghdr", row.text.strip()))
                    bglgt = "-"
                    continue
                if "bglgt" in str(row):
                    bglgt = row.text.strip()
                    new_table.append(("bglgt", row.text.strip()))
                    continue
                new_tr = []
                td = row.find_all("td")
                for columns in td:
                    if columns.text:
                        if columns.text.strip():
                            new_tr.append(columns.text.strip())
                        else:
                            new_tr.append("-")
                if bghdr and bghdr not in table_dict:
                    table_dict[bghdr] = {}
                if bghdr and bghdr in table_dict and bglgt not in table_dict[bghdr]:
                    table_dict[bghdr][bglgt] = []
                if new_tr and bglgt and bghdr:
                    table_dict[bghdr][bglgt].append(new_tr)
                if new_tr:
                    new_table.append(new_tr)
            # print "-------", json.dumps(new_table, indent=4)
            # print "\n\n\n\n"
            # print json.dumps(table_dict, indent=4)
            if div_type == "div1":
                return new_table
            else:
                return table_dict
        except Exception as e:
            print e
            return {}

    def getShareHolding(self, link, sId):
        try:
            data_to_send = {}
            # link = "http://www.moneycontrol.com/company-facts/tatasteel/shareholding-pattern/TIS"
            headers = []
            vals = {}
            hostname, status_code, response = self.requestHandler("moneycontrol", link, timeout=5)

            # response = requests.get(link,proxies = self.proxy_dict,timeout = 5)
            if status_code == 200:
                soup = BeautifulSoup(response, "lxml")
                table_div1 = soup.find_all("div", {"class": "bgrgt01 MT10"})
                table_div2 = soup.find_all("div", {"class": "tbldata24"})
                if table_div1:
                    headers = self.extractTable(table_div1[0], "div1")
                if table_div2:
                    vals = self.extractTable(table_div2[0], "div2")
                if headers and vals:
                    data_to_send["sId"] = sId
                    data_to_send["shareholding_pattern_table_heading"] = vals
                    # socketIO.emit("company_details_accenture", json.dumps(data_to_send))
        except Exception as e:
            print "\nError in getShareHolding", traceback.format_exc(), e

    def main(self, gearman_job, gearman_data):
        try:
            news_list = []
            data = json.loads(gearman_data.data)
            data["source_name"] = "money_control"
            sId = data.get("socket_id", "")
            company_name = ''
            stripped_comp_name = ""
            last_crawl_timestamp = int(data["recent_development"]["crawled_timestamp_dict"].get("money_control",0))
            try:
                last_crawl_date = datetime.date.fromtimestamp(last_crawl_timestamp)
            except ValueError:
                # converting from milliseconds to seconds
                last_crawl_date = datetime.date.fromtimestamp(last_crawl_timestamp/1000)

            try:
                if "company_data" in data and data.get("company_data", []):
                    company_data = data["company_data"][0]
                    company_name = company_data.get("stripped_name", "")
                    stripped_comp_name = company_data.get("stripped_name", "")
                    news_list = self.getCompanyNews(stripped_comp_name)
                    if news_list:
                        news_list = map(
                            lambda d: self.keymodification.changeKeys(d, "money_control", time.time()),
                            NewsHeadingRelevancy().main(news_list, company_name, stripped_comp_name)
                        )
                    print ">>After count :", len(news_list)
            except Exception as e:
                print "\n Error in moneycontrol crawler : ", traceback.format_exc()
        except Exception as e:
            print "\nError in main", traceback.format_exc(), e
        data["data"] = news_list
        data["crawled_timestamp"] = int(time.time()) if data["data"] else last_crawl_timestamp
        print ":::::-----CALL TO ACCUMULATOR-----:::::"
        self.gm_client.submit_job("tata_recent_development_accumulator", data=json.dumps(data), background=True, wait_until_complete=False)
        return json.dumps({})


if __name__ == "__main__":
    mnc_obj = MoneyControlCrawler()
    mnc_obj.gm_worker.work()
    # mnc_obj.getCompanyNews("http://www.moneycontrol.com/company-article/wipro/news/W#W")
    # mnc_obj.getCompanyProducts("http://www.moneycontrol.com/annual-report/wipro/finished-products/W#W")
    # mnc_obj.main({"company_name" : "infosys"})
