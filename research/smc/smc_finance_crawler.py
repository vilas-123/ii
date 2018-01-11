import gearman
import json
from bs4 import BeautifulSoup as bs, NavigableString, Tag
from bs4 import BeautifulSoup
import traceback
import time
import re

class SmcAnnualReportFinance(object):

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

    def crawlSmcFinance(self, response_soup, company_name):
        data_to_send = ""
        table_tag = ""
        try:
            reqd_div = response_soup.find("div", {"id" : "DIVCompInfo3"})
            if reqd_div:
                fs = reqd_div.find_all("p", string =  re.compile(r'financial results', re.IGNORECASE))
                if fs:
                    for each_fs in fs:
                        count = 0
                        for each in each_fs.next_siblings:
                            if isinstance(each, NavigableString) or not isinstance(each, Tag):
                                continue
                            elif each.name == "table":
                                table_tag = each
                                break
                                count += 1
                            else:
                                if count > 2:
                                    break
                        if table_tag:
                            break
            if table_tag:
                with open("web/views/tmp/" + company_name.strip().replace(" ", "_") + "_" + "smc_finance_annual_report.html", "w") as fw:
                    fw.write('<div class="table-responsive">' + str(table_tag) + '</div>')
                    data_to_send = company_name.strip().replace(" ", "_") + "_" + "smc_finance_annual_report.html"
                    # data_to_send = '<div class="table-responsive">' + str(table_tag) + '</div>'
        except Exception as e:
            print "Error in crawlSmcFinance", e
            print traceback.format_exc()
        return data_to_send

    def smcFinanceMain(self, response_content, data, link_to_crawl, crawler_flag = False):
        try:
            print "getting smc finance\n"
            data["crawler_type"] = "research"
            data["crawler_name"] = "smc_finance"
            data["fresh_data"] = False
            company_dict = data["company_data"]
            company_name = ""
            if company_dict:
                company_name = company_dict[0]["company_name"]
                company_id = company_dict[0]["id"]
            unique_id = data["unique_id"]
            # import pdb; pdb.set_trace()
            if crawler_flag and response_content:
                
                link_to_crawl = data.get("crawl_link", "")
                response_soup = bs(response_content, "lxml")
                output_table_list = self.crawlSmcFinance(response_soup, company_name)
                data_to_send = {"financial_results@#@upvote:0@#@downvote:0@#@net_result:0@#@id:" + str(time.time()).split(".")[0] + "_" + data["crawler_name"]    :  output_table_list,
                                "source_link" : [link_to_crawl]}
                data["data"] = data_to_send
                data["source_link"] = [link_to_crawl]
                data["fresh_data"] = True
            elif crawler_flag and not response_content:
                data_to_send = {"financial_results@#@upvote:0@#@downvote:0@#@net_result:0@#@id:" + str(time.time()).split(".")[0] + "_" + data["crawler_name"]    :  [],
                                "source_link" : [link_to_crawl]}
                data["data"] = data_to_send
                data["source_link"] = [link_to_crawl]
                data["fresh_data"] = True
            else:
                print "from mongo"
                data_from_mongo = data[unique_id].get("smc_finance", {})
                data["data"] = data_from_mongo
            # print "data===>"    , json.dumps(data["data"], indent = 4)
            self.gm_client.submit_job(str(self.worker_names["research_finance_accumulator"]), data=json.dumps(data), background = True, wait_until_complete=False)
        except Exception as e:
            print "Error in smcFinanceMain", traceback.format_exc(), e
        return ""

if __name__ == "__main__":
    smct_finance_obj = SmcAnnualReportFinance()
    smct_finance_obj.gm_worker.work()
