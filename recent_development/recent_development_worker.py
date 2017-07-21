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
            timestamp = data_dict["timestamp"]
            ppt_found_flag = req_obj_dict.get("ppt_found", False)
            mongo_company_name = ""
            country_code = ""
            ticker_list = [ ]
            
            if len(company_dict) >= 0:
                if "stripped_name" in company_dict[0]: mongo_company_name = company_dict[0]["stripped_name"]
                if "stripped_country" in company_dict[0] : country_code = company_dict[0]["stripped_country"]
                if "ticker" in company_dict[0] : ticker_list.extend(company_dict[0]["ticker"].split(","))
                
            recent_development = self.getDataFromMongo(mongo_company_name, self.config["recent_development_collection"])

            if not recent_development:
                print "\n\t\t Functions called for recent development data from sources."
                recent_development_kable = self.extractRecentDevelopmentKable(kable_json)
                recent_development_iv = {}
                recent_development_iv = self.extractRecentDevelopmentIV(company_dict)
                recent_development = self.dataMerger(recent_development_kable, recent_development_iv)
                
                blmbrg_data = self.extractBlmbrg(country_code, mongo_company_name, ticker_list )
                recent_development = self.dataMerger(recent_development, blmbrg_data)
                
                recent_development = self.extract_source_obj.getSource(kable_source, recent_development, mongo_company_name, summary_link)
                new_recent, replica_json = self.recentConversion(recent_development, timestamp)
                
            else:
                recent_development, new_recent, replica_json = self.intoOldRecent(recent_development)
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
                    socketIO.emit('tata_recent_development', {'recent_development_data': { "company_data" : recent_development},
                                                            "replica": {"company_data": replica_json, "company_name" : mongo_company_name },
                                                            "company_name": mongo_company_name,
                                                            "crawled_timestamp" : timestamp,
                                                            "source_name" : "kable",
                                                            "sId" : socket_id})
                if not recent_db:
                    print "receent: ", new_recent
                    self.mongo_obj.storeCompanyData({ "collection_name" : self.config["recent_development_collection"],
                                                     "crawled_timestamp" : timestamp, "source_name" : "kable",
                                                     "company_name" : mongo_company_name, "company_data" : new_recent})
            else:
                return json.dumps(recent_development)
                    
        except:
            print traceback.format_exc()
        return json.dumps(recent_development)
    
    def getDataFromMongo(self, company_name, collection):
        
        data_from_mongo = {}
        
        req_obj = { "collection_name" : str(collection), "company_name" : str(company_name)}
        records = self.mongo_obj.getCompanyData(req_obj)
        for record in records:
            source_name = record.get("source_name", "kable")
            data_from_mongo = record["company_data"]
        
        return data_from_mongo
    
    
    def getParameter(self, return_key):
        id_val = ""
        down_vote = ""
        net_result = ""
        upvote = ""
        try:
            splitted_val = return_key.split("@#@")
            id_val = splitted_val[4].split(":")[-1]
            down_vote = int(splitted_val[2].split(":")[-1])
            net_result = int(splitted_val[3].split(":")[-1])
            upvote = int(splitted_val[1].split(":")[-1])
        except:
            pass
        return id_val, down_vote, net_result, upvote
    
    def mergeRecent(self, recent_development):
        filtered_json = {}
        pass
    
    
    def replicaJson(self, recent_data):
        # print "before replica", recent_data
        replica_json = {}
        merged_recent = {}
        
        i = 0
        for year, news_list in recent_data.items():
            
            for each in news_list:
                i+=1
                id_val = ""
                down_vote = ""
                net_result = ""
                upvote = ""
                try:
                    splitted_val = each.split("@#@")
                    data_val = splitted_val[0]
                    id_val = splitted_val[4].split(":")[-1]
                    down_vote = int(splitted_val[2].split(":")[-1])
                    net_result = int(splitted_val[3].split(":")[-1])
                    upvote = int(splitted_val[1].split(":")[-1])
                except:
                    continue
                
                dct = {
                    "upvote" : upvote,
                    "downvote" : down_vote,
                    "source_name" : "kable",
                    "source_link" : "kable.com",
                    "id" : id_val ,
                    "tab_name": "recent_development",
                    "net_result" : net_result
                }
                
                if net_result > -5:
                    if year not in merged_recent:
                        merged_recent[year] = [each]
                    elif year in merged_recent:
                        merged_recent[year].append(each)
                    
                replica_json[str(i-1)] = dct
        # print json.dumps(replica_json, indent = 4)
        return replica_json, merged_recent
    
    def recentConversion(self, recent_development, timestamp):
        new_data = {}
        i = 0
        for year, info_list in recent_development.items():
            
            for each in info_list:
                i+=1
                each = each+"@#@upvote:0@#@downvote:0@#@net_result:0@#@id:"+str(timestamp)+"_"+str(i)
                if year not in new_data:
                    new_data[year] = [each]
                elif year in new_data:
                    new_data[year].append(each)
        replica_json, new_data = self.replicaJson(new_data)
        return new_data, replica_json
    
    def intoOldRecent(self, recent_development):
        old_recent = {}
        
        replica_json, recent_development = self.replicaJson(recent_development)
        
        i = 0
        for year, info_list in recent_development.items():
            for each in info_list:
                i+=1
                each = re.sub(r"@#@upvote.*$", "", each)
                if year not in old_recent:
                    old_recent[year] = [each]
                elif year in old_recent:
                    old_recent[year].append(each)
        # print json.dumps(old_recent, indent = 4)
                
        return old_recent, recent_development, replica_json
    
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
    
    
            
    