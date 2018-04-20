from bs4 import BeautifulSoup, NavigableString, Tag
from common.get_proxy import GetProxyClass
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

socketIO = SocketIO('localhost', 8054, transports=['websocket'])

class MoneyControlNewsCrawler(object):
    def __init__(self):
        self.gm_client = gearman.GearmanClient(['localhost:4730'])
        self.gm_worker = gearman.GearmanWorker(['localhost:4730'])
        self.gm_worker.register_task("money_control_company_news", self.main)
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        if self.config["mongo_security_flag"]:
            self.mongo_data_yahoo_obj = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        else:
            self.mongo_data_yahoo_obj = MongoClient()
        # self.mongo_data_yahoo_obj = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        self.db = "tata_company_data"
        self.proxy_dict = GetProxyClass().getProxy()

    def getCompanyNews(self, link):
        data_to_send = {"recent_news" : {}}
        try:
            current_year = datetime.datetime.now().year
            news_list = []
            all_divs = []
            news_response = requests.get(link,proxies=self.proxy_dict, timeout= 20)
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
                data_to_send["recent_news"] = { str(current_year) : news_list }
        except Exception as e:
            print "\nError in getCompanyNews", traceback.format_exc(), e
        return data_to_send

    def main(self, gearman_job, gearman_data):
        try:
            print "call received====>"
            data = json.loads(gearman_data.data)
            link_to_crawl = data.get("crawl_link", "")
            if link_to_crawl:
                news_data = self.getCompanyNews(link_to_crawl)
                data["recent_news"] = news_data.get("recent_news")
        except Exception as e:
            print "\nError in main", traceback.format_exc(), e
        return json.dumps({})

if __name__ == "__main__":
    mnc_obj = MoneyControlNewsCrawler()
    mnc_obj.gm_worker.work()
