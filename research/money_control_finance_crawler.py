from bs4 import BeautifulSoup as bs
from common.get_proxy import GetProxyClass
import requests
import json
import traceback
from socketIO_client import SocketIO
from pymongo import MongoClient
import gearman
import sys
import time

reload(sys)
sys.setdefaultencoding("utf-8")
socketIO = SocketIO('localhost', 8054, transports=['websocket'])

class MoneyControlFinanceCrawler(object):
    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)

        if self.config["mongo_security_flag"]:
            self.mongo_data_yahoo_obj = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        else:
            self.mongo_data_yahoo_obj = MongoClient()
        # self.mongo_data_yahoo_obj = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        self.db = "tata_company_data"
        self.gm_client = gearman.GearmanClient(['localhost:4730'])
        self.gm_worker = gearman.GearmanWorker(['localhost:4730'])
        self.gm_worker.register_task("money_control_company_finance", self.main)
        self.proxy_dict = GetProxyClass().getProxy()

    def moneyControlFinance(self, html_text):
        money_control_list = []
        finance_money_html = bs(html_text, "lxml")
        all_finance_table = finance_money_html.findAll("div", class_ = "boxBg1")
        for each_finance_table in all_finance_table:
            all_table = each_finance_table.findAll("table")
            if len(all_table) > 2:
                all_tr_tag = all_table[2].findAll("tr")
                for each_tr_tag in all_tr_tag:
                    if each_tr_tag:
                        all_td_tag = each_tr_tag.findAll("td")
                        all_td_tag_list = [each_td_tag.text for each_td_tag in all_td_tag if each_td_tag ]
                        if all_td_tag_list:
                            if len(all_td_tag_list) != 6:
                                all_td_tag_list.extend([""] * (6 - len(all_td_tag_list)))
                            all_td_tag_list = [each_td_tag if each_td_tag else "&nbsp;" for each_td_tag in all_td_tag_list ]
                            money_control_list.append(all_td_tag_list)
        print json.dumps(money_control_list)
        return money_control_list


    def getHtml(self, finance_link):
        html_text = ""
        headers = {
            'accept': "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
            'accept-encoding': "gzip, deflate, sdch",
            'connection': "keep-alive",
        }
        response = requests.request("GET", finance_link, headers=headers,proxies=self.proxy_dict, timeout= 20)
        html_text = response.text
        return html_text

    def run(self, finance_link):
        money_control_list = []
        try:
            # data_to_send = {}
            html_text = self.getHtml(finance_link)
            money_control_list = self.moneyControlFinance(html_text)
            if money_control_list:
                money_control_list = [each for each in money_control_list if not (len(set(each)) == 1 and ("&nbsp;" in set(each)) or "12 mths" in set(each))]
            # data_to_send["financial_results_table"] = money_control_list
        except Exception:
            print traceback.format_exc()
        return money_control_list

    def main(self, gearman_job, gearman_data):
        try:
            print "call received====>"
            data = json.loads(gearman_data.data)
            data["crawler_type"] = "research"
            data["crawler_name"] = "moneycontrol_finance"
            data["fresh_data"] = False
            unique_id = data["unique_id"]
            crawl_status = data[unique_id].get("moneycontrol_finance_crawl_status", True)
            link_to_crawl = data.get("crawl_link", "")
            data_from_mongo = data[unique_id].get("moneycontrol_finance", {})
            # import pdb; pdb.set_trace ()
            if link_to_crawl and crawl_status:
                products_list = self.run(link_to_crawl)
                data["data"] = { "financial_results_table@#@upvote:0@#@downvote:0@#@net_result:0@#@id:" + str(time.time()).split(".")[0] + "_" + data["crawler_name"]  : products_list,
                                "moneycontrol_crawled_timestamp" : str(time.time()).split(".")[0],
                                "source_link" : [link_to_crawl]
                                }
                data["source_link"] = [link_to_crawl]
                data["fresh_data"] = True
            elif data_from_mongo:
                data["data"] = data_from_mongo
            else:
                data["data"] = { "financial_results_table@#@upvote:0@#@downvote:0@#@net_result:0@#@id:" + str(time.time()).split(".")[0] + "_" + data["crawler_name"]  : [],
                                "moneycontrol_crawled_timestamp" : str(time.time()).split(".")[0],
                                "source_link" : [link_to_crawl]
                                }
                data["source_link"] = [link_to_crawl]
                data["fresh_data"] = True
            print data.keys()
            self.gm_client.submit_job(str(self.worker_names["research_finance_accumulator"]), data=json.dumps(data), background = True, wait_until_complete=False)
        except Exception as e:
            print "\nError in main", traceback.format_exc(), e
        return json.dumps({})

if __name__ == '__main__':
    obj = MoneyControlFinanceCrawler()
    obj.gm_worker.work()
    # obj.main("http://www.moneycontrol.com/financials/tatasteel/balance-sheetVI/TIS")
