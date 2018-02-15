import requests
import json
import gearman
from socketIO_client import SocketIO
import time
from time import sleep
from copy import deepcopy
from common.get_proxy import GetProxyClass
import traceback
from common.mongo_get_store import MongoGetStore
from common.crawl_status_provider import retreiveCrawlStatus
from common.platform_redis import PlatfromCacheDb


class ResearchTabReceiver(object):
    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.source_names = self.config["research_sources"]
        self.mongo_obj = MongoGetStore()
        self.cache_obj = PlatfromCacheDb()
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        # self.gm_worker.register_task(str(self.worker_names["recent_development"]), self.recentDevelopmentReceiver )
        self.gm_worker.register_task(str(self.worker_names["research_tab_reciever"]), self.researchTabReceiver)
        # self.mongo_collections = ["money_control_company_data", "smc_company_data"]
        self.total_sources = ["moneycontrol", "smc"]
        self.sender_worker_mapper = {
            "research_product_sender" : ["moneycontrol_products", "smc_products"],
            "research_shareholding_sender" : ["moneycontrol_shareholdings", "smc_shareholdings", "annualreport_shareholdings"],
            "research_locations_sender" : ["moneycontrol_plantlocations", "annualreport_plantlocations"],
            "research_finance_sender" : ["moneycontrol_finance", "smc_finance", "annualreport_finance"],
            "research_expansion_sender" : ["annualreport_expansion"],
            "research_technology_sender" : ["annualreport_technology"],
            "research_financial_analysis_sender" : ["research_financial_analysis_collector"] #, "research_financial_analysis_ar_crawler"]
            }
        self.redis_data_list = ["research_product", "research_locations", "research_shareholding", "research_finance", "research_expansion","research_technology", "research_financial_analysis"]

    def researchTabReceiver(self, gjob, gdata):

        try:
            data_dict = json.loads(gdata.data)
            company_dict = data_dict["company_data"]
            timestamp = data_dict["timestamp"]
            socket_id = data_dict["socket_id"]
            unique_id = socket_id + "_" + str(timestamp)
            data_dict["unique_id"] = unique_id
            data_dict[unique_id] = {}
            data_dict["stored_data"] = []
            crawl_status_list = []
            finance_analyser_flag = False
            if "finance_analyser_flag" in data_dict:
                finance_analyser_flag = data_dict["finance_analyser_flag"]

            if company_dict:
                company_id = company_dict[0]["id"]
            try:

                ### checking and gettting redis data for each tab
                data_dict["platform_redis_data"] = {}

                for each_redis_data in self.redis_data_list:
                    # if each_redis_data == "research_product" :
                    #     print "research_product"
                    data_dict["platform_redis_data"][each_redis_data] = self.cache_obj.getTabData(each_redis_data, company_id)
                    if data_dict["platform_redis_data"][each_redis_data]:
                        crawl_status_list = data_dict["platform_redis_data"][each_redis_data]["crawled_timestamp_dict"].values()
                        # crawl_status_list = [True]

                    temp_sources_to_crawl = []
                    temp_sources_to_sender = []
                    req_obj = { "collection_name": "tata_research_collection",  "company_id": company_id }
                    if not data_dict["platform_redis_data"][each_redis_data] or any(crawl_status_list):
                        records = self.mongo_obj.getCompanyData(req_obj)
                        data_dict["stored_data"] = records
                        # self.source_names
                        for source in self.source_names:
                            print ">>>>>>>>", source
                            for record in records:
                                if source in record.get("source_name", ""):
                                    data_dict[unique_id][source] = record["company_data"]
                                    data_dict[unique_id][source+"_crawled_timestamp"] = record["crawled_timestamp"]
                                    print "record>>"
                                    print "\n>>>>"
                                    print "\n calling retreiveCrawlStatus"
                                    print record
                                    crawl_status = retreiveCrawlStatus(record, source, "research")
                                    data_dict[unique_id][source + "_crawl_status"] = crawl_status
                                    crawl_status_list.append(crawl_status)
                                    # if crawl_status: temp_sources_to_crawl.append(source)
                                    temp_sources_to_crawl.append(source)
                                    break
                            else:
                                temp_sources_to_crawl.append(source)
                                crawl_status_list.append(True)

            except Exception as e:

                print "Exception in recent receiver", traceback.format_exc(), e

            ############ Need to call all crawler main scripts
            if (any(crawl_status_list) or not crawl_status_list) and not data_dict.get("feedback_flag", False):
                data_dict_crawler = deepcopy(data_dict)
                data_dict_crawler["platform_redis_data"] = {}
                call_research_financial_analysis_collector = True
                # self.gm_client.submit_job("money_control_worker", json.dumps(data_dict_crawler), background= True)
                print "*"*100, temp_sources_to_crawl
                if temp_sources_to_crawl:
                    temp_sources_to_crawl = list(set(map(lambda x: x.split("_")[0], temp_sources_to_crawl)))

                    for each_sources in temp_sources_to_crawl:
                        each_sources_splitted_name = each_sources.split("_")[0]
                        if each_sources_splitted_name == "smc" and not finance_analyser_flag:
                            self.gm_client.submit_job("smc_crawler_worker", json.dumps(data_dict_crawler), background= True)
                            print ":::-----CALL TO CRAWLERS------::::" , each_sources_splitted_name
                        elif each_sources_splitted_name == "moneycontrol" and not finance_analyser_flag:
                            self.gm_client.submit_job("money_control_worker", json.dumps(data_dict_crawler), background= True)
                            print ":::-----CALL TO CRAWLERS------::::" , each_sources_splitted_name
                        # if each_sources_splitted_name == "annualreport" and not finance_analyser_flag:
                        #     self.gm_client.submit_job("research_annual_report_crawler", json.dumps(data_dict_crawler), background= True)
                        finance_analyser_flag = True
                        if each_sources in ["yahoo", "kable", "craft"] and call_research_financial_analysis_collector and finance_analyser_flag:
                            print ":::-----CALL TO CRAWLERS------::::" , each_sources_splitted_name
                            call_research_financial_analysis_collector = False
                            self.gm_client.submit_job(str(self.worker_names["research_financial_analysis_collector"]), json.dumps(data_dict_crawler), background= True)
                            finance_analyser_flag = False

                            print ":::-----CALL TO CRAWLERS------::::" , each_sources_splitted_name
                        # elif each_sources == "finance" and not finance_analyser_flag:
                        #     self.gm_client.submit_job(str(self.worker_names["research_financial_analysis_ar_crawler"]), json.dumps(data_dict_crawler), background= True)


            ############ Need to call all different senders
            if data_dict[unique_id] or data_dict["platform_redis_data"]:
                data_dict_sender = deepcopy(data_dict)
                data_dict_sender[unique_id]["fresh_data_keys"] = []
                data_dict_sender["bypass_crawler"] = True
                sender_worker_list = []
                # self.gm_client.submit_job(str(self.worker_names["recent_sender"]), json.dumps(data_dict_sender), background= True)
                if data_dict["platform_redis_data"]:
                    for each_key in data_dict["platform_redis_data"]:
                        if data_dict["platform_redis_data"][each_key]:
                            data_dict_sender["platform_redis_data"] = data_dict["platform_redis_data"][each_key]
                            self.gm_client.submit_job(str(self.worker_names[each_key + "_sender"]), json.dumps(data_dict_sender), background= True)
                            sender_worker_list.append(str(self.worker_names[each_key + "_sender"]))
                            print ":::-----CALL TO SENDER------::::---- from redis", each_key

                if data_dict[unique_id]:
                    # already_send = []
                    for key, values in self.sender_worker_mapper.items():
                        worker_name_list = list(set(values) & set(data_dict[unique_id].keys()))
                        if len(worker_name_list) and str(self.worker_names[key]) not in sender_worker_list:
                            data_dict_sender[unique_id] = {}
                            for index, value in enumerate(worker_name_list):
                                # if str(self.worker_names[key]) not in already_send:
                                print ":::-----CALL TO SENDER------::::---- from mongo", worker_name_list[index]
                                data_dict_sender["platform_redis_data"] = {}
                                data_dict_sender[unique_id]["fresh_data_keys"] = []
                                data_dict_sender["bypass_crawler"] = True
                                data_dict_sender[unique_id][worker_name_list[index]] = data_dict[unique_id][worker_name_list[index]]
                                data_dict_sender[unique_id]["fresh_data_keys"] = []
                            self.gm_client.submit_job(str(self.worker_names[key]), json.dumps(data_dict_sender), background= True)
                                # already_send.append(str(self.worker_names[key]))

        except Exception as e:
            print "Error in researchTabReceiver", traceback.format_exc(), e
        return json.dumps({})

    def researchTabFinanceReceiver(self, gjob, gdata):
        data_dict = json.loads(gdata.data)
        company_dict = data_dict["company_data"]
        timestamp = data_dict["timestamp"]
        socket_id = data_dict["socket_id"]
        unique_id = socket_id + "_" + str(timestamp)
        data_dict["unique_id"] = unique_id
        self.gm_client.submit_job(str(self.worker_names["research_financial_analysis_collector"]), json.dumps(data_dict), background= True)

        return ({})

if __name__ == '__main__':
    ResearchTabReceiver().gm_worker.work()
