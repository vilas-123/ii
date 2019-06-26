import json
from copy import deepcopy
import traceback
import gearman
import re
from common.data_analyzer import DataAnalyzer
from common.update_sourcelink import SourceLink
from opportunity.geography_insights import GeoInsights
from incf.countryutils.datatypes import Country
from socketIO_client import SocketIO
socketIO = SocketIO('localhost', 9054, transports=['websocket'])

class GeographicSender(object):
    def __init__(self):
        self.threshold = -5
        self.data_analyzer_obj = DataAnalyzer()
        self.geo_insights_obj = GeoInsights()
        self.gm_worker = gearman.GearmanWorker(["localhost:4730"])
        self.gm_client = gearman.GearmanClient(["localhost:4730"])
        self.gm_worker.register_task("tata_geographic_sender", self.interface )
        self.country_lat_long_details = self.countryLatLongDetails()
        with open('./propensity/data/country_code_mapped.json','r') as js:
            self.country_dict_mapped = json.load(js)['country_code']
        with open('./geographic/tata_region_mapping.json','r') as rg:
            self.region_mapping_dict = json.load(rg)
        self.country_city_alternative = self.getCountryCityAlternative()


    def log_traceback(self,ex):
        alert = {
            "alert": " :: GEOGRAPHIC SENDER ERROR :: ",
            "recipients" : ["vishwvir@lightinfosys.com"]
        }
        print "ERROR :",ex
        alert["alert"] = alert["alert"] + "".join(ex)
        self.gm_client.submit_job("alert_about_issues", json.dumps(alert), background= True)

    def receptionist(self,instant,diary):
        diary["data_changed"] = {}
        diary["timestamp"] = instant["timestamp"]
        diary["company_id"] = instant["company_id"]
        diary["company_name"] = instant["company_name"]
        diary["reverse_priority"] = instant["sources"]
        diary["relevancy_checked"] = instant["relevancy_checked"]
        diary["accumulator_endmost"] = instant.get('endmost', False)
        diary["receiver_to_sender"] = instant.get('receiver_to_sender_call', False)
        diary["skip_receiver_to_sender"] = instant.get('skip_receiver_to_sender_call', False)
        diary["mongo_status"] = instant["mongo_status"]
        diary["crawled_timestamp_dict"] = {}

    def storeInRedis(self,diary):
        try:
            data_to_redis = {
                "module_name" : "geographic",
                "operation" : "storeTabData",
                "company_id": diary["company_id"],
                "company_data": diary["geo_data"],
                "replica" : diary["geo_replica"],
                "crawled_timestamp_dict" : diary["crawled_timestamp_dict"],
                "geo_address_data" : diary["merged_address"],
            }
            redis_data = json.loads(self.gm_client.submit_job('redis_writer', json.dumps(data_to_redis),background = False).result)
            if redis_data:
                print ("SAVED IN REDIS")
            else:
                print ("FAILED TO SAVE IN REDIS")
        except Exception as e:
            self.log_traceback(traceback.format_exc())

    def storeInMongo(self,diary):
        try:
            for source, data in diary["geo_raw"].items():
                data_to_mongo = {
                    "operation" : "storeCompanyData",
                    "collection_name" : "tata_geographic_collection",
                    "company_id" : diary["company_id"],
                    "company_name" : diary["company_name"],
                    "crawled_timestamp": diary["timestamp"],
                    "source_name" : source,
                    "source_link": data["source_link"],
                    "company_data" : data["country_list"],
                    "location_info" : data["location_info"],
                    "relevancy_checked": diary["relevancy_checked"],

                }
                stored_data = json.loads(self.gm_client.submit_job('mongo_writer', json.dumps(data_to_mongo),background = False).result)
                if stored_data:
                    print ("SAVED IN MONGO")
                else:
                    print ("FAILED TO SAVE IN MONGO")
        except Exception:
            self.log_traceback(traceback.format_exc())

    def getParameter(self,return_key):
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

    def mongoToCrawlFrmt(self,stored_data):
        geo_json = {}
        try:
            for data in stored_data:
                crawler = data["source_name"]
                geo_json[crawler] = {}
                geo_json[crawler]["source_link"] = data["source_link"]
                geo_json[crawler]["location_info"] = data["location_info"]
                geo_json[crawler]["country_list"] = data["company_data"]
        except Exception:
            self.log_traceback(traceback.format_exc())
        return geo_json

    def mongo_crawler_interface(self,instant,diary):                   #old receiver functionality
        try:
            if diary["mongo_status"]:
                try:
                    stored_data = json.loads(self.gm_client.submit_job('mongo_reader', json.dumps({
                        "operation":"getCompanyData",
                        "company_id": diary["company_id"],
                        "collection_name":"tata_geographic_collection"}),background = False).result)
                    if stored_data:
                        diary["stored_data"] = stored_data
                except Exception as e:
                    self.log_traceback(traceback.format_exc())

            if diary["receiver_to_sender"]:
                diary["geo_raw"]= self.mongoToCrawlFrmt(diary["stored_data"])
                map(lambda d: diary["crawled_timestamp_dict"].update({d["source_name"]:d["crawled_timestamp"]}), diary["stored_data"] )
            else:
                diary["geo_raw"] = self.crawlFrmt(instant,diary)
                map(lambda (k,v): diary["crawled_timestamp_dict"].update({k:v.get('crawled_timestamp',diary["timestamp"])}), diary["geo_raw"].items())
        except Exception:
            self.log_traceback(traceback.format_exc())

    def crawlFrmt(self,instant,diary):
        geo_json = instant["module_data"]
        geo_json = self.CityFilter(geo_json)
        stored_data = self.mongoToCrawlFrmt(diary["stored_data"])
        geo_json, diary["data_changed"] = self.data_analyzer_obj.recentGeoAnalyzer(stored_data, geo_json, "geographic")
        # print diary["data_changed"]
        geo_json = self.changeGeoData(geo_json,diary)
        return geo_json

    def countryLatLongDetails(self):
        country_lat_long_details = {}
        with open("helper/country_data.json", "r") as rj:
            country_data = json.load(rj)
            for each in country_data:
                country_lat_long_details[each['code']] = each
        return country_lat_long_details

    def CityFilter(self,geo_json):
        result={}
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
        return result

    def getAlteranativesName(self,code,search_city):
       # city_name = self.getAlteranativesName('IN','bangalore')
       try:
           country_city_alternative = self.country_city_alternative.get(code,[])
           result = [each_city for each_city in country_city_alternative if search_city in [alternatives.lower() for alternatives in each_city.split(',')]]
           if result : result = result[0].split(',')[-1].lower()
           else : result = search_city
       except Exception as e:
           print "Error: AlteranativesName"
           result = search_city

       return result
    def getCountryCityAlternative(self):
        country_city_alternative = {}
        try:
            mongo_status = json.loads(self.gm_client.submit_job('mongo_reader', json.dumps({
                "operation":"getCountryCityRegion",
                "search_key":"city_alternative_name",
                "country_code":""}),background = False).result)
            if mongo_status:
                country_city_alternative = mongo_status.get('city_alternative_name',{})
        except Exception as e:
           print ("Error in CountryCount",traceback.format_exc(),e)
        return country_city_alternative

    def changeGeoData(self, geo_json, diary):
        """
        This function takes the country_list key whose value is a list
        and converts it to a dictionary for each crawler
        """
        timestamp = diary["timestamp"]
        for crawler_name, crawler_data in geo_json.items():
            if 'new_country_list' not in crawler_data :
                sv = self.arrangeCountry(crawler_data.get("country_list",[]))
                geo_json[crawler_name]["country_list"] = self.geographicConversion(sv,timestamp,crawler_name)
            else :
                spliter = '_'+crawler_name+'_'
                sv = self.arrangeCountry(crawler_data.get("new_country_list",[]))
                geo_json[crawler_name]["new_country_list"] = self.geographicConversion(sv,timestamp,crawler_name)
                index_no = []
                for region,val_list in geo_json[crawler_name]["country_list"].items():
                    temp = val_list[-1].split(spliter)
                    if len(temp) > 1: index_no.append(int(temp[1]))

                index_no = max(index_no)+1 if index_no else 1
                for region,val_list in geo_json[crawler_name]["new_country_list"].items():
                    val_list, index_no = self.updateIndex(val_list,index_no,spliter)
                    if region not in geo_json[crawler_name]["country_list"]:
                        geo_json[crawler_name]["country_list"][region]= val_list
                    else :geo_json[crawler_name]["country_list"][region].extend(val_list)

        return geo_json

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

    def updateIndex(self,list_data,index_no,spliter):
        result=[]
        for each in list_data:
           if len(each.split(spliter)) > 1:
                each = each.split(spliter)
                each[1] = str(index_no)
                result.append(spliter.join(each))
                index_no += 1
        return result,index_no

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

    def mergeGeographyData(self, geo_json):
        final_json,replica_json = {},{}
        merged_countryWiseCityCount,merged_CountryCodeWiseCount ={},{}
        down_voted_country = []
        temp_country_list = []
        merged_source_links = []
        merged_address = {}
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
                                country_with_lat_long['actual_name']= country_with_lat_long.get('name','')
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
                    if country_code not in merged_address: merged_address[country_code] = {}
                    for city,address_list in cities.items():
                        if city not in merged_address[country_code]: merged_address[country_code][city] = []
                        address_list = sd.get('location_info',{}).get('address_details',{}).get(country_code,{}).get(city,[])
                        if address_list:
                            address_list = [address for address in address_list if address not in merged_address[country_code][city]]
                            merged_address[country_code][city].extend(address_list)

        except:
           print traceback.format_exc()
        # print json.dumps(merged_address)
        merged_CountryCodeWiseCount = {key: len(value) for (key, value) in merged_countryWiseCityCount.items() if len(value) > 0}

        replica_json = self.replicaJson(replica_json)
        final_json["source_link"] = merged_source_links
        replica_json["source_link"] = merged_source_links

        return final_json,replica_json,merged_CountryCodeWiseCount,merged_address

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

    def post_office(self,diary,instant):
        print "DATA STATUS :",diary["data_status"]
        for each_instant in instant["response_to"]:
            print "CHANNEL : ", each_instant["channel"]
            try:
                self.post_man_ui(instant, diary,each_instant)
            except Exception as e:
                self.log_traceback(traceback.format_exc())

    def post_man_ui(self,instant, diary,each_instant):
        if not diary["skip_receiver_to_sender"]:
            if each_instant["channel"] in ["icp_prediction"]:
                try:
                    instant_ = deepcopy(each_instant)
                    data  = deepcopy(diary["merged_address"])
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

            elif each_instant["channel"] not in ["SFB","sfb_online"] :
                ppt_geo_data = {}
                for continent, country_list in diary["geo_data"].items():
                    if continent not in ["source_link","crawled_timestamp"]:
                        ppt_geo_data[continent] = [each.get('code','') for each in country_list if each.get('code','')]
                    else:
                        ppt_geo_data[continent] = country_list   #source_link
                data_for_ppt = {
                    "data" : ppt_geo_data,
                    "company_data": each_instant["company_data"],
                    "tab_label" : "geographic",
                    "channel" : each_instant["channel"],
                    "feedback_flag": False,
                    "update_flag": any(diary["data_changed"].values()),
                    "grouped_socket_id":dict(map(lambda d: (d["socket_id"],d),instant["response_to"]))
                }
                diary["ppt_call_sent"] = True
                self.gm_client.submit_job("tata_ppt", json.dumps(data_for_ppt), background= True)
                print "Called PPT Worker ......"

                if diary["data_status"]:
                    platform_data = {
                        'geographic_presence_data':  {
                            "company_data" : deepcopy(diary["geo_data"]),
                        },
                        "replica" : {
                            "company_data": diary["geo_replica"],
                            "company_name" : diary["company_name"]
                        },
                        "company_name": diary["company_name"],
                        "crawled_timestamp" : each_instant["timestamp"],
                        "sId" : each_instant["socket_id"],
                        "company_id": diary["company_id"]
                    }
                    if platform_data['geographic_presence_data']['company_data'].keys() == ['source_link']:
                        del platform_data['geographic_presence_data']['company_data']['source_link']
                    if platform_data['replica']['company_data'].keys() == ['source_link']:
                        del platform_data['replica']['company_data']['source_link']
                    if 'http://excel' in platform_data['geographic_presence_data']['company_data']['source_link']:
                        index = platform_data['geographic_presence_data']['company_data']['source_link'].index('http://excel')
                        del platform_data['geographic_presence_data']['company_data']['source_link'][index]
                else:
                    platform_data = {'geographic_presence_data': {}, "sId" : each_instant["socket_id"],"company_id": diary["company_id"]}


                data_for_opp = {
                    "company_dict": each_instant["company_data"][0],
                    "redirect_page_data": each_instant.get("redirect_page_data",{}),
                    "geography_data": deepcopy(diary["geo_data"]),
                    "timestamp": each_instant["timestamp"],
                    "uId": each_instant["socket_id"],
                    }
                if each_instant.get("redirect_page_name", "") == "opportunity_page":
                    self.gm_client.submit_job("geography_insights", json.dumps(data_for_opp), background=True)
                    print "\tCall to geography insights worker for opportunity page."
                elif each_instant.get("redirect_page_name", "") == "propensity_page":
                    platform_data["geographic_presence_data"]["company_data_v2"] = self.geo_insights_obj.get_company_locations(data_for_opp)
                    platform_data["account_id"] = each_instant["company_data"][0].get("SFAccounts_Id","") if each_instant.get("company_data",[]) else ""
                    platform_data = json.loads(self.gm_client.submit_job('mongo_reader', json.dumps({
                        "operation":"getPropensityDataRequests",
                        "account_id": each_instant["company_data"][0].get("SFAccounts_Id",""),
                        "email_id": each_instant.get("email_id",""),
                        "user_type": each_instant.get("user_type",""),
                        "widget_key": "geographic_presence",
                        "data_dict": platform_data,
                        }),background=False).result)
                    socketIO.emit('tata_geographic_presence', platform_data)
                    print "######## Data emitted to propensity page #########"
                else:
                    platform_data["geographic_presence_data"]["company_data_v2"] = self.geo_insights_obj.get_company_locations(data_for_opp)
                    socketIO.emit('tata_geographic_presence', platform_data)
                    print "Socket Emitted On Platfrom ..."

                heatmap_dict = {
                    "timestamp": each_instant["timestamp"],
                    "socket_id": each_instant["socket_id"],
                    "query": each_instant["query"],
                    "data": diary["geo_data"],
                    "company_id":diary["company_id"],
                    "unique_id": each_instant["unique_id"],
                    "tab_name": "geographic",
                    "crawler_name": "geographic",
                    "company_data": each_instant["company_data"],
                    "channel" :each_instant["channel"],
                    "query_details": each_instant.get("query_details",{})
                }
                self.gm_client.submit_job('tata_heatmap_accumulator',json.dumps(heatmap_dict), background=True)
                print ":::::::::::::::: Call to HEATMAP :::::::::::::::::"
                
                coverage_data= {
                    "query":each_instant.get('query',''),
                    "company_id": diary["company_id"],
                    "company_name" :diary["company_name"],
                    "tab":"geography",
                    "data_status": diary["data_status"],
                    "channel" : each_instant["channel"],
                    'source_file_name': each_instant.get("source_file_name","") ,
                    'sfdc_id':each_instant['company_data'][0].get('SFAccounts_Id', ''),
                    'sfdc_name':each_instant['company_data'][0].get('SFAccounts_Name', ''),
                    'user_id': each_instant.get('user_id', ''),
                    'email_id': each_instant.get('email_id', ''),
                    'coverage_unique_id':each_instant.get('coverage_unique_id', '')
                    }
                print json.dumps(coverage_data,indent=4)
                # if each_instant.get('company_coverage',False) :
                #     coverage_data['channel'] ='coverage'
                #     coverage_data['source_file_name'] = each_instant.get("source_file_name","")
                self.gm_client.submit_job('tata_coverage_mongo_operations',json.dumps(coverage_data),background= True)
                print ":::::::::::::::: Call to COVERAGE ::::::::::::::::"

    def interface(self,_,g_obj):
        print "call received ......"
        instant =  json.loads(g_obj.data)
        diary = {}
        try:
            self.receptionist(instant,diary)
            if not instant["redis_data"]:
                diary["stored_data"] = {}
                diary["replica_json"] = {}
                self.mongo_crawler_interface(instant,diary)
                diary["geo_data"],diary["geo_replica"],diary["count_data"],diary["merged_address"] = self.mergeGeographyData(diary["geo_raw"])
                if diary["count_data"]: diary["geo_data"], diary["count_data"] = self.GetCountryCount(diary["geo_data"], diary["count_data"])
                if diary["geo_data"].get('source_link',[]) :
                    diary["geo_data"]['source_link'] = [SourceLink(link) for link in diary["geo_data"]['source_link']]
                if diary["accumulator_endmost"]:
                    self.storeInMongo(diary)
                self.storeInRedis(diary)
            else:
                diary["geo_data"] = instant["redis_data"]["company_data"]
                diary["geo_replica"] = instant["redis_data"]["replica"]
                diary["merged_address"] = instant["redis_data"]["geo_address_data"]

            diary["data_status"] = True if diary["geo_data"] and any(len(val)>0 for k, val in diary["geo_data"].iteritems()) else False
        except Exception:
            self.log_traceback(traceback.format_exc())
        self.post_office(diary,instant)
        print "DONE WITH THE JOB"
        return ""




if __name__ == '__main__':
    print "Waiting for request..."
    GeographicSender().gm_worker.work()
