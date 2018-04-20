from bs4 import BeautifulSoup, NavigableString, Tag
from common.get_proxy import GetProxyClass
from socketIO_client import SocketIO
from pymongo import MongoClient
import traceback
import datetime
import requests
import gearman
import json
import time
import re
import sys

reload(sys)
sys.setdefaultencoding("utf-8")

socketIO = SocketIO('localhost', 8054, transports=['websocket'])

class MoneyControlProductsCrawler(object):
    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.gm_client = gearman.GearmanClient(['localhost:4730'])
        self.gm_worker = gearman.GearmanWorker(['localhost:4730'])
        self.gm_worker.register_task("money_control_company_products", self.main)
        # self.mongo_data_yahoo_obj = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        if self.config["mongo_security_flag"]:
            self.mongo_data_yahoo_obj = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        else:
            self.mongo_data_yahoo_obj = MongoClient()
        self.db = "tata_company_data"
        self.proxy_dict = GetProxyClass().getProxy()

    def getCompanyProducts(self, link):
        all_products_list = []
        # data_to_send = {"product" : {"table_list" : []}}
        try:
            all_tables = []
            columns = []
            row_values = []
            products_response = requests.get(link,proxies=self.proxy_dict, timeout= 20)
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
                all_products_list.append(columns)
                all_products_list.extend(row_values)
            # data_to_send = {"product" : {"table_list" :all_products_list}}
            # print json.dumps(data_to_send, indent = 4)
        except Exception as e:
            print "\nError in getCompanyProducts", traceback.format_exc(), e
        return all_products_list

    def changeKeys(self, dictionary):
       new_dict = {}
       if dictionary:
        timestamp = str(time.time()).split(".")[0]
        for key, value in dictionary.items():
            key = key + "@#@upvote:0@#@downvote:0@#@net_result:0@#@id:" + timestamp + "_" + str(self.i)
            new_dict[key] = value
            self.i = self.i + 1
       return new_dict

    def main(self, gearman_job, gearman_data):
        try:
            print "call received====>"
            data = json.loads(gearman_data.data)
            # import pdb; pdb.set_trace()
            data["crawler_type"] = "research"
            data["crawler_name"] = "moneycontrol_products"
            data["fresh_data"] = False
            unique_id = data["unique_id"]
            crawl_status = data[unique_id].get("moneycontrol_products_crawl_status", True)
            link_to_crawl = data.get("crawl_link", "")
            data_from_mongo = data[unique_id].get("moneycontrol_products", {})
            if link_to_crawl and crawl_status:
                products_list = self.getCompanyProducts(link_to_crawl)
                data["data"] = { "product@#@upvote:0@#@downvote:0@#@net_result:0@#@id:" + str(time.time()).split(".")[0] + "_" + data["crawler_name"] : {"table_list" : products_list},
                                "moneycontrol_crawled_timestamp" : str(time.time()).split(".")[0],
                                "source_link" : [link_to_crawl]}
                data["source_link"] = [link_to_crawl]
                data["fresh_data"] = True
            elif data_from_mongo:
                data["data"] = data_from_mongo
            else:
                data["data"] = { "product@#@upvote:0@#@downvote:0@#@net_result:0@#@id:" + str(time.time()).split(".")[0] + "_" + data["crawler_name"] : {"table_list" : []}, 
                                "moneycontrol_crawled_timestamp" : str(time.time()).split(".")[0],
                                "source_link" : [link_to_crawl]}
                data["source_link"] = [link_to_crawl]
                data["fresh_data"] = True
            print data.keys()
            self.gm_client.submit_job(str(self.worker_names["research_product_accumulator"]), data=json.dumps(data), background = True, wait_until_complete=False)

        except Exception as e:
            print "\nError in main", traceback.format_exc(), e
        return json.dumps({})

if __name__ == "__main__":
    mnc_obj = MoneyControlProductsCrawler()
    mnc_obj.gm_worker.work()
