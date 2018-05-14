import re
import json
import time
import datetime
import traceback

import gearman
import requests
from pymongo import MongoClient
from dateutil.parser import parse
from bs4 import BeautifulSoup, NavigableString, Tag

from common.get_proxy import GetProxyClass
from common.mongo_get_store import MongoGetStore
from recent_development.keymodification import KeyModification
from recent_development.news_heading_relevancy import NewsHeadingRelevancy


class MoneyControlCrawler(object):
    def __init__(self):
        print "\n Inside MoneyControlCrawler "
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        # if self.config["mongo_security_flag"]:
        #     self.client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        # else:
        #     self.client = MongoClient()
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.mongo_obj = MongoGetStore()
        self.keymodification = KeyModification()
        self.proxy_dict = GetProxyClass().getProxy()
        self.gm_client = gearman.GearmanClient([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker = gearman.GearmanWorker([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker.register_task(str(self.worker_names["recent_development_money_control"]), self.main)
        self.reqd_keys = ["ANNUAL REPORT", "Shareholding Pattern", "Finished Products", "FINANCIALS"]

        # self.money_control_finance = MoneyControlFinance()
        self.functionCaller = {
                                     # "Shareholding Pattern" : self.getShareHolding,
                                     # "Finished Products" : self.getCompanyProducts,
                                     # "FINANCIALS" : self.money_control_finance.main,
                                     "All News": self.getCompanyNews
                              }

    def getCompanySuggestions(self, company_name):
        reqd_data = []
        try:
            link = "http://www.moneycontrol.com/mccode/common/autosuggesion.php?query={}&type=1&format=json&callback=suggest1".format(company_name)
            link_response = requests.get(link,proxies = self.proxy_dict,timeout = 5)
            if link_response.status_code == 200:
                link_content = link_response.content
                match = re.search(r"^suggest1\((.*)\]\)", link_content)
                if match:
                    reqd_data = json.loads(match.group(1).decode('utf8') + "]")
        except Exception as e:
            print "\nError in main", traceback.format_exc(), e
        return reqd_data

    def validateCompanyData(self, company_data, ticker_ids):
        data_to_send = {}
        try:
            for each in company_data:
                if "pdt_dis_nm" in each and each["pdt_dis_nm"]:
                    match = re.findall(r"<span>(.*?)<\/span>", each["pdt_dis_nm"])
                    if match:
                        vals = map(lambda x: " " + x.strip().lower() + " ", match[0].split(","))
                        if len(set(ticker_ids) & set(vals)):
                            data_to_send = each
                            break
        except Exception as e:
            print "\nError in validateCompanyData", traceback.format_exc(), e
        return data_to_send

    def getAllLinks(self, link):
        data_to_send = {}
        try:
            all_a_tags = []
            link_response = requests.get(link,proxies = self.proxy_dict,timeout = 5)
            if link_response.status_code == 200:
                link_content = link_response.content
                soup = BeautifulSoup(link_content, "lxml")
                reqd_div = soup.find_all("div", {"class": "FL leftNav"})
                if reqd_div and len(reqd_div) == 1:
                    all_a_tags = reqd_div[0].find_all("a")
            if all_a_tags:
                for each_a_tag in all_a_tags:
                    if each_a_tag.text.strip() and each_a_tag["href"]:
                        data_to_send[each_a_tag.text.strip()] = "http://www.moneycontrol.com{}".format(each_a_tag["href"])
            # print json.dumps(data_to_send, indent = 4)
        except Exception as e:
            print "Error in getAllLinks", traceback.format_exc(), e
        return data_to_send

    def callAllCrawlers(self, link_dict, last_crawl_date, sId):
        result = []
        try:
            for each in self.functionCaller:
                if each in link_dict:
                    result = self.functionCaller[each](link_dict[each], last_crawl_date, sId)
        except Exception:
            print "\nError in callAllCrawlers", traceback.format_exc()

        return result

    def getCompanyNews(self, link, last_crawl_date, sId):
        # data_to_send = {}
        today = datetime.date.today()
        news_list = []
        try:
            current_year = datetime.datetime.now().year
            all_divs = []
            news_response = requests.get(link,proxies = self.proxy_dict,timeout = 5)
            if news_response.status_code == 200:
                soup = BeautifulSoup(news_response.content, "lxml")
                all_divs = soup.find_all("div", {"class": "MT15 PT10 PB10"})
            if all_divs:
                for each in all_divs:
                    temp_dict = {}
                    reqd_div = each.find(lambda tag: tag.name == 'div' and tag.get('class') == ['FL'])
                    if reqd_div:
                        a_tag = reqd_div.find("a")
                        p_tag = reqd_div.find(lambda tag: tag.name == 'p' and tag.get('class') == ['PT3'])
                        date_time = reqd_div.select(".a_10dgry")
                        add_flag = False
                        if date_time:
                            date_time = date_time[0].text
                            match = re.search(r'(\d{2} \w+ \d{1,4})', date_time)
                            if match:
                                match = match.group()
                                date = parse(match).date()
                                if last_crawl_date < date <= today:
                                    add_flag = True

                        if a_tag.has_attr('href') and a_tag.text and p_tag and p_tag.text and add_flag:
                            temp_dict["date"] = date.strftime('%d/%m/%Y')
                            temp_dict["heading"] = a_tag.text
                            temp_dict["link"] = "http://www.moneycontrol.com{}".format(a_tag["href"].encode('utf-8'))
                            temp_dict["snippet"] = p_tag.text
                            news_list.append(temp_dict)
                            # news_list.append(p_tag.text + " Source : " + "http://www.moneycontrol.com{}".format(a_tag["href"]))
            # if news_list:
            #     data_to_send["recent_news"] = {str(current_year): news_list, "source": "moneycontrol"}
            #     data_to_send["sId"] = sId
                # socketIO.emit("company_details_accenture", json.dumps(data_to_send))
            # print json.dumps(data_to_send, indent = 4)
        except Exception as e:
            print "\nError in getCompanyNews", traceback.format_exc(), e

        return news_list

    def getDataFromMongo(self, company_id):
        company_data = ""
        if self.config["mongo_security_flag"]:
            mongo_data_yahoo_obj = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        else:
            mongo_data_yahoo_obj = MongoClient()
        # mongo_data_yahoo_obj = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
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
            products_response = requests.get(link,proxies = self.proxy_dict,timeout = 5)
            if products_response.status_code == 200:
                soup = BeautifulSoup(products_response.text, "lxml")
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
            response = requests.get(link,proxies = self.proxy_dict,timeout = 5)
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, "lxml")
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
            all_links_dict = {}
            data = json.loads(gearman_data.data)
            data.update({"data": {}})
            data.update({"crawler_type": "recent_development"})
            data.update({"crawler_name": "money_control"})
            data.update({"fresh_data": False})
            unique_id = data.get("unique_id", "")
            sId = data.get("socket_id", "")
            company_name = ''
            stripped_comp_name = ""
            news_list = []
            data.update({"fresh_data": True})

            try:
                last_crawl_timestamp = int(data.get('money_control_last_crawl', 0))
                last_crawl_date = datetime.date.fromtimestamp(last_crawl_timestamp)
            except ValueError:
                # converting from milliseconds to seconds
                last_crawl_date = datetime.date.fromtimestamp(last_crawl_timestamp/1000)

            try:
                if "company_data" in data and data.get("company_data", []):
                    company_data = data["company_data"][0]
                    company_name = company_data.get("stripped_name", "")
                    stripped_comp_name = company_data.get("stripped_name", "")
                    tickers = map(lambda x: " " + x.lower().strip() + " ", filter(lambda x: len(x.strip()), company_data.get("ticker", "").split(",")))
                    reqd_data = self.getCompanySuggestions(company_name)
                    if reqd_data:
                        validated_data = self.validateCompanyData(reqd_data, tickers)
                        if validated_data:
                            link = validated_data.get("link_src", "")
                            all_links_dict = self.getAllLinks(link)
                        if all_links_dict:
                            news_list = self.callAllCrawlers(all_links_dict, last_crawl_date, sId)
                            print ">>before count :", len(news_list)
                            if news_list:
                                news_list = map(
                                    lambda d: self.keymodification.changeKeys(d, "money_control", time.time()),
                                    NewsHeadingRelevancy().main(news_list, company_name, stripped_comp_name)
                                )
            except Exception as e:
                print "\n Error in moneycontrol crawler : ", traceback.format_exc()

            data["data"] = news_list
            data[unique_id]["crawled_timestamp_dict"] = {"money_control": time.time() if data["data"] else last_crawl_timestamp}
            print ">>After count :", len(news_list)


        except Exception as e:
            print "\nError in main", traceback.format_exc(), e

        self.gm_client.submit_job(str(self.worker_names["recent_development_accumulator"]), data=json.dumps(data), background=True, wait_until_complete=False)
        print("Done......", company_name)
        return json.dumps({})


if __name__ == "__main__":
    mnc_obj = MoneyControlCrawler()
    mnc_obj.gm_worker.work()
    # mnc_obj.getCompanyNews("http://www.moneycontrol.com/company-article/wipro/news/W#W")
    # mnc_obj.getCompanyProducts("http://www.moneycontrol.com/annual-report/wipro/finished-products/W#W")
    # mnc_obj.main({"company_name" : "infosys"})
