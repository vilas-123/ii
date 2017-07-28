import json
import pdb
import sys
import gearman
import pickle
import time
import traceback
import re
import os
from copy import deepcopy
from socketIO_client import SocketIO
from time import sleep
from common.iv_api import InsideViewApi
from common.mongo_get_store import MongoGetStore
from helper.country_abbr import nameChanger
from geographic.bing_api import SearchBing
reload(sys)
sys.setdefaultencoding('utf-8')
socketIO = SocketIO('localhost', 8054, transports=['websocket'])

class GeographicPresence(object):
    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        with open('./geographic/continent_company_syn.json') as f:
            self.master = json.load(f)
        self.bing_api_obj = SearchBing()
        self.iv_api = InsideViewApi()
        self.mongo_obj = MongoGetStore()
        self.country_list_iv = []
        self.companies_dict = self.getCompaniesJSON()
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["geographic"]), self.getGeographicLocations )


    def getGeographicLocations(self, gjob, gdata):
        try:
            self.country_list_iv = []
            iv_json = {}
            geo_db = False
            mongo_company_name = ""
            data_dict =  json.loads(gdata.data)
            channel = data_dict["channel"]
            kable_json = data_dict["summary_response"]
            req_obj_dict = data_dict["req_obj_dict"]
            ppt_found_flag = req_obj_dict.get("ppt_found", False)
            socket_id = data_dict["socket_id"]
            company_dict = data_dict["company_dict"]
            kable_summary_link = data_dict["summary_link"]
            kable_source = data_dict["kable_source"]
            timestamp = data_dict["timestamp"]
            comp_orig_name = ""
            if len(company_dict) >= 0:
                if "stripped_name" in company_dict[0]: mongo_company_name = company_dict[0]["stripped_name"]
                if "company_name" in company_dict[0]:  comp_orig_name = company_dict[0]["company_name"]

            geographic_presence = self.getDataFromMongo(mongo_company_name, self.config["geographic_collection"])
            if not geographic_presence:
                print "\n\t\t Functions called for geographical data from sources."
                self.getCompanyInfoIV(company_dict)
                kable_countries = self.extractCountrykable(kable_json)
                excel_countries = self.extractCountryExcel(mongo_company_name)
                # print "excel_countries", excel_countries
                # print "kable_countries", kable_countries
                # print "self.country_list_iv", self.country_list_iv
                # bing_countries, bing_dct = self.bing_api_obj.get_locations([comp_orig_name])
                bing_countries, bing_dct = [], {}
                final_country_list = kable_countries + self.country_list_iv + excel_countries + bing_countries
                geographic_presence = self.arrangeCountry(final_country_list)

                new_geo_dct = {}
                # dct = {u'Europe': [u'Italy', u'Germany', u'Montenegro'], u'South America': [u'Brazil'], u'Australia Oceania': [u'Australia', u'New Zealand'], u'Other': [u'ME', u'SE Asia'], u'Asia': [u'India', u'China']}
                print geographic_presence
                for continent, cont_list in geographic_presence.items():
                    if isinstance(cont_list, list):
                        country_code = []
                        for country_name in cont_list:
                            country_code.append(nameChanger(country_name))
                        new_geo_dct[continent] = country_code
                geographic_presence = new_geo_dct
                print geographic_presence
                geographic_presence["source_link"] = []
                if kable_countries:
                    geographic_presence["source_link"].append(kable_source)
                if self.country_list_iv:
                    geographic_presence["source_link"].append("iv")
                if excel_countries:
                    geographic_presence["source_link"].append("excel file")
                if bing_dct:
                    geographic_presence["source_link"].extend(bing_dct.keys())

                new_geographic_presence, replica_json = self.geographicConversion(geographic_presence, timestamp)
                if not all(len(val)>0 for k, val in geographic_presence.iteritems()):
                    geographic_presence = {}

            else:
                print "\n\t\t Data retreived from mongo."
                new_geographic_presence, geographic_presence, replica_json = self.intoOld(geographic_presence)
                geo_db = True

            if not ppt_found_flag:
                data_for_ppt = {
                    "data" : geographic_presence,
                    "ppt_name" : req_obj_dict["timestamp"],
                    "tab_label" : "geographic",
                    "channel" : req_obj_dict["channel"],
                    "socket_id" : data_dict["socket_id"],
                    "req_obj_kable" : req_obj_dict["req_obj_kable"],
                    "req_obj_iv" : req_obj_dict["req_obj_iv"],
                    "req_obj_discover" : req_obj_dict["req_obj_discover"]
                    }
                self.gm_client.submit_job(str(self.worker_names["tata_ppt"]), json.dumps(data_for_ppt), background= True)

            if geographic_presence and any(len(val)>0 for k, val in geographic_presence.iteritems()):
                if channel in ["SFB"]:
                    return json.dumps(geographic_presence)
                else:
                    socketIO.emit('tata_geographic_presence', {'geographic_presence_data':  {"company_data" : geographic_presence},
                                                            "replica" : {"company_data": replica_json, "company_name" : mongo_company_name },
                                                            "company_name": mongo_company_name,
                                                            "crawled_timestamp" : timestamp,
                                                            "source_name" : "kable",
                                                            "sId" : socket_id})
                if not geo_db:
                    self.mongo_obj.storeCompanyData({ "crawled_timestamp": timestamp,
                                                    "source_name" : "kable",
                                                    "collection_name" : self.config["geographic_collection"],
                                                    "company_name" : mongo_company_name,
                                                    "company_data" : new_geographic_presence})
            elif channel not in ["SFB"]:
                socketIO.emit('tata_geographic_presence', {'geographic_presence_data': {}, "sId" : socket_id})
            else:
                return json.dumps(geographic_presence)
        except:
            print "Exception in getGeographicLocations ", traceback.format_exc()
        return json.dumps(geographic_presence)


    def replicaJson(self, geo_data):
        replica_json = {}
        merged_json = {}

        i = 0
        for continent, country_list in geo_data.items():
            if continent == "source_link":
                continue
            for each in country_list:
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
                    "tab_name": "geographic",
                    "net_result" : net_result
                }

                if continent not in replica_json:
                    replica_json[continent] = {}
                    replica_json[continent][re.sub(r"@#@upvote.*$", "", each)] = dct
                elif continent in replica_json:
                    replica_json[continent][re.sub(r"@#@upvote.*$", "", each)] = dct


                if net_result > -5:
                    if continent not in merged_json:
                        merged_json[continent] = [each]
                    elif continent in merged_json:
                        merged_json[continent].append(each)

        return replica_json, merged_json

    def intoOld(self, geo_data):
        old_data = {}
        replica_json, geo_data = self.replicaJson(geo_data)

        i = 0
        for continent, country_list in geo_data.items():
            if continent == "source_link":
                continue
            for each in country_list:
                i+=1
                each = re.sub(r"@#@upvote.*$", "", each)
                if continent not in old_data:
                    old_data[continent] = [each]
                elif continent in old_data:
                    old_data[continent].append(each)

        return geo_data, old_data, replica_json

    def getDataFromMongo(self, company_name, collection):

        data_from_mongo = {}

        req_obj = { "collection_name" : str(collection), "company_name" : str(company_name)}
        records = self.mongo_obj.getCompanyData(req_obj)
        for record in records:
            source_name = record.get("source_name", "kable")
            data_from_mongo = record["company_data"]

        return data_from_mongo

    def geographicConversion(self, geographic_presence, timestamp):

        new_data = {}
        i = 0
        for continent, country_list in geographic_presence.items():
            if continent == "source_link":
                continue
            for each in country_list:
                i+=1
                each = each+"@#@upvote:0@#@downvote:0@#@net_result:0@#@id:"+str(timestamp)+"_"+str(i)
                if continent not in new_data:
                    new_data[continent] = [each]
                elif continent in new_data:
                    new_data[continent].append(each)
        replica_json, new_data = self.replicaJson(new_data)
        return new_data, replica_json




    def extractCountryExcel(self, mongo_company_name):
        excel_countries = []
        country_mapper = {
                        "presence_in_us" : "USA",
                        "presence_in_uk" : "UK",
                        "presence_in_china" : "China",
                        "presence_in_france" : "France",
                        "presence_in_africa" : "Africa",
                        "presence_in_se_asia" : "SE Asia",
                        "presence_in_germany" : "Germany",
                        "presence_in_me" : "ME",
                        "presence_in_india" : "India"
        }
        try:
            if mongo_company_name in self.companies_dict:
                company_dict = self.companies_dict[mongo_company_name]
                for presence, name in country_mapper.iteritems():
                    if presence in company_dict and company_dict[presence] in ["Yes"]:
                        excel_countries.append(name)
        except:
            print traceback.format_exc()
        print excel_countries
        return excel_countries

    def getCompanyInfoIV(self, company_dict):
        try:
            company_id = ""
            if len(company_dict) >= 0:
                if 'site_link' in company_dict[0] and 'iv' in company_dict[0]['site_link'] and company_dict[0]['site_link']['iv']:
                    company_id = re.findall(r'\&id\=(\d+)\&', company_dict[0]['site_link']['iv'])

                #comment when company id is recieved from chat worker
                if not company_id:
                    if "stripped_name" in company_dict[0] and company_dict[0]["stripped_name"]:
                        company_name = company_dict[0]["stripped_name"]
                        search_result, resp_json_target = self.iv_api.getDetails(company_name)
                        print search_result, resp_json_target
                        if "companies" in search_result:
                            for each_comp in search_result["companies"]:

                                if re.sub('[^a-zA-Z]+', ' ', each_comp["name"].lower()) == re.sub('[^a-zA-Z]+', ' ', company_name.lower()):
                                    company_id = each_comp["companyId"]
                                    break

            print "company id: ", company_id
            if company_id:
                iv_json = self.iv_api.getFamilyTree(str(company_id))
                self.getCountryIV(iv_json)
        except:
            print "Exception in getCompanyInfoIV ", traceback.format_exc()


    def extractCountrykable(self, kable_json):
        key_mapper = { "Locations" : "Country", "Subsidiaries" : "Country"}
        results = []
        try:
            for key, inside_key in key_mapper.items():
                    if key in kable_json and kable_json[key]:
                            results.extend( [addr_dict[inside_key] for addr_dict in kable_json[key] if inside_key in addr_dict and addr_dict[inside_key] ])
        except Exception as e:
            print "Exception in extractCountrykable", traceback.format_exc, e

        return sorted(list(set(results)))

    def arrangeCountry(self, country_list):
        # print "country_list",country_list
        arrange = {}
        for each in country_list:
            for continent, country_dicts in self.master.iteritems():
                for country, country_variations in country_dicts.iteritems():
                    if each.lower() in [varr.lower() for varr in country_variations if varr]:
                        if not arrange.has_key(continent):  arrange[continent] = [country]
                        elif not each in arrange[continent]: arrange[continent].append(country)

        return arrange

    def getCountryIV(self, iv_dict):
        try:
            if "familyTreeCompany" in iv_dict and "country" in iv_dict["familyTreeCompany"]:
                self.country_list_iv.append(iv_dict["familyTreeCompany"]["country"])
            if "children" in iv_dict:
                for comp_dict in iv_dict["children"]:
                    self.getCountryIV(comp_dict)
        except Exception as e:
            print  "Exception in getCountryIV",e, type(iv_dict), iv_dict
            print traceback.format_exc()

    def getCompaniesJSON(self):
        companies_list_data = []
        companies_dict = {}
        try:
            if "companies_list.json" in os.listdir("./"):
                with open("companies_list.json", "r") as comp:
                    companies_list_data = json.load(comp)

            for company in companies_list_data:
                companies_dict[company["account_name"]] = company
        except:
            print "Exception in getCompaniesJSON: ", traceback.format_exc()
        # print companies_dict

        return companies_dict

if __name__ == '__main__':
    print "waiting for request:\n"
    gobj = GeographicPresence()
    # print gobj.arrangeCountry(['India', 'China', 'Australia', 'Russia', 'Italy', 'Germany', 'US', 'Brazil', 'New Zealand', 'LR'])
    gobj.gm_worker.work()
