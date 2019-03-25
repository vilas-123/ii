import requests
import json
import sys
import pprint
import gearman
import traceback
from ict.ict_data_transformation import IctDataTransformation
from common.mongo_get_store import MongoGetStore
import os
import pickle
from ict.dataToDisplay import DisplayData
import re
import time
from copy import deepcopy

class IctPivotalCrawler(object):

    def __init__(self):
        print "\nInside ICT Pivotal Crawler....."
        self.mongo_obj = MongoGetStore()
        self.ict_data_transformation = IctDataTransformation()
        self.display_data = DisplayData()
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task("ict_pivotal", self.ictPivotalCrawler)
        self.headers = {
           'authorization': "Basic Y2xpZW50dGF0YTE6VGF0YUNvbW1zKiE=",
           'cache-control': "no-cache"
           }
        self.name_mapping = {
            "it-budget": "Total ICT Expenditure",

            "hw": "Hardware",
            "sw": "Software",
            "ser": "Services",
            "comms": "Communications",

            "hw-client-computing": "Client Computing",
            "hw-network-infrastructure": "Network Infrastructure",
            "hw-security": "Security",
            "hw-server-computing": "Server Computing",
            "hw-storage": "Storage",

            "ser-application-led-outsourcing": "Infrastructure Led Outsourcing",
            "ser-infrastructure-led-outsourcing": "Application Led Outsourcing",
            "ser-network-services": "Network Services",
            "ser-end-user-services": "End User Services",
            "ser-consulting-system-integration": "Consulting and System Integration",
            "ser-business-process-outsourcing": "Business Process Outsourcing",
            "ser-cloud-services": "Cloud Services",
            "ser-digital-enterprise": "Digital Enterprise",
            "ser-internet-of-things": "Internet of Things (IoT)",

            "comms-fixed-voice": "Fixed Data",
            "comms-fixed-data": "Fixed Voice",
            "comms-mobile-services": "Mobile Services",
            "comms-satellite-comms-services": "Satellite Communications Services",

            "sw-appdev-application-development-software": "Application Development Software",
            "sw-appdev-application-life-cycle-management": "Application Life Cycle Management",
            "sw-appdev-application-infrastructure-middleware": "Application Infrastructure Middleware",
            "sw-appdev-business-process-management": "Business Process Management",
            "sw-appdev-database-management-system": "Database Management System",
            "sw-appdev-managed-file-transfer": "Managed File Transfer",
            "sw-inf-information-management": "Information Management",
            "sw-inf-operating-systems": "Operating Systems",
            "sw-inf-operations-management": "Operations Management",
            "sw-inf-security": "Security",
            "sw-inf-storage-management": "Storage Management",
            "sw-inf-virtualisation": "Virtualisation",
            "sw-entapps-business-risk-compliance": "Business Risk & Compliance",
            "sw-entapps-business-intelligence-analytics": "Business Intelligence and Analytics Tools",
            "sw-entapps-collaboration": "Collaboration",
            "sw-entapps-commerce-applications": "Commerce Applications",
            "sw-entapps-content-management-creation": "Content Management & Creation",
            "sw-entapps-engineering-applications": "Engineering Applications",
            "sw-entapps-enterprise-asset-management": "Enterprise Asset Management",
            "sw-entapps-enterprise-resource-planning-applications": "Enterprise Resource Planning Applications",
            "sw-entapps-industry-specific-applications": "Industry Specific Applications",
            "sw-entapps-office-productivity-applications": "Office Productivity Applications & Suites",
            "sw-entapps-performance-management-analytic-applications": "Performance Management & Analytic Applications",
            "int" : "Internal",
            "name": "ORACLE CORPORATION"
        }


    def arbiter(self, duns_id, recrawler_status):
        spend_data = {}
        spend_country_data = []
        pummel = True
        pummel_country_data = True
        print "duns_id : ",duns_id ,":::::::::::::  recrawler_status : ",recrawler_status
        if duns_id:# and not recrawler_status:
            req_obj = {
                "duns_id" : duns_id,
                "collection_name" : "spendData",
                "result_type" : {}
            }
            print "Searching in Assist DataBase"
            spend_data =  self.mongo_obj.getAssist(req_obj)
            if spend_data:
                pummel = False
                if "spend_country_data" in spend_data  and spend_data["spend_country_data"]:
                    pummel_country_data = False
                    spend_country_data = spend_data["spend_country_data"]
                    print "Got data in Assist DataBase"
                else:
                    print "Spend_country_data is Blank in Assist DataBase"

        if pummel:
            print "Pummeling Both"
            # spend_data = self.spendView(duns_id)
            # spend_country_data = self.spendViewCountry(duns_id)
            spend_data = {}
            spend_country_data = []
        if pummel_country_data and not pummel:
            print "Pummeling Only For Spend_country_data"
            # spend_country_data = self.spendViewCountry(duns_id)
            spend_country_data = []
        return spend_data , spend_country_data



    def spendView(self, duns_id):
        spend_data = {}
        try:
            url = 'https://client-beta.pivotal.iq/api/company/spend-view/' + str(duns_id)
            response = requests.request("GET", url, headers=self.headers)
            spend_data = json.loads(response.content)
            # print json.dumps(vendor_data)
        except Exception as e:
            print "\n Error in spendView : ", traceback.format_exc()
        return spend_data

    def spendViewCountry(self, duns_id):
        spend_country_data = []
        try:
            url = 'https://client-beta.pivotal.iq/api/company/spend-view-by-country/' + str(duns_id)
            response = requests.request("GET", url, headers=self.headers)
            spend_country_data = json.loads(response.content)
            # print json.dumps(vendor_data)
        except Exception as e:
            print "\n Error in spendViewCountry : ", traceback.format_exc()
        return spend_country_data


    def processICT(self, spend_data):
        bySegement = {}
        by_function = []
        try:
            if "comms" in spend_data and "hw" in spend_data and "sw" in spend_data and "ser" in spend_data:
                bySegement = {
                    "Communications" : { "subSegment" : [], "value" : spend_data["comms"] },
                    "Hardware" : { "subSegment" : [], "value" : spend_data["hw"] },
                    "Software" : { "subSegment" : [], "value" : spend_data["sw"] },
                    "Services" : { "subSegment" : [], "value" : spend_data["ser"] }
                    }
                by_function = []
                keyword_list = ["comms", "hw", "ser", "sw", "it-budget", "int"]
                comms_list = ["comms-fixed-voice", "comms-fixed-data",
                              "comms-mobile-services", "comms-satellite-comms-services"]
                hw_list = ["hw-client-computing", "hw-network-infrastructure", "hw-security",
                           "hw-server-computing", "hw-storage"]
                ser_list = ["ser-application-led-outsourcing", "ser-infrastructure-led-outsourcing",
                            "ser-network-services", "ser-end-user-services", "ser-consulting-system-integration",
                            "ser-business-process-outsourcing", "ser-cloud-services", "ser-digital-enterprise",
                            "ser-internet-of-things"]
                sw_list = ["sw-appdev-application-development-software","sw-appdev-application-life-cycle-management",
                           "sw-appdev-application-infrastructure-middleware","sw-appdev-business-process-management",
                           "sw-appdev-database-management-system","sw-appdev-managed-file-transfer",
                           "sw-inf-information-management","sw-inf-operating-systems",
                           "sw-inf-operations-management","sw-inf-security", "sw-inf-storage-management",
                           "sw-inf-virtualisation","sw-entapps-business-risk-compliance",
                           "sw-entapps-business-intelligence-analytics","sw-entapps-collaboration",
                           "sw-entapps-commerce-applications","sw-entapps-content-management-creation",
                           "sw-entapps-engineering-applications","sw-entapps-enterprise-asset-management",
                           "sw-entapps-enterprise-resource-planning-applications","sw-entapps-industry-specific-applications",
                           "sw-entapps-office-productivity-applications", "sw-entapps-performance-management-analytic-applications"]
                for key, val in spend_data.iteritems():
                    temp = {}
                    if key in self.name_mapping:
                        temp["name"] = self.name_mapping[key]
                        temp["value"] = val
                    if key in comms_list:
                        bySegement["Communications"]["subSegment"].append(temp)
                    elif key in hw_list:
                        bySegement["Hardware"]["subSegment"].append(temp)
                    elif key in ser_list:
                        bySegement["Services"]["subSegment"].append(temp)
                    elif key in sw_list:
                        bySegement["Software"]["subSegment"].append(temp)
                    if key in keyword_list:
                        temp = {}
                        temp["name"] = self.name_mapping[key]
                        if key != "it-budget":
                            temp["y"] = str("{0:.2f}".format((val * 100)/ spend_data["it-budget"])) if val else ""
                        else:
                            temp["y"] = val
                        by_function.append(temp)
        except Exception as e:
            print "\n Error in processICT : ", traceback.format_exc()
        return bySegement, by_function


    def Calculatevalue(self,data_to_convert):
        total_value = [dicts['y'] for dicts in data_to_convert if dicts["name"] =="Total ICT Expenditure"]
        if total_value: total_value = float(total_value[0])/1000000
        try:
            percentage = 0.0
            other_flag = False
            if total_value:
                for each in data_to_convert:
                    if each['name'] not in["Total ICT Expenditure"] and 'value' not in each:
                        if each['name'].lower() in ['others','other']: other_flag = True
                        value = round(float((total_value)*(float(each['y'])/100.00)),2)
                        each.update({'value':value})
                        percentage = percentage + float(each['y'])
                    else:
                        each.update({"y":round(total_value,3)})
            if percentage!=100.00 and not other_flag:
                rem_percentage = 100.00 - percentage
                value = round(float((total_value)*(float(each['y'])/100.00)),2)
                name = 'Others'
                data_to_convert.append({'value':value,'name':name,'y':rem_percentage})


        except Exception as e:
            print "\n Error in Calculatevalue:",traceback.format_exc()
        return data_to_convert


    def processCountryITC(self, duns_id, timestamp,spend_country_data):
        country_list = []
        dump_mongo_list = []
        try:
            # spend_country_data = self.spendViewCountry(duns_id)
            if spend_country_data:
                for country_spend in spend_country_data:
                    country_mapping = {}
                    country_name = country_spend["country"]
                    country_mapping["country_name"] = country_name
                    country_mapping["duns"] = duns_id
                    country_list.append(country_mapping)
                    bySegement, by_function = self.processICT(country_spend)
                    by_function = self.Calculatevalue(by_function)
                    company_data = {

                        "byFunction":by_function,
                        "bySegment":bySegement,
                        "byChannel":[],
                        "source_link": ["https://client-beta.pivotal.iq/#/company/" + str(duns_id) +"/spendview"],

                    }
                    dump_mongo = { "company_data" : company_data,
                                  "duns": duns_id,
                                  "country_name":country_name
                                  }
                    dump_mongo_list.append(dump_mongo)
        except Exception as e:
            print "\n Error in processCountryITC : ", traceback.format_exc()
        return country_list , dump_mongo_list

    # def dumpCountrySpend(self, dump_mongo_list):
        # pass
    def dataCheckStatus(self, data):
        status=False
        if isinstance(data,list) and [each for each in data if each.get('y','')]:status=True
        if isinstance(data,dict ) and {key:val for key,val in data.items() if val.get('value','') or [each.get('value') for each in val.get('subSegment',{}) if each.get('value')]} : status=True
        return status

    def ictPivotalCrawler(self,  job, gearman_job):
        print "\n inside ictPivotalCrawler......"
        json_data = json.loads(gearman_job.data)
        bySegement, SpendView_bySegement = {},{}
        by_function, SpendView_byFunction = [],[]
        country_list = []
        company_data = {}
        data_Visualize_dict = {}
        dump_mongo_list = []
        duns_id = ""
        json_data["crawler_type"] = "ict"
        json_data["crawler_name"] = "pivotal"
        json_data["fresh_data"] = False
        json_data["module_name"] = "ict"
        timestamp = json_data["timestamp"]
        company_dict = json_data["company_data"]
        recrawler_status =  json_data['ict']['data'].get("pivotal_crawl_status", False)
        json_data["data"] = {}
        ppt_found_flag = json_data.get("ppt_found", False)
        crawler_data = {"crawled_timestamp": timestamp, "source_name" : "", "collection_name" : self.config["ict_collection"],"company_id" : "","company_name" : "", "company_data" : {}}
        collection_name = "tata_ict_collection"
        company_name , company_id = "" , ""
        timestamp = json_data["timestamp"]
        source_link = ""
        if company_dict:
            SFAccounts_Name = company_dict[0].get('SFAccounts_Name','')
            SFAccounts_Id = company_dict[0].get('SFAccounts_Id','')
        else: SFAccounts_Name , SFAccounts_Id = "" , ""

        try:

            bySegement_data_found_status,byFunction_data_found_status = False,False
            if SFAccounts_Name:
                spend_data = self.mongo_obj.getSpendViewDocument(SFAccounts_Name)
                if spend_data:
                    processICT_data = {k.lstrip('it_budget').rstrip('total').rstrip('_').replace('_','-'):v for k,v in spend_data.items() if k.startswith('it_budget_') and k.lstrip('it_budget').rstrip('total')}
                    processICT_data["it-budget"] = spend_data.get("it_budget_total","")
                    SpendView_bySegement, SpendView_byFunction = self.processICT(processICT_data)
                    bySegement_data_found_status,byFunction_data_found_status = False,False
                    if not self.dataCheckStatus(SpendView_bySegement): SpendView_bySegement = {}
                    else : bySegement_data_found_status = True
                    if not self.dataCheckStatus(SpendView_byFunction): SpendView_byFunction = []
                    else : byFunction_data_found_status = True
            if "company_data" in json_data and json_data["company_data"] and "duns" in json_data["company_data"][0] and (not bySegement_data_found_status or not byFunction_data_found_status):
                duns_id = json_data["company_data"][0]["duns"]
                spend_data_,spend_country_data = self.arbiter(duns_id,recrawler_status)
                if not spend_data:spend_data = spend_data_
                if spend_data:
                    bySegement, by_function = self.processICT(spend_data)
                    source_link = "https://client-beta.pivotal.iq/#/company/" + str(duns_id) + "/spendview"
                    country_list , dump_mongo_list = self.processCountryITC(duns_id, timestamp,spend_country_data)

            if any([by_function, bySegement, dump_mongo_list,SpendView_bySegement,SpendView_byFunction]):
                print "SpendView_byFunction" if SpendView_byFunction else "by_function"
                print "SpendView_bySegement" if SpendView_bySegement else "bySegement"
                if SpendView_byFunction:
                    SpendView_byFunction = self.Calculatevalue(SpendView_byFunction)
                company_data = {
                    "ict@#@upvote:0@#@downvote:0@#@net_result:0@#@id:" + str(timestamp) + "_pivotal" : {
                        "byFunction": SpendView_byFunction if SpendView_byFunction else by_function,
                        "bySegment": SpendView_bySegement if SpendView_bySegement else bySegement,
                        "byChannel":[],
                        "source_link": [source_link] if source_link else [],
                        "country_segment_list": dump_mongo_list
                        }
                    }
            if json_data["company_data"]:
                if "company_name" in json_data["company_data"][0]: original_company_name = json_data["company_data"][0]["company_name"]
                if "id" in json_data["company_data"][0]: comp_id = str(json_data["company_data"][0]["id"])
                crawler_data = {"crawled_timestamp": timestamp, "source_name" : "pivotal", "collection_name" : self.config["ict_collection"],"company_id" : comp_id,"company_name" : original_company_name, "company_data" : company_data}
                json_data["data"] = crawler_data["company_data"]
        except Exception as e:
            print "\n Error in ictPivotalCrawler : ", traceback.format_exc()
        self.gm_client.submit_job("ict_accumulator", json.dumps(json_data), background= True)
        print "Data to Accumulator----->"
        return json.dumps({})

if __name__ == "__main__":
    IctPivotalCrawler().gm_worker.work()
