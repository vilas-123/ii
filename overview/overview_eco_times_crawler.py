import json
import re
import traceback
import gearman
import requests
from bs4 import BeautifulSoup
from preprocess.summarization_gensim import Summarize
from common.get_proxy import GetProxyClass
from common.mongo_get_store import MongoGetStore
from common.network_IO_requests import Helper


class GetEcoTimesData(Helper):
    def __init__(self):
        super(GetEcoTimesData, self).__init__()
        with open("./web/config.json", "r") as filename:
            self.config = json.load(filename)
        self.proxy_dict = GetProxyClass().getProxy()
        self.mongo_obj = MongoGetStore()
        self.summarize_obj = Summarize()
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task("tata_overview_economic_times", self.getOverview)

    def getOverview(self, gjob, gdata):
        print "--------inside economics Times getOverview------"
        # toCheckCompList = ["tcs" , "wipro" , "Tata Motors" , "Phillips "]
        company_name = ""
        company_id = ""
        company_overview_data = ""
        company_details_url = ""
        link_read_more = ""
        company_url = ""
        site_link = ""
        ticker_list = []
        company_overview = ""
        company_stripped_url = ""

        data_dict = json.loads(gdata.data)
        data_dict["data"] = {}
        data_dict["crawler_type"] = "overview"
        data_dict["crawler_name"] = "economics_times"
        data_dict["fresh_data"] = False
        unique_id = data_dict["unique_id"]
        data_from_mongo = data_dict[unique_id].get("economics_times", {})
        crawl_status = data_dict[unique_id].get("economics_times_crawl_status", True)
        data_dict["fresh_data"] = True if crawl_status else False
        company_data_list = data_dict["company_data"]
        if company_data_list:
            company_dict = company_data_list[0]

        if company_dict:
            company_name = company_dict["company_name"]
            company_id = company_dict["id"]
            site_link = company_dict["site_link"].get("economics_times", "")
            ticker =  company_dict.get("ticker","")
            ticker_list = filter(None, ticker.split(",")) #change


            if crawl_status:
                print company_name
                ecotimes_link = ""
                try:
                    get_overview = ""
                    ecotimes_link = "https://economictimes.indiatimes.com/topic/"+company_name
                    _, request_status, get_data = self.requestHandler("economictimes", ecotimes_link)
                    if request_status == 200:
                        get_overview = get_data.content
                    new_soup = BeautifulSoup(get_overview, "lxml")
                    try:
                        tags = new_soup.findAll("div", class_="aboutComp")
                        for data in tags:
                            company_overview =  data.text
                            print company_overview , "\n\n\n\n" , "==========" , "\n"
                            if company_overview:
                                break
                    except Exception as error:
                        print error,traceback.format_exc()

                    overview_json = json.load(open("./overview/overview.json", "r"))
                    overview_json["overview"]["description"]  =  company_overview
                    if company_overview:
                        overview_json["source_link"].append(ecotimes_link)
                    if "description" in overview_json["overview"] and overview_json["overview"]["description"]:
                        overview_json["overview"]["description"] = overview_json["overview"]["description"].replace('"', '&quot;')
                        overview_json["overview"]["summarized_description"] = self.summarize_obj.run(overview_json["overview"]["description"])
                except Exception as error:
                        print error,traceback.format_exc()
                data_dict["data"] = overview_json
            else:
                data_dict["data"] = data_from_mongo
            print "Data sent"
            self.gm_client.submit_job("tata_overview_accumulator", json.dumps(data_dict), background= True)
            return json.dumps({})


if __name__ == "__main__":
    ask_obj = GetEcoTimesData()
    print "waiting for call..."
    ask_obj.gm_worker.work()
