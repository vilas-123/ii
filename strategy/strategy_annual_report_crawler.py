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
        # self.comp_names = json.load(open('strategy/10-k-name.json'))
        # self.form_10k = json.load(open('strategy/10-k.json'))
        self.swot_keys = ["strength", "weakness", "opportunity", "threat", "strategy"]
        self.clients = ["swot","strategy"]
        print "LOADED"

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

    def cursorHandling(self, cursor, company_name, flow_key):
        link = ""
        try:
            if cursor and cursor.count() >= 1:
                record = cursor.next()
                if flow_key != "search_term":
                    link = record['link']
                elif company_name == record['stripped_name']:
                    link = record["link"]
        except Exception:
            print traceback.format_exc()
        return link

    def get10KLinks(self, stripped_name, search_term, company_name):
        link = ""
        try:
            print "stripped_name :{}, search_term:{} , company_name:{}".format(stripped_name,search_term,company_name)
            print "LOOKING AT SEC SOURCE"
            cursor = self.mongo_obj.getSecPdfLink({"company_name": company_name})
            link = self.cursorHandling(cursor, company_name, "company_name")

            if not link:
                print"not found with direct match!trying with stripped name.."
                cursor = self.mongo_obj.getSecPdfLink({"stripped_name": stripped_name})
                link = self.cursorHandling(cursor, stripped_name, "stripped_name")
            if not link and search_term:
                print"not found!!trying with search term"
                cursor = self.mongo_obj.getSecPdfLink({"stripped_name": search_term})
                link = self.cursorHandling(cursor, search_term, "search_term")
            if link:
                print "10K Link : ",link
        except Exception:
            print traceback.format_exc()
        return link



    def sourceDecider(self,company_name, stripped_name, search_term):
        try:
            url =  self.get10KLinks(stripped_name, search_term, company_name)
            print url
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
                company_name = company_dict.get("company_name","")
                stripped_comp_name = company_dict["stripped_name"]
                company_stripped_url = company_dict["stripped_url"]
                company_url = company_dict["company_url"]
                search_term = data_dict.get("query","")
                crawler_source_name, url = self.sourceDecider(company_name, stripped_comp_name, search_term)
                print url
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
