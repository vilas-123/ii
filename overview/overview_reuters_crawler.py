import json
import traceback
import gearman
from concurrent.futures import ThreadPoolExecutor, as_completed
from bs4 import BeautifulSoup
from preprocess.summarization_gensim import Summarize
from common.network_IO_requests import Helper


class GetReutersData(Helper):
    def __init__(self):
        super(GetReutersData, self).__init__()
        with open("./web/config.json", "r") as filename:
            self.config = json.load(filename)

        self.summarize_obj = Summarize()
        self.gm_worker = gearman.GearmanWorker([str(self.config["gearmanip"])+":"+str(self.config["gearmanport"])])
        self.gm_client = gearman.GearmanClient([str(self.config["gearmanip"])+":"+str(self.config["gearmanport"])])
        self.gm_worker.register_task("tata_overview_reuters", self.getOverview)

    def getOverview(self, gjob, gdata):
        print "--------inside getOverview------"
        data_dict = json.loads(gdata.data)
        data_dict["data"] = {}
        data_dict["crawler_type"] = "overview"
        data_dict["crawler_name"] = "reuters"
        company_overview_data = ""
        ticker_list = []
        company_data_list = data_dict["company_data"]

        if company_data_list:
            company_dict = company_data_list[0]

        if company_dict:
            ticker = company_dict.get("ticker", "")
            ticker_list = filter(None, ticker.split(","))

        reuter_link = ""
        try:
            with ThreadPoolExecutor(20) as pool:
                futures = [pool.submit(self.get_data, ticker_name) for ticker_name in ticker_list]
                results = [r.result() for r in as_completed(futures)]
            for each in results:
                if each:
                    company_overview_data = each
                    break

            with open("./overview/overview.json", "r") as target:
                overview_json = json.load(target)

            overview_json["overview"]["description"] = company_overview_data
            if company_overview_data:
                overview_json["source_link"].append(reuter_link)
            if "description" in overview_json["overview"] and overview_json["overview"]["description"]:
                overview_json["overview"]["description"] = overview_json["overview"]["description"].replace('"', '&quot;')
                overview_json["overview"]["summarized_description"] = self.summarize_obj.run(overview_json["overview"]["description"])
        except Exception:
            print "\n Error in getOverview : ", traceback.format_exc()

        data_dict["data"] = overview_json

        print "Data sent"
        self.gm_client.submit_job("tata_overview_accumulator", json.dumps(data_dict), background=True)
        return json.dumps({})

    def get_data(self, ticker_name):
        ticker_name = ticker_name.strip()
        link_read_more = ""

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
                print error, traceback.format_exc()
            if link_read_more:
                overview_url = "http://www.reuters.com"+str(link_read_more)
                _, status_code, company_overview = self.requestHandler("reuters", overview_url)
                company_overview_soup = BeautifulSoup(company_overview, "lxml")
                mydivs = company_overview_soup.findAll('div', {'class': 'column1 gridPanel grid8'})
                for div in mydivs:
                    company_overview_data = div.find('div', {'class': 'moduleBody'})
                    company_overview_data = company_overview_data.text.strip()
                    company_overview_data = company_overview_data.encode('ascii', 'ignore')
                    company_overview_data = unicode(company_overview_data, "utf-8")
                    company_overview_data = "".join(company_overview_data.split("Full Overview")[:-1])
                    if company_overview_data:
                        break

        except Exception:
            print "HTTP ERROR", traceback.format_exc()
        return company_overview_data


if __name__ == "__main__":
    ask_obj = GetReutersData()
    print "waiting for call..."
    ask_obj.gm_worker.work()
