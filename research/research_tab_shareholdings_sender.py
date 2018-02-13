import sys # sys.setdefaultencoding() does not exist, here!
reload(sys) # Reload does the trick!
sys.setdefaultencoding('UTF8')
import json
import pdb
import re
import sys
from copy import deepcopy
import traceback
import gearman
import redis
from recent_development.extract_source import GetSource
from common.mongo_get_store import MongoGetStore
from socketIO_client import SocketIO
from nltk.stem.porter import PorterStemmer
from common.crawl_status_provider import cleanData
from common.data_analyzer import DataAnalyzer
from common.platform_redis import PlatfromCacheDb
from tatabot.telegram_alarm.telegram_alarm import TelegramAlarm
from research.shareholding_merger import ShareHoldingMerger
socketIO = SocketIO('localhost', 9054, transports=['websocket'])


class ResearchShareholdingsSender(object):

    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.extract_source_obj = GetSource()
        self.threshold = -1
        self.cache_obj = PlatfromCacheDb()
        self.mongo_obj = MongoGetStore()
        self.data_analyzer_obj = DataAnalyzer()
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=12)
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["research_shareholding_sender"]), self.recentDevSender )
        self.porter_stemmer = PorterStemmer()
        with open("recent_development/keyword.json","r") as main:
            self.keywords = json.load(main)
        self.telegram_alarm = TelegramAlarm()
        self.shareholding_merger = ShareHoldingMerger()
        self.crawler_list = ["moneycontrol_shareholdings", "smc_shareholdings", "annualreport_shareholdings"]

    def telegramAlert(self,error):
        error_dict = {"worker_name" : str(self.worker_names["recent_sender"]), "error_desc" : str(error)}
        if self.config["production_server"] : self.telegram_alarm.telegramAlert(error_dict)



