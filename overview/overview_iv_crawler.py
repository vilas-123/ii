import json
import re
import redis
import gearman
import traceback
from bs4 import BeautifulSoup as bs
from copy import deepcopy
from common.get_proxy import GetProxyClass
from common.mongo_get_store import MongoGetStore
from common.network_IO_requests import Helper
from preprocess.summarization_gensim import Summarize

class OverviewIVCrawler(Helper):

    def __init__(self):
        super(OverviewIVCrawler, self).__init__()
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        self.mongo_obj = MongoGetStore()
        self.proxy_dict = GetProxyClass().getProxy()
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=12)
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task("tata_overview_iv", self.overviewIVCrawler )

    # def nestedSet(self, dic, keys, value):
    #     try:
    #         for key in keys[:-1]:
    #             dic = dic.setdefault(key, {})
    #         if value == None:
    #             dic[keys[-1]] = ""
    #         else:
    #             if keys[-1] == "employees" and str(value) in ["0", 0]:
    #                 value = ""
    #             dic[keys[-1]] = value
    #     except:
    #         print traceback.format_exc()

    def overviewIVCrawler(self, gjob, gdata):

        data_dict = json.loads(gdata.data)
        data_dict["data"] = {}
        data_dict["crawler_type"] = "overview"
        data_dict["crawler_name"] = "iv"
        data_dict["fresh_data"] = False
        company_name = ""
        company_id = ""
        unique_id = data_dict["unique_id"]
        data_from_mongo = data_dict[unique_id].get("iv", {})
        crawl_status = data_dict[unique_id].get("iv_crawl_status", True)
        company_data_list = data_dict["company_data"]

        with open('./overview/overview.json', 'r') as fr:
            sample_overview = json.load(fr)
        with open('./overview/location.json', 'r') as fr:
            temp_location = json.load(fr)

        if company_data_list:
            company_dict = company_data_list[0]
        if company_dict:
            company_name = company_dict["company_name"]
            company_id = company_dict["id"]
            if 'site_link' in company_dict and 'iv' in company_dict['site_link'] and company_dict['site_link']['iv']:
                company_id = re.findall(r'\&id\=(\d+)\&', company_dict['site_link']['iv'])
            if 'address' in company_dict and company_dict['address']:
                sample_overview['overview']['address'] = company_dict['address']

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

                if company_id:

                    iv_url = 'https://my.insideview.com/iv/getCompanyHoverInfo.iv?id=' + str(company_id )
                    _, status_code, hoover_response = self.requestHandler("iv", iv_url, type_json=True, session_obj_needed=True)
                    hoover_data = hoover_response.get('data', {})
                    if hoover_data:
                        if hoover_data['address'] and not sample_overview['overview']['address']:
                            sample_overview['overview']['address'] = hoover_data['address']

                        for loc_k, loc_v in temp_location_mapper.iteritems():
                            temp_location[loc_v] = hoover_data[loc_k]

                    _, status_code, iv_response = self.requestHandler("iv", company_dict['site_link'].get('iv',''), session_obj_needed=True)

                    # iv_response = req_obj_v.get(, proxies = self.proxy_dict)
                    soup = bs(iv_response, 'lxml')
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
                    if 'sources' in sample_overview:
                        sample_overview['sources'].append('https://my.insideview.com')
                    else:
                        sample_overview['sources'] = []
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
        self.gm_client.submit_job("tata_overview_accumulator", json.dumps(data_dict), background= True)
        return json.dumps({})

if __name__ == '__main__':
    OverviewIVCrawler().gm_worker.work()
