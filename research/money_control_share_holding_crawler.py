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
import time
reload(sys)
sys.setdefaultencoding("utf-8")

socketIO = SocketIO('localhost', 8054, transports=['websocket'])

class MoneyControlShareHoldingsCrawler(object):
    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.gm_client = gearman.GearmanClient(['localhost:4730'])
        self.gm_worker = gearman.GearmanWorker(['localhost:4730'])
        self.gm_worker.register_task("money_control_company_share_holding", self.main)
        # self.mongo_data_yahoo_obj = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        if self.config["mongo_security_flag"]:
            self.mongo_data_yahoo_obj = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        else:
            self.mongo_data_yahoo_obj = MongoClient()
        self.db = "tata_company_data"
        self.proxy_dict = GetProxyClass().getProxy()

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

    def getShareHolding(self, link):
        data_to_send = {}
        try:
            # link = "http://www.moneycontrol.com/company-facts/tatasteel/shareholding-pattern/TIS"
            headers = []
            vals = {}
            response = requests.get(link,proxies=self.proxy_dict, timeout= 20)
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, "lxml")
                table_div1 = soup.find_all("div", {"class" : "bgrgt01 MT10"})
                table_div2 = soup.find_all("div", {"class" : "tbldata24"})
                if table_div1:
                    headers = self.extractTable(table_div1[0], "div1")
                if table_div2:
                    vals = self.extractTable(table_div2[0], "div2")
                if headers and vals:
                    data_to_send = vals
        except Exception as e:
            print "\nError in getShareHolding", traceback.format_exc(), e
        return data_to_send

    def main(self, gearman_job, gearman_data):
        try:
            print "call received====>"
            data = json.loads(gearman_data.data)
            data["crawler_type"] = "research"
            data["crawler_name"] = "moneycontrol_shareholdings"
            data["fresh_data"] = False
            unique_id = data["unique_id"]
            crawl_status = data[unique_id].get("moneycontrol_shareholdings_crawl_status", True)
            link_to_crawl = data.get("crawl_link", "")
            data_from_mongo = data[unique_id].get("moneycontrol_shareholdings", {})
            if link_to_crawl and crawl_status:
                products_list = self.getShareHolding(link_to_crawl)
                data["data"] = { "shareholding_pattern_table_heading@#@upvote:0@#@downvote:0@#@net_result:0@#@id:" + str(time.time()).split(".")[0] + "_" + data["crawler_name"] : products_list, "moneycontrol_crawled_timestamp" : str(time.time()).split(".")[0],
                                "source_link" : [link_to_crawl]
                                }
                data["source_link"] = [link_to_crawl]
                data["fresh_data"] = True
            elif data_from_mongo:
                print "from Mongo"
                data["data"] = data_from_mongo
            else:
                data["data"] = { "shareholding_pattern_table_heading@#@upvote:0@#@downvote:0@#@net_result:0@#@id:" + str(time.time()).split(".")[0] + "_" + data["crawler_name"] : [], "moneycontrol_crawled_timestamp" : str(time.time()).split(".")[0],
                                "source_link" : [link_to_crawl]
                                }
                data["source_link"] = [link_to_crawl]
                data["fresh_data"] = True
            self.gm_client.submit_job(str(self.worker_names["research_shareholding_accumulator"]), data=json.dumps(data), background = True, wait_until_complete=False)
        except Exception as e:
            print "\nError in main", traceback.format_exc(), e
        return json.dumps({})

if __name__ == "__main__":
    mnc_obj = MoneyControlShareHoldingsCrawler()
    mnc_obj.gm_worker.work()
