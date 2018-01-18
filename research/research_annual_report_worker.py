from socketIO_client import SocketIO
from copy import deepcopy
import os
import pprint
import json
import gearman
import traceback
import time
from dump_annual_report import DumpAnnualReport
from read_html_was import ReadHTML

socketIO = SocketIO('localhost', 8054, transports=['websocket'])

class ShareHolderExtractor(object):
    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.gm_client = gearman.GearmanClient(['localhost:4730'])
        self.worker = gearman.GearmanWorker(['localhost:4730'])
        self.worker.register_task("research_annual_report_crawler", self.find_shareholder)
        self.dump_pdf = DumpAnnualReport()
        self.rhobj = ReadHTML()
        self.output_path = "companyPdfs/htmls"

    def makeEachTabData(self, data, key_name, tab_data, input_path, tab_name):
        copied_data = deepcopy(data)
        copied_data["crawler_name"] = "annualreport_" + tab_name
        copied_data["data"] = { key_name + "@#@upvote:0@#@downvote:0@#@net_result:0@#@id:" + str(time.time()).split(".")[0] + "_" + copied_data["crawler_name"] : tab_data, "annualreport_crawled_timestamp" : str(time.time()).split(".")[0],
                               "source_link" : [input_path]}
        copied_data["source_link"] = [input_path]
        copied_data["fresh_data"] = True
        return copied_data

    def makeEachTabDataNoFile(self, data, key_name, tab_data, input_path, tab_name):
        copied_data = deepcopy(data)
        copied_data["crawler_name"] = "annualreport_" + tab_name
        copied_data["data"] = { key_name + "@#@upvote:0@#@downvote:0@#@net_result:0@#@id:" + str(time.time()).split(".")[0] + "_" + copied_data["crawler_name"]  : [], "annualreport_crawled_timestamp" : str(time.time()).split(".")[0],
                               "source_link" : [input_path]}
        copied_data["source_link"] = [input_path]
        copied_data["fresh_data"] = False
        return copied_data

    def makeEachTabDataMongo(self, data, key_name, tab_name):
        copied_data = deepcopy(data)
        data_from_mongo = data["unique_id"].get(key_name, {})
        copied_data["crawler_name"] = "annualreport_" + tab_name
        copied_data["data"] = data_from_mongo
        return copied_data

    def getAnnualReportPath(self, data):
        input_path = ""
        link = ""
        try:
            # import pdb;pdb.set_trace()
            company_dict = data["company_data"][0]
            result = self.gm_client.submit_job("get_annual_report_link", json.dumps(company_dict))
            if result.complete:
                data = json.loads(result.result)
                input_path = data.get("pdf_path","")
                link = data.get("link","")
        except Exception as e:
            print "Error in getAnnualReportPath", traceback.format_exc()
        return input_path, link

    def find_shareholder(self,gearman_worker, gearmanjob):
        try:
            # import pdb; pdb.set_trace()
            print "got data ====>"
            data_to_send = {}
            pprint.pprint(gearmanjob.data)
            data = json.loads(gearmanjob.data)
            # input_path = data["path"]
            craled_path_flag = False
            data["crawler_type"] = "research"
            data["fresh_data"] = False
            unique_id = data["unique_id"]
            crawl_status = data[unique_id].get("annualreport_crawl_status", True)
            if crawl_status:

                ##call annual report link worker and get the path
                # input_path = data["path"]
                # input_path = "companyPdfs/jsw steel ltd_annualreport.pdf"
                input_path, link =  self.getAnnualReportPath(data)
                # import pdb;pdb.set_trace()
                if input_path and link:
                    if not os.path.exists(self.output_path):
                        os.mkdir(self.output_path)


                    output_name = self.dump_pdf.extract_pdf(input_path, self.output_path)

                    ####calls tech abs, seperate worker, emit
                    # self.gm_client.submit_job('get_tech', json.dumps({"path" : output_name, "sId" : data.get("sId", ""), "company_dict": data.get("company_dict", {}) }), background=True)
                    data_for_tech_abs = {}
                    # import pdb; pdb.set_trace()
                    data_for_tech_abs.update(data)
                    data_for_tech_abs["path"] = output_name


                    self.gm_client.submit_job('get_tech', json.dumps(data_for_tech_abs), background=True)

                    print "output_name", output_name
                    # import pdb; pdb.set_trace()
                    ###calls
                    result = self.rhobj.read_data(output_name)
                    data["css"] = result.get("css", [])

                    data_to_send_shareholding = result.get("shareholdingpattern", "")
                    shareholding_data = self.makeEachTabData(data, "shareholding_pattern", data_to_send_shareholding, link, "shareholdings")

                    data_to_send_financial = result.get("financialresults", "")
                    financial_data = self.makeEachTabData(data, "financial_results", data_to_send_financial, link, "finance")

                    data_to_send_plant_locations = result.get("plantlocations", "")
                    plant_locations_data = self.makeEachTabData(data, "plant_locations", data_to_send_plant_locations, link, "plantlocations")

                    craled_path_flag = True
                else:
                    shareholding_data = self.makeEachTabData(data, "shareholding_pattern", "", link, "shareholdings")

                    financial_data = self.makeEachTabData(data, "financial_results", "", link, "finance")

                    plant_locations_data = self.makeEachTabData(data, "plant_locations", "", link, "plantlocations")

                    technology_tab_data = self.makeEachTabData(data, "technology_data", "", link, "technology")

                    expansion_tab_data = self.makeEachTabData(data, "expansion_data", "", link, "expansion")

            else:
                shareholding_data = self.makeEachTabDataMongo(data, "annualreport_shareholdings", "shareholdings")

                financial_data = self.makeEachTabDataMongo(data, "annualreport_finance", "finance")

                plant_locations_data = self.makeEachTabDataMongo(data, "annualreport_plantlocation", "plantlocations")

                technology_tab_data = self.makeEachTabDataMongo(data, "annualreport_technology", "technology")

                expansion_tab_data = self.makeEachTabDataMongo(data, "annualreport_expansion", "expansion")

            self.gm_client.submit_job(str(self.worker_names["research_shareholding_accumulator"]), data=json.dumps(shareholding_data), background = True, wait_until_complete=False)

            self.gm_client.submit_job(str(self.worker_names["research_finance_accumulator"]), data=json.dumps(financial_data), background = True, wait_until_complete=False)

            self.gm_client.submit_job(str(self.worker_names["research_locations_accumulator"]), data=json.dumps(plant_locations_data), background = True, wait_until_complete=False)

            if not craled_path_flag:
                self.gm_client.submit_job(str(self.worker_names["research_technology_accumulator"]), data=json.dumps(technology_tab_data), background = True, wait_until_complete = False)

                self.gm_client.submit_job(str(self.worker_names["research_expansion_accumulator"]), data=json.dumps(expansion_tab_data), background = True, wait_until_complete = False)
        except Exception as e:
            print traceback.format_exc()
        return json.dumps({})

if __name__ == '__main__':
    obj = ShareHolderExtractor()
    print "===working===="
    obj.worker.work()
