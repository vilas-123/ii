import requests
import json
import pdb
import sys
import gearman
import pickle
import time
import traceback
import re
from copy import deepcopy
from socketIO_client import SocketIO
from common.iv_api import InsideViewApi
from common.mongo_get_store import MongoGetStore
from data_formatter.data_formatter import DataFormatter
from helper.cleaner import Cleaner
from helper.country_abbr import nameChanger
from recent_development.extract_source import GetSource
from time import sleep
reload(sys)
sys.setdefaultencoding('utf-8')
socketIO = SocketIO('localhost', 8054, transports=['websocket'])

class RecentDevelopment(object):
    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.iv_api_obj  = InsideViewApi()
        self.mongo_obj = MongoGetStore()
        self.cleaner_obj = Cleaner()
        self.data_formatter_obj = DataFormatter()
        self.extract_source_obj = GetSource()
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["recent_development"]), self.getRecentDevelopment )


    def getRecentDevelopment(self, gjob, gdata):
        
        try:
            data_dict =  json.loads(gdata.data)
            recent_db = False
            channel = data_dict["channel"]
            kable_json = data_dict["summary_response"]
            summary_link = data_dict["summary_link"]
            kable_source = data_dict["kable_source"]
            socket_id = data_dict["socket_id"]
            company_dict = data_dict["company_dict"]
            req_obj_dict = data_dict["req_obj_dict"]
            ppt_found_flag = req_obj_dict.get("ppt_found", False)
            mongo_company_name = ""
            country_code = ""
            ticker_list = [ ]
            recent_development = data_dict["mongo_result"][self.config["recent_development_collection"]]
            if len(company_dict) >= 0:
                if "stripped_name" in company_dict[0]: mongo_company_name = company_dict[0]["stripped_name"]
                if "stripped_country" in company_dict[0] : country_code = company_dict[0]["stripped_country"]
                if "ticker" in company_dict[0] : ticker_list.extend(company_dict[0]["ticker"].split(","))

            if not recent_development:
                print "\n\t\t Functions called for recent development data from sources."
                recent_development_kable = self.extractRecentDevelopmentKable(kable_json)
                # recent_development_iv = {}
                # recent_development_iv = self.extractRecentDevelopmentIV(company_dict)
                # recent_development = self.dataMerger(recent_development_kable, recent_development_iv)
                recent_development = self.extract_source_obj.getSource(kable_source, recent_development, mongo_company_name, summary_link)
                blmbrg_data = self.extractBlmbrg(country_code, mongo_company_name, ticker_list )
                new_recent_development = self.data_formatter_obj.RecentDevNewFormat(recent_development, blmbrg_data)
                
            else:
                print "\n\t\t Data retreived from mongo."
                recent_db = True
            if not ppt_found_flag:
                data_for_ppt = {
                    "data" : recent_development,
                    "ppt_name" : req_obj_dict["timestamp"],
                    "tab_label" : "recent_development",
                    "channel" : req_obj_dict["channel"],
                    "socket_id" : data_dict["socket_id"],
                    "req_obj_kable" : req_obj_dict["req_obj_kable"],
                    "req_obj_iv" : req_obj_dict["req_obj_iv"],
                    "req_obj_discover" : req_obj_dict["req_obj_discover"]
                    }
                self.gm_client.submit_job(str(self.worker_names["tata_ppt"]), json.dumps(data_for_ppt), background= True)

            if any(len(val)>0  for k, val in recent_development.iteritems()):
                if channel in ["SFB"]:
                    return json.dumps(recent_development)
                else:
                    socketIO.emit('tata_recent_development', {'recent_development_data': recent_development, "sId" : socket_id})
                if not recent_db:
                    self.mongo_obj.storeCompanyData({ "collection_name" : self.config["recent_development_collection"], "company_name" : mongo_company_name, "company_data" : recent_development})
            else:
                return json.dumps(recent_development)
                    
        except:
            print traceback.format_exc()
        return json.dumps(recent_development)
    
    def extractBlmbrg(self, country_code, mongo_company_name, ticker_list ):
        blmbrg_data = {}
        if "us" in country_code.lower():
            for news_type in ["press_releases", "company_news"]:
                data_sent = dict(company_name = mongo_company_name, ticker_list = ticker_list, country_code = "US", type = news_type)
                blmbrg_data = json.loads(self.gm_client.submit_job("bloomberg_request",json.dumps(data_sent)).result)
                if blmbrg_data:
                    blmbrg_data = self.addBlmbrgData(blmbrg_data)
                    print "blmbrg_data", blmbrg_data
                    break
        return blmbrg_data
    
    
    def addBlmbrgData(self,  blmbrg_data):
        blmbrg_recent = {}
        try:
            for news in blmbrg_data:
                year = news["date"].split("/")[-1]
                if "link" in news and news["link"] :
                    link = news["link"]
                else:
                    link = "bloomberg"
                if "headline" in news and news["headline"]:
                    string = news["headline"] + ". ( " +news["date"] +" ) Source : " + link
                    if year not in blmbrg_recent:
                        blmbrg_recent[year] = [string]
                    else:
                        blmbrg_recent[year].append(string)
        except:
            pass
        return blmbrg_recent

    def addData(self, recent_development_data, year, desc):
        if year not in recent_development_data:
            recent_development_data[year] = [desc]
        elif year in recent_development_data:
            recent_development_data[year].append(desc)
        
        return recent_development_data

    def getCID(self, company_name, company_dict):
        try:
            cid = ""
            city = company_dict.get("city", "")
            stripped_country = company_dict.get("stripped_country", "")
    
            resp_json, resp_json_target = self.iv_api_obj.getDetails(company_name)
            companies = resp_json_target.get("companies", [])
            for company_res in companies:
                city_res = str(company_res.get("city", "")).lower()
                stripped_country_res = nameChanger(str(company_res.get("country", "")))
                company_name_res = self.cleaner_obj.synonymsMatch(str(company_res.get("name", "")), True)
                print city_res, stripped_country_res, company_name_res
                if city.strip() == city_res.strip() and stripped_country.strip() == stripped_country_res.strip() and company_name.strip() == company_name_res.strip():
                    cid = company_res.get("id", "")
                    break
            print "cid", cid
        except:
            print traceback.format_exc()
        return cid


    def extractRecentDevelopmentIV(self, company_dict):

        company_name = ""
        iv_json = {}
        news_data = {}
        company_dict_new = {}
        cid = ""

        if len(company_dict) > 0:
            if "stripped_name" in company_dict[0] and company_dict[0]["stripped_name"]:
                company_name = company_dict[0]["stripped_name"]
                company_dict_new = company_dict[0]

        if company_name:
            cid = self.getCID(company_name, company_dict_new)

        if cid:
            news_data = self.iv_api_obj.getNews(cid)
            print "news_data\n\n\n", news_data
            if "companyNews" in news_data:
                for news_dict in news_data["companyNews"]:
                    year = ""
                    try:
                        year = re.search('(\d{4})', news_dict["publicationDate"].split('T')[0]).group()
                        iv_json = self.addData(iv_json, year, news_dict["title"])
                    except:
                        pass
        return iv_json

    def extractRecentDevelopmentKable(self, kable_json):
        recent_development_data = {}
        try:
            if "History" in kable_json and kable_json["History"]:
                for news in kable_json["History"]:
                    if "Year" in news and news["Year"]:
                        recent_development_data = self.addData(recent_development_data, news["Year"], news["Description"])                   
        except:
            print "Exception in extractRecentDevelopment: ", traceback.format_exc()

        return recent_development_data
    
    def dataMerger(self, kable_data, iv_data):
        final_dict = {}
        try:
            for key in set().union(kable_data, iv_data):
                if key in kable_data: final_dict.setdefault(key, []).extend(kable_data[key])
                if key in iv_data: final_dict.setdefault(key, []).extend(iv_data[key])

            for year in final_dict:
                history_list = list(set(final_dict[year]))
                history_list.sort()
                final_dict[year] = history_list

        except:
            print traceback.format_exc()

        if len(final_dict.keys()) > 1:
            for years in sorted(final_dict.keys(), reverse = True)[1:]:
                del final_dict[years]
                
        return final_dict
    
    
   
if __name__ == '__main__':
    print "waiting for request:\n"
    robj = RecentDevelopment()
    robj.gm_worker.work()
    
    
            
    