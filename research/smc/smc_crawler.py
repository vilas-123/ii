from socketIO_client import SocketIO
from bs4 import BeautifulSoup as bs
from research.smc.smc_product_details import SmcProductDetails
from common.get_proxy import GetProxyClass
from research.smc.smc_shareholdings_worker import SmcShareHolding
from research.smc.smc_finance_crawler import SmcAnnualReportFinance
import traceback
import gearman
import requests
import json
import re

class SMCCrawler(object):
    def __init__(self):
        self.smc_crawler_worker = ["smc_announcement", "smc_product_details", "smc_share_holdings"]
        self.smc_product_obj = SmcProductDetails()
        self.smc_share_holding_obj = SmcShareHolding()
        self.smc_finance_obj = SmcAnnualReportFinance()
        self.company_collection_key_mapper = {
                                                "shareholding_pattern_table" : self.smc_share_holding_obj.shareholdingsMain,
                                                "product" : self.smc_product_obj.productsMain,
                                                "financial_results" : self.smc_finance_obj.smcFinanceMain
                                        }
        self.gm_worker = gearman.GearmanWorker(["localhost:4730"])
        self.gm_worker.register_task("smc_crawler_worker", self.main)
        self.gm_client = gearman.GearmanClient(['localhost:4730'])
        self.proxy_dict = GetProxyClass().getProxy()

    def getCompanySuggestions(self, company_name):
        data_to_send = {}
        try:
            url = "http://www.smctradeonline.com/Company-Information/Quote-Finder.aspx/GetCompletionList"
            payload = {"prefixText": company_name, "count": 20}
            headers = {
                        'accept': "*/*",
                        'accept-encoding': "gzip, deflate",
                        'accept-language': "en-US,en;q=0.8,mr;q=0.6",
                        'connection': "keep-alive",
                        'content-length': "33",
                        'content-type': "application/json; charset=UTF-8",
                        'cookie': "__utma=177889959.1037960927.1512816514.1513171272.1513188664.12; __utmz=177889959.1513149105.10.5.utmcsr=content.smctradeonline.com|utmccn=(referral)|utmcmd=referral|utmcct=/CompanyProfile/CompanyList.aspx; ASP.NET_SessionId=ynik01cikzdwfzt305ezaijw; _ga=GA1.2.1037960927.1512816514; _gid=GA1.2.1076066247.1513582441; _gat_gtag_UA_108475709_1=1; otpsend=0; otpregistersend=0; otpmbileupdatesend=0",
                        'host': "www.smctradeonline.com",
                        'origin': "http://www.smctradeonline.com",
                        'referer': "http://www.smctradeonline.com/company-information/Get-Quotes.aspx?co_code=566",
                        'user-agent': "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/55.0.2883.87 Safari/537.36",
                        'x-requested-with': "XMLHttpRequest",
                        'cache-control': "no-cache",
                        'postman-token': "da29b90b-9e1d-3dda-c68b-7f6085f91c0d"
                        }
            response = requests.request("POST", url, data=json.dumps(payload), headers=headers,proxies=self.proxy_dict, timeout= 20)
            if response.status_code == 200:
                data_to_send = json.loads(response.text)
        except Exception as e:
            print "\nError in getCompanySuggestions", traceback.format_exc(), e
        return data_to_send

    def getFinCode(self, company_name):
        try:
            fin = ""
            response_content = ""
            company_name = company_name.strip()
            company_name = company_name.replace(" ", "%20")
            url = "http://www.smctradeonline.com/Company-Information/BindCode.aspx?searchtxt={}&PageType=EQUITY".format(company_name)
            response = requests.get(url,proxies=self.proxy_dict, timeout= 20)
            if response.status_code == 200:
                response_url = response.url
                match = re.findall(r"co_code=(\d+)", response_url)
                if match:
                    fin = match[0]
                    response_content = response.text
        except Exception as e:
            print "\nError in getFinCode", traceback.format_exc(), e
        return fin, response_content, url

    def main(self, gearman_job, gearman_data):
    # def main(self, company_dict):
        try:
            print "====> new Call received ==>"
            to_crawl_items = []
            company_id = ""
            company_name = ""
            sId = ""
            data = json.loads(gearman_data.data)
            if "company_data" in data and data["company_data"]:
                company_dict = data["company_data"][0]
                suggested_name = ""
                company_name = company_dict["stripped_name"]
                sId = data["socket_id"]
                if "id" in company_dict:
                    company_id = company_dict["id"]
            if company_id and company_name and sId:
                unique_id = data["unique_id"]
                crawl_status = data[unique_id].get("smc_products_crawl_status", True)
                if crawl_status:
                    company_suggestions = self.getCompanySuggestions(company_name)
                    print "company_suggestions===>\n", company_suggestions
                    if "d" in company_suggestions and company_suggestions["d"] and len(company_suggestions["d"]) == 1:
                        suggested_name = company_suggestions["d"][0]
                        fin, response_content, url = self.getFinCode(suggested_name)
                        if fin and response_content:
                            for each in self.company_collection_key_mapper:
                                self.company_collection_key_mapper[each](response_content, data, url, True)
                    else:
                        for each in self.company_collection_key_mapper:
                            self.company_collection_key_mapper[each]("", data, "", True)
                else:
                    for each in self.company_collection_key_mapper:
                        self.company_collection_key_mapper[each]("", data, "")
        except Exception as e:
            print "\nError in main", traceback.format_exc(), e
        return json.dumps({})

if __name__ == "__main__":
    smct_obj = SMCCrawler()
    # smct_obj.main({"company_name":"tata steel"})
    # smct_obj.crawlShareHolding()
    smct_obj.gm_worker.work()
