import sys # sys.setdefaultencoding() does not exist, here!
reload(sys) # Reload does the trick!
sys.setdefaultencoding('UTF8')
import json
import pandas as pd
from nltk import ngrams
import re, os
from copy import deepcopy
import traceback
import gearman
import redis
from socketIO_client import SocketIO
from nltk.stem.porter import PorterStemmer
from common.platform_redis import PlatfromCacheDb
from heatmap.get_region import GetCountry
from tatabot.telegram_alarm.telegram_alarm import TelegramAlarm
from heatmap.sfdc_authentication import checkAccess
socketIO = SocketIO('localhost', 9054, transports=['websocket'])


class HeatmapSender(object):
    """docstring forHeatmapSender."""
    def __init__(self):
        with open("./heatmap/product_category_map.json") as json_file:
            self.product_category_map = json.load(json_file)
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        with open("./heatmap/playbook_link.json") as playbook_links:
            self.product_links = json.load(playbook_links)
        with open("./geographic/tata_region_mapping.json") as region_file:
            self.region_map = json.load(region_file)
        self.threshold = -1
        self.server_url = "localhost:7054/"
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=12)
        self.cache_obj = PlatfromCacheDb()
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["heatmap_sender"]), self.heatmapSender )
        self.porter_stemmer = PorterStemmer()
        self.telegram_alarm = TelegramAlarm()
        #self.heatmap_dict = {}
        self.get_contry_obj = GetCountry ()
        self.priority = ['product launches / infrastructure updates', 'geographic and infrastructure expansion', 'mergers and acquisitions / partnerships','financial highlights / strategic initiatives / investments', 'key executives update', 'news of the week', 'awards & recognition',  'organizational updates', 'other news']
        # self.icp_products_links = {"ETHERNET", "INTERNET", "GSIP", "MSS", "HOSTING", "UCAAS", "SD WAN", "MOVE", "MMX", "GVPN"}

    def telegramAlert(self,error):
        error_dict = {"worker_name" : str(self.worker_names["heatmap_sender"]), "error_desc" : str(error)}
        if self.config["production_server"] : self.telegram_alarm.telegramAlert(error_dict)

    def heatmapSender(self, gearman_job, gearman_data):
        try:
            overview_data = {}
            bot_data_dict = {}
            heatmap_json = {}
            cust_ref_data = {}
            recent_data = {}
            key_people_data = []
            geography_data = {}
            excel_data = []
            sfdc_data = []
            ict_data = []
            print "\n inside heatmapSender : "
            data_dict = json.loads(gearman_data.data)
            user_id = data_dict.get('user_id', 1)

            company_data = data_dict.get("company_data", [])
            # company_data = data_dict.get("company_data", {})
            socket_id = data_dict["socket_id"]
            company_name = company_data[0]["company_name"] if company_data else ""
            company_id = company_data[0]["id"] if company_data else ""
            update_flag = False
            if not data_dict.get("sfdc_flag", False):
                unique_id = data_dict["unique_id"]
                data_changed = []
                channel = data_dict["channel"]

                if data_dict.get("platform_redis_data", {}):
                    heatmap_json = data_dict["platform_redis_data"].get('company_data', {})
                else:
                    crawler_data = data_dict[unique_id]["data"]
                    if "heatmap_excel" in crawler_data:
                        excel_data = crawler_data.get("heatmap_excel",[])
                    if "heatmap_sfdc" in crawler_data:
                        sfdc_data = crawler_data.get("heatmap_sfdc",[])
                    if 'recent_development' in crawler_data:
                        recent_data = crawler_data.get('recent_development',{})
                    if 'overview' in crawler_data:
                        overview_data = crawler_data.get('overview',{})
                    if 'key_people' in crawler_data:
                        key_people_data = crawler_data.get('key_people', [])
                    if 'geographic' in crawler_data:
                        geography_data = crawler_data.get('geographic', {})
                    if 'ict' in crawler_data:
                        ict_data = crawler_data.get('ict', {})
                    if 'heatmap_receiver' in crawler_data:
                        heatmap_json = crawler_data.get('heatmap_receiver', {})

                    data = data_dict[unique_id].get("data", [])
                    # excel_data = data.get("excel_data",[])

    #                    company_data = data_dict.get("company_data", {})
                    crawled_timestamp_dict = {}
                    try:
                        crawled_timestamp_dict = self.getCrawledTimestamp(data_dict[unique_id], crawled_timestamp_dict)
                        heatmap_json = self.addKeyPeople(heatmap_json, excel_data, sfdc_data,key_people_data, company_id, channel)
                        heatmap_json = self.addNews(heatmap_json, recent_data)
                        heatmap_json = self.checkGeneralKeys(heatmap_json, overview_data,ict_data, geography_data)

                    except Exception as e:
                        print "Exception in Heatmap sender : ", traceback.format_exc()

                try:
                    data_to_send = {
                           "tab_name":"heatmap",
                           "product_name" : "",
                           "customer_name" : "",
                           "uId" : data_dict["socket_id"],
                           "selection_type":"",
                           "timestamp" : data_dict["timestamp"],
                           "query" : company_name,
                           "diary":{'ngrams':self.grams(company_name), 'specific':[], 'product_name': '', 'industry_name': '', 'customer_name': ''}
                         }

                    if data_dict.get("endmost", False):
                        print "=========>FINAL CALL"
                        print "sending job to product_customer"

                        try:
                            access_flag = checkAccess(user_id)
                            cust_ref_link = self.gm_client.submit_job(str(self.worker_names["product_customer"]), json.dumps(data_to_send))
                            cust_ref_data = json.loads(cust_ref_link.result)["data"]
                        except Exception:
                            print "Error in product_customer gearman call:\n", traceback.format_exc()
                        print "received response from product_customer"

                        if not data_dict.get('receiver_to_sender', False):

                            if heatmap_json and not "icp_products" in heatmap_json or not heatmap_json["icp_products"]:
                                data_to_icp = {"heatmap_data": heatmap_json, "region_wise_spread": geography_data}
                                try:
                                    icp_product_list = self.gm_client.submit_job("get_icp_product_list", json.dumps(data_to_icp))
                                    icp_product_list = json.loads(icp_product_list.result)
                                except Exception:
                                    icp_product_list = []
                                heatmap_json["icp_products"] = icp_product_list
                            heatmap_json = self.changeStructure(heatmap_json, cust_ref_data, recent_data)
                            self.cache_obj.storeTabData("heatmap", company_id, heatmap_json, heatmap_json, crawled_timestamp_dict)
                        print "ACCESS FLAG: ===>", access_flag
                        if not access_flag:
                            if "sfdc_analysis" in heatmap_json: del heatmap_json["sfdc_analysis"]
                            if "sfdc_snapshot" in heatmap_json: del heatmap_json["sfdc_snapshot"]
                        if access_flag and heatmap_json["sfdc_key_people"]["key_records"]:
                            heatmap_json["key_people"] = deepcopy(heatmap_json["sfdc_key_people"])
                        else:
                            heatmap_json["key_people"] = deepcopy(heatmap_json["tab_key_people"])
                        excel_suffix = "_" + ("key_people_sfdc" if access_flag else "key_people")
                        heatmap_json["key_people"]["excel_path"] = self.generateExcel(heatmap_json["key_people"]["key_records"],company_id,excel_suffix) if heatmap_json["key_people"]["key_records"] else ""
                        print "excel generated.."
                        del heatmap_json["sfdc_key_people"]
                        del heatmap_json["tab_key_people"]


                except Exception as e:
                    print traceback.format_exc()
                    print "Exception in heatmap", e
                    self.telegramAlert(e)


                bot_data_dict = {"timestamp": data_dict["timestamp"],
                    "socket_id": data_dict["socket_id"],
                    "query": data_dict.get("query",""),
                    "company_name": company_name,
                    "data": heatmap_json,
                    "company_id": company_id,
                    "tab_name": "heatmap",
                    "replica_data":heatmap_json,
                    "channel" : data_dict.get("channel",""),
                    "final_flag": data_dict.get("endmost",True),
                    "query_details": data_dict.get("query_details",{})}
                # print bot_data_dict

                if data_dict["channel"] in ["SFB","sfb_online"]:
                    if "ppt_flag" in data_dict:
                        socketIO.emit('platform_tab_data_bot', bot_data_dict)
                        print "emmited to bot"

                elif channel not in ["SFB","sfb_online"]:
                    if data_dict.get("endmost", False) and not data_dict.get('redis_call', False):
                        # data = bot_data_dict.get('data', {})
                        # bot_data_dict["data"] = heatmap_json
                        socketIO.emit('tata_heatmap', bot_data_dict)
                        # self.heatmap_dict = {}
                        print "Final Data sent to ui","\n","*"*20

                    elif data_dict.get("endmost", False) and data_dict.get('redis_call', False):
                        # data = bot_data_dict.get('data', {})
                        bot_data_dict["data"] = heatmap_json
                        socketIO.emit('tata_heatmap', bot_data_dict)
                        # self.heatmap_dict = {}
                        print "Reids Data sent to ui","\n","*"*20

                    elif not data_dict.get('redis_call', False):
                        # data = bot_data_dict.get('data', {})
                        if isinstance(heatmap_json.get("icp_products", []), list):
                            heatmap_json["icp_products"] = {}
                        bot_data_dict["data"] = {k:v for k,v in heatmap_json.items() if v}

                        socketIO.emit('tata_heatmap', bot_data_dict)
                        print "Data sent to ui"
                    # self.gm_client.submit_job('main_category_change',json.dumps({"selected_val":"Closed Lost"}))

            elif "sfdc_flag" in data_dict and data_dict["sfdc_flag"]:
                bot_data_dict = {
                    "socket_id": data_dict["socket_id"],
                    "data": data_dict.get("data",{}),
                    "company_id": data_dict.get("company_id",""),
                    # "company_id": company_id,
                    "tab_name": "heatmap"}
                if data_dict.get("channel","") not in ["SFB", "sfb_online"]:
                    socketIO.emit('tata_heatmap', bot_data_dict)
                else:
                    socketIO.emit('send_heatmap_filterdata', bot_data_dict)
                print "---> Data sent to UI"

            ppt_found_flag = data_dict.get("ppt_found", False)
            feedback_flag = data_dict.get("feedback_flag", False)
            if feedback_flag: ppt_found_flag = False
            if data_dict.get("endmost", True) and not ppt_found_flag and not "ppt_flag" in data_dict and not data_dict.get("sfdc_flag",False):
            # if data_dict.get("endmost", True) and not ppt_found_flag and not "ppt_flag" in data_dict:
                data_for_ppt = {
                    "data" : heatmap_json,
                    "company_data": data_dict.get("company_data", []),
                    "ppt_name" : data_dict.get("timestamp", ''),
                    "tab_label" : "heatmap",
                    "channel" :data_dict.get("channel", ''),
                    "socket_id" :data_dict.get("socket_id", ''),
                    "req_obj_kable" : data_dict.get("req_obj_kable", ''),
                    "req_obj_iv" : data_dict.get("req_obj_iv", ''),
                    "req_obj_discover" : data_dict.get("req_obj_discover", ''),
                    "feedback_flag" :  data_dict.get("feedback_flag", False),
                    "update_flag": update_flag,
                    "query_details": data_dict.get("query_details",{})
                }                              

                self.gm_client.submit_job("tata_ppt", json.dumps(data_for_ppt), background= True)
                print ("++++++++++++++++++++++++++++++++++ CALL SENT TO PPT ++++++++++++++++++++++++++++++++++ ")
            # import pdb; pdb.set_trace()
            # if data_dict.get("endmost", False):import pdb;pdb.set_trace()
            if data_dict.get("endmost", False) and company_id and  channel =='ui' :
                data_status=False
                data_status_check = {k:v for k,v in heatmap_json.items() if v}
                if len(data_status_check)== 1 and 'key_people' in data_status_check:
                    data_status_check = {k:v for k,v in data_status_check['key_people'].items() if v}
                if data_status_check : data_status = True
                # coverage_channel = 'ui'
                # if data_dict.get('company_coverage',False) : coverage_channel='coverage'
                # if data_dict.get('query','') : self.gm_client.submit_job('tata_coverage_mongo_operations', json.dumps({'query':data_dict.get('query',''),'company_id': data_dict.get("company_id",""),'company_name': company_name,'tab':'heatmap','data_status': data_status,'channel' : coverage_channel}), background= True)

                coverage_data= {'query':data_dict.get('query',''),'company_id': company_id,'company_name': company_name,'tab':'heatmap','data_status': data_status,'channel' :'ui'}
                if data_dict.get('company_coverage',False) :
                    coverage_data['channel'] ='coverage'
                    coverage_data['source_file_name'] = data_dict.get("source_file_name","tata_top_300_5_oct_2018")
                self.gm_client.submit_job('tata_coverage_mongo_operations',json.dumps(coverage_data),background= True)
		print "COVERAGE CALL SENT"

