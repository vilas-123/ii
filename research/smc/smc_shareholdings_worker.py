import gearman
import json
from bs4 import BeautifulSoup as bs
from pymongo import MongoClient
import traceback
import time

class SmcShareHolding(object):
    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.gm_client = gearman.GearmanClient(['localhost:4730'])
        self.gm_worker = gearman.GearmanWorker(["localhost:4730"])
        # self.gm_worker.register_task("smc_share_holdings", self.shareholdingsMain)
        self.db = "tata_company_data"
        self.collection = "accenture_smc_data"
        self.company_dict = {}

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

    def crawlShareHolding(self, response_soup):
        output_table_list = []
        try:
            # soup = bs(response_content, "lxml")
            reqd_div = response_soup.find("div", {"id" : "ContentPlaceHolder1_DivShareHolding"})
            if reqd_div:
                reqd_table = reqd_div.find("table", {"class" : "table table-striped instrument-table "})
                if reqd_table:
                    output_table_list = self.getDataFromTable(reqd_table)
            # if output_table_list:
            #     output_shareholding_dict = {"shareholding_pattern_table" : output_table_list, "sId": sId, "source" : "smc"}
        except Exception as e:
            print "\nError in crawlShareHolding", traceback.format_exc(), e
        return output_table_list

    # def shareholdingsMain(self, gearman_job, gearman_data):
    def shareholdingsMain(self, response_content, data, link_to_crawl, crawler_flag = False):
        try:
            print "getting smc shareholding"
            data["crawler_type"] = "research"
            data["crawler_name"] = "smc_shareholdings"
            data["fresh_data"] = False
            unique_id = data["unique_id"]
            if crawler_flag:
                link_to_crawl = data.get("crawl_link", "")
                response_soup = bs(response_content, "lxml")
                output_table_list = self.crawlShareHolding(response_soup)
                data_to_send = {}
                # data_to_send["share_holding_list@#@upvote:0@#@downvote:0@#@net_result:0@#@id:" + str(time.time()).split(".")[0] + "_" + data["crawler_name"]]  : products_list, "moneycontrol_crawled_timestamp" : str(time.time()).split(".")[0]] = {"table_list" : output_table_list}
                data_to_send = {"shareholding_pattern_table@#@upvote:0@#@downvote:0@#@net_result:0@#@id:" + str(time.time()).split(".")[0] + "_" + data["crawler_name"]  :  output_table_list,
                                "source_link" : [link_to_crawl]}
                # data["data"] = data_to_send
                # data_to_send["source_link"] = [link_to_crawl]
                data["data"] = data_to_send
                data["fresh_data"] = True
                data["source_link"] = [link_to_crawl]
            elif crawler_flag and not response_content:
                data_to_send = {"shareholding_pattern_table@#@upvote:0@#@downvote:0@#@net_result:0@#@id:" + str(time.time()).split(".")[0] + "_" + data["crawler_name"]  :  [],
                                "source_link" : [link_to_crawl]}
                # data["data"] = data_to_send
                # data_to_send["source_link"] = [link_to_crawl]
                data["data"] = data_to_send
                data["fresh_data"] = True
                data["source_link"] = [link_to_crawl]
            else:
                data_from_mongo = data[unique_id].get("smc_shareholdings", {})
                data["data"] = data_from_mongo
            self.gm_client.submit_job(str(self.worker_names["research_shareholding_accumulator"]), data=json.dumps(data), background = True, wait_until_complete=False)
        except Exception as e:
            print "Error in shareholdingsMain", traceback.format_exc(), e
        # data = json.loads(gearman_data.data)
        # sId = data["sId"]
        # fin = data["fin"]
        return ""

if __name__ == "__main__":
    smct_share_holding_obj = SmcShareHolding()
    smct_share_holding_obj.gm_worker.work()
