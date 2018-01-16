from bs4 import BeautifulSoup as bs
from pymongo import MongoClient
import traceback
import gearman
import json
import time

class SmcProductDetails(object):
    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.gm_client = gearman.GearmanClient(['localhost:4730'])
        # self.gm_worker = gearman.GearmanWorker(['localhost:4730'])
        # self.gm_worker.register_task("smc_product_details", self.productsMain)
        self.db = "tata_company_data"
        self.collection = "accenture_smc_data"
        self.company_dict = {}

    def getProductSmctData(self, response_soup):
        output_table_list = []
        try:
            # smct_html_soup_obj = bs(smct_html,"lxml")
            product_smct_html = response_soup.find("div",{"id" : "DIVCompInfo7"})
            smct_table_html = product_smct_html.findAll("table")
            if len(smct_table_html) == 1:
                output_table_list = self.getDataFromTable(smct_table_html[0])
        except Exception as e:
            print "Error in getProductSmctData", traceback.format_exc(), e
        return output_table_list

    def getDataFromTable(self, smct_table_html):
        output_table_list = []
        try:
            heading_row = []
            list_table_html = []
            row_html = smct_table_html.findAll("tr")
            list_table_html = [ [ each_value.text.strip() for each_value in each_row.findAll("td") if each_value ] for each_row in row_html if each_row and each_row.findAll("td")]
            heading_row = [ [ each_value.text.strip() for each_value in each_row.findAll("th") if each_value ] for each_row in row_html if each_row and each_row.findAll("th")]
            if len(heading_row) == 1 and any(list_table_html):
                heading_row.extend(list_table_html)
                output_table_list = heading_row
        except Exception as e:
            print "Error in getDataFromTable", traceback.format_exc(), e
        return output_table_list

    # def productsMain(self, gearman_job, gearman_data):
    def productsMain(self, response_content, data, link_to_crawl, crawler_flag = False):
        # data = json.loads(gearman_data.data)
        try:
            print "getting smc products\n"
            data["crawler_type"] = "research"
            data["crawler_name"] = "smc_products"
            data["fresh_data"] = False
            unique_id = data["unique_id"]
            # crawl_status = data[unique_id].get("moneycontrol_shareholdings_crawl_status", True)
            if crawler_flag and response_content:
                data_to_send = {}
                link_to_crawl = data.get("crawl_link", "")
                response_soup = bs(response_content, "lxml")
                output_table_list = self.getProductSmctData(response_soup)
                data_to_send = {"product@#@upvote:0@#@downvote:0@#@net_result:0@#@id:" + str(time.time()).split(".")[0] + "_" + data["crawler_name"]  : {"table_list" : output_table_list},
                                "source_link" : [link_to_crawl]}
                data["data"] = data_to_send
                data["source_link"] = [link_to_crawl]
                data["fresh_data"] = True
            elif crawler_flag and not response_content:
                data_to_send = {"product@#@upvote:0@#@downvote:0@#@net_result:0@#@id:" + str(time.time()).split(".")[0] + "_" + data["crawler_name"]  : {"table_list" : []},
                                "source_link" : [link_to_crawl]}
                data["data"] = data_to_send
                data["source_link"] = [link_to_crawl]
                data["fresh_data"] = True
            else:
                print "from mongo"
                data_from_mongo = data[unique_id].get("smc_products", {})
                data["data"] = data_from_mongo
            # print "data===>"    , json.dumps(data["data"], indent = 4)
            self.gm_client.submit_job(str(self.worker_names["research_product_accumulator"]), data=json.dumps(data), background = True, wait_until_complete=False)
        except Exception as e:
            print "Error in productsMain", traceback.format_exc(), e
        return ""


if __name__ == "__main__":
    smct_product_obj = SmcProductDetails()
    smct_product_obj.gm_worker.work()
