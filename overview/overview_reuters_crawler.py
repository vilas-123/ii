import json
import re
import traceback
import gearman
from bs4 import BeautifulSoup
from preprocess.summarization_gensim import Summarize
from common.get_proxy import GetProxyClass
from common.mongo_get_store import MongoGetStore
from common.network_IO_requests import Helper


class GetReutersData(Helper):
    def __init__(self):
        super(GetReutersData, self).__init__()
        with open("./web/config.json", "r") as filename:
            self.config = json.load(filename)

        self.proxy_dict = GetProxyClass().getProxy()
        self.mongo_obj = MongoGetStore()
        self.summarize_obj = Summarize()
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task("tata_overview_reuters",self.getOverview)

    def getOverview(self, gjob, gdata):
        print "--------inside getOverview------"
        data_dict = json.loads(gdata.data)
        data_dict["data"] = {}
        data_dict["crawler_type"] = "overview"
        data_dict["crawler_name"] = "reuters"
        data_dict["fresh_data"] = False
        company_name = ""
        company_id = ""
        unique_id = data_dict["unique_id"]
        data_from_mongo = data_dict[unique_id].get("reuters", {})
        crawl_status = data_dict[unique_id].get("reuters_crawl_status", True)
        company_overview_data = ""
        company_details_url = ""
        link_read_more = ""
        company_url = ""
        site_link = ""
        ticker_list = []
        company_stripped_url = ""
        company_data_list = data_dict["company_data"]

        if company_data_list:
            company_dict = company_data_list[0]

        if company_dict:
            company_name = company_dict["company_name"]
            company_id = company_dict["id"]
            site_link = company_dict["site_link"].get("reuters", "")
            ticker =  company_dict.get("ticker","")
            ticker_list = filter(None, ticker.split(",")) #change

        if crawl_status:
            data_dict["fresh_data"] = True
            print ticker_list
            reuter_link = ""
            try:
                for ticker_name in ticker_list:
                    ticker_name = ticker_name.strip()
                    try:
                        company_overview_data = ""
                        reuter_link = "http://in.reuters.com/finance/stocks/overview/{}".format(ticker_name)
                        _, status_code, get_company_details_url = self.requestHandler("reuters", reuter_link)
                        new_soup = BeautifulSoup(get_company_details_url, "lxml")
                        try:
                            div_class = new_soup.find("div", {"id": "companyProfile"})
                            if div_class:
                                for div in div_class:
                                    for tag in div.findAll('a', href=True):
                                            link_read_more = tag['href']
                                            break
                                    if link_read_more:
                                        break
                        except Exception as error:
                            print error,traceback.format_exc()
                        if link_read_more:
                            overview_url = "http://www.reuters.com"+ str(link_read_more)
                            _, status_code, company_overview = self.requestHandler("reuters", overview_url)
                            company_overview_soup = BeautifulSoup(company_overview, "lxml")
                            mydivs =  company_overview_soup.findAll('div',{'class':'column1 gridPanel grid8'})
                            for div in mydivs:
                                company_overview_data = div.find('div',{'class':'moduleBody'})
                                company_overview_data = company_overview_data.text.strip()
                                company_overview_data = company_overview_data.encode('ascii','ignore')
                                company_overview_data = unicode(company_overview_data, "utf-8")
                                company_overview_data = "".join(company_overview_data.split("Full Overview")[:-1])
                                if company_overview_data:
                                    break
                            if company_overview_data:
                                break
                    except Exception:
                        print "HTTP ERROR",traceback.format_exc()

                with open("./overview/overview.json", "r") as target:
                    overview_json = json.load(target)

                overview_json["overview"]["description"]  =  company_overview_data
                if company_overview_data: #change
                    overview_json["source_link"].append(reuter_link) #change
                if "description" in overview_json["overview"] and overview_json["overview"]["description"]:
                    overview_json["overview"]["description"] = overview_json["overview"]["description"].replace('"', '&quot;')
                    overview_json["overview"]["summarized_description"] = self.summarize_obj.run(overview_json["overview"]["description"])
            except Exception as e:
                print "\n Error in getOverview : ", traceback.format_exc()

            data_dict["data"] = overview_json
        else:
            data_dict["data"] = data_from_mongo
        print "Data sent"
        self.gm_client.submit_job("tata_overview_accumulator", json.dumps(data_dict), background= True)
        return json.dumps({})


if __name__ == "__main__":
    ask_obj = GetReutersData()
    print "waiting for call..."
    ask_obj.gm_worker.work()
    # ask_obj.getCompanyUrl("Daimler")
    # ask_obj.getOverview()
