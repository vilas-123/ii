from __future__ import division
import json
from math import ceil
import traceback
import re
import time
import urllib
import gearman
from tqdm import tqdm
from pprint import pprint
from helper.cleaner import Cleaner
from helper.country_abbr import nameChanger
from common.get_proxy import GetProxyClass
from unidecode import unidecode
from tatabot.telegram_alarm.telegram_alarm import TelegramAlarm
from copy import deepcopy
from common.network_IO_requests import Helper
from common.mongo_get_store import MongoGetStore

class KableLogin(Helper):
    def __init__(self):
        super(KableLogin, self).__init__()
        # self.data_template = {
        #     "P_AddressLine1": "address",
        #     "P_Url":"company_url",
        #     "P_CompanyName": "company_name",
        #     "P_TickerSymbol":"ticker",
        #     "P_city":"city",
        #     "P_country":"country",
        #     "P_Id":"pid",
        #     "P_Linkedin":"linkedin",
        #     "P_Twitter":"twitter",
        #     "P_Facebook":"facebook"
        # }
        self.data_template = {
            "AddressLine1": "address",
            # "P_Url":"company_url",
            "CompanyName": "company_name",
            # "P_TickerSymbol":"ticker",
            "City":"city",
            "Country":"country",
            "CompanyId":"pid",
            "Linkedin":"linkedin",
            "Twitter":"twitter",
            "Facebook":"facebook"
        }
        self.cln_obj = Cleaner()
        self.mongo_obj = MongoGetStore()
        self.proxy_dict = GetProxyClass().getProxy()
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        with open("./common/empty_comp_dict.json") as f:
            self.empty_comp_dict = json.load(f)
        self.kable_rawdata_collection = self.mongo_obj.crawler_raw_db["kable"]
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.config["kable_login"]),self.kableCall)
        self.telegram_alarm = TelegramAlarm()
        self.check_index()

    def check_index(self):
        index_name = "kable_id_1"
        if "kable" in self.mongo_obj.crawler_raw_db.collection_names():
            index_info = self.kable_rawdata_collection.index_information()
            if index_name not in index_info.keys():
                self.kable_rawdata_collection.create_index([("kable_id", self.mongo_obj.mongo_db_ascending)], name=index_name, unique=True)
                print "created index: ", index_name
        else:
            self.kable_rawdata_collection.create_index([("kable_id", self.mongo_obj.mongo_db_ascending)], name=index_name, unique=True)
            print "created index: ", index_name

    def telegramAlert(self,error):
        error_dict = {"worker_name" : str(self.config["kable_login"]), "error_desc" : str(error)}
        if self.config["production_server"] : self.telegram_alarm.telegramAlert(error_dict)

    def gramMatch(self, company_name,search_result):
        flag = False
        company_name = company_name.strip().lower()
        cleaned_company_name = re.sub(' +',' ', re.sub('[^A-Za-z0-9 -&]', '', company_name))
        pattern = r'\b' + re.escape(company_name) + r'\b'
        cleaned_pattern = r'(\b|\s)' + re.escape(cleaned_company_name) + r'(\b|\s)'
        if re.search(pattern,search_result, re.IGNORECASE) or re.search(cleaned_pattern,re.sub(' +',' ', re.sub('[^A-Za-z0-9 -&]', '', search_result)), re.IGNORECASE):
            flag = True
        return flag

    def transformURL(self, url):
        corrected_url = url
        if url:
            regexp = re.compile(r'(?:https?://)?(?:www\.)?(.+)')
            match = re.search(regexp,url)
            if match:
                corrected_url = match.group(1).rstrip('/')
        return corrected_url

    def storeInMongo(self,company_data,timestamp):
        try:
            data_to_mongo = {
                "operation" : "storeNameResolution",
                "collection_name" : "source_issue" ,
                "SFAccounts_Name" :  company_data["SFAccounts_Name"],
                "SFAccounts_Id" : company_data["SFAccounts_Id"],
                "crawl_timestamp" : str(timestamp),
                "source_name" : "kable"
            }
            stored_data = json.loads(self.gm_client.submit_job('mongo_writer', json.dumps(data_to_mongo),background = False).result)
            if not stored_data:
                print ("FAILED TO SAVE IN MONGO")
        except Exception:
            print traceback.format_exc()

    def get_summary_data(self, kable_id, pid):
        data = {}
        try:
            kable_link = "https://technology.globaldata.com/ict-client-prospector/Summary?Id={}".format(kable_id)
            mongo_raw = self.kable_rawdata_collection.find_one({"kable_id":kable_id})
            if mongo_raw and mongo_raw.get("raw_data",{}):
                data = mongo_raw["raw_data"]
            else:
                _, status_code, response_json = self.requestHandler("kable",kable_link, type_json=True, session_obj_needed=True, timeout=60)
                if status_code == 200:
                    data = response_json
                    document = {
                        "pid": pid,
                        "kable_id": kable_id,
                        "source_link": kable_link,
                        "raw_data": response_json,
                        "crawled_timestamp": int(time.time())
                        }
                    self.kable_rawdata_collection.insert(document)
                    # print "\t inserted..!!"
        except Exception as e:
            print "Error in get_summary_data:\n", traceback.format_exc(), e
        return data

    def kableCall(self, job, gearman_job):
        data = json.loads(gearman_job.data)
        print "Data request!!!"
        companies_list = data["companies_list"]
        print "\ncompany_list: ", map(lambda x:x["SFAccounts_Name"],companies_list)
        result = {}
        fixed_kable_prefix = "https://technology.globaldata.com/ict-client-prospector/ClientProspectorQuery?"
        try:
            for company_entity in companies_list:
                print "\nGetting search results for: ", company_entity["SFAccounts_Name"]
                intermediate_results = []
                for search_name in company_entity["search_names"]:
                    print "\tSearch term: ", search_name
                    params = {
                        "SearchByExactWord": True,
                        "ReturnContracts": False,
                        "Compare": False,
                        "ItEventsRequired": False,
                        "GraphList": False,
                        "PageNumber": "1",
                        "RecordsPerPage": "20",
                        "SearchTerms": search_name,
                        "SearchKeyName": "prospectors",
                        "SortDirection": "Descending",
                        "CustomizedColumns": ",".join(self.data_template.keys()) + "UrlNode,State,DisplayRevenue"
                        }

                    # kable_link = "https://technology.globaldata.com/ict-client-prospector/ClientProspectorQuery?DimensionIdNumber=&AppliedDimensions=&SearchTerms={}&SearchByExactWord=false&ExpandMore=&ReturnContracts=false&PageNumber=&RecordsPerPage=&SortKeyName=&SortDirection=&Filters=&CompareFilters=&EqlExpression=&ItEventsRequired=false&MyprospectorId=&GraphList=false".format(search_name)
                    kable_link = fixed_kable_prefix + urllib.urlencode(params)
                    _, status_code, result_json = self.requestHandler("kable", kable_link, type_json=True, session_obj_needed=True, timeout=60)
                    if status_code != 200:
                        print "Session Expired..", status_code
                        self.storeInMongo(company_entity,data.get("timestamp",""))
                    if status_code == 200 and result_json:
                        records_per_page = result_json["RecordsPerPage"]
                        company_count = result_json["TotalProspectorCount"]
                        number_of_calls = int(ceil(company_count / records_per_page))
                        for i in range(1,number_of_calls + 1):
                            if i > 3:
                                break
                            if result_json.get("ClientProspectors",{}):
                                for company in tqdm(result_json["ClientProspectors"], desc="\tSearch Results: ".format(i), ncols=100):
                                    filtered_result = deepcopy(self.empty_comp_dict)
                                    if self.gramMatch(search_name, company["ClientProspectorProperties"]["CompanyName"]):

                                        for key in self.data_template:
                                            if key in company["ClientProspectorProperties"].keys():
                                                if key in ["Linkedin","Twitter","Facebook"]:
                                                    filtered_result["social_media_links"][self.data_template[key]] = str(company["ClientProspectorProperties"][key].encode("utf-8")).lower()
                                                else:
                                                    try:
                                                        filtered_result[self.data_template[key]] = str(unidecode(company["ClientProspectorProperties"][key])).lower()
                                                    except Exception:
                                                        filtered_result[self.data_template[key]] = str(company["ClientProspectorProperties"][key].encode("utf-8")).lower()

                                        if "address" in filtered_result.keys() and filtered_result['address']:
                                            for key in ["City","State","Country"]:
                                                if key in company["ClientProspectorProperties"].keys():
                                                    filtered_result['address'] = filtered_result['address'] + "," + str(company["ClientProspectorProperties"][key].encode("utf-8")).lower()
                                        filtered_result["stripped_name"] = self.cln_obj.synonymsMatch(str(filtered_result["company_name"]), True)
                                        filtered_result["stripped_country"] = nameChanger(filtered_result["country"])
                                        #add page number
                                        filtered_result['result_page'] = result_json["PageNumber"]
                                        filtered_result['search_term'] = search_name
                                        kable_link = str(company["ClientProspectorProperties"]["UrlNode"].encode("utf-8")).lower()
                                        summary_data = self.get_summary_data(kable_link, company["ClientProspectorProperties"]["CompanyId"])
                                        filtered_result["company_url"] = summary_data["CompanyWebsiteUrl"] if summary_data.get("CompanyWebsiteUrl","") else ""
                                        filtered_result["stripped_url"] = self.transformURL(filtered_result["company_url"])
                                        filtered_result["ticker"] = summary_data["TickerSymbol"] if summary_data.get("TickerSymbol","") else ""

                                        if kable_link:filtered_result["site_link"]["kable"] = kable_link
                                        filtered_result["revenue"] = float(company.get("ClientProspectorProperties",{}).get("DisplayRevenue",0))
                                        intermediate_results.append(filtered_result)

                            # kable_link = "https://technology.globaldata.com/ict-client-prospector/ClientProspectorQuery?DimensionIdNumber=&AppliedDimensions=&SearchTerms={}&SearchByExactWord=false&ExpandMore=&ReturnContracts=false&PageNumber={}&RecordsPerPage=&SortKeyName=&SortDirection=&Filters=&CompareFilters=&EqlExpression=&ItEventsRequired=false&MyprospectorId=&GraphList=false".format(search_name,i+1)
                            params["PageNumber"] = str(i + 1)
                            kable_link = fixed_kable_prefix + urllib.urlencode(params)
                            _, status_code, result_json = self.requestHandler("kable", kable_link, type_json=True, session_obj_needed=True, timeout=60)
                            if status_code != 200:
                                print "Session Expired..", status_code
                                self.storeInMongo(company_entity,data.get("timestamp",""))

                #TO GET DISTINCT SORTED RESULTS
                intermediate_results = {"_".join([self.cln_obj.synonymsMatch(i["company_name"]),i["city"],i["country"]]):i for i in intermediate_results}.values()
                intermediate_results = sorted(intermediate_results, key=lambda x: (-x["revenue"],len(x['company_name']),x["company_name"]))
                if company_entity["SFAccounts_Name"] not in result:
                    result[company_entity["SFAccounts_Name"]] = intermediate_results
                    self.mongo_obj.save_crawlers_search("kable", company_entity["SFAccounts_Name"], intermediate_results)
            print "printing first 5 search results..."
            pprint({key: map(lambda x:(x["company_name"],x["city"],x["country"],x["revenue"]),values[:5]) for key, values in result.items()})
        except Exception,e:
            print "Error While reaching sources :: ", traceback.print_exc()
            self.telegramAlert(e)
        data["crawler_name"] = "kable"
        if data.get("kable_ict_call",False):
            data_to_return = result
        else:
            data_to_return =  {}
            data["search_resources"]["kable"] = result
            self.gm_client.submit_job(str(self.worker_names["search_list_accumulator"]), json.dumps(data), background= True)
            print "Data sent"
            print "------"*20
        return json.dumps(data_to_return)

if __name__=='__main__':
    obj = KableLogin()
    obj.gm_worker.work()
