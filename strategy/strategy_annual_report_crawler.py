from common.mongo_get_store import MongoGetStore
from strategy.key_mapper import KeyMapper
from fuzzywuzzy import process, fuzz
from helper.cleaner import Cleaner
from unidecode import unidecode
from copy import deepcopy
import traceback
import gearman
import pickle
import time
import json
import sys
import re
import os

class StrategyAnnualReportCrawler(object):
    def __init__(self):
        print "\n Started Strategy Annual Report Crawler...."
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        with open("./web/ui_config.json") as ui_file:
            self.ui_config = json.load(ui_file)
        self.accumulator_data  = {}
        self.cleaner_obj = Cleaner()
        self.mongo_obj = MongoGetStore()
        self.all_calls_data = {}
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker.register_task(str(self.worker_names["strategy_annual_report_crawl"]), self.accumulator)
        self.prepare_data_calling_dict = {
                                            "sec" : self.prepareSecRunnerData,

                                            "ask_search" : self.preparePdfRunnerData
                                        }

        with open("./strategy/pid.json") as pidfile:
            self.json_dict = json.load(pidfile)
        self.dataExtractorFilter = KeyMapper()
        self.comp_names = json.load(open('strategy/10-k-name.json'))
        self.form_10k = json.load(open('strategy/10-k.json'))
        self.swot_keys = ["strength", "weakness", "opportunity", "threat", "strategy"]
        self.clients = ["swot","strategy"]

    def accumulator(self,gearman_job,gearman_data):
        try:
            print "Inside accumulator of Strategy-Swot Annual Report.......!"
            accu_data = json.loads(gearman_data.data)
            company_data = accu_data.get("company_data","")
            company_id = company_data[0].get("id","")
            channel = accu_data["channel"]
            crawler_name = accu_data["source_name"]
            crawler_status = accu_data["crawler_status"]
            unique_id = accu_data["unique_id"]
            data_to_crawler = {"id":company_id}


            if unique_id not in self.all_calls_data :
                self.all_calls_data[unique_id] = {}
                self.all_calls_data[unique_id]["crawl_sources"] = []
            if crawler_name not in self.all_calls_data[unique_id] :
                self.all_calls_data[unique_id][crawler_name] = accu_data

            if crawler_status:
                if crawler_name not in self.all_calls_data[unique_id]["crawl_sources"]:
                    self.all_calls_data[unique_id]["crawl_sources"].append(crawler_name)

            if len(list(set(self.all_calls_data[unique_id].keys()).intersection(set(self.clients)))) == len(self.clients) or (channel in ["SFB"]):
                if self.all_calls_data[unique_id]["crawl_sources"]:
                    for each in self.all_calls_data[unique_id]["crawl_sources"]:
                        data_to_crawler[each] = self.all_calls_data[unique_id][each]
                    self.main(data_to_crawler)
                del self.all_calls_data[unique_id]
        except Exception as e:
            print "\n\nError in Pre-accumulator..!", traceback.format_exc(), e

        return json.dumps({})

    def sourceDecider(self, company_name):
        try:
            input_name = unidecode(company_name.lower())
            print "Input company :: ", input_name
            regexp = re.compile(r'^the\b|^a\b|^an\b',re.I)
            input_name_without_det = re.sub(regexp,"",input_name)
            # output = {"information on the company":[], "risk factors": [],"business":[]}
            output = {}
            company_name = list(map(lambda x : (x,fuzz.ratio(input_name,x)), self.comp_names[input_name[0].lower()]))
            company_name = sorted(company_name, key = lambda x: x[1], reverse = True)[0]
            # print company_name, "direct match"
            company_name_without_det = list(map(lambda x : (x,fuzz.ratio(input_name_without_det,x)), self.comp_names[input_name_without_det[0].lower()]))
            company_name_without_det = sorted(company_name_without_det, key = lambda x: x[1], reverse = True)[0]
            url = ""
            # if company_name[0][1] >= 90:
            #     url = self.form_10k[company_name[0][0]]
            if company_name[1] >= 90:
                url = self.form_10k[company_name[0]]
            elif company_name_without_det[1] >= 90:
                url = self.form_10k[company_name_without_det[0]]
            else:
                flag = True
                country_flag = False
                input_name_clean = self.cleaner_obj.synonymsMatch(input_name,flag, country_flag)
                comp_names = self.comp_names[input_name[0]]
                comp_names_clean =  list(map(lambda x : self.cleaner_obj.synonymsMatch(x,flag, country_flag), comp_names))
                # company_name = process.extract(input_name_clean, comp_names_clean, limit=5)
                company_name = list(map(lambda x : (x,fuzz.ratio(input_name_clean,x)), comp_names_clean))
                # print company_name
                company_name = sorted(company_name, key = lambda x: x[1], reverse = True)[:5]
                print company_name
                # print "clean company_name", company_name
                # print company_name
                if company_name[0][1] >= 90:
                    company_name = filter(lambda x: x[1] == company_name[0][1],company_name)
                    # print "clean input :: " , input_name_clean, "clean company_name ::", company_name
                    company_name_index = [comp_names_clean.index(x) for x in comp_names_clean if x in [data[0] for data in company_name]]
                    not_clean_comp = [comp_names[i] for i in company_name_index]
                    print not_clean_comp
                    if len(not_clean_comp)>1:
                        company_name = process.extractOne(input_name, not_clean_comp)
                        url = self.form_10k[company_name[0]]
                    else:

                        url = self.form_10k[not_clean_comp[0]]
            if url:
                source_name = "sec"
            else:
                source_name = "ask_search"
        except Exception as e:
            print "\n Error in sourceDecider : ", traceback.format_exc()
        return source_name, url

    def callp2v(self, data_dict):
        data_to_send = {}
        data_to_send["p2v_data"] = data_dict
        p2v_call = self.gm_client.submit_job("swot_strat", json.dumps(data_to_send), background = True)

    def prepareSecRunnerData(self, data_dict):
        try:
            list_to_send = []
            for each_key in data_dict:
                for each_val in data_dict[each_key]:
                    list_to_send.append(each_val["sentences"])
        except Exception as e:
            print data_dict.keys()
            print "\n Error in  prepareSecRunnerData :", traceback.format_exc()
        return list_to_send

    def preparePdfRunnerData(self, data_dict):
        try:
            list_to_send = []
            for each_key in data_dict:
                list_to_send.append(data_dict[each_key])
        except Exception as e:
            print "\n Error in  preparePdfRunnerData :", traceback.format_exc()
        return list_to_send

    def main(self, data_for_crawlers):
        try:
            print "\n----Inside main of StrategyAnnualReportCrawler-----"
            filtered_data_dict = {}

            data_dict = data_for_crawlers
            data_dict["data"] = {}
            company_id = data_dict.get("id","")
            company_name = ""
            company_dict = {}
            for each in data_dict:
                if each in ["swot","strategy"]:
                    company_dict = data_dict[each]["company_data"]
                    break

            if company_dict:
                company_dict = company_dict[0]
                company_name = company_dict["company_name"]
                stripped_comp_name = company_dict["stripped_name"]
                company_stripped_url = company_dict["stripped_url"]
                company_url = company_dict["company_url"]
                crawler_source_name, url = self.sourceDecider(company_name)
                link = ""
                download_path =""
                download_flag = False
                # url = ""
                # crawler_source_name = "ask_search"
                ## Call to annual report link
                if crawler_source_name == "ask_search":
                    print "call to annual report link"
                    annual_link_data = {
                        "company_name" : company_name,
                        "stripped_name" : stripped_comp_name,
                        "company_url" : company_url,
                        "stripped_url" : company_stripped_url,
                        "id":company_id
                        }
                    job = self.gm_client.submit_job("get_annual_report_link", json.dumps(annual_link_data))
                    if job.state == 'COMPLETE':
                        obj = json.loads(job.result)
                        download_flag = obj["download_flag"]
                        link = obj["link"]
                        download_path = obj["pdf_path"]
                        print "download_flag :: ", download_flag , "  link :: ", link

                filtered_data_dict = self.dataExtractorFilter.run(data_dict, company_name, stripped_comp_name, url, crawler_source_name, link , download_flag,download_path)
                data_dict["swot_strategy_data"] = {}
                data_dict["data"]["source_link"] = filtered_data_dict["source_link"]
                if crawler_source_name == "sec":
                    for each_key in self.swot_keys:
                        list_to_send = []
                        list_to_send = self.prepare_data_calling_dict[crawler_source_name](filtered_data_dict["data"][each_key] if each_key in filtered_data_dict["data"] else {} )
                        data_dict["swot_strategy_data"][each_key] =  list_to_send
                elif crawler_source_name == "ask_search":
                    list_to_send = self.prepare_data_calling_dict[crawler_source_name](filtered_data_dict["data"])
                    data_dict["swot_strategy_data"]["strategy"] =  list_to_send
                self.callp2v(data_dict)
        except Exception as e :
            print "\n\nError in main:::::\n"
            print traceback.format_exc(), e
        return json.dumps({})

if __name__ == '__main__':
    print "waiting for request:\n"
    # StrategyAnnualReportCrawler().main()
    StrategyAnnualReportCrawler().gm_worker.work()
