import gearman
import json
import time
import traceback
import redis
import re
from common.mongo_get_store import MongoGetStore
import pickle
import os
from fuzzywuzzy.fuzz import ratio as similarity_ratio
from helper.cleaner import Cleaner
from pymongo import MongoClient
from copy import deepcopy
import base64
from unidecode import unidecode
from helper.wikipedia import Wikipedia
from helper.company_logo_crawler import LogoCrawler
from helper.search_results_merger import SearchResultMerger
from tatabot.extractor.add_new_sfdc_companies import AddResolution
from opportunity.opportunity_worker import Opportunity
from socketIO_client import SocketIO
from common.network_IO_requests import Helper as IO_requests
socketIO = SocketIO('localhost', 9054, transports=['websocket'])


class Sender(object):

    def __init__(self, ):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        with open("tatabot/worker_name.config","r") as config_file:
            self.worker_name_bot = json.load(config_file)
        with open("./common/empty_comp_dict.json") as f:
            self.empty_comp_dict = json.load(f)
        self.logo_crawler = LogoCrawler()
        self.resolution_obj = AddResolution()
        self.opportunity_obj = Opportunity()
        self.io_requests = IO_requests()
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["finalizer"]), self.main)
        self.gm_worker.register_task(str(self.config["feedback_reply"]),self.feedbackCall)
        self.gm_worker.register_task(str(self.config["refresh_call"]),self.refreshCall)
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=9)
        self.req_obj_discover = ""
        self.req_obj_iv = ""
        self.req_obj_kable = ""
        self.req_obj_agent3 = ""
        self.cln_obj = Cleaner()
        self.wikipedia_obj = Wikipedia()
        self.search_results_merger = SearchResultMerger()
        self.ttl = 88000
        self.mongo_obj = MongoGetStore()
        self.sfdeals_collection = self.mongo_obj.client["tata_sfdc_data"]["SFDeals"]
        with open("helper/companies_dict.json") as check_company_file:
            self.check_company_dict = json.load(check_company_file)
        with open("helper/companylist.json") as check_company_file2:
            self.check_company_uk = json.load(check_company_file2)
        self.checkLoginObj()
        self.display_company_options = True
        print ("FINALIZER LOADED")

    def searchResults(self, sfdc_dict, search_resources):
        print "in searchResults"
        sfdc_name = sfdc_dict["company_name"]  ###
        unique_ids = sfdc_dict["unique_ids"]
        # search_dict = search_resources[sfdc_name]
        search_results = {source: results for source,results in search_resources.get(sfdc_name,{}).items()}
        merged_results = self.search_results_merger.mergeAllSources(search_results, sfdc_dict["SFAccounts_Name"])
        for company_dict in merged_results:
            company_dict["unique_ids"] = unique_ids
            for keys, default_value in self.empty_comp_dict.items():
                if keys not in company_dict:
                    company_dict[keys] = default_value
            if not company_dict["ticker"]:
                company_dict["ticker"] = self.tickerFinder(company_dict["stripped_name"])
            if "id" not in company_dict:
                company_dict["id"] = base64.b64encode(company_dict["company_name"].strip().lower() + "_" + company_dict["city"].strip().lower() + "_" + company_dict["country"].strip().lower())
            if company_dict["site_link"].get("sfdc",{}):
                del company_dict["site_link"]["sfdc"]
            if "revenue" in company_dict: del company_dict["revenue"]
        print "leaving searchResults"
        return merged_results

    def get_matched_dict(self, sfdc_dict, search_results):
        try:
            final_dict = {}
            SFAccounts_Name = sfdc_dict['SFAccounts_Name']
            company_name = sfdc_dict['company_name'].strip().lower()
            country_present_name = self.cln_obj.synonymsMatch(company_name, True, country_flag=False)
            stripped_name = sfdc_dict['stripped_name'].strip().lower()
            search_term = stripped_name if stripped_name else company_name
            priority_dict = {
                "company_name": [],
                "SFAccounts_Name": [],
                "country_present_stripped":[],
                "wiki_headquarter":[],
                "headquarter": [],
                "stripped_name": []
                }
            searched_comp_city = ""
            for each_search_term in sfdc_dict.get("search_names",[]):
                searched_comp_city = self.wikipedia_obj.get_headquarter(each_search_term)
                if searched_comp_city:
                    # print "For ",each_search_term," ::: headquater city : ",searched_comp_city
                    break
                # else:
                    # print "Missed to get headquarter city : ",each_search_term
            priority_order = ["company_name","SFAccounts_Name","country_present_stripped","wiki_headquarter","headquarter","stripped_name"]
            kable_ict_all = self.mongo_obj.client["tata_crawlers_data"]["kable_ict"]
            for search_dict in search_results:
                search_company_name = self.cln_obj.synonymsMatch(search_dict["company_name"])
                if company_name == search_company_name:
                    priority_dict["company_name"].append(search_dict)
                if SFAccounts_Name.strip().lower() == search_dict["company_name"].strip().lower():
                    priority_dict["SFAccounts_Name"].append(search_dict)
                if country_present_name == self.cln_obj.synonymsMatch(search_company_name, True, country_flag=False):
                    priority_dict["country_present_stripped"].append(search_dict)
                if search_dict["site_link"].get("kable",""):
                    mongo_data = kable_ict_all.find_one({"kable_id":search_dict["site_link"]["kable"]})
                    if (stripped_name == search_dict["stripped_name"].strip().lower() if stripped_name else False) and mongo_data and mongo_data.get("ict_data",{}) and ("P_Subsidary" in mongo_data["ict_data"].keys() or "P_ParentCompany" not in mongo_data["ict_data"].keys()):
                        priority_dict["headquarter"].append(search_dict)
                if searched_comp_city and self.wikipedia_obj.get_match_status(searched_comp_city,search_dict):
                    priority_dict["wiki_headquarter"].append(search_dict)
                if (stripped_name == search_dict["stripped_name"].strip().lower() if stripped_name else ""):
                    priority_dict["stripped_name"].append(search_dict)

            if country_present_name == stripped_name and country_present_name != company_name: priority_order.remove("country_present_stripped")
            if company_name == stripped_name: priority_order.remove("company_name")
            if SFAccounts_Name.strip().lower() == stripped_name: priority_order.remove("SFAccounts_Name")
            for key in priority_order:
                if priority_dict[key]:
                    # print "\t\tMatched via ", key
                    final_dict = deepcopy(priority_dict[key][0])
                    break
            if not final_dict:
                print "========> Generating default dict..."
                final_dict = deepcopy(self.empty_comp_dict)
                final_dict["ticker"] = self.tickerFinder(stripped_name if stripped_name else company_name)
                final_dict["company_name"] = str(unidecode(SFAccounts_Name))
                final_dict["stripped_name"] = stripped_name if stripped_name else company_name
                final_dict["search_term"] = search_term

            final_dict["abbreviation"] = sfdc_dict.get("abbr","")
            final_dict["SFAccounts_Name"] = SFAccounts_Name
            final_dict["SFAccounts_Id"] = sfdc_dict["SFAccounts_Id"]
            if final_dict["site_link"].get("sfdc",{}): del final_dict["site_link"]["sfdc"]
            if "id" not in final_dict:
                final_dict["id"] = base64.b64encode(final_dict["company_name"].strip().lower() + "_" + final_dict["city"].strip().lower() + "_" + final_dict["country"].strip().lower())
            if not final_dict["company_url"]:
                final_dict = self.add_company_domain(final_dict)
            if not final_dict["company_url"]:
                final_dict = self.add_company_domain(final_dict,True)
        except Exception:
            print traceback.format_exc()

        return final_dict

    def tickerFinder(self, valz):
        ticker = ""
        try:
            with open("helper/ticker/"+valz.strip()[0].upper()+".json") as comp_name_file:
                comp_name_list = json.load(comp_name_file)
        except Exception as file_not_found:
            print file_not_found
        else:
            func1 = similarity_ratio
            valz = self.cln_obj.synonymsMatch(valz.lower(), True)
            filtered_match_list = map(lambda x: (func1(x.lower(),valz), x), comp_name_list.keys())
            highest_val = max(filtered_match_list,key = lambda x:x[0])
            # print "highest possible match in ticker json", highest_val
            if highest_val[0] > 85:
                try:
                    ticker = ",".join(comp_name_list[highest_val[1]][0])
                except Exception:
                    ticker = ""
        return ticker

    def add_company_domain(self, company_dict,collection_change = False):
        url = ""
        try:
            url = self.mongo_obj.client["tata_sfdc_data"]["maroonScore"].find_one({'SFDC Id':company_dict['SFAccounts_Id'], "website":{"$type":"string"}},{"_id":0,"website":1})
            url = url.get("website","") if url else ""
            if not url:
                if collection_change:
                    domain_collection = self.mongo_obj.client["tata_sfdc_data"]["Top300_domains_collection"]
                else:
                    domain_collection = self.mongo_obj.client["tata_sfdc_data"]["Top7000_domains_collection"]

                sfdc_name = company_dict["SFAccounts_Name"]
                company_name = company_dict["company_name"]
                stripped_name = company_dict["stripped_name"]
                direct_match = domain_collection.find_one({"Account Name":{"$regex":"^"+re.escape(sfdc_name)+"$","$options":"i"},"domain":{"$type":"string"}})
                company_match = domain_collection.find_one({"Account Name":{"$regex":"^"+re.escape(company_name)+"$","$options":"i"},"domain":{"$type":"string"}})
                stripped_match = domain_collection.find_one({"Account Name":{"$regex":"^"+re.escape(stripped_name)+"$","$options":"i"},"domain":{"$type":"string"}})
                loose_match = list(domain_collection.find({"Account Name":{"$regex":re.escape(stripped_name),"$options":"i"},"domain":{"$type":"string"}},{"_id":0}))
                if not loose_match:
                    loose_match = list(domain_collection.find({"Account Name":{"$regex":re.escape(company_name),"$options":"i"},"domain":{"$type":"string"}},{"_id":0}))
                if direct_match:
                    url = direct_match["domain"]
                elif company_match:
                    url = company_match["domain"]
                elif stripped_match:
                    url = stripped_match["domain"]
                elif loose_match:
                    company_mapping = self.get_comp_mapping(loose_match)
                    for cleaned_name, info_dict in company_mapping.items():
                        if company_name == cleaned_name or stripped_name == cleaned_name:
                            url = info_dict["domain"]
                            break
            if url:
                company_dict["company_url"] = url
                company_dict["stripped_url"] = self.transformURL(url)
        except Exception as e:
            print "Error in add_company_domain:\n", traceback.format_exc(), e
        return company_dict

    def transformURL(self, url):
        corrected_url = url
        if url:
            regexp = re.compile(r'(?:https?://)?(?:www\.)?(.+)')
            match = re.search(regexp,url)
            if match:
                corrected_url = match.group(1).rstrip('/')
        return corrected_url

    def get_comp_mapping(self, companies_list):
        mapping_dict = {}
        try:
            for comp in companies_list:
                for each_name in comp["Account Name"].split("/"):
                    cleaned_name, _ = self.resolution_obj.process_bracket_text(unidecode(each_name))
                    cleaned_name = re.sub("\'s", " ", cleaned_name).strip()
                    cleaned_name = self.resolution_obj.cleaner_obj.synonymsMatch(cleaned_name)
                    stripped_name = self.resolution_obj.cleaner_obj.synonymsMatch(cleaned_name, True)
                    mapping_dict[cleaned_name] = comp
                    mapping_dict[stripped_name] = comp
        except Exception as e:
            print "Error in get_comp_mapping:\n", traceback.format_exc(), e
        return mapping_dict

    def feedbackCall(self, gjob, gdata):
        try :
            json_data = json.loads(gdata.data)
            print "data in feedback call",json_data
            self.loadrunner(json_data)
        except Exception:
            print "\n Error in feedbackCall : ", traceback.format_exc()

        return json.dumps({})

    def refreshCall(self, gjob, gdata):
        try :
            print "\n inside refresh call",
            json_data = json.loads(gdata.data)
            print "\n data in refresh call : ",json_data
            self.loadrunner(json_data)
        except Exception:
            print "\n Error in refreshCall : ", traceback.format_exc()
        return json.dumps({})


    def get_user_companies(self, companies, json_data):
        landing_page_companies = []
        try:
            email_id = json_data["email_id"]
            if json_data.get("page", "") == "propensity_page":
                for company in companies:
                    logo_path = "../../../" + (company["logo_path"] if company.get("logo_path","") else "logo_images/company.jpg")
                    data_to_append = {
                        "logo_path": logo_path,
                        "account_id": company["SFAccounts_Id"],
                        "account_name": company["SFAccounts_Name"]
                        }
                    landing_page_companies.append(data_to_append)

                # Commented this section to grant access to all users (removed access_requests flow and masked MRC entries from relationship_analysis on propensity_page)
                # if json_data["user_type"] != "analyst":
                #     landing_page_companies = self.mongo_obj.handle_account_access(json_data, landing_page_companies)

                # added this call to handle followed accounts
                landing_page_companies = self.mongo_obj.check_followed_accounts(json_data, landing_page_companies)
                # followed accounts ENDS

                landing_data = {"companies":landing_page_companies, "heading": "Search Results"}
            else:
                user_specific_stats = self.mongo_obj.get_landing_page_data(email_id)
                # print json.dumps(user_specific_stats, indent=4)
                pipelined_opportunities = {i["account_id"]: i for i in user_specific_stats.get("companies",[])}
                for company in companies:
                    if company["SFAccounts_Id"] in pipelined_opportunities:
                        company_data = pipelined_opportunities[company["SFAccounts_Id"]]
                        if "opportunity_details" in company_data: del company_data["opportunity_details"]
                        landing_page_companies.append(company_data)
                    else:
                        landing_page_companies.append({
                            "company_info": {
                                "city": company["city"],
                                "company_name": company["company_name"],
                                "country": company["country"]
                                },
                            "opportunities_in_pipelines": 0,
                            "logo_path": company.get("logo_path",""),
                            "account_id": company["SFAccounts_Id"],
                            "account_name": company["SFAccounts_Name"],
                            "opportunity_page_flag": self.opportunity_obj.get_opportunity_page_flag(company["SFAccounts_Id"])
                            })

                for i in landing_page_companies:
                    if i["opportunity_page_flag"]:
                        opportunities = self.opportunity_obj.get_opportunities(i["account_id"], email_id)
                        i["opportunity_id"] = opportunities[0]["opportunity_id"]
                    if not i["logo_path"]:
                        i["logo_path"] = "logo_images/company.jpg"
                    i["logo_path"] = "../../../" + i["logo_path"]
                landing_data = {"companies":landing_page_companies, "user_statistics":user_specific_stats.get("user_statistics",{})}
        except Exception as e:
            print "Error in get_user_companies:\n", traceback.format_exc(),e
        landing_data.update({"page":json_data.get("page", "")})
        print json.dumps(landing_data, indent=4)
        return landing_data

    def sendSelectedCompany(self, comp_data, socket_ID):
        selected_comp = {k:v for k,v in comp_data.items() if k in ["city","country","id","company_name"]}
        selected_comp["socket_id"] = socket_ID
        if comp_data.get("SFAccounts_Name",""):
            selected_comp["SFAccounts_Name"] = comp_data["SFAccounts_Name"]
        socketIO.emit("set_default_company", selected_comp)
    
    def propensityPageCall(self,json_data,comp_data):
        try:
            timestamp = str(int(time.time()*1000))
            data_to_send = {
                "user_id": json_data["user_id"],
                "username": json_data["username"],
                "user_type": "analyst",
                "channel": "excel_interface",
                "uId": json_data["uId"],
                "email_id": json_data["email_id"],
                "timestamp": timestamp,
                "unique_id": json_data["unique_id"] + "__" + str(timestamp),
                "coverage_unique_id": json_data["coverage_unique_id"],
                "query": comp_data[0]["SFAccounts_Name"],
                "account_id":comp_data[0]["SFAccounts_Id"]
            }
            self.gm_client.submit_job("propensity_page_call", json.dumps(data_to_send), background=True)
        except Exception:
            print traceback.format_exc()

    def loadrunner(self, json_data):
        comp_data = []
        if json_data.get("company_dict"):
            comp_data.append(json_data["company_dict"])
        elif json_data.get("url_id") in self.redis_obj.keys():
            redis_data = json.loads(self.redis_obj.get(json_data["url_id"]))
            comp_data = filter(lambda x:x["id"] == json_data["_id"],redis_data)
        elif json_data.get("uId") in self.redis_obj.keys():
            redis_data = json.loads(self.redis_obj.get(json_data["uId"]))
            comp_data = filter(lambda x:x["id"] == json_data["_id"],redis_data)
        elif json_data.get("_id"):
            comp_data = [self.mongo_obj.getCompanyDict(json_data["_id"])]

        self.sendSelectedCompany(comp_data[0],json_data["uId"])
        print json.dumps(comp_data, indent = 4)
        req_obj_kable = pickle.dumps(self.req_obj_kable )
        req_obj_iv = pickle.dumps(self.req_obj_iv)
        req_obj_discover = pickle.dumps(self.req_obj_discover)
        req_obj_agent3 = pickle.dumps(self.req_obj_agent3)
        if comp_data and "merged_entities" in comp_data[0]: del comp_data[0]["merged_entities"]
        data_to_send = {
            "user_id":json_data.get("user_id",1),
            "email_id": json_data.get("email_id",""),
            "company_data" : comp_data,
            "req_obj_kable" : req_obj_kable,
            "req_obj_iv" : req_obj_iv,
            "req_obj_discover" : req_obj_discover,
            "req_obj_agent3": req_obj_agent3,
            "socket_id" : json_data["uId"],
            "channel":json_data["channel"],
            "tab_label":"finalizer",
            "timestamp" : str(json_data["timestamp"]),
            "ppt_found" : False,
            "feedback_flag" : json_data.get("feedback_flag", False),
            "query" : json_data.get("query",""),
            "redirect_page_data": json_data.get("redirect_page_data",{}),
            "redirect_page_name": json_data.get("redirect_page_name", "")
            }
        comp_name_gen = self.pptNameCreator(comp_data[0]["company_name"])
        channel = json_data.get("channel","")
        if json_data.get('uId',"") == 'TESTING_COMP_SEARCH_FLOW' or json_data["channel"] == 'excel_interface':
            data_to_send['company_coverage'] = True
            data_to_send["coverage_unique_id"] = json_data.get("coverage_unique_id","")
            data_to_send['source_file_name'] = json_data.get("source_file_name","")
            self.gm_client.submit_job(str(self.worker_names["ict"]), json.dumps(data_to_send), background = True)
            self.gm_client.submit_job(str(self.worker_names["overview"]), json.dumps(data_to_send), background = True)
            self.gm_client.submit_job(str(self.worker_names["geographic"]), json.dumps(data_to_send), background = True)
            self.gm_client.submit_job(str(self.worker_names["finance"]), json.dumps(data_to_send), background = True)
            # self.gm_client.submit_job(str(self.worker_names["people"]), json.dumps(data_to_send), background = True)
            self.propensityPageCall(json_data,comp_data)
            print "<<====== COVERAGE CALL ======>>"
        elif channel not in ["SFB","sfb_online"]:#channel != "SFB" :
            self.emit_company_data(comp_data[0], json_data)
            self.gm_client.submit_job(str(self.worker_names["overview"]), json.dumps(data_to_send), background = True)
            self.gm_client.submit_job(str(self.worker_names["recent_development"]), json.dumps(data_to_send), background = True)
            self.gm_client.submit_job(str(self.worker_names["geographic"]), json.dumps(data_to_send), background = True)
            self.gm_client.submit_job(str(self.worker_names["finance"]), json.dumps(data_to_send), background = True)
            self.gm_client.submit_job(str(self.worker_names["ict"]), json.dumps(data_to_send), background = True)
            self.gm_client.submit_job(str(self.worker_names["people"]), json.dumps(data_to_send), background = True)
            self.gm_client.submit_job(str(self.worker_names["client_relation"]), json.dumps(data_to_send), background = True)
            self.gm_client.submit_job(str(self.worker_names["vendor"]), json.dumps(data_to_send), background = True)
            self.gm_client.submit_job(str(self.worker_names["research_tab_reciever"]), json.dumps(data_to_send), background = True)
            self.gm_client.submit_job("lsi_wmd_worker_sharepoint", json.dumps(data_to_send), background = True);
            self.gm_client.submit_job(str(self.worker_names["heatmap"]), json.dumps(data_to_send), background=True)
            self.gm_client.submit_job("swot_strategy", json.dumps(data_to_send), background = True)
            self.gm_client.submit_job("tata_ppt", json.dumps(data_to_send), background = True)
            print "<<====== Background call to all tab workers...!! ======>>"

            if json_data.get("redirect_page_name", "") == "opportunity_page":
                self.gm_client.submit_job("vendor_insights", json.dumps(data_to_send), background=True)
                self.gm_client.submit_job("get_blended_intent", json.dumps(data_to_send), background=True)
                print "call to all opportunity insights workers"

            if json_data.get("redirect_page_name", "") == "propensity_page":
                self.gm_client.submit_job("icp_prediction_receiver", json.dumps(data_to_send), background=True)
                self.gm_client.submit_job("marketing_touch", json.dumps(data_to_send), background=True)
                print "call to propensity workers"

            if json_data.get("page", "") == "salesforce":
                data_to_send.update({"salesforce_call": True})
                self.gm_client.submit_job("get_blended_intent", json.dumps(data_to_send), background=True)
                print "Received from salesforce: call to blended_intent"

    def call_top_companies(self, json_data, data_to_send):
        try:
            print "Geting Top 5 companies"
            top_five_companies = []
            if json_data.get("uId") in self.redis_obj.keys():
                redis_data = json.loads(self.redis_obj.get(json_data["uId"]))
                top_five_companies = filter(lambda x:x["id"] != json_data["_id"],redis_data)[:5]
            for company_dict in top_five_companies:
                print "\tCalling.. ", company_dict["company_name"]
                data_to_send["company_data"] = [company_dict]
                self.gm_client.submit_job(str(self.worker_names["overview"]), json.dumps(data_to_send), background = True)
                self.gm_client.submit_job(str(self.worker_names["recent_development"]), json.dumps(data_to_send), background = True)
                self.gm_client.submit_job(str(self.worker_names["geographic"]), json.dumps(data_to_send), background = True)
                self.gm_client.submit_job(str(self.worker_names["finance"]), json.dumps(data_to_send), background = True)
                self.gm_client.submit_job(str(self.worker_names["ict"]), json.dumps(data_to_send), background = True)
                self.gm_client.submit_job(str(self.worker_names["people"]), json.dumps(data_to_send), background = True)
                self.gm_client.submit_job(str(self.worker_names["client_relation"]), json.dumps(data_to_send), background = True)
                self.gm_client.submit_job(str(self.worker_names["vendor"]), json.dumps(data_to_send), background = True)
                self.gm_client.submit_job(str(self.worker_names["research_tab_reciever"]), json.dumps(data_to_send), background = True)
                self.gm_client.submit_job("lsi_wmd_worker_sharepoint", json.dumps(data_to_send), background = True);
                self.gm_client.submit_job(str(self.worker_names["heatmap"]), json.dumps(data_to_send), background=True)
                self.gm_client.submit_job("swot_strategy", json.dumps(data_to_send), background = True)
        except Exception as e:
            print "Error in call_top_companies:\n", traceback.format_exc(),e

    def emit_company_data(self, company_dict, json_data):
        try:
            data_to_send = {
                "sId": json_data["uId"],
                "logo_path": company_dict.get("logo_path",""),
                "opportunities_in_pipelines": 0,
                "mrc":0,
                "opportunity_page_flag": self.opportunity_obj.get_opportunity_page_flag(company_dict["SFAccounts_Id"]),
                "company_id": company_dict["id"]
                }
            if data_to_send["opportunity_page_flag"]:
                opportunities = self.opportunity_obj.get_opportunities(company_dict["SFAccounts_Id"], json_data["email_id"])
                data_to_send["opportunity_id"] = opportunities[0]["opportunity_id"]
            user_specific_stats = self.mongo_obj.get_landing_page_data(json_data["email_id"])
            user_company = filter(lambda x:x["account_id"] == company_dict["SFAccounts_Id"],user_specific_stats.get("companies",[]))
            if user_company:
                user_company = user_company[0]
                data_to_send["opportunities_in_pipelines"] = user_company.get("opportunity_details",{}).get("opportunities_in_pipelines",{}).get("count",0)
                data_to_send["mrc"] = user_company.get("opportunity_details",{}).get("opportunities_in_pipelines",{}).get("mrc",0)
            if not data_to_send["logo_path"]:
                data_to_send["logo_path"] = "logo_images/company.jpg"
            data_to_send["logo_path"] = "../../../" + data_to_send["logo_path"]
            socketIO.emit("logo_and_opp", data_to_send)
            print "Logo and opportunities emitted to ui",data_to_send
        except Exception as e:
            print "Error in emit_company_data:\n", traceback.format_exc(), e

    def pptNameCreator(self,pptName):
        pptName = re.sub(r'[^A-Za-z0-9 ]',r'_',pptName)
        # pptName = re.sub(r'\s',r'',pptName)
        return pptName

    def checkPptInFolder(self, comp_data):
        found_ppt = False
        ppt_name = ""
        ppt_link=''
        company_id = comp_data[0]["id"]
        # mongo_obj = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        if self.config["mongo_security_flag"]:
            mongo_obj = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        else:
            mongo_obj = MongoClient()
        db = mongo_obj[str(self.config["mongo_data_dump_db"])]["ppt_company_list"]
        mongo_doc = db.find_one({"company_id":company_id})
        mongo_obj.close()
        if mongo_doc:
            ppt_path = "web/docs/All/"+company_id
            if not os.path.exists(ppt_path) : os.makedirs(ppt_path)
            if str(mongo_doc["ppt_name"])+".pptx" in os.listdir(ppt_path+"/") and time.time() - mongo_doc["timestamp"] < 86400:
                found_ppt = True
                ppt_name = mongo_doc["ppt_name"]
                ppt_link = '/docs/All/'+company_id +"/"+ str(mongo_doc["ppt_name"])+".pptx"
            else:
                _ = db.delete_one({"company_id":company_id})
            if not os.listdir(ppt_path+"/"):
                os.rmdir(ppt_path)
        return found_ppt, ppt_name, ppt_link

    def identifyFailed(self, json_data, data):
        try:
            if json_data["channel"].strip().lower() == "ui" and json_data['uId'] != 'TESTING_COMP_SEARCH_FLOW':
                company_dict = data.get("company_dict",[])
                sql_data = {
                    "qid": json_data["qid"],
                    "company":"",
                    "city":"",
                    "country":"",
                    "flag": True
                    }
                if company_dict:
                    sql_data["company"] = company_dict[0]["company_name"]
                    sql_data["country"] = company_dict[0]["country"]
                    sql_data["city"] = company_dict[0]["city"]
                    sql_data["flag"] = False
                socketIO.emit("update_query_bot", sql_data)
                print "===> Failed Query: ", sql_data["flag"]
        except Exception as e:
            print "Error in identifyFailed:\n", traceback.format_exc(),e

    def getPickleDumpsVal(self, value):
        if not value:
            value = pickle.dumps("")
        return value

    def checkLoginObj(self):
        login_obj = {}
        if "LOGIN_REQ_OBJECTS" in self.redis_obj.keys():
            login_obj = json.loads(self.redis_obj.get("LOGIN_REQ_OBJECTS"))

            self.req_obj_discover = pickle.loads(self.getPickleDumpsVal(login_obj.get("discover","")))
            self.req_obj_iv = pickle.loads(self.getPickleDumpsVal(login_obj.get("iv","")))
            self.req_obj_kable = pickle.loads(self.getPickleDumpsVal(login_obj.get("kable","")))
            self.req_obj_agent3 = pickle.loads(self.getPickleDumpsVal(login_obj.get("agent3","")))

        self.gm_client.submit_job(str(self.config["login_request"]), json.dumps({}), background= True)



    def getSearchResourcesKeys(self, sfdc_dict, search_resources):
        search_resources_keys = {}
        try:
            sfdc_name = sfdc_dict.get("company_name","")
            search_dict = deepcopy(search_resources[sfdc_name])
            #this dictionary is for passing as an argument to save_company_search_results instead of json_data
            # search_resources_keys["search_resources"] = {source: result for source,results in search_dict.items() for result in results}
            search_resources_keys["search_resources"] = search_dict
        except Exception:
            print traceback.format_exc()
        return search_resources_keys

    def storeInMongo(self,company_data,timestamp):
        try:
            data_to_mongo = {
                "operation" : "storeNameResolution",
                "collection_name" : "finalizer_issue" ,
                "SFAccounts_Name" :  company_data["SFAccounts_Name"],
                "SFAccounts_Id" : company_data["SFAccounts_Id"],
                "crawl_timestamp" : str(timestamp),
                "source_name" : "merging_issue"
            }
            stored_data = json.loads(self.gm_client.submit_job('mongo_writer', json.dumps(data_to_mongo),background = False).result)
            if not stored_data:
                print ("FAILED TO SAVE IN MONGO")
        except Exception:
            print traceback.format_exc()

    def merge_sfdc_data(self,stored_data,merged_data,timestamp):
        try:
            version_data = stored_data.get("version",[])
            version_data = sorted(version_data,key = lambda x: x["timestamp"],reverse = True)
            merged_data["version"] = list(version_data)
            keys_completed = []
            if version_data:
                for version_dict in version_data:
                    if "." in version_dict["key"] and version_dict["by"] not in ["ASMI"]:
                        outer_key,inner_key = version_dict["key"].split(".")
                        if version_dict["updated"] and version_dict["key"] not in keys_completed:
                            merged_data[outer_key][inner_key] = version_dict["updated"]
                            keys_completed.append(outer_key+"."+inner_key)

                        elif not version_dict["updated"] and version_dict["key"] not in keys_completed:
                            merged_data[outer_key].pop(inner_key,None)
                            keys_completed.append(outer_key+"."+inner_key)

                    elif "." not in version_dict["key"] and version_dict["by"] not in ["ASMI"]:
                        key = version_dict["key"]
                        if version_dict["key"] not in keys_completed:
                            merged_data[key] =  version_dict["updated"]
                            keys_completed.append(key)
            for key,value in merged_data.items():
                version_dict = {}
                if not (isinstance(value,dict) or isinstance(value,list)):
                    if stored_data.get(key,None) != value:
                        version_dict["key"] = key
                        version_dict["previous"] = stored_data.get(key,"")
                        version_dict["updated"] = merged_data[key]
                        version_dict["timestamp"] = timestamp
                        version_dict["by"] = "ASMI"
                        if key not in stored_data: version_dict["new_added"] = True
                        merged_data["version"].append(version_dict)

                elif isinstance(value,dict):
                    parent_key = key
                    stored_value = stored_data.get(parent_key,{})
                    stored_keys = stored_value.keys()
                    merged_keys = value.keys()
                    all_keys = list(set(stored_data[key].keys() + value.keys()))
                    keys_left = list(set(stored_data[key].keys()) ^ set(value.keys()))
                    common_keys = list(set(stored_data[key].keys()).intersection(set(value.keys())))
                    for inner_key in all_keys:
                        version_dict = {}
                        if  inner_key in keys_left and inner_key in stored_keys and inner_key not in merged_keys:
                            version_dict["key"] = parent_key+"."+inner_key
                            version_dict["previous"] = stored_data[parent_key][inner_key]
                            version_dict["updated"] = ""
                            version_dict["timestamp"] = timestamp
                            version_dict["by"] = "ASMI"
                            merged_data["version"].append(version_dict)

                        elif inner_key in keys_left and inner_key in merged_keys and inner_key not in stored_keys:
                            version_dict["key"] = parent_key+"."+inner_key
                            version_dict["previous"] = ""
                            version_dict["updated"] = merged_data[parent_key][inner_key]
                            version_dict["timestamp"] = timestamp
                            version_dict["by"] = "ASMI"
                            merged_data["version"].append(version_dict)

                        elif inner_key in common_keys:
                            merged_value = merged_data[parent_key][inner_key]
                            stored_value = stored_data[parent_key][inner_key]
                            if merged_value != stored_value:
                                version_dict["key"] = parent_key+"."+inner_key
                                version_dict["previous"] = stored_value
                                version_dict["updated"] = merged_value
                                version_dict["timestamp"] = timestamp
                                version_dict["by"] = "ASMI"
                                merged_data["version"].append(version_dict)
        except Exception:
            print traceback.format_exc()
            self.storeInMongo(stored_data,timestamp)
            merged_data = stored_data
        return merged_data

    def main(self, gjob, gdata):
        print "in sender"
        try:
            json_data_list =  json.loads(gdata.data)
            companies_list = []
            search_resources = {}
            companies_ = {}
            results = []
            reference_results = []
            for json_data in json_data_list:
                unique_id = json_data["unique_id"]
                for company in json_data["companies_list"]:
                    if company['company_name'] in companies_:
                        companies_[company['company_name']]["unique_ids"].append(unique_id)
                    else:
                        company["unique_ids"] = [unique_id]
                        companies_[company['company_name']] = company
                search_resources.update(json_data["search_resources"])
            else:
                companies_list = companies_.values()

            if search_resources:
                for company_dict in companies_list:
                    company_search_results = self.searchResults(company_dict, search_resources)
                    company_search_results = self.mongo_obj.getSortedResults(company_search_results, company_dict)
                    map(lambda d: d.update({"unique_ids" : company_dict["unique_ids"]}) if "unique_ids" not in d else {}, company_search_results)
                    matched_search_dict = self.get_matched_dict(company_dict, company_search_results)
                    matched_search_dict_ = deepcopy(matched_search_dict)
                    if "unique_ids" not in matched_search_dict:
                        matched_search_dict["unique_ids"] = company_dict["unique_ids"]
                    if "unique_ids" in matched_search_dict_:
                        del matched_search_dict_["unique_ids"]
                    # self.mongo_obj.save_company_dict(matched_search_dict_)
                    #######################FAILED NAME RESOLUTION START##############
                    affected_account = self.mongo_obj.get_company_dict(matched_search_dict['SFAccounts_Id']) if matched_search_dict and "SFAccounts_Id" in matched_search_dict else {}
                    if affected_account:
                        print "AFFECTED ACCOUNT FOUND"
                        account_update = self.merge_sfdc_data(affected_account,matched_search_dict_,int(time.time()))
                        self.mongo_obj.UpdateCompanyDictSFDC(matched_search_dict['SFAccounts_Id'],account_update)
                    else:
                        print "NEW ACCOUNT"
                        self.mongo_obj.save_company_dict(matched_search_dict_)

                    ######################FAILED NAME RESOLUTION END##############
                    if matched_search_dict["id"] not in map(lambda x:x["id"], results):
                        results.append(matched_search_dict)
                    if self.display_company_options:
                        other_results = [i for i in company_search_results if i["id"] != matched_search_dict["id"]]
                        # other_results = self.mongo_obj.getDistinctResults(other_results, company_dict["search_name"])
                        reference_results.extend(other_results)
                    company_search_results_ = deepcopy(company_search_results)
                    for each in company_search_results_:
                        if "unique_ids" in each:
                            del each["unique_ids"]
                    comp_search_resources = {}
                    if company_dict.get("company_name",""):
                        comp_search_resources = deepcopy(search_resources.get(company_dict["company_name"],{}))
                    self.mongo_obj.save_company_search_results(company_dict["SFAccounts_Name"], company_search_results_, {"search_resources" : comp_search_resources})

                if self.display_company_options:
                    for i in reference_results:
                        if i["id"] not in map(lambda x:x["id"], results):
                            results.append(i)

            for json_data in json_data_list:
                unique_id = json_data["unique_id"]
                socket_ID = json_data["uId"]
                channel = json_data.get("channel","")
                results_ = json_data["results"]
                results_.extend([result for result in results if unique_id in result["unique_ids"]])
                intermediate_results = json_data["intermediate_results"]
                map(lambda d: d.update({"unique_ids" : unique_id}) , intermediate_results)
                results_.extend(intermediate_results)
                sfdc_companies = filter(lambda x:x.get("SFAccounts_Id"), results_)
                for each in sfdc_companies:
                    each["logo_path"] = self.logo_crawler.get_image_link(each)
                    #To update landing page data of account owners
                    self.mongo_obj.client["tata_company_data"]["landing_page_data"].update_many(
                        {"companies": {"$elemMatch": {"account_id":each["SFAccounts_Id"], "company_info":{}}}},
                        {"$set":{
                            "companies.$.logo_path": each["logo_path"],
                            "companies.$.company_info": dict(filter(lambda x:x[0] in ["company_name","city","country"],each.items())) if each else {}
                            }}
                        )
                ################# EXCEL PLATFORM SECTION ############################
                if channel in ["excel_interface"]:
                    if sfdc_companies:
                        print ("COUNT OF SFDC_COMPANIES : ", len(sfdc_companies))
                        json_data["company_dict"] = sfdc_companies[0]
                        self.loadrunner(json_data)
                    else:
                        coverage_data = {
                            'query':json_data['query'],
                            "user_id": json_data["user_id"],
                            "channel": "excel_interface",
                            "email_id": json_data["email_id"],
                            "timestamp": json_data["timestamp"],
                            "coverage_unique_id": json_data["coverage_unique_id"],
                            'source_file_name' : json_data.get("source_file_name",""),
                            "resolution_status" : "NOT RESOLVED"
                        }
                        self.gm_client.submit_job('tata_coverage_mongo_operations', json.dumps(coverage_data), background=True)
                ################# EXCEL PLATFORM SECTION END ############################
                ################# V1 SECTION ############################################
                elif json_data["email_id"] == "asmiv1@test.com":
                    if sfdc_companies or results_:
                        self.redis_obj.setex(socket_ID, self.ttl, json.dumps(results_))
                        json_data["company_dict"] = sfdc_companies[0] if sfdc_companies else results_[0]
                        self.loadrunner(json_data)
                    else:
                        data_to_ui = {"session_id":json_data["uId"],"search_results":results_}
                        socketIO.emit("platform_return_data",data_to_ui)
                ################ V1 SECTION ENDS ########################################
                elif (json_data.get("account_id","") and sfdc_companies):
                    json_data["company_dict"] = sfdc_companies[0]
                    self.loadrunner(json_data)
                else:
                    landing_page_data = self.get_user_companies(sfdc_companies, json_data)
                    landing_page_data.update({"sId":json_data["uId"]})

                    for each in landing_page_data.get("companies",[]):
                        each["v3"] = False
                        api_url = "https://tataresearchstag.lightinfosys.com/asmi/redirect_to_v3"
                        response = json.loads(self.io_requests.requestHandlerGET("tata_reserach",api_url, params = {"account_id": each["account_id"]})[-1])
                        if response and response["status"] == 200:
                            each["v3"] = response["data"]

                    socketIO.emit('landing_page_data', landing_page_data)
                    print "Landing page data emitted..!!"
                
                # if not sfdc_companies and channel not in ["SFB","sfb_online","excel_interface"]:
                #     coverage_data = {'query':json_data.get('query',''),'channel': 'ui'}
                #     if json_data['uId'] == 'TESTING_COMP_SEARCH_FLOW':
                #         coverage_data['channel'] = 'coverage'
                #         coverage_data['source_file_name'] = json_data.get("source_file_name","")
                #     self.gm_client.submit_job('tata_coverage_mongo_operations', json.dumps(coverage_data), background=True)
        except Exception:
            print "Error in main",traceback.format_exc()
        print "DONE WITH THE JOB"
        return json.dumps({})

if __name__ == "__main__":
    print "LOADING ...."
    Sender().gm_worker.work()
