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
import sys
import re

reload(sys)
sys.setdefaultencoding("utf-8")

socketIO = SocketIO('localhost', 8054, transports=['websocket'])

class MoneyControlLocationsCrawler(object):
    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.gm_client = gearman.GearmanClient(['localhost:4730'])
        self.gm_worker = gearman.GearmanWorker(['localhost:4730'])
        self.gm_worker.register_task("money_control_company_locations", self.main)
        # self.mongo_data_yahoo_obj = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        if self.config["mongo_security_flag"]:
            self.mongo_data_yahoo_obj = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        else:
            self.mongo_data_yahoo_obj = MongoClient()
        self.db = "tata_company_data"
        self.proxy_dict = GetProxyClass().getProxy()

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

    def getLocation(self, link):
        data_to_send = {"plant_locations_list" : []}
        try:
            table_data = []
            request_obj = requests.get(link,proxies=self.proxy_dict, timeout= 20)
            html_page = request_obj.text
            location_soup = BeautifulSoup(html_page,"lxml")
            box_bg_list = location_soup.find("div",{ "class" : "boxBg" })
            table_data = box_bg_list.find("table")
            all_rows = table_data.findAll("tr")
            # headings = [[each_element.text for each_element in each_row.findAll("td", {"class" : "hed"}) if each_element and each_element.text ] for each_row in all_rows if each_row ]
            # headings = [each for each in headings if each]
            table_data = [[each_element.text for each_element in each_row.findAll("td") if each_element and each_element.text ] for each_row in all_rows if each_row ]
            table_data = [ each_row for each_row in table_data if each_row ]
            table_flag = self.validateLocationTable(table_data)
            if table_flag:
                table_data = table_data[1:]
                table_data = [each for each in table_data if len(each) == len(table_data[0])]
                data_to_send["plant_locations_list"] = table_data
        except Exception as e:
            print "Error in getLocation", traceback.format_exc(), e
        return data_to_send

    def main(self, gearman_job, gearman_data):
        try:
            print "call received====>"
            data = json.loads(gearman_data.data)
            link_to_crawl = data.get("crawl_link", "")
            data["crawler_type"] = "research"
            data["crawler_name"] = "moneycontrol_plantlocations"
            data["fresh_data"] = False
            unique_id = data["unique_id"]
            crawl_status = data[unique_id].get("moneycontrol_plantlocations_crawl_status", True)
            data_from_mongo = data[unique_id].get("moneycontrol_plantlocations", {})
            # import pdb; pdb.set_trace()
            if link_to_crawl and crawl_status:
                plants_data = self.getLocation(link_to_crawl)
                data["data"] = {"plant_locations_list@#@upvote:0@#@downvote:0@#@net_result:0@#@id:" + str(time.time()).split(".")[0] + "_" + data["crawler_name"] : plants_data.get("plant_locations_list", []),
                                "source_link" : [link_to_crawl]}
                data["source_link"] = [link_to_crawl]
                data["fresh_data"] = True
            elif data_from_mongo:
                print "data from mongo"
                data["data"] = data_from_mongo
            else:
                data["data"] = {"plant_locations_list@#@upvote:0@#@downvote:0@#@net_result:0@#@id:" + str(time.time()).split(".")[0] + "_" + data["crawler_name"] : [],
                                "source_link" : [link_to_crawl]}
                data["source_link"] = [link_to_crawl]
                data["fresh_data"] = True
            self.gm_client.submit_job(str(self.worker_names["research_locations_accumulator"]), data=json.dumps(data), background = True, wait_until_complete=False)

        except Exception as e:
            print "\nError in main", traceback.format_exc(), e
        return json.dumps({})

if __name__ == "__main__":
    mnc_obj = MoneyControlLocationsCrawler()
    mnc_obj.gm_worker.work()
