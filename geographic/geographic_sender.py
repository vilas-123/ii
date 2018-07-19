import json
from copy import deepcopy
import traceback
from common.iv_api import InsideViewApi
from common.mongo_get_store import MongoGetStore
from helper.country_abbr import nameChanger
from helper.getCountryLatLong import addCountryLatLong
# from geographic.bing_api import SearchBing
from socketIO_client import SocketIO
socketIO = SocketIO('localhost', 9054, transports=['websocket'])
import redis
import gearman
import re
from common.data_analyzer import DataAnalyzer
from common.crawl_status_provider import cleanData
from common.platform_redis import PlatfromCacheDb
from common.update_sourcelink import SourceLink
from tatabot.telegram_alarm.telegram_alarm import TelegramAlarm

class GeographicSender(object):
    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        with open('./geographic/continent_company_syn.json') as f:
            self.master = json.load(f)
        # self.bing_api_obj = SearchBing()
        self.iv_api = InsideViewApi()
        self.threshold = -5
        self.cache_obj = PlatfromCacheDb()
        self.data_analyzer_obj = DataAnalyzer()
        self.mongo_obj = MongoGetStore()
        self.sources_name = self.config["geographic_sources"]
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=12)
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["geographic_sender"]), self.geographicSender )
        self.telegram_alarm = TelegramAlarm()

    def telegramAlert(self,error):
        error_dict = {"worker_name" : str(self.worker_names["geographic_sender"]), "error_desc" : str(error)}
        if self.config["production_server"] : self.telegram_alarm.telegramAlert(error_dict)

    def geographicSender(self, gjob, gdata):
        data_dict = json.loads(gdata.data)
        # copy paste emit logic
        unique_id = data_dict["unique_id"]
        geo_json = data_dict[unique_id]
        ppt_found_flag = data_dict.get("ppt_found", False)
        company_dict = data_dict["company_data"]
        fresh_data_keys = deepcopy(data_dict[unique_id]["fresh_data_keys"])
        acmlr_endmost_call = data_dict.get("endmost", True)
        data_dict = cleanData(data_dict, unique_id)
        timestamp = data_dict["timestamp"]
        socket_id = data_dict["socket_id"]
        skip_call = data_dict.get("skip_call", False)
        channel = data_dict["channel"]
        update_flag = False
        bot_data_dict ={}
        feedback_flag = data_dict.get("feedback_flag", False)
        if feedback_flag: ppt_found_flag = False
        company_name ,company_id = "" , ""
        crawled_timestamp_dict = {}
        old_geo_with_latlong = {}
        data_changed = []
        if company_dict:
            company_name = company_dict[0]["company_name"]
            company_id = company_dict[0]["id"]
        print "Comapny Name passed >>>>", company_name, "*-"*15
        try:
            if not data_dict["platform_redis_data"]:
                print "In if, got NO data from Redis"
                map(lambda s_name:   self.cache_obj.storeTabData("geographic_"+ s_name, company_id, geo_json[s_name]["location_info"], geo_json[s_name]["location_info"], crawled_timestamp_dict, geo_json[s_name].get("source_link", [])) if s_name in ["craft","ask"] else ""     ,geo_json.keys())
                crawled_timestamp_dict, geo_json = self.getCrawledTimestamp(geo_json, crawled_timestamp_dict)
                if fresh_data_keys:
                    for sk, sd in geo_json.items():
                        sv = sd["country_list"]
                        if sk not in fresh_data_keys:
                            continue
                        sv = self.arrangeCountry(sv)
                        new_geo_dct = {}
                        for continent, cont_list in sv.items():
                            if isinstance(cont_list, list):
                                country_code = []
                                for country_name in cont_list:
                                    cc = nameChanger(country_name)
                                    if cc not in country_code:
                                        country_code.append(cc)
                                new_geo_dct[continent] = country_code
                        sv = new_geo_dct
                        sv = self.geographicConversion(sv, timestamp,sk)
                        geo_json[sk]["country_list"] = sv
                # print "after conversion ", json.dumps(geo_json, indent = 4)
                geo_json, data_changed = self.data_analyzer_obj.recentGeoAnalyzer(data_dict["stored_data"], geo_json, "geographic")
                new_geo, replica_geo = self.mergeGeography(geo_json)

                old_geo = self.intoOld(new_geo)

                if fresh_data_keys:
                    for source, source_data_dct in geo_json.items():
                        source_data = source_data_dct["country_list"]
                        source_link = source_data_dct["source_link"]
                        if source in fresh_data_keys:
                            crawled_timestamp_dict[source] = timestamp
                            self.mongo_obj.storeCompanyData({ "crawled_timestamp": timestamp,
                                                "source_name" : source,
                                                "collection_name" : self.config["geographic_collection"],
                                                "company_name" : company_name,
                                                "source_link": source_link,
                                                "company_data" : source_data,
                                                "location_info" : source_data_dct.get("location_info", {}),
                                                "company_id" : company_id
                                                })
                old_geo_with_latlong = addCountryLatLong(old_geo)
                Count_data = self.cache_obj.getTabData("geographic_craft", company_id)
                ask_data = self.cache_obj.getTabData("geographic_ask", company_id)
                Count_data = self.count_data_merger(Count_data, ask_data)
                if Count_data:
                    old_geo_with_latlong, Count_data = self.GetCountryCount(deepcopy(old_geo_with_latlong), Count_data)
                # self.cache_obj.storeTabData("geographic", company_id, old_geo, replica_geo, crawled_timestamp_dict, old_geo.get("source_link", []))
                self.cache_obj.storeTabData("geographic", company_id, old_geo_with_latlong, replica_geo, crawled_timestamp_dict, old_geo.get("source_link", []))
            else:
                print "In Else, got data from Redis"
                source_link = data_dict["platform_redis_data"]["source_link"]
                old_geo_with_latlong = data_dict["platform_redis_data"]["company_data"]
                replica_geo = data_dict["platform_redis_data"]["replica"]
                company_id = data_dict["platform_redis_data"]["company_id"]

        except Exception as e:
            print "Exception in geo sender", e
            self.telegramAlert(e)

        # print json.dumps(old_geo)
        source_link_list = old_geo_with_latlong.get('source_link',[])
        if source_link_list : old_geo_with_latlong['source_link'] = [SourceLink(link) for link in source_link_list]
        
        if not self.config["source_link"]:
            print "Removing source link"
            old_geo_with_latlong['source_link'] = []

        if any(data_changed): update_flag = True
        if "bypass_crawler" in data_dict and data_dict["bypass_crawler"]:
                data_changed = [ True ]


        if (not ppt_found_flag and not "ppt_flag" in data_dict) and acmlr_endmost_call :
            # if not all(len(val)>0 for k, val in old_geo_with_latlong.iteritems()):
            #     ppt_geo_data = {}
            ppt_geo_data = {}
            for continent, country_list in old_geo_with_latlong.items():
                if continent not in ["source_link"]:
                    ppt_geo_data[continent] = map(lambda d: d["code"], country_list)
                else:
                    ppt_geo_data[continent] = country_list   #source_link

            data_for_ppt = {
                "data" : ppt_geo_data,
                "company_data": company_dict,
                "ppt_name" : data_dict["timestamp"],
                "tab_label" : "geographic",
                "channel" : data_dict["channel"],
                "socket_id" : data_dict["socket_id"],
                "req_obj_kable" : data_dict["req_obj_kable"],
                "req_obj_iv" : data_dict["req_obj_iv"],
                "req_obj_discover" : data_dict["req_obj_discover"],
                "feedback_flag": feedback_flag,
                "update_flag": update_flag,
                "query_details": data_dict.get("query_details",{})
                }
            self.gm_client.submit_job(str(self.worker_names["tata_ppt"]), json.dumps(data_for_ppt), background= True)

        bot_data_dict = {"timestamp": data_dict["timestamp"],
                         "company_name" :company_name,
                         "query": data_dict.get("query",""),
                         "data" : old_geo_with_latlong,
                         "tab_name" : "geographic",
                         "replica_data": replica_geo,
                         "company_id": company_id,
                         "socket_id" : socket_id,
                         "channel" : channel,
                         "query_details": data_dict.get("query_details",{})}

        heatmap_dict = {
                    "timestamp": data_dict["timestamp"],
                    "socket_id": data_dict["socket_id"],
                    "query": data_dict["query"],
                    "data": old_geo_with_latlong,
                    "company_id": company_id,
                    "unique_id":data_dict["socket_id"]+"_"+str(data_dict["timestamp"]),
                    "tab_name": "geographic",
                    "crawler_name": "geographic",
                    "company_data": data_dict["company_data"],
                    "channel" :channel,
                    "query_details": data_dict.get("query_details",{})

        }
        # print old_geo_with_latlong
        data_status = False
        if old_geo_with_latlong and any(len(val)>0 for k, val in old_geo_with_latlong.iteritems()):data_status = True
        if old_geo_with_latlong and any(len(val)>0 for k, val in old_geo_with_latlong.iteritems()) and any(data_changed):
            if channel in ["SFB","sfb_online"]:
                # return json.dumps(geographic_presence)

                if "ppt_flag" in data_dict:
                    socketIO.emit('platform_tab_data_bot', bot_data_dict)
            else:
                print "Emitting data"
                socketIO.emit('tata_geographic_presence', {'geographic_presence_data':  {"company_data" : old_geo_with_latlong},
                                                        "replica" : {"company_data": replica_geo, "company_name" : company_name },
                                                        "company_name": company_name,
                                                        "crawled_timestamp" : timestamp,
                                                        "source_name" : "kable",
                                                        "sId" : socket_id,
                                                        "company_id": company_id})

        elif channel not in ["SFB","sfb_online"] and any(data_changed):
            socketIO.emit('tata_geographic_presence', {'geographic_presence_data': {}, "sId" : socket_id,"company_id": company_id})
        elif any(data_changed):
            # return json.dumps(geographic_presence)

            if "ppt_flag" in data_dict:
                socketIO.emit('platform_tab_data_bot', bot_data_dict)
        if acmlr_endmost_call and not skip_call:
            self.gm_client.submit_job('tata_heatmap_accumulator',json.dumps(heatmap_dict), background=True)
            print 'data sent to heatmap'
        
        if acmlr_endmost_call and not skip_call and company_id and channel == 'ui' :
            # coverage_channel = 'ui'
            # if data_dict.get('company_coverage',False) : coverage_channel='coverage'
            # if data_dict.get('query','') : self.gm_client.submit_job('tata_coverage_mongo_operations', json.dumps({'query':data_dict.get('query',''),'company_id': company_id,'company_name' :company_name, 'tab':'geography','data_status': data_status,'channel' : coverage_channel}), background= True)
            
            coverage_data= {'query':data_dict.get('query',''),'company_id': company_id,'company_name' :company_name, 'tab':'geography','data_status': data_status,'channel' : 'ui'}
            if data_dict.get('company_coverage',False) :
                coverage_data['channel'] ='coverage'
                coverage_data['source_file_name'] = data_dict.get("source_file_name","")
            self.gm_client.submit_job('tata_coverage_mongo_operations',json.dumps(coverage_data),background= True)
            
        return json.dumps({})

    def getCrawledTimestamp(self, geo_dict, crawled_timestamp_dict):
        for source, source_val in geo_dict.items():
            if "_crawled_timestamp" in source:
                temp_source = source.split("_crawled_timestamp")[0]
                crawled_timestamp_dict[temp_source] = source_val

        for k, v in geo_dict.items():
            if "_crawled_timestamp" in k:
                del geo_dict[k]
        return crawled_timestamp_dict, geo_dict


    def count_data_merger(self, Count_data, ask_data):
        print "in count_data_merger"
        merged_count = {}
        ask_count = ask_data["company_data"].get("CountryCodeWiseCount", {}) if "company_data" in ask_data else {}
        Craft_count = Count_data["company_data"].get("CountryCodeWiseCount", {}) if "company_data" in Count_data else {}
        if Craft_count and ask_count:
            print "Merging Craft and Ask"
            ask_country_cities = ask_data["company_data"].get("countryWiseCityCount", {})
            craft_country_cities  = Count_data["company_data"].get("countryWiseCityCount", {})
            union_counties = list(set(sum([ask_country_cities.keys(),craft_country_cities.keys()],[])))
            merged_count = dict(map(lambda c: (c,len(set(filter(None,map(lambda l_c: l_c.lower(),sum([ask_country_cities.get(c,[]),craft_country_cities.get(c,[])],[])))))),union_counties))
            # print json.dumps(merged_count,indent = 4)
        elif ask_count:
            print "only ask count found"
            merged_count = ask_count
        elif Craft_count:
            print "only Craft count found"
            merged_count = Craft_count
        return merged_count



    def GetCountryCount(self, old_geo_with_latlong, Count_data):
        print "in GetCountryCount"
        # bot_with_latlong = {}
        try:
            for eachContinent, Countries_list in old_geo_with_latlong.iteritems():
                if eachContinent != "source_link":
                    for eachCountry in Countries_list:
                        if eachCountry["code"] in Count_data:
                            eachCountry["continent"] = eachContinent
                            if "actual_name" in eachCountry:
                                eachCountry["name"] = eachCountry["actual_name"] + " (" + str(Count_data[str(eachCountry["code"])]) + ")"
                            else:
                                eachCountry["actual_name"] = eachCountry["name"]
                                eachCountry["name"] = eachCountry["actual_name"] + " (" + str(Count_data[str(eachCountry["code"])]) + ")"
                            eachCountry["count"] = str(Count_data[str(eachCountry["code"])])
                        # bot_with_latlong.setdefault(eachContinent,[]).append(Countries_list)

        except Exception as e:
            print e
        return old_geo_with_latlong, {}

    # def dataMerger(self, recent_json):
    #     final_dict = {}
    #     kable_data = recent_json.get("kable", {})
    #     iv_data = recent_json.get("iv", {})
    #     bloomberg_data = recent_json.get("bloomberg", {})
    #     try:
    #         for key in set().union(kable_data, iv_data, bloomberg_data):
    #             if key in kable_data: final_dict.setdefault(key, []).extend(kable_data[key])
    #             if key in iv_data: final_dict.setdefault(key, []).extend(iv_data[key])
    #             if key in bloomberg_data: final_dict.setdefault(key, []).extend(bloomberg_data[key])
    #
    #         for year in final_dict:
    #             history_list = list(set(final_dict[year]))
    #             history_list.sort()
    #             final_dict[year] = history_list
    #
    #     except:
    #         print traceback.format_exc()
    #
    #     if len(final_dict.keys()) > 1:
    #         for years in sorted(final_dict.keys(), reverse = True)[1:]:
    #             del final_dict[years]
    #
    #     return final_dict

    def arrangeCountry(self, country_list):
        # print "country_list",country_list
        arrange = {}
        try:
            for each in country_list:
                for continent, country_dicts in self.master.iteritems():
                    for country, country_variations in country_dicts.iteritems():
                        if each.lower() in [varr.lower() for varr in country_variations if varr]:
                            if not arrange.has_key(continent):  arrange[continent] = [country]
                            elif not each in arrange[continent]: arrange[continent].append(country)
        except:
            print traceback.format_exc()

        return arrange


    def mergeGeography(self, geo_json):
       final_json = { "source_link": [] }

       temp_country_list = []
       try:
           for sk, sd in geo_json.items():
                sv = sd["country_list"]
                if isinstance(sv, dict):
                   for continent, country_list in sv.items():
                       for country in country_list:
                           id_val, down_vote, net_result, upvote, org_country_name = self.getParameter(country)
                           if net_result > self.threshold:
                               if continent not in final_json:
                                   final_json[continent] = []
                               if country not in final_json[continent] and org_country_name not in temp_country_list:
                                   final_json[continent].append(country)

                                   temp_country_list.append(org_country_name)
                if sv:
                    final_json["source_link"].extend(sd["source_link"])
       except:
           print traceback.format_exc()
       temp_country_list = []
       final_json["source_link"] = list(set(final_json["source_link"]))
       replica_json = self.replicaJson(final_json)
       return final_json, replica_json


    def getParameter(self, return_key):
        id_val = ""
        down_vote = ""
        net_result = ""
        upvote = ""
        org_country_name = ""
        try:
            splitted_val = return_key.split("@#@")
            org_country_name = splitted_val[0]
            id_val = splitted_val[4].split(":")[-1]
            down_vote = int(splitted_val[2].split(":")[-1])
            net_result = int(splitted_val[3].split(":")[-1])
            upvote = int(splitted_val[1].split(":")[-1])
        except:
            pass
        return id_val, down_vote, net_result, upvote, org_country_name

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
                    
                    #####new functionality
                    source_name = splitted_val[-1].split('_')[-2]
                    ####

                except:
                    continue

                dct = {
                    "upvote" : upvote,
                    "downvote" : down_vote,
                    "source_name" : source_name,
                    "id" : id_val ,
                    "tab_name": "geographic",
                    "net_result" : net_result
                }

                if continent not in replica_json:
                    replica_json[continent] = {}
                    replica_json[continent][re.sub(r"@#@upvote.*$", "", each)] = dct
                elif continent in replica_json:
                    replica_json[continent][re.sub(r"@#@upvote.*$", "", each)] = dct

        return replica_json


    def intoOld(self, geo_data):
        old_data = {}

        for continent, country_list in geo_data.items():
            if continent == "source_link":
                old_data["source_link"] = country_list #Putting source link in the right key
            else:
                for each in country_list:
                    each = re.sub(r"@#@upvote.*$", "", each)
                    if continent not in old_data:
                        old_data[continent] = [each]
                    elif continent in old_data:
                        old_data[continent].append(each)

        return old_data

    # def getDataFromMongo(self, company_name, collection, company_id):
    #
    #     data_from_mongo = {}
    #
    #     req_obj = { "collection_name" : str(collection), "company_name" : str(company_name), "company_id" : company_id}
    #     records = self.mongo_obj.getCompanyData(req_obj)
    #     for record in records:
    #         source_name = record.get("source_name", "kable")
    #         data_from_mongo = record["company_data"]

        return data_from_mongo

    def geographicConversion(self, geographic_presence, timestamp,source_name):

        new_data = {}
        i = 0
        try:
            for continent, country_list in geographic_presence.items():
                if continent == "source_link":
                    continue
                for each in country_list:
                    i+=1
                    each = each+"@#@upvote:0@#@downvote:0@#@net_result:0@#@id:"+str(timestamp)+"_"+str(source_name)+"_"+str(i)
                    if continent not in new_data:
                        new_data[continent] = [each]
                    elif continent in new_data:
                        new_data[continent].append(each)
        except Exception as e :
            print "Error in geo conversion", traceback.format_exc()
        return new_data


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
        # print excel_countries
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
                        # print search_result, resp_json_target
                        if "companies" in search_result:
                            for each_comp in search_result["companies"]:

                                if re.sub('[^a-zA-Z]+', ' ', each_comp["name"].lower()) == re.sub('[^a-zA-Z]+', ' ', company_name.lower()):
                                    company_id = each_comp["companyId"]
                                    break

            # print "company id: ", company_id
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



    def getCountryIV(self, iv_dict):
        try:
            if "familyTreeCompany" in iv_dict and "country" in iv_dict["familyTreeCompany"]:
                self.country_list_iv.append(iv_dict["familyTreeCompany"]["country"])
            if "children" in iv_dict:
                for comp_dict in iv_dict["children"]:
                    self.getCountryIV(comp_dict)
        except Exception as e:
            # print  "Exception in getCountryIV",e, type(iv_dict), iv_dict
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
    print "Waiting for request..."
    GeographicSender().gm_worker.work()
