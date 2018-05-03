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
        self.gm_worker.register_task(str(self.worker_names["research_tab_reciever"]), self.researchTabReceiver)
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
        self.source_list ={
            "research_shareholding" : ["annualreport_shareholdings","moneycontrol_shareholdings","smc_shareholdings"],
            "research_locations" : ["annualreport_plantlocations","moneycontrol_plantlocations"],
            "research_product" : ["moneycontrol_products","smc_products"],
            "research_finance" : ["annualreport_finance","moneycontrol_finance","smc_finance"],
            "research_expansion" : ["annualreport_expansion"],
            "research_technology" : ["annualreport_technology"],
            "research_financial_analysis" : ["yahoo_finance_data","kable_finance_data"]
        }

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
            crawl_status_list = {}
            finance_analyser_flag = data_dict.get("finance_analyser_flag",False)
            if company_dict: company_id = company_dict[0]["id"]
            feedback_flag = data_dict.get("feedback_flag", False)
            data_dict["platform_redis_data"] = {}
            sources_to_crawl = []        
            temp_sources_to_crawl = {}
            call_to_sender = []
            req_obj = { "collection_name": "tata_research_collection",  "company_id": company_id }
            records = self.mongo_obj.getCompanyData(req_obj)
            data_dict["stored_data"] = records
            # import pdb;pdb.set_trace()
            for each_redis_data in self.redis_data_list:
                data_dict["platform_redis_data"][each_redis_data] = self.cache_obj.getTabData(each_redis_data, company_id)
                for source in self.source_list.get(each_redis_data,[]):
                    temp_sources_to_crawl.update({source:True})
                    crawl_status_list[each_redis_data] = []
                    mongo_data_flag = False                   
                    if data_dict["platform_redis_data"][each_redis_data] :
                        crawl_status_list[each_redis_data] = data_dict["platform_redis_data"][each_redis_data]["crawled_timestamp_dict"].values()
                    # print crawl_status_list[each_redis_data]
                    if (not data_dict["platform_redis_data"][each_redis_data] or not any(crawl_status_list[each_redis_data])) and records:
                        mongo_data_flag = True
                        for record in records:
                            if source in record.get("source_name", ""):
                                data_dict[unique_id][source] = record["company_data"]
                                data_dict[unique_id][source+"_crawled_timestamp"] = record["crawled_timestamp"]
                                crawl_status = retreiveCrawlStatus(record, source, "research")
                                data_dict[unique_id][source + "_crawl_status"] = crawl_status
                                temp_sources_to_crawl.update({source:crawl_status})
                                crawl_status_list[each_redis_data].append(crawl_status)                       
                
                tmp_list = [temp_sources_to_crawl[each_source] for each_source in self.source_list.get(each_redis_data,[])]
                print each_redis_data,tmp_list
                if not all(tmp_list) or mongo_data_flag : call_to_sender.append(each_redis_data+'_sender')
                if any (tmp_list) : sources_to_crawl.extend([each.split('_')[0] for each in self.source_list.get(each_redis_data,[])])    
            
            sources_to_crawl = set(sources_to_crawl)
            call_to_sender = set(call_to_sender)

            if sources_to_crawl:  # Call to Crawler
                data_dict_crawler = deepcopy(data_dict)
                data_dict_crawler["platform_redis_data"] = {}
                call_research_financial_analysis_collector=True
                for each_sources_splitted_name in sources_to_crawl:
                    if each_sources_splitted_name == "smc" and not finance_analyser_flag:
                        self.gm_client.submit_job("smc_crawler_worker", json.dumps(data_dict_crawler), background= True)
                    elif each_sources_splitted_name == "moneycontrol" and not finance_analyser_flag:
                        self.gm_client.submit_job("money_control_worker", json.dumps(data_dict_crawler), background= True)
                    if each_sources_splitted_name == "annualreport" and not finance_analyser_flag:
                        self.gm_client.submit_job("research_annual_report_crawler", json.dumps(data_dict_crawler), background= True)
                    if each_sources_splitted_name in ["yahoo", "kable"] and call_research_financial_analysis_collector:
                        call_research_financial_analysis_collector = False
                        self.gm_client.submit_job(str(self.worker_names["research_financial_analysis_collector"]), json.dumps(data_dict_crawler), background= True)
                    print ":::-----CALL TO CRAWLERS------::::" , each_sources_splitted_name
            # import pdb;pdb.set_trace()
            if call_to_sender : # Call to different Senders
                data_dict_sender = deepcopy(data_dict)
                data_dict_sender[unique_id]["fresh_data_keys"] = []
                data_dict_sender["bypass_crawler"] = True
                for each_sender in call_to_sender:                   
                    if data_dict["platform_redis_data"][each_sender.replace('_sender','')]:                        
                        if not any(crawl_status_list[each_sender.replace('_sender','')]) : data_dict_sender["platform_redis_data"] = {} 
                        data_dict_sender["platform_redis_data"] = data_dict["platform_redis_data"][each_sender.replace('_sender','')]
                        print ":::-----CALL TO SENDER------::::---- from redis", each_sender
                    elif data_dict[unique_id]:                        
                        data_dict_sender[unique_id] = {}                        
                        data_dict_sender[unique_id]["fresh_data_keys"] = []                       
                        data_dict_sender["platform_redis_data"] = {} 
                        tmp = self.sender_worker_mapper[each_sender]
                        if each_sender == 'research_financial_analysis_sender': tmp =['yahoo_finance_data','kable_finance_data']
                        worker_name_list = list(set(tmp) & set(data_dict[unique_id].keys()))
                        # print each_sender,worker_name_list
                        for key in worker_name_list:
                            data_dict_sender[unique_id][key] = data_dict[unique_id][key]
                            data_dict_sender[unique_id][key+'_crawled_timestamp'] = data_dict[unique_id][key+'_crawled_timestamp']
                            data_dict_sender[unique_id][key+'_crawl_status'] = data_dict[unique_id][key+'_crawl_status']
                            print ":::-----CALL TO SENDER------::::---- from mongo", key
                    self.gm_client.submit_job(str(self.worker_names[each_sender]), json.dumps(data_dict_sender), background= True)
        
        except Exception as e:
            print "Error in researchTabReceiver", traceback.format_exc(), e
        # import pdb;pdb.set_trace()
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
    print "inside research receiver"
    ResearchTabReceiver().gm_worker.work()