#            if data_dict.get("endmost", False) : self.heatmap_dict = {}

        except Exception as e:
            print "\n Error in heatmap main : ", traceback.format_exc()
            self.telegramAlert(e)
            # print "Response send\n\n",bot_data_dict,"*"*50,"\n\n"
        return json.dumps({})

    def checkGeneralKeys(self, heatmap_json, overview_data,ict_data, geography_data):
        hq = ""

        if not heatmap_json.get('hq_region',"") and overview_data:
            # hq = overview_data['overview']['headquarter']
            hq = overview_data['overview'].get('headquarter', "")

            if hq: hq = hq.split(",")[-1]
            elif overview_data['overview'].get("address",""):
                hq = overview_data['overview']["address"].split(",")[-1].split()[-1]
                if hq.isdigit():
                    hq = overview_data['overview']["address"].split(",")[-2].strip()
            country_found = self.get_contry_obj.get_country(hq)
            if hq.lower().strip() in self.region_map.keys():
                heatmap_json['hq_region'] = hq.title()

            else:

                for region,country  in self.region_map.items():
                    if hq.lower().strip() in country:
                        heatmap_json['hq_region'] = region.title()
                        break
                    elif country_found.lower() in country:
                        heatmap_json['hq_region'] = region.title()
                        break
                else:
                    heatmap_json['hq_region'] = country_found.title() if country_found else ""# else hq.title()

        if not heatmap_json.get('industry',"") and overview_data:
            heatmap_json['industry'] = overview_data['overview'].get('industry_type',"")
        if not heatmap_json.get('tier', ""):
            if ict_data:
                total_ict = 0
                ict_spent_list = ict_data.get('byFunction', [])
                for each in ict_spent_list:
                    total_ict = total_ict + float(str(each.get('y','0')).replace(',',""))

                if total_ict > 1900:
                    heatmap_json['tier'] = "Tier 1"
                else:
                    heatmap_json['tier'] = "Tier 2/3"
            elif not ict_data:
                heatmap_json['tier'] = ""


        if geography_data:
            # client_sites = geography_data["total_count"]
            # del geography_data["total_count"]
            del geography_data["source_link"]
            global_count, client_sites = 0, 0
            for each_region in geography_data.keys():
                global_count = global_count + len(geography_data[each_region])
                for each_city in geography_data[each_region]:
                    client_sites = client_sites + int(each_city.get("count", "1"))
            if not heatmap_json.get('client_sites',0):
                heatmap_json['client_sites'] = client_sites
            if not heatmap_json.get('global_footprint',0):
                heatmap_json['global_footprint'] = global_count
        return heatmap_json

    def grams(self,query):
        q_grams = {}
        words_num = len(query.split())
        g_limit = words_num + 1
        q_grams = dict(map(lambda grams: (grams,map(lambda ngram : " ".join(ngram),ngrams(query.split(), grams))),range(1,g_limit,1)))
        return q_grams

    def addkeys(self, product, shared_assets):
        link, link_type = "", ""
        if product in self.product_links:
            link = self.product_links[product]
            link_type = 'Go to Playbook'
        elif shared_assets:
            for each in shared_assets.values():
                if product in each:
                    link = each[product]
                    link_type = "Assets"
        return {'link':link,'link_type':link_type,'highlight':False}

    # def checkAssets(self, product, shared_assets):
    #     link, link_type = "",""
    #
    #     return {'link':link,'link_type':link_type,'highlight':False}

    def add_icp_dict(self,topic_list,icp_list, shared_assets):
        icp_dict = {}
        if icp_list:
            topic_list = list(set(sum([x.lower().split(' ') for x in topic_list],[])))
            icp_dict = dict((k.lower(), self.addkeys(k, shared_assets)) for k in icp_list)
            common = list(set(topic_list).intersection(set(icp_list)))
            for c in common:
                icp_list[c]['highlight']=True
        return icp_dict

    def changeStructure(self, heatmap_json, cust_ref_data, recent_data):
        shared_assets, current_intent = {}, []
        recv_category, recv_product = "", ""
        icp_list = heatmap_json.get("icp_products", [])
        if recent_data:
            current_intent = recent_data["intent_data"]['intent_data_graph'].keys()
        if heatmap_json:
            heatmap_json["current_intent"] = current_intent

        found_category = {}
        if cust_ref_data:
            if "Product / solution sub-category" in cust_ref_data[0]:
                recv_product = cust_ref_data[0]["Product / solution sub-category"]
            if "Product / solution category" in cust_ref_data[0]:
                recv_category = cust_ref_data[0]["Product / solution category"]
            recv_category = recv_category.strip()
            recv_product = re.sub(r'\(.*\)',"",recv_product)
            recv_product = re.sub(r'\-',',',recv_product)
            recv_category_list = map(lambda x:x.strip().title(),recv_category.split(','))
            recv_product_list = map(lambda x:x.strip().title(),recv_product.split(','))
            shared_assets[recv_category] = {}
            final_product_list = set(recv_product_list).difference(set(recv_category_list))

            for each in final_product_list:
                if each:
                    #shared_assets[recv_category].update({each:cust_ref_data[0].get("Asset URL", "")})
		    shared_assets[recv_category].update({each:cust_ref_data[0].get("Asset URL", "") if "Please Contact Customer Reference Team" not in cust_ref_data[0].get("Asset URL", "") else "" })
        icp_list=self.add_icp_dict(current_intent,icp_list, shared_assets)
        if icp_list:
            del heatmap_json["icp_products"]
            if heatmap_json:
                heatmap_json["icp_products"] = icp_list
                heatmap_json["shared_assets"] = shared_assets
            #elif not heatmap_json:
            #    heatmap_json = [{"icp_products":icp_list, "shared_assets": shared_assets}]
        if "shared_assets" not in heatmap_json: heatmap_json["shared_assets"] = shared_assets
        revenue_dist = heatmap_json.get("revenue_dist",{})
        for key, val in revenue_dist.items():
            revenue_dist[key] = round(float(val), 7)                   # need to look
        heatmap_json['revenue_dist'] = revenue_dist
        return heatmap_json

    def getCrawledTimestamp(self, heatmap_dict, crawled_timestamp_dict):
        for source, source_val in heatmap_dict.items():
            if "_crawled_timestamp" in source:
                temp_source = source.split("_crawled_timestamp")[0]
                crawled_timestamp_dict[temp_source] = source_val
        return crawled_timestamp_dict

    def generateExcel(self, key_people_list, company_id, channel = ""):
        excel_path = ""
        prefix = "https://" if self.config["production_server"] else "http://"
        serverpath = prefix + str(self.config["serverip"]) + ":" + str(self.config["serverport"])
        df = pd.DataFrame.from_dict(key_people_list)
        if os.path.exists("./web/docs/key_people") and not os.path.exists("./web/docs/key_people/contacts"):
            os.makedirs("./web/docs/key_people/contacts")
        elif not os.path.exists("./web/docs/key_people"):
            os.makedirs("./web/docs/key_people")
            os.makedirs("./web/docs/key_people/contacts")

        df.to_excel("./web/docs/key_people/contacts/"+str(company_id)+channel+'.xlsx')
        excel_path = serverpath+"/docs/key_people/contacts/"+str(company_id)+channel+'.xlsx'
        return excel_path

    def addNews(self, heatmap_json, recent_data):
        news_list = []

        for each_category in self.priority:
            if len(news_list) <= 3 and recent_data and each_category in recent_data.get("news",{}):
                news_list.extend(recent_data["news"][each_category])
                if len(news_list) > 3:
                    break
        if heatmap_json and news_list:
            heatmap_json["news"] = news_list[:3]
        elif not news_list:
            heatmap_json["news"] = []

        return heatmap_json

    def addKeyPeople(self, heatmap_json, excel_data, sfdc_data,key_people_data, company_id, channel):
        try:
            sfdc_key_people_list = []
            tab_key_people_list = []
            records = []
            excel_path = ""
            if excel_data and not heatmap_json:
                heatmap_json = excel_data[0]

            if sfdc_data and sfdc_data[0]:
                if not heatmap_json.get("sfdc_analysis", {}):
                    heatmap_json["sfdc_analysis"] = sfdc_data[0].get("sfdc_analysis",{})

                if not heatmap_json.get("sfdc_snapshot", []):
                    heatmap_json["sfdc_snapshot"] = sfdc_data[0].get("sfdc_snapshot",[])

                if not heatmap_json.get("ratio", 0):
                    heatmap_json["ratio"] = sfdc_data[0].get("ratio",0.0)

                if sfdc_data[0].get("Contacts",{}):
                    records = sfdc_data[0].get("Contacts",{}).get("records",[])
                if records:
                    for each in records:
                        key_people_json = {}
                        key_people_json["Name"] = each["Name"]
                        key_people_json["Title"] =  each["Title"]
                        key_people_json["Id"] =  each["Id"]
                        key_people_json["Email"] =  each["Email"]
                        key_people_json["Description"] =  each["Description"]
                        key_people_json["Url"] =  each["attributes"]["url"]
                        key_people_json["Type"] =  each["attributes"]["type"]
                        sfdc_key_people_list.append(key_people_json)

            if key_people_data:
                for each in key_people_data:
                    key_people_json = {}
                    key_people_json["Name"] = each["Name"]
                    key_people_json["Title"] =  each["Title"]
                    key_people_json["Id"] =  each["Id"]
                    key_people_json["Email"] =  each["Email"]
                    key_people_json["Description"] =  each["Description"]
                    key_people_json["Url"] =  each["LinkedInUrl"]
                    #key_people_json["Type"] =  each["attributes"]["type"]
                    tab_key_people_list.append(key_people_json)

            key_people_list = []
            # if channel in ["SFB","sfb_online"]:
            heatmap_json["sfdc_key_people"] = {"key_records":[], "excel_path":""}
            heatmap_json["tab_key_people"] = {"key_records":[], "excel_path":""}
            if sfdc_key_people_list and heatmap_json:
                # excel_path = self.generateExcel(sfdc_key_people_list, company_id)
                heatmap_json["sfdc_key_people"] = {"key_records":sfdc_key_people_list[:5], "excel_path":excel_path}
            if tab_key_people_list and heatmap_json:
                # excel_path = self.generateExcel(tab_key_people_list, company_id)
                heatmap_json["tab_key_people"] = {"key_records":tab_key_people_list[:5], "excel_path":excel_path}
            # else:
            #     excel_data["key_people"] = {"key_records":[], "excel_path":""}
            #     key_people_list = sfdc_key_people_list if bool(sfdc_key_people_list) and access_flag else tab_key_people_list
            #     if key_people_list and excel_data:
            #         excel_path = self.generateExcel(key_people_list, company_id)
            #         excel_data["key_people"] = {"key_records":key_people_list[:5], "excel_path":excel_path}

            # elif not excel_data and key_people_list:
            #     excel_path = self.generateExcel(key_people_list, company_id)
            #     excel_data = [{"key_people":{"key_records":key_people_list[:5], "excel_path":excel_path}}]
            # elif not excel_data and not key_people_list:
            #     excel_data = [{"key_people":{"key_records":[], "excel_path":excel_path}}]
            # elif excel_data and not key_people_list:
            #     excel_data[0]["key_people"] = {"key_records":[], "excel_path":excel_path}
        except Exception as e:
            print "Error in addKeyPeople:\n",traceback.format_exc(),e
        return heatmap_json

if __name__ == '__main__':
    HeatmapSender().gm_worker.work()
