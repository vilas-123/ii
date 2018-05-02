from bs4 import BeautifulSoup, NavigableString, Tag
from socketIO_client import SocketIO
from pymongo import MongoClient
from common.get_proxy import GetProxyClass
import traceback
import datetime
import requests
import gearman
import json
import sys
import re

reload(sys)
sys.setdefaultencoding("utf-8")

# socketIO = SocketIO('localhost', 8054, transports=['websocket'])

class MoneyControlCrawler(object):
    def __init__(self):
        # self.reqd_keys = [ "Location", "ANNUAL REPORT", "Shareholding Pattern", "Finished Products", "FINANCIALS"]
        self.gm_client = gearman.GearmanClient(['localhost:4730'])
        self.gm_worker = gearman.GearmanWorker(['localhost:4730'])
        self.gm_worker.register_task("money_control_worker", self.main)
        self.functionCaller = {
                                     "Finished Products" : ["money_control_company_products", "moneycontrol_products"],
                                     "FINANCIALS" : ["money_control_company_finance", "moneycontrol_finance"],
                                     # "All News" : ["money_control_company_news", "moneycontrol_news"],
                                     "Shareholding Pattern" : ["money_control_company_share_holding", "moneycontrol_shareholding"],
                                     "Location" : ["money_control_company_locations", "moneycontrol_locations"]
                              }
        # self.mongo_data_yahoo_obj = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        if self.config["mongo_security_flag"]:
            self.mongo_data_yahoo_obj = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        else:
            self.mongo_data_yahoo_obj = MongoClient()
        self.money_control_workers = ["moneycontrol_products"]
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
                link_response = requests.get(link,proxies=self.proxy_dict, timeout= 20)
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
            link_response = requests.get(link,proxies=self.proxy_dict, timeout= 20)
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

    def callAllCrawlers(self, link_dict, data_to_send):
        try:
            # data_to_send = {
            #                     "sId" : sId,
            #                     "company_data" : company_data,
            #                     "crawl_flag" : False,
            #                 }
            for each in self.functionCaller:
                # if each in link_dict:
                data_to_send["crawl_link"] = link_dict.get(each, "")
                self.gm_client.submit_job(self.functionCaller[each][0], json.dumps(data_to_send), background=True)
        except Exception as e:
            print "\nError in callAllCrawlers", traceback.format_exc(), e

    def main(self, gearman_job, gearman_data):
        try:
            print "call received====>"
            all_links_dict = {}
            data = json.loads(gearman_data.data)
            # import pdb; pdb.set_trace()
            # sId = data["socket_id"]
            unique_id = data["unique_id"]
            # data[unique_id]
            to_crawl = []
            bypass = True
            for each_key, each_value in self.functionCaller.items():
                if each_value[1] not in data[unique_id]:
                    to_crawl.append(each_value[1])
                    break
            if to_crawl:
                bypass = False

            if "company_data" in data and data["company_data"]:
                company_data = data["company_data"][0]
                company_name = company_data["stripped_name"]
                company_id = company_data["id"]
                tickers = map(lambda x: " " + x.lower().strip() + " ", filter(lambda x: len(x.strip()) ,company_data["ticker"].split(",")))

            if not bypass:
                reqd_data = self.getCompanySuggestions(company_name)
                if reqd_data:
                    validated_data = self.validateCompanyData(reqd_data, tickers)
                    if validated_data:
                        link = validated_data.get("link_src", "")
                        all_links_dict = self.getAllLinks(link)
                if all_links_dict:
                    self.callAllCrawlers(all_links_dict, data)
                else:
                    self.callAllCrawlers({}, data)
            else:
                self.callAllCrawlers({}, data)
        except Exception as e:
            print "\nError in main", traceback.format_exc(), e
        print "DONE"
        return json.dumps({})

if __name__ == "__main__":
    mnc_obj = MoneyControlCrawler()
    mnc_obj.gm_worker.work()
