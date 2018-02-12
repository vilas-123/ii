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
from datetime import datetime
from recent_development.extract_source import GetSource
from common.mongo_get_store import MongoGetStore
from socketIO_client import SocketIO
from nltk.stem.porter import PorterStemmer
from common.crawl_status_provider import cleanData
from common.data_analyzer import DataAnalyzer
from common.platform_redis import PlatfromCacheDb
from tatabot.telegram_alarm.telegram_alarm import TelegramAlarm
socketIO = SocketIO('localhost', 9054, transports=['websocket'])
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import os

class RecentDevSender(object):

    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.extract_source_obj = GetSource()
        self.threshold = -1
        self.total_sources = self.config["recent_sources"]
        self.cache_obj = PlatfromCacheDb()
        self.mongo_obj = MongoGetStore()
        self.data_analyzer_obj = DataAnalyzer()
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=12)
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["recent_sender"]), self.recentDevSender )
        self.porter_stemmer = PorterStemmer()
        with open("recent_development/keyword.json","r") as main:
            self.keywords = json.load(main)
        self.telegram_alarm = TelegramAlarm()

    def telegramAlert(self,error):
        error_dict = {"worker_name" : str(self.worker_names["recent_sender"]), "error_desc" : str(error)}
        if self.config["production_server"] : self.telegram_alarm.telegramAlert(error_dict)

    def recentDevSender(self, gjob, gdata):
        try:
            data_dict = json.loads(gdata.data)
            # copy paste emit logic
            bypass_crawler = ""
            data_changed = []
            channel = data_dict["channel"]
            unique_id = data_dict["unique_id"]
            recent_json = data_dict[unique_id]
            ppt_found_flag = data_dict.get("ppt_found", False)
            company_dict = data_dict["company_data"]
            acmlr_endmost_call = data_dict.get("endmost", True)
            timestamp = data_dict["timestamp"]
            socket_id = data_dict["socket_id"]
            crawler_calls = data_dict.get("crawler_calls", True)
            bypass_crawler = data_dict.get("bypass_crawler", False)
            feedback_flag = data_dict.get("feedback_flag", False)
            skip_newsletter_call = data_dict.get("skip_newsletter_call",False)
            weekly_newsletter = True if channel in ["newsletter"] else False
            if feedback_flag: ppt_found_flag = False
            update_flag = False
            newsletter_flag = False
            analyst_newsletter_flag =  False
            intent_data_graph = {}
            for temp_source_name , temp_source_val in recent_json.items():
                if temp_source_name == "agent3":
                    if "intent_data_graph" in recent_json["agent3"]:
                        intent_data_graph = deepcopy(recent_json["agent3"]["intent_data_graph"])
                        del recent_json["agent3"]["intent_data_graph"]

            fresh_data_keys = list(set(deepcopy(data_dict[unique_id]["fresh_data_keys"])))
            data_dict = cleanData(data_dict, unique_id)
            all_received_sources = data_dict[unique_id].keys()

            crawled_timestamp_dict = {}

            recent_development = {}
            if company_dict:
                company_name = company_dict[0]["company_name"]
                company_id = company_dict[0]["id"]

            print "fresh_data_keys", fresh_data_keys
            try:
                if not data_dict["platform_redis_data"]:
                    crawled_timestamp_dict, recent_json = self.getCrawledTimestamp(recent_json, crawled_timestamp_dict)
                    if fresh_data_keys:
                        for sk, sv in recent_json.items():
                            # if sk in fresh_data_keys and sk not in ["bloomberg", "prnews", "agent3", "kable", "press_release","economic_times","capacity_media","telecoms","telecompaper","nojitter","money_control"]:
                            #     sv = self.extract_source_obj.getSource(kable_source, sv, company_name, summary_link)

                            recent_json[sk] = self.recentConversion(sv, timestamp,sk)
                    recent_json, data_changed = self.data_analyzer_obj.recentGeoAnalyzer(data_dict["stored_data"], recent_json, "recent_development")
                    final_json, replica_json = self.mergeRecent(recent_json, weekly_newsletter)
                    #---------patch for repeated data in intent data-------
                    if 'intent_data' in final_json and final_json['intent_data']:
                        temp_intent = []
                        for sent in final_json['intent_data']:
                            if (sent.startswith("Engagement opportunities") or sent.startswith("A recent rise")) and sent not in temp_intent:
                                temp_intent.append(sent)
                        final_json['intent_data'] = temp_intent
                    recent_development = self.intoOldRecent(final_json)
                    recent_development["intent_data_graph"] = intent_data_graph
                    if fresh_data_keys:
                        for nk, nv in recent_json.items():
                            if nk in fresh_data_keys:
                                crawled_timestamp_dict[nk] = timestamp
                                if nk == "agent3":
                                        nv["intent_data_graph"] = intent_data_graph
                                self.mongo_obj.storeCompanyData({ "collection_name" : self.config["recent_development_collection"],
                                                         "crawled_timestamp" : timestamp, "source_name" : nk,
                                                         "company_name" : company_name, "company_data" : nv,
                                                         "company_id": company_id,
                                                         "relevancy_checked" : 4
                                                         })

                    self.cache_obj.storeTabData("recent_development", company_id, recent_development, replica_json, crawled_timestamp_dict)
                else:
                    recent_development = data_dict["platform_redis_data"]["company_data"]
                    replica_json = data_dict["platform_redis_data"]["replica"]
                    company_id = data_dict["platform_redis_data"]["company_id"]

            except Exception as e:
                print "Exception in recent sender", e
                self.telegramAlert(e)

            if any(data_changed): update_flag = True
            if ("bypass_crawler" in data_dict and data_dict["bypass_crawler"]) or fresh_data_keys:
                data_changed = [ True ]

            if (not ppt_found_flag and not "ppt_flag" in data_dict) and acmlr_endmost_call:
                recent_dev_ppt = deepcopy(recent_development)
                # if "intent_data_graph" in recent_dev_ppt:
                #     del recent_dev_ppt["intent_data_graph"]
                if "intent_data" in recent_dev_ppt:
                    del recent_dev_ppt["intent_data"]
                data_for_ppt = {
                    "data" : recent_dev_ppt,
                    "company_data": company_dict,
                    "ppt_name" : data_dict["timestamp"],
                    "tab_label" : "recent_development",
                    "channel" : data_dict["channel"],
                    "socket_id" : data_dict["socket_id"],
                    "req_obj_kable" : data_dict["req_obj_kable"],
                    "req_obj_iv" : data_dict["req_obj_iv"],
                    "req_obj_discover" : data_dict["req_obj_discover"],
                    "feedback_flag": feedback_flag,
                    "update_flag": update_flag
                    }                
                
                self.intentChart(recent_dev_ppt.get("intent_data_graph",{}),company_id,company_name)
                self.gm_client.submit_job(str(self.worker_names["tata_ppt"]), json.dumps(data_for_ppt), background= True)

            bot_data_dict = {"timestamp": data_dict["timestamp"],
                        "socket_id": data_dict["socket_id"],
                        "query": data_dict["query"],
                        "company_name": company_name,
                        "data": recent_development,
                        "replica_data": replica_json,
                        "company_id": company_id,
                        "tab_name": "recent_development",
                        "company_dict": company_dict,
                        "channel": channel}
            if channel not in ["newsletter","analyst_newsletter"]:
                if any(len(val)>0  for k, val in recent_development.iteritems()) and any(data_changed):
                    if channel in ["SFB","sfb_online"]:
                        # return json.dumps(recent_development)
                        if "ppt_flag" in data_dict:
                            socketIO.emit('platform_tab_data_bot', bot_data_dict)
                    else:
                        socketIO.emit('tata_recent_development', {'recent_development_data': { "company_data" : recent_development},
                                                                "replica": {"company_data": replica_json, "company_name" : company_name },
                                                                "company_name": company_name,
                                                                "crawled_timestamp" : timestamp,
                                                                "source_name" : "kable",
                                                                "sId" : socket_id,
                                                                "company_id": company_id})

                elif channel not in ["SFB","sfb_online"] and any(data_changed):
                    socketIO.emit('tata_recent_development', {'recent_development_data': {}, "sId" : socket_id,"company_id": company_id})
                elif any(data_changed):
                    # return json.dumps(recent_development)

                    if "ppt_flag" in data_dict:
                        socketIO.emit('platform_tab_data_bot', bot_data_dict)

        except Exception as e:
            print "EXCEPTION IN RECENT DEVELOPMENT :",traceback.format_exc()
            self.telegramAlert(e)

        try:
            # print "+++++++",len(list(set(self.total_sources)-set(all_received_sources))), list(set(self.total_sources)-set(all_received_sources))
            if channel == "newsletter" and (bypass_crawler or acmlr_endmost_call) and not skip_newsletter_call:
                newsletter_flag = True
            elif channel == "newsletter" and (bypass_crawler):
                print "\n\n\n---------SKIPPED SENDER's DIRECT REQUEST----------"
            
            if channel == "analyst_newsletter" and (bypass_crawler or acmlr_endmost_call) and not skip_newsletter_call:
                analyst_newsletter_flag = True
            elif channel == "analyst_newsletter" and (bypass_crawler):
                print "\n\n\n---------SKIPPED SENDER's DIRECT REQUEST----------"
            

            if newsletter_flag:
                print "--------CALLED NEWSLETTER------ \n\n\n"
                if "intent_data_graph" in recent_development:
                    del recent_development["intent_data_graph"]
                if "intent_data" in recent_development:
                    del recent_development["intent_data"]
                news_to_send = {"company_data": company_dict,
                                "recent_development" : recent_development,
                                "subscribers"  : data_dict.get("subscribers",[])}
                self.gm_client.submit_job("newsletter_gather", json.dumps(news_to_send), background= True)
            if analyst_newsletter_flag:
                print "--------CALLED ANALYST NEWSLETTER------ \n\n\n"
                if "intent_data_graph" in recent_development:
                    del recent_development["intent_data_graph"]
                if "intent_data" in recent_development:
                    del recent_development["intent_data"]
                news_to_send = {"company_data": company_dict,
                                "threads"  : data_dict["threads"],
                                "socket_id" :data_dict["socket_id"],
                                "recipients" :data_dict["recipients"],
                                "recent_development" : recent_development,
                                "newsletter_id" :data_dict["newsletter_id"],
                                "accumulate_id" :data_dict["accumulate_id"],
                                }
                self.gm_client.submit_job("tata_analyst_newsletter_accumulator", json.dumps(news_to_send), background= True)

        except Exception as er3:
            print "NEWSLETTER RELATED : ",traceback.format_exc()

        return json.dumps({})
    
    def intentChart(self,data,company_id,company_name):
        try:
            print("Genrating Intent Chart image")
            path = ""
            if data:
                img_path = "web/docs/All/"+company_id+"/intent_chart.png"
                if not os.path.exists(os.path.dirname(img_path)):
                    try:
                        os.makedirs(os.path.dirname(img_path))
                    except Exception as er:
                        print "INTENT CHART : ",traceback.format_exc()
                        
                array_dict={}
                for key, value_list in data.items():
                    array_dict.update({key:{}})
                    for value in value_list:                
                        score = value.get('score',0)
                        week =  value.get('week',"")
                        if week :
                            array_dict[key].update({week:score})
                                            
                if array_dict:
                    df = pd.DataFrame(array_dict)
                    df.fillna(0, inplace=True)
                    df.sort_index(inplace=True)
                    
                    df_max = max(df.max().values.tolist())
                    df_max += 40
                    df_min = min(df.min().values.tolist())
                    if df_min > 5: df_min -= 5
                    
                    columns = df.columns.values.tolist()
                    weeks = df.index.values.tolist()
                    weeks = sorted(weeks, key=lambda x: datetime.strptime(x, '%d %b %Y'))
                    weeks.insert(0, "")
                    
                    if weeks and columns:
                        # fig = plt.figure(figsize=(8,4))
                        fig = plt.figure()
                        ax = fig.add_subplot(111)
                        for each in columns:
                            scores = [df[each][index] for index in weeks[1:]]
                            ax.plot(scores,linewidth=0.8,label="%s"%(each,),marker = '.', ms = 5, mfc = '#EB1717')    
                            ax.set_xticklabels(weeks)
                            ax.set_yticklabels([])
                        
                        ax.set_ylim([df_min,df_max])    
                        ax.legend(loc='upper right',fontsize = 'x-small')
                        ax.grid(color='grey', linestyle='-.')                
                        ticklabels = ax.get_xticklabels() + ax.get_yticklabels()
                        ticklines = ax.get_xticklines() + ax.get_yticklines()                
                        for label in ticklabels: label.set_fontsize('x-small')
                        for line in ticklines:line.set_linewidth(3);line.set_color('grey')                
                        fig.suptitle('Weekly Intent Chart for '+ company_name.title())    
                        fig.savefig(img_path, dpi=fig.dpi, bbox_inches='tight', pad_inches=0.5)
                        path = img_path
            
            else :print("No data found for genrating Intent Chart image")        
            # print (path)
        except Exception as er3:
            print "NEWSLETTER INTENT CHART RELATED : ",traceback.format_exc()

    
    def weeklyNews(self,newsdata):
        s_news = []
        newsdata = [i.strip() for i in newsdata]
        curr_date = ""
        try:
            curr_date = datetime.now()
        except Exception:
            print traceback.format_exc()
        for item in newsdata:
            item = re.sub("\s+", " ", item)
            item_date = self.extract_date(item)
            try:
                if item_date and curr_date and (curr_date - item_date).days <=7: s_news.append(item)
            except Exception: print traceback.format_exc()
        return s_news

    def categorizeNews(self, recent_development,newsletter):
        keys = recent_development.keys()
        year = [i for i in keys if i.isdigit()]
        if year:
            all_data = []
            for y in year:
                if newsletter: all_data.extend(self.weeklyNews(recent_development[y]))
                else: all_data.extend(recent_development[y])
                del recent_development[y]
            news = self.callPara2Vec(all_data)
            recent_development.update(news)
        return recent_development
    
    def extract_date(self,item):
        date = ""
        try:
            date = re.search(r"\((\d{1,2}\/\d{1,2}\/\d{4})\)", item)
            if date:
                date = date.group(1)
                try:
                    date = datetime.strptime(date, '%d/%m/%Y')
                except Exception as e:
                    date = ""
                    print traceback.format_exc()
    
            if not date:
                date = re.search(r"\((\d{4}\/\d{1,2}\/\d{1,2})\)", item)
                if date:
                    date = date.group(1)
                    try:
                        date = datetime.strptime(date, '%Y/%m/%d')
                    except Exception as e:
                        date = ""
                        print traceback.format_exc()
    
            if not date:
                date = re.search(r"\((\d+hoursago)\)", item)
                if date:
                    try:
                        date = datetime.now()
                    except Exception as e:
                        date = ""
                        print traceback.format_exc()
        except Exception:
            print traceback.format_exc()
        return date

    def callPara2Vec(self, newsdata):
        org_data = deepcopy(newsdata)
        newsdata = [i.strip() for i in newsdata]
        companys = []
        for item in newsdata:
            company = re.search(r"@company@(.*)",item)
            if company:
                company = company.group(1)
                # print "+++",company
                if company:
                    companys.append(company)
                else:
                    companys.append("")
            else:
                companys.append("")
        print "^"*30
        print list(set(companys))
        print "^"*30
        # raw_input("---")
        newsdata = [re.sub(r"@company@.*", "", i) for i in newsdata]
        dates = []
        for item in newsdata:
            item = re.sub("\s+", " ", item)
            # date = ""
            # date = re.search(r"\((\d{1,2}\/\d{1,2}\/\d{4})\)", item)
            # if date:
            #     date = date.group(1)
            #     try:
            #         date = datetime.strptime(date, '%d/%m/%Y')
            #     except Exception as e:
            #         date = ""
            #         print traceback.format_exc()
            # 
            # if not date:
            #     date = re.search(r"\((\d{4}\/\d{1,2}\/\d{1,2})\)", item)
            #     if date:
            #         date = date.group(1)
            #         try:
            #             date = datetime.strptime(date, '%Y/%m/%d')
            #         except Exception as e:
            #             date = ""
            #             print traceback.format_exc()
            # 
            # if not date:
            #     date = re.search(r"\((\d+hoursago)\)", item)
            #     if date:
            #         try:
            #             date = datetime.now()
            #         except Exception as e:
            #             date = ""
            #             print traceback.format_exc()
            date = self.extract_date(item)
            if date: dates.append(date)
            else:
                print "no date in ::: ",item
                try:
                    dates.append(datetime(2017, 10, 18, 0, 0))
                except Exception:
                    print traceback.format_exc()

        urls = []
        for item in newsdata:
            url = ""
            url = re.search(r"source : ?(.+)", item)
            if url:
                url = url.group(1)
            if url:
                url = url.strip("/")
                urls.append(url)
            else:
                urls.append("")
        newsdata = [re.sub(r"\([\d]+\/[\d]+\/[\d]+\).*" ,"", i).strip() for i in newsdata]
        newsdata = [[re.sub(r"source :.*" ,"", i).strip()] for i in newsdata]
        send_to_para2vec = { "newsletters_flag": True , "p2v_data" : { "news_overview_data" : { "newsletters": []}}}
        send_to_para2vec["p2v_data"]["news_overview_data"]["newsletters"] = newsdata
        print "no. of items before : ",len(newsdata)
        print "request to para2vec submitted"
        job = self.gm_client.submit_job("news_overview", json.dumps(send_to_para2vec))
        res = json.loads(job.result)
        res = res.get("newsletter",[])
        res = sorted(res, key = lambda x:x[0])
        print "no. of items after : ",len(res)
        #flatten newsdata
        newsdata = [i[0] for i in newsdata]
        newsletter = {}
        comp_added = {}
        for item in res:
            category = item[2].title()
            score = item[0]
            # if category in self.categories:
            if category not in newsletter:
                newsletter[category] = []
            if category not in comp_added:
                comp_added[category] = []
            if len(newsletter[category]) < 5:
                index = newsdata.index(item[1])
                url = urls[index]
                date = dates[index]
                # if date > datetime(2017, 12, 11, 0, 0) and "ct.moreover.com" not in url and not url.endswith(".pdf") and companys[index] not in comp_added[category]:
                if companys[index] not in comp_added[category]:
                    comp_added[category].append(companys[index])
                    comp_added[category] = list(set(comp_added[category]))
                if not len(newsletter[category]) >= 3:
                    newsletter[category].append(org_data[index])

        if "news of the week" in newsletter:
            # newsletter["news of the week"] = newsletter["news of the week"][0]
            del newsletter["news of the week"]
        return newsletter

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

    def mergeRecent(self, recent_json, weekly_newsletter):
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
            # print json.dumps(final_json)
        except:
            print "error in sorting by keyword!"
        recent_development = self.categorizeNews(final_json, weekly_newsletter)
        replica_json = self.replicaJson(recent_development)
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

    RecentDevSender().gm_worker.work()
