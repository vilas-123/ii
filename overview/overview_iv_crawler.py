import requests
import json
import re
import sys
import redis
import gearman
from copy import deepcopy
import pickle
import time
from time import sleep
from common.get_proxy import GetProxyClass
from common.mongo_get_store import MongoGetStore
import traceback
from preprocess.summarization_gensim import Summarize

class OverviewIVCrawler():
    
    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        
        self.mongo_obj = MongoGetStore()
        self.proxy_dict = GetProxyClass().getProxy()
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=12)
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["overview_iv"]), self.overviewIVCrawler )
        
    def overviewIVCrawler(self, gjob, gdata):

        data_dict = json.loads(gdata.data)
        req_obj_iv =  pickle.loads(data_dict["req_obj_iv"])
        
        data_dict["data"] = {}
        data_dict["crawler_type"] = "overview"
        data_dict["crawler_name"] = "iv"
        data_dict["fresh_data"] = False
        company_name = ""
        company_id = ""
        unique_id = data_dict["unique_id"]
        data_from_mongo = data_dict[unique_id].get("iv", {})
        crawl_status = data_dict[unique_id].get("iv_crawl_status", True)
        company_dict = data_dict["company_data"]
        
        if company_dict:
            company_name = company_dict[0]["company_name"]
            company_id = company_dict[0]["id"]
            
            
        if crawl_status:
            data_dict["fresh_data"] = True
            try:
                iv_mapper = {
                            "companyUrl" : ["overview", "website"],
                            "companyType" : ["overview", "class"],
                            # "address" : ["overview", "address"],
                            "primaryIndustry" : ["overview", "industry_type"],
                            "f" : ["overview", "employees"],
                            "revenue" : ["key_financials", "revenue"]
                        
                            }
                temp_location_mapper = {
                                        "city" : "City",
                                        "country" : "Country",
                                        "companyName" : "CompanyName",
                                        "state" : "State",
                                        "companyId" : "Id",
                            }
                
                with open('./overview/overview.json', 'r') as fr:
                    sample_overview = json.load(fr)
                with open('./overview/location.json', 'r') as fr:
                    temp_location = json.load(fr)
                company_id = ""
                if req_obj_iv:
                    if len(company_dict) >= 0:
                        if 'site_link' in company_dict[0] and 'iv' in company_dict[0]['site_link'] and company_dict[0]['site_link']['iv']:
                            company_id = re.findall(r'\&id\=(\d+)\&', company_dict[0]['site_link']['iv'])
                        if 'address' in company_dict[0] and company_dict[0]['address']:
                            sample_overview['overview']['address'] = company_dict[0]['address']
                    if len(company_id) > 0: 
                        company_id = company_id[0]
                        hoover_response = req_obj_iv.get( 'https://my.insideview.com/iv/getCompanyHoverInfo.iv?id=' + str(company_id ), proxies = self.proxy_dict)
                       
                        temp_data = json.loads(hoover_response.content)
                        hoover_data = temp_data['data']
                        
                        for iv_k, iv_v in iv_mapper.iteritems():
                            self.nestedSet(sample_overview, iv_v, hoover_data[iv_k])
                     
                        if hoover_data['address'] and not sample_overview['overview']['address']:
                            sample_overview['overview']['address'] = hoover_data['address']
                     
                        for loc_k, loc_v in temp_location_mapper.iteritems():
                            temp_location[loc_v] = hoover_data[loc_k]
                            
                        iv_response = req_obj_v.get(company_dict[0]['site_link']['iv'], proxies = self.proxy_dict)
                        soup = bs(iv_response.content, 'lxml')
                        add = soup.find("div",{"class" :"column2"})
                        to_search = soup.find("div",{"id" : "showless", "class" :"dataContent"})
                        if to_search:
                            sample_overview['overview']['description'] = to_search.text.strip().replace('|less', '')
                        fiscl_search = soup.find("div",{"class" : "revenue-content"})
                        if fiscl_search:
                            temp_data = fiscl_search.text
                            temp_data = fiscl_search.text.split(":")
                            if len(temp_data) > 1:
                                temp_data = re.sub(r'\\n|\\t|\\r|\s+', '', temp_data[-1])
                                sample_overview['key_financials']['fiscal_year_end'] = temp_data
                        phone_search = soup.find("div",{"class" :"dataLabel dataLabelRight"})
                        if phone_search and phone_search.text == 'Phone':
                            phone_no = soup.find("div",{"class" :"dataLabel dataLabelRight"}).next_sibling.text
                            temp_location["TelephoneNumber"] = phone_no
                        sample_overview['overview']['geographic_presence'].append(temp_location)
                        sample_overview['sources'].append('https://my.insideview.com')
                        
                        try:
                            if isinstance(sample_overview["overview"]["founder"], list):
                                sample_overview["overview"]["founder"] = ", ".join(sample_overview["overview"]["founder"])
                                
                                
                            country_list = sorted(list(set([location["Country"] for location in sample_overview["overview"]["geographic_presence"]])))
                    
                            address_keys = ["City", "Country"]
                            address_list = []
                            string = ""
                    
                            for loc in sample_overview["overview"]["geographic_presence"]:
                                if "IsHeadOffice" in loc and loc["IsHeadOffice"]:
                                    for a_key in address_keys:
                                        if a_key in loc and loc[a_key]: address_list.append(loc[a_key])
                                    break
    
                            if address_list: sample_overview["overview"]["headquarter"] = ", ".join(address_list)
                            if country_list : string = "Located in " + ", ".join(country_list) 
                            sample_overview["overview"]["geographic_presence"] = string
                        except Exception as e:
                            print "Exception in iv", e
                    # print json.dumps(sample_overview, indent = 4)
            except Exception as e:
                    print "Error caused in IV", e
                    print traceback.format_exc()
                    print e.message
                    
            data_dict["data"] = sample_overview
        else:
            data_dict["data"] = data_from_mongo
            
        self.gm_client.submit_job(str(self.worker_names["overview_accumulator"]), json.dumps(data_dict), background= True)
        
        return json.dumps({})


        
if __name__ == '__main__':
    OverviewIVCrawler().gm_worker.work()
    
    
    
    