from research.money_control_finance import MoneyControlFinance
from common.get_proxy import GetProxyClass
from bs4 import BeautifulSoup, NavigableString, Tag
from socketIO_client import SocketIO
from pymongo import MongoClient
import traceback
import datetime
import requests
import gearman
import json
import re
import sys

reload(sys)
sys.setdefaultencoding("utf-8")

socketIO = SocketIO('localhost', 9054, transports=['websocket'])

class MoneyControlCrawler(object):
    def __init__(self):
        self.reqd_keys = [ "Location", "ANNUAL REPORT", "Shareholding Pattern", "Finished Products", "FINANCIALS"]
        self.gm_client = gearman.GearmanClient(['localhost:4730'])
        self.gm_worker = gearman.GearmanWorker(['localhost:4730'])
        self.gm_worker.register_task("money_control_worker", self.main)
        self.money_control_finance = MoneyControlFinance()
        self.functionCaller = {
                                     "Finished Products" : self.getCompanyProducts,
                                     "FINANCIALS" : self.money_control_finance.main,
                                     "All News" : self.getCompanyNews,
                                     "Shareholding Pattern" : self.getShareHolding,
                                     "Location" : self.getLocation
                              }
        # self.mongo_data_yahoo_obj = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        if self.config["mongo_security_flag"]:
            self.mongo_data_yahoo_obj = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        else:
            self.mongo_data_yahoo_obj = MongoClient()
        self.db = "tata_company_data"
        self.collections = ["accenture_money_control_news_data"]
        self.collection_mapper = {
                                    "All News" : ["accenture_money_control_news_data"],
                                    "Finished Products" : ["accenture_money_control_products_data"],
                                    "Shareholding Pattern" : ["accenture_money_control_shareholding_data"],
                                    "FINANCIALS" : ["accenture_money_control_finance_data"],
                                    "Location" : ["accenture_money_control_location_data"]
                                 }
        self.proxy_dict = GetProxyClass().getProxy()

    def getCompanySuggestions(self, company_name):
        reqd_data = []
        try:
            company_names = []
            if len(company_name.strip().split()) > 2:
                split_names = company_name.strip().split()
                company_names = [company_name, " ".join(split_names[0:len(split_names)-1])]
            else:
                company_names = [company_name]
            # import pdb; pdb.set_trace()
            for each in company_names:
                link = "http://www.moneycontrol.com/mccode/common/autosuggesion.php?query={}&type=1&format=json&callback=suggest1".format(each)
                link_response = requests.get(link,proxies=self.proxy_dict, timeout= 7)
                if link_response.status_code:
                    link_content = link_response.content
                    match = re.search( r"^suggest1\((.*)\]\)", link_content)
                    if match:
                        reqd_data =  json.loads(match.group(1).decode('utf8') +"]")
                        break
        except Exception as e:
            print "\nError in main", traceback.format_exc(), e
        return reqd_data

    def validateCompanyData(self, company_data, ticker_ids):
        data_to_send = {}
        try:
            for each in company_data:
                # import pdb; pdb.set_trace()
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
            link_response = requests.get(link,proxies=self.proxy_dict, timeout= 7)
            if link_response.status_code == 200:
                link_content = link_response.content
                soup = BeautifulSoup(link_content, "lxml")
                reqd_div = soup.find_all("div",{"class":"FL leftNav"})
                if reqd_div and len(reqd_div) == 1:
                    all_a_tags = reqd_div[0].find_all("a")
            if all_a_tags:
                for each_a_tag in all_a_tags:
                    if each_a_tag.text.strip() and each_a_tag["href"]:
                        data_to_send[each_a_tag.text.strip()] = "http://www.moneycontrol.com{}".format(each_a_tag["href"])
            print json.dumps(data_to_send, indent = 4)
        except Exception as e:
            print "Error in getAllLinks", traceback.format_exc(), e
        return data_to_send

    def callAllCrawlers(self, link_dict, sId, company_data, to_crawl_fields):
        try:
            for each in self.functionCaller:
                if each in link_dict and each in to_crawl_fields:
                    self.functionCaller[each](link_dict[each], sId, company_data, False)
        except Exception as e:
            print "\nError in callAllCrawlers", traceback.format_exc(), e

    def getCompanyNews(self, link, sId, company_data, mongo_flag = False):
        data_to_send = {}
        try:
            if not mongo_flag:
                current_year = datetime.datetime.now().year
                news_list = []
                all_divs = []
                news_response = requests.get(link,proxies=self.proxy_dict, timeout= 7)
                if news_response.status_code == 200:
                    soup = BeautifulSoup(news_response.content, "lxml")
                    all_divs = soup.find_all("div", {"class" : "MT15 PT10 PB10"})
                if all_divs:
                    for each in all_divs:
                        temp_dict = {}
                        reqd_div = each.find(lambda tag: tag.name == 'div' and tag.get('class') == ['FL'])
                        if reqd_div:
                            a_tag = reqd_div.find("a")
                            p_tag = reqd_div.find(lambda tag: tag.name == 'p' and tag.get('class') == ['PT3'])
                            if a_tag["href"] and a_tag.text and p_tag and p_tag.text:
                                # temp_dict["headline"] = a_tag.text # temp_dict["link"] = "http://www.moneycontrol.com{}".format(a_tag["href"]) # temp_dict["summary"] = p_tag.text
                                news_list.append(p_tag.text + " Source : " + "http://www.moneycontrol.com{}".format(a_tag["href"]))
                if news_list:
                    mongo_data = {}
                    data_to_send["recent_news"] = { str(current_year) : news_list, "source" : "moneycontrol"}
                    data_to_send["sId"] = sId
                    socketIO.emit("company_details_accenture", json.dumps(data_to_send))
                    mongo_data["recent_news"] = { str(current_year) : news_list, "source" : "moneycontrol"}
                    mongo_data["company_id"] = company_data["id"]
                    mongo_data["company_data"] = company_data
                    self.dumpInMongo(mongo_data, "accenture_money_control_news_data")
            else:
                company_id = company_data["id"]
                mongo_data = self.mongo_data_yahoo_obj[self.db]["accenture_money_control_news_data"].find_one({"company_id" : str(company_id)})
                data_to_send["recent_news"] = mongo_data["recent_news"]
                data_to_send["sId"] = sId
                socketIO.emit("company_details_accenture", json.dumps(data_to_send))
        except Exception as e:
            print "\nError in getCompanyNews", traceback.format_exc(), e

    def getCompanyProducts(self, link, sId, company_data, mongo_flag = False):
        all_products_list = []
        data_to_send = {}
        try:
            if not mongo_flag:
                all_tables = []
                columns = []
                row_values = []
                products_response = requests.get(link,proxies=self.proxy_dict, timeout= 7)
                if products_response.status_code == 200:
                    soup = BeautifulSoup(products_response.text, "lxml")
                    all_tables = soup.find_all("table", {"class" : "table4"})
                if all_tables:
                    for each_table in all_tables:
                        first_td = each_table.find("td")
                        if first_td.get("class") == ['detb']:
                            columns = each_table.find_all("td", {"class" : "hed"})
                            columns = [each.text for each in columns]
                            for each in each_table:
                                if isinstance(each, NavigableString):
                                    continue
                                elif isinstance(each, Tag):
                                    temp_raw_values = each.find_all("td", {"class" : "det brdB"})
                                    if temp_raw_values:
                                        row_values.append([each.text for each in temp_raw_values])
                if columns and row_values:
                    mongo_data = {}
                    all_products_list.append(columns)
                    all_products_list.extend(row_values)
                    data_to_send = {"product" : {"table_list" :all_products_list}, "sId": sId, "source" : "moneycontrol"}
                    socketIO.emit("company_details_accenture", json.dumps(data_to_send))
                    mongo_data["product"] = {"table_list" :all_products_list}
                    mongo_data["company_id"] = company_data["id"]
                    mongo_data["company_data"] = company_data
                    self.dumpInMongo(mongo_data, "accenture_money_control_products_data")
            else:
                company_id = company_data["id"]
                mongo_data = self.mongo_data_yahoo_obj[self.db]["accenture_money_control_products_data"].find_one({"company_id" : str(company_id)})
                data_to_send["product"] = mongo_data["product"]
                data_to_send["sId"] = sId
                data_to_send["source"] = "moneycontrol"
                socketIO.emit("company_details_accenture", json.dumps(data_to_send))
            print json.dumps(data_to_send, indent = 4)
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
            print "-------",json.dumps(new_table, indent = 4)
            print "\n\n\n\n"
            print json.dumps(table_dict, indent = 4)
            if div_type == "div1":
                return new_table
            else:
                return table_dict
        except Exception as e:
            print e
            return {}

    def getShareHolding(self, link, sId, company_data, mongo_flag = False):
        data_to_send = {}
        try:
            if not mongo_flag:
                # link = "http://www.moneycontrol.com/company-facts/tatasteel/shareholding-pattern/TIS"
                headers = []
                vals = {}
                response = requests.get(link,proxies=self.proxy_dict, timeout= 7)
                if response.status_code == 200:
                    soup = BeautifulSoup(response.content, "lxml")
                    table_div1 = soup.find_all("div", {"class" : "bgrgt01 MT10"})
                    table_div2 = soup.find_all("div", {"class" : "tbldata24"})
                    if table_div1:
                        headers = self.extractTable(table_div1[0], "div1")
                    if table_div2:
                        vals = self.extractTable(table_div2[0], "div2")
                    if headers and vals:
                        mongo_data = {}
                        data_to_send["sId"] = sId
                        data_to_send["shareholding_pattern_table_heading"] = vals
                        socketIO.emit("company_details_accenture", json.dumps(data_to_send))
                        mongo_data["shareholding_pattern_table_heading"] = vals
                        mongo_data["company_id"] = company_data["id"]
                        mongo_data["company_data"] = company_data
                        self.dumpInMongo(mongo_data, "accenture_money_control_shareholding_data")
            else:
                company_id = company_data["id"]
                mongo_data = self.mongo_data_yahoo_obj[self.db]["accenture_money_control_shareholding_data"].find_one({"company_id" : str(company_id)})
                data_to_send["shareholding_pattern_table_heading"] = mongo_data["shareholding_pattern_table_heading"]
                data_to_send["sId"] = sId
                data_to_send["source"] = "moneycontrol"
                socketIO.emit("company_details_accenture", json.dumps(data_to_send))
        except Exception as e:
            print "\nError in getShareHolding", traceback.format_exc(), e

    def validateLocationTable(self, table_list):
        try:
            table_flag = False
            if len(table_list):
                first_row = table_list[0]
                if first_row and "location details" in first_row[0].lower():
                    table_flag = True
        except Exception as e:
            print "Error in validateLocationTable", traceback.format_exc(), e
        return table_flag

    def getLocation(self, link, sId, company_data, mongo_flag = False):
        try:
            data_to_send = {}
            if not mongo_flag:
                table_data = []
                request_obj = requests.get(link,proxies=self.proxy_dict, timeout= 7)
                html_page = request_obj.text
                location_soup = BeautifulSoup(html_page,"lxml")
                # import pdb; pdb.set_trace()
                box_bg_list = location_soup.find("div",{ "class" : "boxBg" })
                table_data = box_bg_list.find("table")
                all_rows = table_data.findAll("tr")
                # headings = [[each_element.text for each_element in each_row.findAll("td", {"class" : "hed"}) if each_element and each_element.text ] for each_row in all_rows if each_row ]
                # headings = [each for each in headings if each]
                table_data = [[each_element.text for each_element in each_row.findAll("td") if each_element and each_element.text ] for each_row in all_rows if each_row ]
                table_data = [ each_row for each_row in table_data if each_row ]
                table_flag = self.validateLocationTable(table_data)
                if table_flag:
                    mongo_data = {}
                    table_data = table_data[1:]
                    table_data = [each for each in table_data if len(each) == len(table_data[0])]
                    data_to_send["sId"] = sId
                    data_to_send["plant_locations_list"] = table_data
                    socketIO.emit("company_details_accenture", json.dumps(data_to_send))
                    mongo_data["plant_locations_list"] = table_data
                    mongo_data["company_id"] = company_data["id"]
                    mongo_data["company_data"] = company_data
                    self.dumpInMongo(mongo_data, "accenture_money_control_location_data")
            else:
                company_id = company_data["id"]
                mongo_data = self.mongo_data_yahoo_obj[self.db]["accenture_money_control_location_data"].find_one({"company_id" : str(company_id)})
                data_to_send["plant_locations_list"] = mongo_data["plant_locations_list"]
                data_to_send["sId"] = sId
                data_to_send["source"] = "moneycontrol"
                socketIO.emit("company_details_accenture", json.dumps(data_to_send))
            # print json.dumps(table_data, indent = 4)
        except Exception as e:
            print "Error in getLocation", traceback.format_exc(), e
        # return table_data

    def getFromMongo(self, company_data, sId):
        try:
            to_crawl_fields = []
            for key, collection in self.collection_mapper.iteritems():
                output_company_data = {}
                company_id = ""
                if "id" in company_data:
                    company_id = company_data["id"]
                    output_company_data = self.mongo_data_yahoo_obj[self.db][collection[0]].find_one({"company_id" : str(company_id)})
                    if output_company_data:
                        self.functionCaller[key]("", sId, company_data, True)
                    else:
                        to_crawl_fields.append(key)
            # print json.dumps(to_crawl_fields, indent = 4)
        except Exception as e:
            print traceback.format_exc(), e
        return to_crawl_fields

    def dumpInMongo(self, company_data, collection_name):
        self.mongo_data_yahoo_obj[self.db][collection_name].insert(company_data)

    # def main(self, company_dict):
    def main(self, gearman_job, gearman_data):
        try:
            print "call received====>"
            all_links_dict = {}
            data = json.loads(gearman_data.data)
            sId = data["socket_id"]
            if "company_data" in data and data["company_data"]:
                company_data = data["company_data"][0]
                company_name = company_data["stripped_name"]
                company_id = company_data["id"]
                tickers = map(lambda x: " " + x.lower().strip() + " ", filter(lambda x: len(x.strip()) ,company_data["ticker"].split(",")))
                to_crawl_fields = self.getFromMongo(company_data, sId)
                # import pdb; pdb.set_trace()
                if to_crawl_fields:
                    reqd_data = self.getCompanySuggestions(company_name)
                    if reqd_data:
                        validated_data = self.validateCompanyData(reqd_data, tickers)
                        if validated_data:
                            link = validated_data.get("link_src", "")
                            all_links_dict = self.getAllLinks(link)
                        if all_links_dict:
                            self.callAllCrawlers(all_links_dict, sId, company_data, to_crawl_fields)
        except Exception as e:
            print "\nError in main", traceback.format_exc(), e
        return json.dumps({})

if __name__ == "__main__":
    mnc_obj = MoneyControlCrawler()
    mnc_obj.gm_worker.work()
    # mnc_obj.getCompanyNews("http://www.moneycontrol.com/company-article/wipro/news/W#W")
    # mnc_obj.getCompanyProducts("http://www.moneycontrol.com/annual-report/wipro/finished-products/W#W")
    # mnc_obj.main({"company_name" : "infosys"})
