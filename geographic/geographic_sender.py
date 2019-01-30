import json
from copy import deepcopy
import traceback
from common.mongo_get_store import MongoGetStore
from helper.country_abbr import nameChanger
import redis
import gearman
import re
from common.data_analyzer import DataAnalyzer
from common.crawl_status_provider import cleanData
from common.platform_redis import PlatfromCacheDb
from common.update_sourcelink import SourceLink
from tatabot.telegram_alarm.telegram_alarm import TelegramAlarm
from incf.countryutils.datatypes import Country
from opportunity.geography_insights import GeoInsights
from socketIO_client import SocketIO
socketIO = SocketIO('localhost', 9054, transports=['websocket'])

class GeographicSender(object):
    def __init__(self):
        with open("./web/config.json") as filename: self.config = json.load(filename)
        self.active_sources=['craft','ask','excel','kable']
        self.threshold = -5
        self.cache_obj = PlatfromCacheDb()
        self.data_analyzer_obj = DataAnalyzer()
        self.mongo_obj = MongoGetStore()
        self.geo_insights_obj = GeoInsights()
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=12)
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"])+ ":" +str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"])+ ":" +str(self.config["gearmanport"]) ])
        self.gm_worker.register_task("tata_geographic_sender", self.main )
        self.telegram_alarm = TelegramAlarm()
        self.country_lat_long_details = self.countryLatLongDetails()
        with open('./propensity/data/country_code_mapped.json','r') as js:
            self.country_dict_mapped = json.load(js)
            self.country_dict_mapped = self.country_dict_mapped['country_code']
        with open('./geographic/tata_region_mapping.json','r') as rg:
            self.region_mapping_dict = json.load(rg)
        
        
        

    def telegramAlert(self,error):
        error_dict = {"worker_name" : "tata_geographic_sender", "error_desc" : str(error)}
        if self.config["production_server"] : self.telegram_alarm.telegramAlert(error_dict)

    def countryLatLongDetails(self):
        country_lat_long_details = {}
        with open("helper/country_data.json", "r") as rj:
            country_data = json.load(rj)
            for each in country_data:
                country_lat_long_details[each['code']] = each
        return country_lat_long_details

    def countryCountExtractor(self,data):
        try:
            country_key_list  = self.country_dict_mapped.keys()
            country_value_list =  self.country_dict_mapped.values()
            region_value_list = self.region_mapping_dict.values()
            region_key_list = self.region_mapping_dict.keys()
            total_number_of_offices,total_number_of_countries = 0,0
            country_dict = {}
            region_dict = {"apac":0,"india":0,"other":0,"mecca":0,"europe":0,"americas":0,"africa":0}
            total_number_of_countries  = len(data.keys())
            country_region_nf = []
            for country,cities in data.items():
              country_name,region_name = '','other'
              if country in country_value_list:
                country_name  = country_key_list[country_value_list.index(country)]
              for each_list in region_value_list:
                 if country_name.lower() in each_list:
                    region_name = region_key_list[region_value_list.index(each_list)].lower()
                    break
              if region_name=='other':country_region_nf.append(country_name)
              country_count = 0
             
              if not cities:
                country_count = country_count+1
              else:
                for city,address in cities.items():
                  if len(address)>=1:
                    country_count = country_count+len(address)
                  else:
                    country_count = country_count+1
              if country_name != '':
                country_dict[country_name] = country_count
              region_dict.update({region_name:int(region_dict[region_name])+int(country_count)})
            
            total_number_of_offices = sum(country_dict.values())
          
        except Exception as e:
          print ("Error in CountryCount",traceback.format_exc(),e)
        
        return country_dict,region_dict,total_number_of_offices,total_number_of_countries
    
    def getAlteranativesName(self,code,search_city):
        # city_name = self.getAlteranativesName('IN','bangalore')
        try:
            country_city_alternative = self.mongo_obj.getCountryCityRegion('city_alternative_name',code)
            country_city_alternative = country_city_alternative.get('city_alternative_name',{}).get(code,{})
            result = [each_city for each_city in country_city_alternative if search_city in [alternatives.lower() for alternatives in each_city.split(',')]]
            if result : result = result[0].split(',')[-1].lower()
            else : result = search_city
        except Exception as e:
            print "Error: AlteranativesName"
            result = search_city
        return result

    def CityFilter(self,geo_json):
        result={}
        # print json.dumps(geo_json['craft']['location_info']['address_details'])
        for source,source_data in geo_json.items():
            result[source] = deepcopy(geo_json[source])
            countryWiseCityCount = source_data.get('location_info',{}).get('countryWiseCityCount',{})
            for country_code,city_list in countryWiseCityCount.items():
                city_list = list(set([self.getAlteranativesName(country_code,city) for city in city_list]))
                result[source]['location_info']['countryWiseCityCount'][country_code] = city_list
                if country_code in result[source]['location_info']['CountryCodeWiseCount'] :
                    result[source]['location_info']['CountryCodeWiseCount'][country_code] = len(city_list)

                city_address_details = result.get(source,{}).get('location_info',{}).get('address_details',{}).get(country_code,{})
                if city_address_details :
                   result[source]['location_info']['address_details'][country_code] = {self.getAlteranativesName(country_code,city): address for city,address in city_address_details.items()}
        # print json.dumps(result['craft']['location_info']['address_details'])
        return result

    def main(self, gjob, gdata):
        print "call recived"
        data_dict = json.loads(gdata.data)
        socket_id = data_dict.get("socket_id")
        grouped_socket_id = data_dict.get('grouped_socket_id',{socket_id:data_dict})
        unique_id = data_dict.get("unique_id","")
        geo_json = data_dict[unique_id]
        ppt_found_flag = data_dict.get("ppt_found", False)
        company_dict = data_dict["company_data"]
        acmlr_endmost_call = data_dict.get("endmost", True)
        data_dict = cleanData(data_dict, unique_id)
        timestamp = data_dict.get("timestamp",0)
        skip_call = data_dict.get("skip_receiver_to_sender_call", False)
        receiver_call = data_dict.get("receiver_to_sender_call",False)
        channel = data_dict.get("channel","")
        feedback_flag = data_dict.get("feedback_flag", False)
        if feedback_flag: ppt_found_flag = False
        crawled_timestamp_dict = {}
        old_geo_with_latlong = {}
        data_changed = {}
        update_flag = False
        bot_data_dict ={}
        if company_dict:
            company_name = company_dict[0]["company_name"]
            company_id = company_dict[0]["id"]
        else : company_name ,company_id = "" , ""
        print "Comapny Name passed >>>>", company_name, "*-"*15
        new_geo = {}
        crawler_name = data_dict.get('crawler_name','')
        merged_countryWiseCityCount,Count_data,merged_address_list={},{},{}
        acmlr_data_flag = True if crawler_name == 'receiver' else False
        try:
            fresh_data_flag,mongo_data_flag = False,False
            if data_dict.get("module_data",{}):
                geo_json = data_dict.get("module_data",{})
                if not receiver_call:
                    fresh_data_flag = True
                    if acmlr_data_flag : print "::::: Call form Accumulator :::::"
                    else : print "::::: Data from Crawler :::::", crawler_name
                else :
                    print "::::: Data from Mongo :::::"
                    mongo_data_flag = True

            if data_dict.get("redis_data",{}) and receiver_call:
                print "::::: Redis Data :::::"
                geo_json = data_dict.get("redis_data",{})
                old_geo_with_latlong = geo_json.get('company_data',{})
                replica_geo = geo_json.get('replica',{})

            if mongo_data_flag or fresh_data_flag:
                crawled_timestamp_dict ={crawler:data.get('crawled_timestamp',timestamp) for crawler,data in geo_json.items()}

                # map(lambda s_name: self.cache_obj.storeTabData("geographic_"+ s_name, company_id, geo_json[s_name].get("location_info",{}), geo_json[s_name].get("location_info",{}), {key: val for key,val in crawled_timestamp_dict.items() if key == s_name}, geo_json[s_name].get("source_link", [])) if s_name in self.active_sources else "" ,geo_json.keys())
                if fresh_data_flag and not receiver_call:
                    geo_json = self.CityFilter(geo_json)
                    geo_json, data_changed = self.data_analyzer_obj.recentGeoAnalyzer(data_dict.get("stored_data",{}), geo_json, "geographic")
                    # geo_json[crawler_name]['crawled_timestamp'] = timestamp


                    for sk, sd in geo_json.items():
                        if 'new_country_list' not in sd :
                            sv = self.arrangeCountry(sd.get("country_list",[]))
                            geo_json[sk]["country_list"] = self.geographicConversion(sv,timestamp,sk)
                        else :
                            spliter = '_'+sk+'_'
                            sv = self.arrangeCountry(sd.get("new_country_list",[]))
                            geo_json[sk]["new_country_list"] = self.geographicConversion(sv,timestamp,sk)
                            index_no = []
                            for region,val_list in geo_json[sk]["country_list"].items():
                                temp = val_list[-1].split(spliter)
                                if len(temp) > 1: index_no.append(int(temp[1]))

                            index_no = max(index_no)+1 if index_no else 1
                            for region,val_list in geo_json[sk]["new_country_list"].items():
                                val_list, index_no = self.updateIndex(val_list,index_no,spliter)
                                if region not in geo_json[sk]["country_list"]:
                                    geo_json[sk]["country_list"][region]= val_list
                                else :geo_json[sk]["country_list"][region].extend(val_list)

                    analyst_flag = []
                    for crawler_name in self.active_sources:
                        source_data_dct = geo_json.get(crawler_name,{})
                        crawled_timestamp_dict[crawler_name] = timestamp
                        self.mongo_obj.storeCompanyData({
                                "crawled_timestamp": timestamp,
                                "source_name" : crawler_name,
                                "collection_name" : self.config["geographic_collection"],
                                "company_name" : company_name,
                                "source_link": source_data_dct.get("source_link", []),
                                "company_data" : source_data_dct.get("country_list", {}),
                                "location_info" : source_data_dct.get("location_info", {}),
                                "company_id" : company_id,
                                "relevancy_checked":data_dict["relevancy_checked"],
                            })
                        print '::::: ::::: SAVED DATA IN MONGO FOR :', crawler_name
                        if source_data_dct.get("country_list", {}) or source_data_dct.get("location_info", {}).get('countryWiseCityCount') or source_data_dct.get("location_info", {}).get('CountryCodeWiseCount'): analyst_flag.append(crawler_name)

                    if not analyst_flag:
                        self.mongo_obj.storeCompanyData({
                            "location_info" : {"countryWiseCityCount" : {},"address_details" : {},"CountryCodeWiseCount" : {}},
                            "source_name" : "analyst",
                            "company_name" : company_name,
                            "source_link" : [],
                            "collection_name" : "tata_geographic_collection",
                            "company_data" : {},
                            "company_id" : company_id,
                            "crawled_timestamp" : timestamp
                            })
                        print '::::: ::::: SAVED DATA IN MONGO FOR : analyst'

                old_geo_with_latlong,replica_geo,Count_data,merged_address_list = self.mergeGeographyData(geo_json)
                if Count_data: old_geo_with_latlong, Count_data = self.GetCountryCount(old_geo_with_latlong, Count_data)
                # self.cache_obj.storeTabData("geographic_address_details", company_id, merged_address_list, {}, crawled_timestamp_dict, [])
                if acmlr_endmost_call :
                    self.cache_obj.storeTabData("geographic_address_details", company_id, merged_address_list, {}, crawled_timestamp_dict, [])

                if acmlr_endmost_call and not skip_call:
                    self.cache_obj.storeTabData("geographic", company_id, old_geo_with_latlong, replica_geo, crawled_timestamp_dict, old_geo_with_latlong.get("source_link", []))

        except Exception as e:
            print "Exception in geo sender", e
            self.telegramAlert(e)

        data_status = False
        if old_geo_with_latlong and any(len(val)>0 for k, val in old_geo_with_latlong.iteritems()): data_status = True
        source_link_list = old_geo_with_latlong.get('source_link',[])
        if source_link_list : old_geo_with_latlong['source_link'] = [SourceLink(link) for link in source_link_list]
        if any(data_changed.values()): update_flag = True

        if (not ppt_found_flag and not "ppt_flag" in data_dict) and acmlr_endmost_call and not skip_call:
            ppt_geo_data = {}
            for continent, country_list in old_geo_with_latlong.items():
                if continent not in ["source_link","crawled_timestamp"]: ppt_geo_data[continent] = [each.get('code','') for each in country_list if each.get('code','')]
                else: ppt_geo_data[continent] = country_list   #source_link

            data_for_ppt = {
                "data" : ppt_geo_data,
                "company_data": company_dict,
                "tab_label" : "geographic",
                "channel" : data_dict["channel"],
                "socket_id" : socket_id,
                "feedback_flag": feedback_flag,
                "update_flag": update_flag,
                "grouped_socket_id":grouped_socket_id
            }
            self.gm_client.submit_job("tata_ppt", json.dumps(data_for_ppt), background= True)
            print ":::::::::::::::::: Call to PPT :::::::::::::::::::"

        for each_socket_id,socket_data in grouped_socket_id.items():
            print crawler_name,each_socket_id
            channel = socket_data.get('channel','')
            if channel in ["SFB","sfb_online"] and "ppt_flag" in socket_data and acmlr_endmost_call and not skip_call :
                bot_data_dict = {
                    "timestamp": socket_data["timestamp"],
                    "company_name" :company_name,
                    "query": socket_data.get("query",""),
                    "data" : old_geo_with_latlong,
                    "tab_name" : "geographic",
                    "replica_data": replica_geo,
                    "company_id": company_id,
                    "socket_id" : each_socket_id,
                    "channel" : channel,
                    "query_details": socket_data.get("query_details",{})
                }
                socketIO.emit('platform_tab_data_bot', bot_data_dict)
                print ":::::::::::::: Emitting data to BOT ::::::::::::::",each_socket_id

            if channel in ["icp_prediction"]:
                try:
                    instant_ = deepcopy(socket_data)
                    data  = deepcopy(merged_address_list if merged_address_list else data_dict["geographic_address_data"])
                    country_dict,region_dict,total_number_of_offices,total_number_of_countries = self.countryCountExtractor(data)
                    region_country_count_dict  = {
                        "country_count_dict":country_dict,
                        "region_count_dict":region_dict,
                        "total_offices_count":total_number_of_offices,
                        "total_countries_count":total_number_of_countries
                    }
                    instant_["source_data"] = region_country_count_dict
                    instant_["source_name"] = "geography"
                except Exception as e:
                    print ("Error in Country Count!",traceback.format_exc(),e)
                self.gm_client.submit_job("icp_prediction_accumulator",json.dumps(instant_),background = True)
                print 'icp_prediction_accumulator-------------->>>>'
            
            if channel not in ["SFB","sfb_online"] :
                if data_status  :
                    platform_data = {
                        'geographic_presence_data':  {
                            "company_data" : deepcopy(old_geo_with_latlong),
                        },
                        "replica" : {
                            "company_data": replica_geo,
                            "company_name" : company_name
                        },
                        "company_name": company_name,
                        "crawled_timestamp" : timestamp,
                        "source_name" : "kable",
                        "sId" : each_socket_id,
                        "company_id": company_id
                    }
                    if platform_data['geographic_presence_data']['company_data'].keys() == ['source_link']:
                        del platform_data['geographic_presence_data']['company_data']['source_link']
                    if platform_data['replica']['company_data'].keys() == ['source_link']:
                        del platform_data['replica']['company_data']['source_link']
                    if 'http://excel' in platform_data['geographic_presence_data']['company_data']['source_link']:
                        index = platform_data['geographic_presence_data']['company_data']['source_link'].index('http://excel')
                        del platform_data['geographic_presence_data']['company_data']['source_link'][index]
                    # if 'https://excel' in platform_data['geographic_presence_data']['company_data']['source_link']:
                    #     index = platform_data['geographic_presence_data']['company_data']['source_link'].index('https://excel')
                    #     del platform_data['geographic_presence_data']['company_data']['source_link'][index]
                else:
                    platform_data = {'geographic_presence_data': {}, "sId" : each_socket_id,"company_id": company_id}
                # print json.dumps(platform_data)
                data_for_opp = {
                    "company_dict": socket_data['company_data'][0],
                    "opportunity_page_data": socket_data.get("opportunity_page_data",{}),
                    "geography_data": deepcopy(old_geo_with_latlong),
                    "timestamp": socket_data["timestamp"],
                    "uId": socket_data["socket_id"],
                    }
                if socket_data.get("opportunity_page_call", False):
                    self.gm_client.submit_job("geography_insights", json.dumps(data_for_opp), background=True)
                    print "\tCall to geography insights worker for opportunity page."
                else:
                    platform_data["geographic_presence_data"]["company_data_v2"] = self.geo_insights_obj.get_company_locations(data_for_opp)
                    print "\tDATA PRESENT --->>", bool(old_geo_with_latlong)
                    socketIO.emit('tata_geographic_presence', platform_data)
                    print "::::::::::: Emitting data to PLATFORM ::::::::::::", each_socket_id
                if acmlr_endmost_call and not skip_call:
                    heatmap_dict = {
                        "timestamp": socket_data["timestamp"],
                        "socket_id": each_socket_id,
                        "query": socket_data["query"],
                        "data": old_geo_with_latlong,
                        "company_id": company_id,
                        "unique_id":each_socket_id+"_"+str(socket_data["timestamp"]),
                        "tab_name": "geographic",
                        "crawler_name": "geographic",
                        "company_data": data_dict["company_data"],
                        "channel" :channel,
                        "query_details": socket_data.get("query_details",{})
                    }
                    self.gm_client.submit_job('tata_heatmap_accumulator',json.dumps(heatmap_dict), background=True)
                    print ":::::::::::::::: Call to HEATMAP :::::::::::::::::"
            

        if acmlr_endmost_call and not skip_call and company_id and channel == 'ui' :
            coverage_data= {'query':data_dict.get('query',''),'company_id': company_id,'company_name' :company_name, 'tab':'geography','data_status': data_status,'channel' : 'ui'}
            if data_dict.get('company_coverage',False) :
                coverage_data['channel'] ='coverage'
                coverage_data['source_file_name'] = data_dict.get("source_file_name","")
            self.gm_client.submit_job('tata_coverage_mongo_operations',json.dumps(coverage_data),background= True)
            print ":::::::::::::::: Call to COVERAGE ::::::::::::::::"

        return json.dumps({})

    def updateIndex(self,list_data,index_no,spliter):
        result=[]
        for each in list_data:
           if len(each.split(spliter)) > 1:
                each = each.split(spliter)
                each[1] = str(index_no)
                result.append(spliter.join(each))
                index_no += 1
        return result,index_no

    def getCrawledTimestamp(self, geo_dict, crawled_timestamp_dict):
        for source, source_val in geo_dict.items():
            if "_crawled_timestamp" in source:
                temp_source = source.split("_crawled_timestamp")[0]
                crawled_timestamp_dict[temp_source] = source_val

        for k, v in geo_dict.items():
            if "_crawled_timestamp" in k:
                del geo_dict[k]
        return crawled_timestamp_dict, geo_dict

    def countDataMerger(self,tmp_redis_data):
        merged_count = {}
        merge_data = {}
        for crawler,data in tmp_redis_data.items():
            if data.get("company_data",{}).get("CountryCodeWiseCount", {}):
                country_with_cities = data.get("company_data",{}).get("countryWiseCityCount", {})
                for country,cities in country_with_cities.items():
                    if country not in merge_data: merge_data[country] = []
                    merge_data[country].extend(cities)
        for country,cities  in merge_data.items():
            count = len(list(set(cities)))
            if count > 0 :merged_count[country] = count

        # print json.dumps(merged_count,indent = 4)
        return merged_count

    def GetCountryCount(self, old_geo_with_latlong, Count_data):
        old_geo_with_latlong_with_count = {}
        if 'source_link' in old_geo_with_latlong : old_geo_with_latlong_with_count["source_link"] = old_geo_with_latlong["source_link"]
        if 'crawled_timestamp' in old_geo_with_latlong : old_geo_with_latlong_with_count["crawled_timestamp"] = old_geo_with_latlong["crawled_timestamp"]
        try:
           for eachContinent, Countries_list in old_geo_with_latlong.iteritems():
                if eachContinent not in ["source_link","crawled_timestamp"]:
                    modified_data = []
                    for eachCountry in Countries_list:
                        if not eachCountry.get("actual_name",'') and not eachCountry.get("name",''):continue
                        eachCountry["name"] = eachCountry.get("actual_name",eachCountry.get("name",'other'))
                        eachCountry["continent"] = eachContinent
                        if eachCountry.get("code",'') in Count_data :
                            count =  Count_data[str(eachCountry["code"])]
                            if count > 0: eachCountry["name"] = eachCountry["name"] + " (" + str(count) + ")"
                        else : count = '0'
                        eachCountry["count"] = str(count)
                        modified_data.append(eachCountry)
                    old_geo_with_latlong_with_count[eachContinent] = modified_data
                        # bot_with_latlong.setdefault(eachContinent,[]).append(Countries_list)

        except Exception as e:
            print e
        return old_geo_with_latlong_with_count, {}

    def arrangeCountry(self, country_list):
        result = {}
        for each in country_list:
            try:
                continent = Country(each).continent.name
            except Exception:
                continent = 'other'
            if continent not in result : result[continent] = []
            if each not in result[continent] :result[continent].append(each)
        return result

    def mergeGeographyData(self, geo_json):
        final_json,replica_json = {},{}
        merged_countryWiseCityCount,merged_CountryCodeWiseCount ={},{}
        down_voted_country = []
        temp_country_list = []
        merged_source_links = []
        merged_address_list = {}
        try:
            for sk, sd in geo_json.items():
                # print "MERGING ",sk.upper(),"DATA"

                source_country_list = sd.get("country_list",{})
                for continent, country_list in source_country_list.items():
                    for country in country_list:
                        id_val, down_vote, net_result, upvote, org_country_name = self.getParameter(country)
                        if net_result > self.threshold :
                            if org_country_name not in down_voted_country and org_country_name not in temp_country_list:
                                if continent not in final_json :
                                    final_json[continent] = []
                                    replica_json[continent] = []
                                country_with_lat_long = deepcopy(self.country_lat_long_details.get(org_country_name,{}))
                                country_with_lat_long['actual_name']=country_with_lat_long.get('name','')
                                final_json[continent].append(country_with_lat_long)
                                replica_json[continent].append(country)
                                temp_country_list.append(org_country_name)
                        else :
                            down_voted_country.append(org_country_name)
                            if org_country_name in temp_country_list:
                                for each in [x for x in replica_json[continent] if x.startswith(org_country_name)]:
                                    final_json[continent].remove(each)
                                    replica_json[continent].remove(each)

                if sd.get('source_link',[]):
                    source_links = [each for each in sd.get('source_link',[]) if each not in merged_source_links]
                    merged_source_links.extend(source_links)

            for sk, sd in geo_json.items():
                address_data = {}
                source_data = sd.get('location_info',{}).get('countryWiseCityCount',{})
                for country_code,cities in source_data.items():
                    if country_code not in down_voted_country:
                        if country_code not in merged_countryWiseCityCount : merged_countryWiseCityCount[country_code] = []
                        address_data[country_code] = {each:[] for each in cities}
                        cities = [city for city in cities if city not in merged_countryWiseCityCount[country_code]]
                        merged_countryWiseCityCount[country_code].extend(cities)

                for country_code,cities in address_data.items():
                    if country_code not in merged_address_list: merged_address_list[country_code] = {}
                    for city,address_list in cities.items():
                        if city not in merged_address_list[country_code]: merged_address_list[country_code][city] = []
                        address_list = sd.get('location_info',{}).get('address_details',{}).get(country_code,{}).get(city,[])
                        if address_list:
                            address_list = [address for address in address_list if address not in merged_address_list[country_code][city]]
                            merged_address_list[country_code][city].extend(address_list)

        except:
           print traceback.format_exc()
        # print json.dumps(merged_address_list)
        merged_CountryCodeWiseCount = {key: len(value) for (key, value) in merged_countryWiseCityCount.items() if len(value) > 0}

        replica_json = self.replicaJson(replica_json)
        final_json["source_link"] = merged_source_links
        replica_json["source_link"] = merged_source_links

        return final_json,replica_json,merged_CountryCodeWiseCount,merged_address_list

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
            if continent == "source_link": continue
            for each in country_list:
                i+=1
                id_val,down_vote,net_result,upvote,source_name = "","","","",""

                try:
                    splitted_val = each.split("@#@")
                    data_val = splitted_val[0]
                    id_val = splitted_val[4].split(":")[-1]
                    down_vote = int(splitted_val[2].split(":")[-1])
                    net_result = int(splitted_val[3].split(":")[-1])
                    upvote = int(splitted_val[1].split(":")[-1])
                    if len(splitted_val) > 3 : source_name = splitted_val[4].split("_")[1]
                except:
                    continue
                # if source_name == 'kable':source_link = 'kable.com'
                # elif source_name == 'craft':source_link = 'craft.co'
                # else : source_link = ''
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

if __name__ == '__main__':
    print "Waiting for request..."
    GeographicSender().gm_worker.work()