##### change the merge and dumping logic
    def recentDevSender(self, gjob, gdata):
        try:
            print "called research"
            # import pdb;pdb.set_trace()
            # import pdb;
            # pdb.set_trace()
            data_dict = json.loads(gdata.data)
            # copy paste emit logic
            data_changed = []
            mongo_data = []
            channel = data_dict["channel"]
            unique_id = data_dict["unique_id"]
            recent_json = data_dict[unique_id]
            ppt_found_flag = data_dict.get("ppt_found", False)
            company_dict = data_dict["company_data"]
            acmlr_endmost_call = data_dict.get("endmost", True)
            timestamp = data_dict["timestamp"]
            socket_id = data_dict["socket_id"]
            feedback_flag = data_dict.get("feedback_flag", False)
            if feedback_flag: ppt_found_flag = False
            update_flag = False
            # for temp_source_name , temp_source_val in recent_json.items():
            #     if temp_source_name == "agent3":
            #         if "intent_data_graph" in recent_json["agent3"]:
            #             intent_data_graph = deepcopy(recent_json["agent3"]["intent_data_graph"])
            #             del recent_json["agent3"]["intent_data_graph"]

            fresh_data_keys = list(set(deepcopy(data_dict[unique_id]["fresh_data_keys"])))
            data_dict = cleanData(data_dict, unique_id)
            crawled_timestamp_dict = {}

            recent_development = {}
            if company_dict:
                company_name = company_dict[0]["company_name"]
                company_id = company_dict[0]["id"]

            # import pdb; pdb.set_trace()
            print "fresh_data_keys", fresh_data_keys

            try:

                if not data_dict["platform_redis_data"]:
                    # import pdb; pdb.set_trace()
                    crawled_timestamp_dict, recent_json = self.getCrawledTimestamp(recent_json, crawled_timestamp_dict)
                    mongo_data = self.mongo_obj.getCompanyData({"collection_name" : self.config["research_collection"],
                                              "company_name" : company_name,
                                              "company_id": company_id })


                    if mongo_data and fresh_data_keys:
                        for each_dict in mongo_data:
                            if "shareholdings" in each_dict["source_name"] and each_dict["source_name"] not in fresh_data_keys:
                                recent_json[str(each_dict["source_name"])] = each_dict["company_data"]
                            # for key in fresh_data_keys:
                            #     if each_dict["source_name"] == key+"_shareholdings":
                            #         recent_json

                            # for each_key, each_value in each_dict.items():
                            #
                            #
                            #         if not each_key in recent_json[key]:
                            #         #     recent_json[key].update({each_key:each_dict[each_key]})
                            #         # else:
                            #             recent_json[key][each_key] = each_dict[each_key]


                    # if fresh_data_keys:
                    #     for sk, sv in recent_json.items():
                    #         if sk in fresh_data_keys and sk not in ["bloomberg", "prnews", "agent3", "kable", "press_release","economic_times"]:
                    #             sv = self.extract_source_obj.getSource(kable_source, sv, company_name, summary_link)
                    #
                    #         recent_json[sk] = self.recentConversion(sv, timestamp,sk)

                    ##### new and old data analysis
                    # recent_json, data_changed = self.data_analyzer_obj.recentGeoAnalyzer(data_dict["stored_data"], recent_json, "recent_development")
                    ###merge and prioritize data
                    final_json, replica_json = self.shareholding_merger.main(recent_json)
                    # import pdb;pdb.set_trace()
                    if fresh_data_keys:
                        for nk, nv in recent_json.items():
                            if nk in fresh_data_keys:
                                crawled_timestamp_dict[nk] = timestamp
                                self.mongo_obj.storeCompanyData({ "collection_name" : self.config["research_collection"],
                                                         "crawled_timestamp" : timestamp, "source_name" : nk,
                                                         "company_name" : company_name, "company_data" : nv,
                                                         "company_id": company_id
                                                         })


                    self.cache_obj.storeTabData("research_shareholding", company_id, final_json, replica_json, crawled_timestamp_dict)
                else:
                    # import pdb;pdb.set_trace()
                    final_json = data_dict["platform_redis_data"]["company_data"]
                    replica_json = data_dict["platform_redis_data"]["replica"]
                    company_id = data_dict["platform_redis_data"]["company_id"]

            except Exception as e:
                print "Exception in recent sender", e, traceback.format_exc()
                self.telegramAlert(e)

            if any(data_changed): update_flag = True
            if ("bypass_crawler" in data_dict and data_dict["bypass_crawler"]) or fresh_data_keys:
                data_changed = [ True ]


            if (not ppt_found_flag and not "ppt_flag" in data_dict) and acmlr_endmost_call:
                ## TODO call to ppt
                pass

                # data_for_ppt = {
                #     "data" : recent_dev_ppt,
                #     "company_data": company_dict,
                #     "ppt_name" : data_dict["timestamp"],
                #     "tab_label" : "recent_development",
                #     "channel" : data_dict["channel"],
                #     "socket_id" : data_dict["socket_id"],
                #     "req_obj_kable" : data_dict["req_obj_kable"],
                #     "req_obj_iv" : data_dict["req_obj_iv"],
                #     "req_obj_discover" : data_dict["req_obj_discover"],
                #     "feedback_flag": feedback_flag,
                #     "update_flag": update_flag
                #     }
                # self.gm_client.submit_job(str(self.worker_names["tata_ppt"]), json.dumps(data_for_ppt), background= True)
            data_to_send = self.makeFinalJson(final_json, timestamp, replica_json, company_name, socket_id, company_id)
            bot_data_dict = {"timestamp": data_dict["timestamp"],
                            "socket_id": data_dict["socket_id"],
                            "query": data_dict["query"],
                            "company_name": company_name,
                            "data": data_to_send,
                            "replica_data": replica_json,
                            "company_id": company_id,
                            "tab_name": "research_shareholding",
                            "company_dict": company_dict,
                            "channel": channel,
                            "query_details": data_dict.get("query_details",{})}

            # if any(len(val)>0  for k, val in recent_development.iteritems()) and any(data_changed):
            #     if channel in ["SFB","sfb_online"]:
            #         # return json.dumps(recent_development)
            #         if "ppt_flag" in data_dict:
            #             socketIO.emit('platform_tab_data_bot', bot_data_dict)
            #     else:
            #         data_to_send = self.makeFinalJson(final_json, timestamp, replica_json, company_name, socket_id, company_id)
            #         socketIO.emit('company_details_accenture', json.dumps(data_to_send))

            if channel in ["SFB","sfb_online"]:
                if "ppt_flag" in data_dict and data_dict["classifier"] == "research_shareholding":
                    socketIO.emit('platform_tab_data_bot', bot_data_dict)

            elif channel not in ["SFB","sfb_online"] and any(data_changed):
                # data_to_send = self.makeFinalJson(final_json, timestamp, replica_json, company_name, socket_id, company_id)
                socketIO.emit('company_details_accenture', json.dumps(data_to_send))
            elif any(data_changed):
                # return json.dumps(recent_development)

                if "ppt_flag" in data_dict and data_dict["classifier"] == "research_shareholding":
                    socketIO.emit('platform_tab_data_bot', bot_data_dict)

        except Exception as e:
            print e
            self.telegramAlert(e)

        return json.dumps({})

    def makeFinalJson(self, input_json, timestamp, replica_json, company_name, socket_id, company_id):
        try:
            input_json["replica"] = {"company_data": replica_json, "company_name" : company_name }
            input_json["company_name"] = company_name
            input_json["crawled_timestamp"] = timestamp
            input_json["sId"] = socket_id
            input_json["company_id"] = company_id
        except Exception as e:
            print "\nError in makeFinalJson", traceback.format_exc(), e
        return input_json

    def getCrawledTimestamp(self, recent_dict, crawled_timestamp_dict):
        for source, source_val in recent_dict.items():
            if "_crawled_timestamp" in source:
                temp_source = source.split("_crawled_timestamp")[0]
                crawled_timestamp_dict[temp_source] = source_val

        for k, v in recent_dict.items():
            if "_crawled_timestamp" in k:
                del recent_dict[k]

        return crawled_timestamp_dict, recent_dict

    def dataMerger(self, recent_json):
        final_dict = {}
        kable_data = recent_json.get("kable", {})
        iv_data = recent_json.get("iv", {})
        bloomberg_data = recent_json.get("bloomberg", {})
        try:
            for key in set().union(kable_data, iv_data, bloomberg_data):
                if key in kable_data: final_dict.setdefault(key, []).extend(kable_data[key])
                if key in iv_data: final_dict.setdefault(key, []).extend(iv_data[key])
                if key in bloomberg_data: final_dict.setdefault(key, []).extend(bloomberg_data[key])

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

    def intoOldRecent(self, recent_development):
        old_recent = {}
        for year, info_list in recent_development.items():
            for each in info_list:

                each = re.sub(r"@#@upvote.*$", "", each)
                if year not in old_recent:
                    old_recent[year] = [each]
                elif year in old_recent:
                    old_recent[year].append(each)
        # print json.dumps(old_recent, indent = 4)

        return old_recent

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

    def mergeRecent(self, recent_json):
        final_json = {}

        for sk, sv in recent_json.items():
            for year, news_data in sv.items():
                for news in news_data:
                    id_val, down_vote, net_result, upvote = self.getParameter(news)
                    if net_result > self.threshold:
                        if year not in final_json:
                            final_json[year] = []
                        final_json[year].append(news)


        try:
            final_json = self.sorted_news_by_keywords(final_json)
            print json.dumps(final_json)
        except:
            print "error in sorting by keyword!"
        replica_json = self.replicaJson(final_json)
        return final_json, replica_json

    def sorted_news_by_keywords(self, news, grouping_flag = 1):
        formated_sorted_news=dict()
        sorted_news = {}
        group_keywords = dict()
        news_list_dict = []
        for keyword,elements in self.keywords.items():
            sorted_news.update({str(keyword):[]})
            group = []
            group.append(str(" ".join(map(lambda x : self.porter_stemmer.stem(x), keyword.split('_')))))
            if elements:
                for phrase in elements:
                    group.append(str(" ".join(map(lambda x : self.porter_stemmer.stem(x), phrase.split()))))
            group_keywords.update({keyword : group})

        other_keyword_index = len(group_keywords.keys())
        i = 0
        for year, news_list in news.items():
            for single_news in news_list:
                stemmed_string = str(" ".join(map(lambda x : self.porter_stemmer.stem(x), single_news.split())))
                if stemmed_string:
                    others_flag = 1
                    for keyword, group_list in group_keywords.items():
                        found_flag = 0
                        for element in group_list :
                            if re.findall('\\b'+element+'\\b', stemmed_string) and  found_flag == 0 :
                                others_flag = 0
                                news_dict = {}
                                keyword_index = group_keywords.keys().index(str(keyword))
                                news_dict.update({'news_id':i, 'key':year, 'news': single_news,'keyword_index':keyword_index,'keyword': str(keyword)})
                                news_list_dict.append(news_dict)
                    if others_flag == 1 :
                        news_dict = {}
                        news_dict.update({'news_id':i,'key':year,'news': single_news,'keyword_index':other_keyword_index,'keyword': "others"})
                        news_list_dict.append(news_dict)
                    i += 1

        if  news_list_dict :
            for news_dictionary in news_list_dict:
                keyword = ""
                if news_dictionary.get('keyword') == 'others': keyword ='others'
                else : keyword = str(news_dictionary.get('keyword'))
                if sorted_news.has_key(keyword):
                    keyword_group = sorted_news.get(keyword)
                    keyword_group.append(news_dictionary)
                    if keyword_group : sorted_news.update({keyword : keyword_group})
                else : sorted_news.update({keyword : [news_dictionary]})

            for keyword in group_keywords.keys():
                if sorted_news.has_key(keyword):
                    pass
                else : sorted_news.update({keyword : []})

            # grouped = 0
            # if grouping_flag == 0 and sorted_news:
            #     keyword_matched_news=[]
            #     keyword_group_news = sorted_news.copy()
            #     other_news = sorted_news.get('others')
            #     del keyword_group_news["others"]
            #     for key, value in keyword_group_news.items():
            #         keyword_matched_news += value
            #     sorted_news = {'keyword': keyword_matched_news,'others':other_news}
            #     grouped = 1
            #
            # if grouped == 1:
            #     new_d = []
            #     d = sorted_news.get('keyword')
            #     news_ids = list(set([item.get('news_id') for item in d]))
            #     for news_id in news_ids:
            #         news_dict = {}
            #         d_list = [d for d in sorted_news.get('keyword') if d.get('news_id') == news_id]
            #         keyword = [str(d.get('keyword')) for d in d_list ]
            #         keyword_index = (',').join([str(d.get('keyword_index')) for d in d_list])
            #         news_dict.update({'news_id':news_id, 'key':d_list[0].get('key'), 'news': d_list[0].get('news'),'keyword_index':keyword_index,'keyword': (',').join(keyword),'keyword_count':len(keyword)})
            #         new_d.append(news_dict)
            #     if new_d: sorted_news.update({'keyword':sorted(new_d, key=lambda k: k['keyword_count'], reverse=True)})
            #

            news_year_list = news.keys()
            for year in news_year_list:
                grouped_news = []
                grouped_news_id=[]
                grouped_other_news = []
                grouped_other_news_id =[]
                for key, news_list in sorted_news.items():
                    if key == 'others' :
                        # grouped_other_news = [str(news_dict.get('news')) for news_dict in  news_list if news_dict.get('key') == year]
                        grouped_other_news_id=[int(news_dict.get('news_id')) for news_dict in  news_list if news_dict.get('key') == year]
                    else :
                        # grouped_news += [str(news_dict.get('news')) for news_dict in  news_list if news_dict.get('key') == year]
                        grouped_news_id += [int(news_dict.get('news_id')) for news_dict in  news_list if news_dict.get('key') == year]
                # grouped_news += grouped_other_news
                grouped_news_id += grouped_other_news_id
                ordered_list = sorted(sorted(grouped_news_id), key = grouped_news_id.count, reverse=True)
                grouped_news_id = sorted(set(ordered_list), key=lambda x: ordered_list.index(x))
                # if grouped_news: formated_sorted_news.update({str(year):grouped_news})
                if grouped_news_id:
                    n=[]
                    for i in grouped_news_id:
                        n = [x.get('news','') for x in news_list_dict if x['news_id']== i]
                        if n : grouped_news.append(n[0])
                    if grouped_news :formated_sorted_news.update({str(year):grouped_news})
        return formated_sorted_news


    def replicaJson(self, recent_data):
        # print "before replica", recent_data
        replica_json = {}
        ref_dict = {}
        for year, news_list in recent_data.items():
            if year not in ref_dict : ref_dict[year] = 0
            for each in news_list:
                ref_dict[year]+=1
                recent_id = year + "_" + str(ref_dict[year])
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
                except Exception:
                    print "ERROR IN REPLICA JSON ::: ",traceback.format_exc()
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

                replica_json[recent_id] = dct
        # print json.dumps(replica_json, indent = 4)
        return replica_json

    def recentConversion(self, recent_development, timestamp,source_name):
        new_data = {}
        i = 0
        for year, info_list in recent_development.items():
            for each in info_list:
                i+=1
                if "@#@net_result" not in each:
                    each = each+"@#@upvote:0@#@downvote:0@#@net_result:0@#@id:"+str(timestamp)+"_"+str(source_name)+"_"+str(i)
                if year not in new_data:
                    new_data[year] = [each]
                elif year in new_data:
                    new_data[year].append(each)

        return new_data



if __name__ == '__main__':

    ResearchShareholdingsSender().gm_worker.work()
