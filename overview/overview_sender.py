import json
import re
import gearman
import regex
import traceback
from copy import deepcopy
from unidecode import unidecode
from socketIO_client import SocketIO
from common.data_analyzer import DataAnalyzer
from common.update_sourcelink import SourceLink
from common.mongo_get_store import MongoGetStore
from common.platform_redis import PlatfromCacheDb
from tatabot.telegram_alarm.telegram_alarm import TelegramAlarm
socketIO = SocketIO('localhost', 9054, transports=['websocket'])

class OverviewSender(object):

    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        self.threshold = -5
        self.cache_obj = PlatfromCacheDb()
        self.mongo_obj = MongoGetStore()
        self.data_analyzer_obj = DataAnalyzer()
        self.gm_worker = gearman.GearmanWorker([str(self.config["gearmanip"])+":"+str(self.config["gearmanport"])])
        self.gm_client = gearman.GearmanClient([str(self.config["gearmanip"])+":" + str(self.config["gearmanport"])])
        self.gm_worker.register_task("tata_overview_sender", self.overviewSender)
        self.telegram_alarm = TelegramAlarm()
        self.overview_json_format = json.load(open("./overview/overview.json", "r"))
        self.country_syn = self.getCountrySyn()
        self.city_syn = self.getCitySyn()
        with open('./geographic/tata_region_mapping.json','r') as rg:self.region_mapping_dict = json.load(rg)

    def telegramAlert(self, error):
        error_dict = {"worker_name": "tata_overview_sender", "error_desc": str(error)}
        if self.config["production_server"]:
            self.telegram_alarm.telegramAlert(error_dict)

    def source_link(self,link):
        try:
            if link and not re.search(r'^(http|https)://', link, flags=0):
                link = 'http://' + link
        except Exception:
            print "ERROR in peopleSender", traceback.format_exc()
        return link

    def overviewSender(self, gjob, gdata):
        print "call received ..."
        instant = json.loads(gdata.data)
        timestamp = instant["timestamp"]
        skip_receiver_to_sender = instant.get("skip_receiver_to_sender", False)
        overview_dict = deepcopy(instant["data"])
        bypass_crawler = instant.get("receiver_to_sender", False)
        data_status = False
        ppt_found_flag = instant.get("ppt_found", False)
        acmlr_endmost_call = instant.get("endmost", False)
        company_data = instant["company_data"]
        socket_id = instant.get("socket_id")
        grouped_socket_id = instant.get('grouped_socket_id',{socket_id:instant})
        relevancy_checked = instant["relevancy_checked"]
        #socket_id = instant["socket_id"]
        company_name, company_id = "", ""
        crawled_timestamp_dict, source_crawled_status = {}, {}
        feedback_flag = instant.get("feedback_flag", False)
        update_flag = False
        overview_json = {}
        if feedback_flag: ppt_found_flag = False
        if company_data:
            company_name = company_data[0]["company_name"]
            company_id = company_data[0]["id"]

        try:
            if not instant["redis_data"]:
                try:
                    #need change for timestamp
                    crawled_timestamp_dict, overview_dict = self.getCrawledTimestamp(overview_dict, crawled_timestamp_dict)
                    # add condition for mongo data
                    if acmlr_endmost_call and not skip_receiver_to_sender:
                        overview_dict = self.data_conversion_overview(overview_dict, company_name, timestamp)
                        overview_dict, source_crawled_status,data_change = self.data_analyzer_obj.overviewAnalyzer(instant["stored_data"], overview_dict)
                        if any(data_change):update_flag = True

                    overview_json, replica_json, mongo_json = self.merge_overview(overview_dict)

                    if acmlr_endmost_call and not skip_receiver_to_sender and not instant.get("receiver_to_accumulator",False):
                        for data_key, data_val in mongo_json.items():
                            crawled_timestamp_dict[data_key] = timestamp
                            self.mongo_obj.storeCompanyData({"crawled_timestamp": timestamp, "collection_name": self.config["overview_collection"],
                                                             "company_name": company_name, "company_id": company_id,
                                                             "company_data": data_val, "source_name": data_key,
                                                             "relevancy_checked":relevancy_checked})

                    source_link_list = overview_json.get('source_link', [])
                    if source_link_list: overview_json['source_link'] = [self.source_link(link) for link in source_link_list if link]
                    if acmlr_endmost_call and not skip_receiver_to_sender and not instant.get("receiver_to_accumulator",False):
                        self.cache_obj.storeTabData("overview", company_id, overview_json, replica_json, crawled_timestamp_dict)
                except Exception as er1:
                    print "Exception in overview merging", er1
                    self.telegramAlert(er1)

            else:
                overview_json = instant["redis_data"]["company_data"]
                replica_json = instant["redis_data"]["replica"]
                company_id = instant["redis_data"]["company_id"]

        except Exception as e:
            print "Exception in overview sender", e
            self.telegramAlert(e)
        if not self.config["source_link"]:
            print "Removing source link"
            overview_json['source_link'] = []
        if overview_json.get('source_link',[]) : overview_json['source_link'] = [SourceLink(link) for link in overview_json['source_link']]
        if overview_json.get('overview',{}).get('website',''):overview_json['overview']['website'] = SourceLink(overview_json['overview']['website'])
        try:
            if "overview" in overview_json and "description" in overview_json["overview"] and overview_json["overview"]["description"]:
                tag_overview = overview_json["overview"]["description"]
                overview_json["overview"]["description"] = re.sub('<br>', '', tag_overview)

                if "summarized_description" in overview_json["overview"]:
                    tag_description = overview_json["overview"]["summarized_description"]
                    overview_json["overview"]["summarized_description"] = re.sub('<br>', '', tag_description)

        except Exception as e:
            print "Exception in overview_tag", e

        if (acmlr_endmost_call or bypass_crawler) and not skip_receiver_to_sender:
            if not ppt_found_flag and not "ppt_flag" in instant:
                overview_to_ppt = deepcopy(overview_json)
                if not ("overview" in overview_json and (overview_json["overview"] and any(value for value in overview_json["overview"].values()))):
                    overview_to_ppt = {}
                data_for_ppt = {
                        "data" : overview_to_ppt,
                        "company_data": instant.get("company_data",[]),
                        "ppt_name" : instant["timestamp"],
                        "tab_label" : "overview",
                        "channel" : instant["channel"],
                        "socket_id" : instant["socket_id"],
                        "grouped_socket_id":grouped_socket_id,
                        "update_flag": update_flag
                }
                print "::::::::::CALL TO PPT WORKER:::::::::::"
                self.gm_client.submit_job("tata_ppt", json.dumps(data_for_ppt), background= True)

        if (acmlr_endmost_call or bypass_crawler):
            for each_socket_id,socket_data in grouped_socket_id.items():
                if instant["channel"] in ["ui"]:
                    new_instant = {
                        "company_data": overview_json,
                        "replica": {"company_data": replica_json,
                                    "company_name": company_name},
                        "company_name": company_name,
                        "crawled_timestamp": socket_data["timestamp"],
                        "source_name": "kable",
                        "sId": each_socket_id,
                        "company_id": company_id
                        }
                    print "call sent on platform ........"
                    socketIO.emit('tata_overview', new_instant)

                    heatmap_dict = {
                        "timestamp": instant["timestamp"],
                        "socket_id": each_socket_id,
                        "query": instant["query"],
                        "data": overview_json,
                        "company_id": company_id,
                        "unique_id": instant["socket_id"]+"_"+str(instant["timestamp"]),
                        "tab_name": "overview",
                        "crawler_name": "overview",
                        "company_data": instant["company_data"],
                        "channel": socket_data["channel"],
                        "query_details": socket_data.get("query_details", {}),
                        "company_coverage" : instant.get('company_coverage',False),
                        'source_file_name' : instant.get("source_file_name","")
                        }
                    self.gm_client.submit_job('tata_heatmap_accumulator', json.dumps(heatmap_dict), background=True)
                    print 'data sent to heatmap'

                if instant["channel"] in ["icp_prediction"]:
                    instant_ = dict(instant)
                    try:
                        headquarters,region_name = self.getHeadquarterByCountryAndCity(overview_json)
                        overview_dict = {
                            "class":overview_json.get("overview",{}).get("class",""),
                            "industry" : overview_json.get("overview",{}).get("industry_type",""),
                            "account_rtm": overview_json.get("overview",{}).get("account_rtm",""),
                            "employees": overview_json.get("overview",{}).get("employees",""),
                            "hq_region" : region_name,
                            "hq_country" : headquarters
                            }
                        additional_args = dict(filter(lambda x:x[0] not in overview_dict.keys() and x[1], overview_json.get("overview",{}).items()))
                        if additional_args: overview_dict.update(additional_args)
                        instant_["source_data"] = overview_dict
                        instant_["source_name"] = "overview"
                        self.gm_client.submit_job("icp_prediction_accumulator",json.dumps(instant_),background = True)
                        print 'icp_prediction_accumulator'
                    except Exception:
                        print traceback.format_exc()
            
            if instant["channel"] in ["ui","excel_interface"]:
                if "overview" in overview_json and (overview_json["overview"] and any(value for value in overview_json["overview"].values())):
                    data_status = True
                coverage_data = {
                    'query': instant.get('query', ''),
                    'company_id': company_id,
                    "company_name": company_name,
                    'tab': 'overview',
                    'data_status': data_status,
                    'channel': instant["channel"],
                    'source_file_name': instant.get("source_file_name", ""),
                    'sfdc_id':instant['company_data'][0].get('SFAccounts_Id', ''),
                    'sfdc_name':instant['company_data'][0].get('SFAccounts_Name', ''),
                    'user_id': instant.get('user_id', ''),
                    'email_id': instant.get('email_id', ''),
                    'coverage_unique_id':instant.get('coverage_unique_id', '')
                    }
                print json.dumps(coverage_data,indent=4)
                # if instant.get('company_coverage', False):
                #     coverage_data['channel'] = 'coverage'
                #     coverage_data['source_file_name'] = instant.get("source_file_name", "")
                self.gm_client.submit_job('tata_coverage_mongo_operations', json.dumps(coverage_data), background=True)


            if source_crawled_status and not instant.get("receiver_to_accumulator",False) : self.storeBlankInMongo(instant, source_crawled_status)

        return json.dumps({})

    def getCrawledTimestamp(self, overview_dict, crawled_timestamp_dict):
        return_dict = deepcopy(overview_dict)
        for source, source_val in overview_dict.items():
            if "crawled_timestamp" in source_val:
                # temp_source = source.split("_crawled_timestamp")[0]
                crawled_timestamp_dict[source] = source_val["crawled_timestamp"]

        for k in overview_dict:
            if "crawled_timestamp" in overview_dict[k]:
                del return_dict[k]["crawled_timestamp"]
        return crawled_timestamp_dict, return_dict

    def data_conversion_overview(self, total_data, mongo_company_name, timestamp):
        try:
            if "." in str(timestamp) :
                timestamp = "_".join(str(timestamp).split("."))

            i = 0
            for data_key, old_data in total_data.items():
                if old_data and isinstance(old_data, dict):
                    for k, v in old_data['overview'].items():
                        i += 1
                        del old_data['overview'][k]
                        k = k+"@#@upvote:0@#@downvote:0@#@net_result:0@#@id:"+str(timestamp)+"_"+str(data_key)+"_"+str(i)
                        total_data[data_key]['overview'][k] = v
        except Exception:
            print traceback.format_exc()
        return total_data

    def merge_overview(self, total_data):
        overview_json, replica_json, return_dict = {}, {}, {}
        mongo_json = {}
        overview_json = deepcopy(self.overview_json_format)
        replica_json = deepcopy(self.overview_json_format)

        sort_dict = {}

        for key, value in total_data.items():
            mongo_json[key] = deepcopy(self.overview_json_format)
            found_keys = []
            sort_dict[key] = {}
            if value.get('overview', {}):
                fixed_keys = value['overview'].keys()
                cleaned_keys = [re.sub(r"@#@upvote.*$", "", each) for each in fixed_keys]
                if set(cleaned_keys) & set(overview_json["overview"]):
                    found_keys = list(set(cleaned_keys) & set(overview_json["overview"]))

                for each_key in found_keys:
                    val_key = fixed_keys[cleaned_keys.index(each_key)]
                    if value['overview'][val_key]:
                        sort_dict[key][val_key] = value['overview'][val_key]
            for each in list(set(mongo_json[key]) & set(value)):
                mongo_json[key][each] = value[each]

        return_dict = self.sort_overview(sort_dict)

        overview_json["source_link"] = []
        replica_json["source_link"] = []

        for info_key, info in return_dict.items():
            if info and info_key not in ["summarized_description"]:

                if info_key == "description":
                    for each in sort_dict[info["source"]]:
                        if "summarized_description" in each:
                            overview_json["overview"]["summarized_description"] = sort_dict[info["source"]][each]

                overview_json["overview"][info_key] = sort_dict[info["source"]][info["key"]]
                replica_json["overview"][info_key] = info["element_dict"]
                if not (set(total_data[info["source"]]["source_link"]) & set(overview_json["source_link"])):
                    overview_json["source_link"].extend(total_data[info["source"]]["source_link"])
                    replica_json["source_link"].extend(total_data[info["source"]]["source_link"])
        overview_json["overview"] = {k:v for k, v in overview_json["overview"].items() if v}
        return overview_json, replica_json, mongo_json

    def sort_overview(self, sort_dict):
        source_priority = ['wikipedia', 'pivotal', 'economics_times', 'iv', 'ask_search', 'bloomberg', 'reuters', 'zaubacorp','sfdc','kable']
        source_dict = {}
        tmp_dct = {}
        return_dict = {}
        return_key = ""
        source_name = ""
        id_val = ""
        down_vote = ""
        net_result = ""
        upvote = ""

        for each_source in sort_dict:
            source_dict[each_source] = sort_dict[each_source].keys()

        for each_source in source_dict:
            for k in source_dict[each_source]:
                try:
                    net_result = k.split("@#@")[3].split(":")[-1]
                    key_feature = k.split("@#@")[0]
                    if key_feature not in tmp_dct:
                        tmp_dct[key_feature] = [(k, each_source)]
                    else:
                        tmp_dct[key_feature].append((k, each_source))
                except Exception:
                    print traceback.format_exc()

        if tmp_dct:
            for each in tmp_dct:
                return_dict[each] = {}
                return_key = sorted(tmp_dct[each], key=lambda x:(x[0].split("@#@")[3].split(":")[-1], source_priority.index(x[1])), reverse= True)[0]
                if return_key:
                    id_val, down_vote, net_result, upvote, source = self.getParameter(return_key)
                    if net_result > self.threshold:
                        element_dict = {  "id" : id_val,
                                        "downvote": down_vote,
                                        "net_result" : net_result,
                                        "upvote": upvote,
                                        "tab_name": "overview",
                                        "source_name": source,
                                        "source_link": ""
                                    }
                        return_dict[each]["key"] = return_key[0]
                        return_dict[each]["element_dict"] = element_dict
                        return_dict[each]["source"] = source
        return return_dict

    def getParameter(self, return_key):
        id_val = ""
        down_vote = ""
        net_result = ""
        upvote = ""
        source = return_key[1]
        return_key = return_key[0]
        try:
            splitted_val = return_key.split("@#@")
            id_val = splitted_val[4].split(":")[-1]
            down_vote = int(splitted_val[2].split(":")[-1])
            net_result = int(splitted_val[3].split(":")[-1])
            upvote = int(splitted_val[1].split(":")[-1])
        except Exception:
            print "ERROR in getParameter : ", traceback.format_exc()
        return id_val, down_vote, net_result, upvote, source

    def storeBlankInMongo(self, instant, source_crawled_status):
        for source_name, miss_value in source_crawled_status.items():
            self.mongo_obj.storeFinanceData({
                "tab_name": "overview",
                "company_id": instant["company_data"][0]['id'],
                "company_name": instant["company_data"][0]['company_name'],
                "missing_fields": miss_value,
                "source_name": source_name,
                "crawled_timestamp": str(instant["timestamp"])},
                "tata_crawler_failed_status")

    def getHeadquarterByCountryAndCity(self,overview_json):
        try:
            headquarters = overview_json.get("overview",{}).get("headquarter","")
            region_name = ""
            headquarters_=""
            if headquarters:
                 for country in list(set(regex.findall(r'\b('+'|'.join(self.country_syn.keys())+r')\b', headquarters, re.IGNORECASE))):
                     if isinstance(country, list) or isinstance(country, tuple) :
                         country = [x for x in country if x]
                         if country:country = country[0].lower()
                     if isinstance(country, str): country = country.lower()
                     country_key  = self.country_syn.get(country.lower()).split('|')[0]
                     if country_key and country is not None: headquarters_ = country
                     if headquarters_: break

                 if not headquarters_:
                     for country, all_cities in self.city_syn.items():
                         matched_city = list(set(regex.findall(r'\b('+'|'.join(all_cities)+r')\b', headquarters, re.IGNORECASE)))
                         if matched_city:matched_city = list(matched_city[0])
                         matched_city = filter(None, matched_city)
                         matched_city = matched_city[0] if matched_city else ""
                         if matched_city:
                             for country_name,country_code in self.country_syn.items():
                                 matched_country = list(set(regex.findall(r'\b('+country_code+r')\b', country, re.IGNORECASE)))
                                 if matched_country:
                                     headquarters_ = country_name
                                     break
                 if headquarters_:
                     region_value_list = self.region_mapping_dict.values()
                     region_key_list = self.region_mapping_dict.keys()
                     for each_list in region_value_list:
                          if headquarters_.lower() in each_list:
                             region_name = region_key_list[region_value_list.index(each_list)].lower()
                             break
            headquarters = headquarters_
            headquarters = str(unidecode(headquarters))
            region_name = str(unidecode(region_name))
        except Exception:
            print "Error in getHeadquarterByCountryAndCity",traceback.format_exc()
        return headquarters, region_name

    def getCountrySyn(self,):
        try:
            country_syn = self.mongo_obj.getCountryCityRegion('country_code_name_mapped')
            country_syn = country_syn.get('country_code_name_mapped',{})
            country_syn = {str(name):code for code,name in country_syn.iteritems()}
        except Exception as e:
            print "Error: country_syn",traceback.format_exc()
            country_syn={}
        return country_syn

    def getCitySyn(self,):
        try:
            city_syn = self.mongo_obj.getCountryCityRegion('country_city_mapped')
            city_syn = city_syn.get('country_city_mapped',{})
            city_syn = {code:data.get('all_cities',[]) for code,data in city_syn.iteritems()}
        except Exception as e:
            print "Error: country_syn",traceback.format_exc()
            city_syn={}
        return city_syn


if __name__ == '__main__':
    OverviewSender().gm_worker.work()
