import json
import traceback
from bs4 import BeautifulSoup
import gearman
from preprocess.summarization_gensim import Summarize
from common.network_IO_requests import Helper


class GetEcoTimesData(Helper):
    def __init__(self):
        with open("./web/config.json", "r") as filename:
            self.config = json.load(filename)
        self.summarize_obj = Summarize()
        self.gm_worker = gearman.GearmanWorker([str(self.config["gearmanip"])+":"+str(self.config["gearmanport"])])
        self.gm_client = gearman.GearmanClient([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker.register_task("tata_overview_economic_times", self.getOverview)

    def getOverview(self, gjob, gdata):
        print "--------inside economics Times getOverview------"
        # toCheckCompList = ["tcs" , "wipro" , "Tata Motors" , "Phillips "]
        data_dict = json.loads(gdata.data)
        data_dict["data"] = {}
        data_dict["crawler_type"] = "overview"
        data_dict["crawler_name"] = "economics_times"
        ecotimes_link = ""
        company_name = ""
        company_dict = data_dict["company_data"]
        company_overview = ""
        if company_dict:
            company_name = company_dict[0]["company_name"]

        with open("./overview/overview.json", "r") as json_file:
            overview_json = json.load(json_file)

        try:
            ecotimes_link = "https://economictimes.indiatimes.com/topic/"+company_name
            _, request_status, get_overview = self.requestHandler("economics_times", ecotimes_link, timeout=5)

            new_soup = BeautifulSoup(get_overview, "lxml")
            try:
                tags = new_soup.findAll("div", class_="aboutComp")
                for data in tags:
                    company_overview = data.text
                    print company_overview, "\n\n\n\n", "==========", "\n"
                    if company_overview:
                        break
            except Exception as error:
                print error, traceback.format_exc()

            overview_json["overview"]["description"] = company_overview
            if company_overview:
                overview_json["source_link"].append(ecotimes_link)
            if "description" in overview_json["overview"] and overview_json["overview"]["description"]:
                overview_json["overview"]["description"] = overview_json["overview"]["description"].replace('"', '&quot;')
                overview_json["overview"]["summarized_description"] = self.summarize_obj.run(overview_json["overview"]["description"])
        except Exception as error:
                print error, traceback.format_exc()
        data_dict["data"] = overview_json
        print "Data sent"
        self.gm_client.submit_job("tata_overview_accumulator", json.dumps(data_dict), background=True)
        return json.dumps({})


if __name__ == "__main__":
    ask_obj = GetEcoTimesData()
    print "waiting for call..."
    ask_obj.gm_worker.work()
