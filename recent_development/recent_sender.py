import json
import time
import datetime
import traceback, os
import pandas as pd
import gearman
import math
# from dateutil.parser import parse
from copy import deepcopy
from common.mongo_get_store import MongoGetStore
from common.data_analyzer import DataAnalyzer
from common.platform_redis import PlatfromCacheDb
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from socketIO_client import SocketIO
from common.update_sourcelink import SourceLink
socketIO = SocketIO('localhost', 9054, transports=['websocket'])


class Helper(object):

    def __init__(self):
        self.readJson()
        super(Helper, self).__init__()
        self.cache_obj = PlatfromCacheDb()
        self.mongo_obj = MongoGetStore()
        self.threshold = -1
        self.content_limit = 50
        self.data_analyzer_obj = DataAnalyzer()
        self.gm_worker = gearman.GearmanWorker([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_client = gearman.GearmanClient([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker.register_task("tata_recent_sender", self.interface)
        self.priority = ['product launches / infrastructure updates','news of the week','geographic and infrastructure expansion', 'mergers and acquisitions / partnerships','financial highlights / strategic initiatives / investments', 'key executives update', 'awards & recognition',  'organizational updates', 'other news']

    def readJson(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)

        with open("recent_development/keyword.json", "r") as main:
            self.keywords = json.load(main)

    def blackListModule(self, diary):
        selected_data = []
        black_listed = []
        try:
            permitted_urls = self.mongo_obj.readRecentBlacklist(
                    diary["company_id"],
                    filter(None, map(lambda d: d["link"], diary["recent_data"]))
            )

            map(
                    lambda d: selected_data.append(d) if self.getParameter(d)[2] > self.threshold and d["link"] in permitted_urls else black_listed.append(d),
                    diary["recent_data"]
            )

            self.mongo_obj.setRecentBlacklist(diary['company_id'], diary["company_name"], black_listed)
            # del black_listed,permitted_urls,selected_data
            print "Before black_listed check ::",len(diary["recent_data"])
            diary["recent_data"] = selected_data
            print "After black_listed check ::",len(diary["recent_data"])
            diary["recent_data"].sort(key=lambda x: datetime.datetime.strptime(x["date"], "%d/%m/%Y").date(), reverse=True)
        except Exception as e:
            print "BLACK LIST MODULE : ", e

    def removeAmbiguity(self, recent_data):
        recent_comp = []
        recent_unique = []
        source_priority = ["kable", "agent3", "bloomberg", "prnews",
        "money_control", "hindu_news", "telecoms", "telecompaper", "nojitter",
        "press_release","capacity_media"]

        print "RA-B>>>>>>>" ,len(recent_data)
        recent_data.sort(key=lambda x: (datetime.datetime.strptime(x["date"], "%d/%m/%Y").date(), source_priority.index(self.getParameter(x)[5])), reverse=True)
        for n_dict in recent_data:
            try:
                headline = n_dict[self.headlineKey(n_dict.keys())]
                link = n_dict["link"]
                if headline.lower() not in recent_comp and link.lower() not in recent_comp:
                    recent_unique.append(n_dict)
                recent_comp.extend([headline.lower(),link.lower()])
            except Exception as e:
                print e
                continue
        print "RA-A>>>>>>>", len(recent_unique)
        # recent_unique.sort(key=lambda x: (datetime.datetime.strptime(x["date"], "%d/%m/%Y").date(), source_priority.index(self.getParameter(x)[5])), reverse=True)
        return recent_unique

    def headlineKey(self, keys):
        feedback_key = filter(lambda k: "@#@" in k, keys)[0]
        return feedback_key

    def updateData(self,each_news):
        try:
            if "link" in each_news:
                if each_news["link"].startswith("//"):
                    each_news["link"] = "http:" + each_news["link"]
                elif each_news["link"].startswith("www") or not each_news["link"].startswith("http"):
                    each_news["link"] = "http://" + each_news["link"]
            try:
                if math.isnan(float(each_news["score"])): each_news["score"] = 0
            except Exception as e:
                each_news["score"] = 0
                print e
        except Exception:
            print traceback.format_exc()
        return each_news

    def mergeMongoToRecent(self, recent_data, mongo_data):
        recent_comp = []
        if len(recent_data) < self.content_limit:
            for n_dict in recent_data:
                try:
                    headline = n_dict[self.headlineKey(n_dict.keys())]
                    link = n_dict["link"]
                    recent_comp.extend([headline.lower(),link.lower()])
                except Exception:
                    print traceback.format_exc()
            for n_dict in mongo_data:
                try:
                    headline = n_dict[self.headlineKey(n_dict.keys())]
                    link = n_dict["link"]
                    if headline.lower() not in recent_comp and link.lower() not in recent_comp:
                        recent_data.append(n_dict)
                    recent_comp.extend([headline.lower(),link.lower()])
                    if len(recent_data) == self.content_limit:
                        break
                except Exception:
                    print traceback.format_exc()
        return recent_data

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
                    weeks = sorted(weeks, key=lambda x: datetime.datetime.strptime(x, '%d %b %Y'))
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

    def saveRecentData(self, diary,instant):
        if diary["stored_data"] and not instant.get('receiver_to_sender', False):
            diary["recent_data"] = self.mergeMongoToRecent(diary["recent_data"], diary["stored_data"]["company_data"]["data"])
        # diary["recent_data"] = sorted(diary["recent_data"], key= lambda news_dict:news_dict["score"],reverse= True)[:50]
        self.blackListModule(diary)
        self.mongo_obj.storeRecentDev({
            "collection_name": self.config["recent_development_collection"],
            "crawled_timestamp" : int(time.time()),
            "crawled_timestamp_dict": diary["crawled_timestamp_dict"],
            "company_name": diary["company_name"],
            "company_data": {"data": diary["recent_data"], "intent_data": diary["intent_data"]},
            "company_id": diary["company_id"],
            "relevancy_checked": 4
            })

    def getParameter(self, recent_news):
        feedback_key = self.headlineKey(recent_news.keys())
        id_val = ""
        source_name = ""
        down_vote = net_result = upvote = 0
        try:
            splitted_val = feedback_key.split("@#@")
            id_val = splitted_val[4].split(":")[-1]
            down_vote = int(splitted_val[2].split(":")[-1])
            net_result = int(splitted_val[3].split(":")[-1])
            upvote = int(splitted_val[1].split(":")[-1])
            source_name = "_".join(splitted_val[4].split(":")[-1].split("_")[:-3])
        except Exception as e:
            print "GET PARAMETER : ", e
        return id_val, down_vote, net_result, upvote, feedback_key, source_name

    def mergeP2VCrawl(self, recent_data, categories_news):
        modified_news = []
        p_dict = {p[1]['headline']: p[0] for p in enumerate(categories_news)}
        for news in recent_data:
            headline = news[self.headlineKey(news.keys())]
            if headline in p_dict:
                p2v_elem = categories_news[p_dict[headline]]
                news.update(dict([
                    ('score', p2v_elem['score']),
                    ('category', p2v_elem['category'])
                ]))
                modified_news.append(news)
        return modified_news

    def getWeeklyNews(self,news_list):
        today = datetime.date.today()
        weekly_news = []
        weekly_news = filter(lambda d: datetime.timedelta(0) >= (datetime.datetime.strptime(d["date"], "%d/%m/%Y").date() - today) >= datetime.timedelta(-7), news_list )
        return weekly_news

    def get_replica_json(self, recent_data):
        replica_json = []
        for each_dict in recent_data:
            id_val, down_vote, net_result, upvote, feedback_key, source_name = self.getParameter(each_dict)
            each_dict.update({"feedback":feedback_key,
            "upvote":upvote, "downvote":down_vote, "net_result":net_result, "source_name":source_name})
            # print each_dict,"\n","*"*50,"\n"
            headline = self.headlineKey(each_dict.keys())
            if headline:
                each_dict["headline"] = each_dict[headline]
                del each_dict[headline]
            replica_json.append(each_dict)
        return replica_json



    def addNews(self,recent_data):
        news_list = []
        for each_category in self.priority:
            if len(news_list) < 5 and recent_data and each_category in recent_data:
                news_list.extend(recent_data[each_category])
                if len(news_list)==5:
                    break
        return news_list


    def sfbMerchant(self, instant, diary,each_instant):
        try:
            update_flag = False
            channel = each_instant['channel']
            ppt_found_flag = each_instant.get("ppt_found", False)
            feedback_flag = each_instant.get("feedback_flag", False)
            acmlr_endmost_call = instant.get('endmost', False)
            receiver_to_sender  = instant.get("receiver_to_sender",False)
            skip_receiver_to_sender = instant.get("skip_receiver_to_sender",False)
            call_to_ppt = bool(not ppt_found_flag and not "ppt_flag" in each_instant)
            consider_call = bool(bool(acmlr_endmost_call or receiver_to_sender) and not skip_receiver_to_sender)
            if not receiver_to_sender:
                stored_data = diary.get('stored_data',{})
                update_flag = self.data_analyzer_obj.recentDevAnalyzer(stored_data,diary["recent_data"],"recent_development")
            data_status = False
            if any(recent_development for recent_development in diary["recent_data"]) :
                data_status = True

            intent_data_graph = diary.get('intent_data',{})
            intent_data_graph = intent_data_graph.get('intent_data_graph',{})
            if not diary.get("intent_data_graph_generated",False) and consider_call:
                self.intentChart(diary["intent_data"].get("intent_data_graph",{}), diary["company_id"], diary["company_name"])
                diary["intent_data_graph_generated"] = True

            if call_to_ppt and consider_call and not diary.get("ppt_call_sent",False):
                data_for_ppt = {
                    "data" : {"recent_data":diary['recent_data'],"intent_data_graph": diary["intent_data"].get("intent_data_graph",{})},
                    "company_data": each_instant["company_data"],
                    "ppt_name" : each_instant["timestamp"],
                    "tab_label" : "recent_development",
                    "channel" : channel,
                    "socket_id" : each_instant["socket_id"],
                    "feedback_flag": feedback_flag,
                    "update_flag": update_flag,
                    "query_details": each_instant.get("query_details",{}),
                    "grouped_socket_id":dict(map(lambda d: (d["socket_id"],d),instant["response_to"]))
                    }
                diary["ppt_call_sent"] = True
                self.gm_client.submit_job("tata_ppt", json.dumps(data_for_ppt), background= True)
                print "::::----CALL TO PPT----::::"

            if channel in ["ui"]:
                news_list_ = diary["replica_json"]
                news_list_ = self.addNews(news_list_)
                news_list_sorted = []
                # widget_news = []
                if news_list_:
                    news_list_sorted = sorted(news_list_,key=lambda k:datetime.datetime.strptime(k['date'], '%d/%m/%Y').date(),reverse =True)[:5]
                    # for each_news in news_list_:
                    #     widget_news_dict={}
                    #     widget_news_dict['headline'] = each_news['headline']
                    #     widget_news_dict['source'] = each_news['source_name']
                    #     widget_news_dict['date'] = each_news['date']
                    #     widget_news.append(widget_news_dict)

                data_to_ui = {
                    'recent_development_data': {
                        "company_data" : {
                            "data":diary["replica_json"],
                            "intent_data" :diary["intent_data"],
                            "widget_data":news_list_sorted
                        }
                    },
                    "replica": {"company_data": diary["replica_json"], "company_name" : diary["company_name"] },
                    "company_name": diary["company_name"],
                    "timestamp" : each_instant["timestamp"],
                    "source_name" : "recent_development",
                    "sId" : each_instant["socket_id"],
                    "company_id": diary["company_id"]
                }
                if each_instant.get("redirect_page_name", "") == "opportunity_page":
                    data_for_opportunity = {
                        "timestamp":each_instant["timestamp"],
                        "uId":each_instant["socket_id"],
                        "opportunity_data":{"recent_news":data_to_ui if diary["replica_json"] else {}}
                    }
                    self.gm_client.submit_job("opportunity_page_accumulator", json.dumps(data_for_opportunity), background=True)
                    print "\tCall to opportunity_page_accumulator"
                elif each_instant.get("redirect_page_name", "") == "propensity_page":
                    data_to_ui["account_id"] = each_instant["company_data"][0].get("SFAccounts_Id","") if each_instant.get("company_data",[]) else ""
                    data_to_ui = json.loads(self.gm_client.submit_job('mongo_reader', json.dumps({
                        "operation":"getPropensityDataRequests",
                        "account_id": each_instant["company_data"][0].get("SFAccounts_Id",""),
                        "email_id": each_instant["email_id"],
                        "user_type": each_instant["user_type"],
                        "widget_key": "recent_development",
                        "data_dict": data_to_ui,
                        }),background=False).result)

                    temp_data = data_to_ui.get('recent_development_data',{}).get('company_data',{}).get('data',{})
                    if temp_data:
                        today = datetime.datetime.strptime(str(datetime.datetime.now()), "%Y-%m-%d %H:%M:%S.%f")
                        filtered_data_to_ui ={}
                        for k,item_list in temp_data.items():
                            temp_list = []
                            for each in item_list:
                                if len(str(each['date']).split('/'))==3:
                                    news_date  = datetime.datetime.strptime(str(each['date']), "%d/%m/%Y")
                                    if (today-news_date).days<60 :temp_list.append(each)
                            if temp_list:filtered_data_to_ui[k] = temp_list
                        data_to_ui['recent_development_data']['company_data']['data']= filtered_data_to_ui
                        if not filtered_data_to_ui:
                            data_to_ui['recent_development_data']['company_data']['widget_data'] = []
                    socketIO.emit("tata_recent_development", data_to_ui)
                else:
                    socketIO.emit("tata_recent_development", data_to_ui)
                    print "---------PLATFORM CALL----------"
            if consider_call:
                heatmap_dict = {"timestamp" : each_instant["timestamp"],
                                "socket_id": each_instant["socket_id"],
                                "unique_id": each_instant["unique_id"],
                                "query": each_instant["query"],
                                "company_name": diary["company_name"],
                                "data":{
                                    "news":diary["replica_json"],
                                    "intent_data" :diary["intent_data"]
                                },
                                "replica_data": diary["replica_json"],
                                "company_id": diary["company_id"],
                                "tab_name": "recent_development",
                                "company_data": each_instant["company_data"],
                                "channel": channel,
                                "crawler_name":"recent_development",
                                "query_details": each_instant.get("query_details",{}),
                                "company_coverage" : each_instant.get('company_coverage',False),
                                'source_file_name' : each_instant.get("source_file_name","")}
                self.gm_client.submit_job('tata_heatmap_accumulator',json.dumps(heatmap_dict), background=True)
                print '::::::---------HEATMAP CALL----------::::::'
            
            if consider_call  and diary["company_id"] and  channel =='ui' :
                coverage_data = {'query':each_instant.get('query',''),'company_id': diary["company_id"],"company_name": diary["company_name"],'tab':'recent_devlopment','data_status': data_status,'channel' : 'ui'}
                coverage_data['sfdc_id'] = each_instant['company_data'][0].get('SFAccounts_Id', '')
                coverage_data['sfdc_name'] = each_instant['company_data'][0].get('SFAccounts_Name', '')
                if each_instant.get('company_coverage',False) :
                    coverage_data['channel'] ='coverage'
                    coverage_data['source_file_name'] = each_instant.get("source_file_name","")
                self.gm_client.submit_job('tata_coverage_mongo_operations',json.dumps(coverage_data),background= True)
                print "---------COVERAGE CALL----------"
        except Exception:
            print "SFB RELATED : ", traceback.format_exc()

    def asmiv3Merchant(self, instant, diary, each_instant):
        print "ASMI v3 CALL "
        keys_to_consider = ["category","headline","snippet","source_name","date"]
        news_data = diary.get("recent_data",[])
        news_data = list(map(lambda nd:dict(filter(lambda x:x[0] in keys_to_consider, nd.items())), news_data))
        data_to_send = {
            "account_id": each_instant["company_data"][0].get("SFAccounts_Id",""),
            "asmi_v3_unique_id" : each_instant["asmi_v3_unique_id"],
            "socket_id" : each_instant["socket_id"],
            "asmi_v3_data" : {
                "v3_data": news_data,
                "v3_data_status": bool(news_data)
                },
            "asmi_v3_job" : each_instant["asmi_v3_job"]
            }
        self.gm_client.submit_job("asmi_v3_accumulator", json.dumps(data_to_send),background=True)
        print "ASMI v3 data sent"

    def newsletterMerchant(self, instant, diary,each_instant):
        newsletter = self.getWeeklyNews(diary["recent_data"])
        channel = each_instant['channel']
        acmlr_endmost_call = instant.get('endmost', False)
        receiver_to_sender = instant.get('receiver_to_sender', False)
        skip_receiver_to_sender = instant.get('skip_receiver_to_sender', False)
        consider_call = bool(bool(acmlr_endmost_call or receiver_to_sender) and not skip_receiver_to_sender)
        try:
            if channel == "newsletter" and consider_call:
                print "--------CALLED NEWSLETTER------ \n\n\n"
                news_to_send = {"company_data": each_instant["company_data"],
                                "recent_development": newsletter,
                                "subscribers": each_instant.get("subscribers", [])}
                self.gm_client.submit_job("newsletter_gather", json.dumps(news_to_send), background=True)
            elif channel == "newsletter" and (receiver_to_sender):
                print "---------SKIPPED SENDER's DIRECT REQUEST----------"
            if channel == "analyst_newsletter" and consider_call:
                print "--------CALLED ANALYST NEWSLETTER------ \n\n\n"
                news_to_send = {
                    "company_data": each_instant["company_data"],
                    "threads": each_instant["threads"],
                    "socket_id": each_instant["socket_id"],
                    "recipient_id": each_instant["recipient_id"],
                    "recent_development": newsletter,
                    "newsletter_id": each_instant["newsletter_id"],
                    "accumulate_id": each_instant["accumulate_id"],
                    # "newsletter_companys" : instant["newsletter_companys"],
                    'newsletter_time' : each_instant['newsletter_time'],
                    "emitOnSocket" : each_instant["emitOnSocket"]
                }
                self.gm_client.submit_job("tata_analyst_newsletter_accumulator", json.dumps(news_to_send), background=True)
            elif channel == "analyst_newsletter" and (receiver_to_sender):
                print "---------SKIPPED SENDER's DIRECT REQUEST----------"

        except Exception:
            print "NEWSLETTER RELATED : ", traceback.format_exc()

    def post_office(self,diary,instant):
        replica_json_={}
        for k,v in diary["replica_json"].items():
            replica_json_[k] = [{a:SourceLink(b) if a=='link' else b for a,b in ech.items()} for ech in v]
        if replica_json_: diary["replica_json"] = replica_json_
        for each_instant in instant["response_to"]:
            print "CHANNEL :",each_instant["channel"]
            try:
                if each_instant["channel"] in ["newsletter","analyst_newsletter"]:
                    self.newsletterMerchant(instant, diary,each_instant)
                elif each_instant["channel"] in ["asmi_v3"]:
                    self.asmiv3Merchant(instant, diary, each_instant)
                else:
                    self.sfbMerchant(instant, diary,each_instant)
            except Exception:
                print traceback.format_exc()


class RecentDevSender(Helper):

    def __init__(self):
        super(RecentDevSender, self).__init__()

    def callPara2Vec(self, categories_news, news_batch, count):
        try:
            send_to_para2vec = {
                "newsletters_flag": True,
                "p2v_data": {
                    "news_overview_data": {
                        "newsletters": []
                    }
                }
            }
            send_to_para2vec["p2v_data"]["news_overview_data"]["newsletters"] = filter(None, map(lambda n: [n], news_batch))
            print "no. of items before : ", len(news_batch)
            print "request to para2vec submitted"
            job = self.gm_client.submit_job("news_overview", json.dumps(send_to_para2vec))
            res = json.loads(job.result)
            res = res.get("newsletter", [])
            print "no. of items after : ", len(res)

            for l in res:
                try:
                    if not math.isnan(float(l[0])):
                        categories_news.append({"score": l[0], "category": l[2], "headline": l[1]})
                        count += 1
                except Exception:
                    print traceback.format_exc()
            # del job,res,send_to_para2vec
        except Exception:
            print traceback.format_exc()
        return count

    def p2VModule(self, diary):
        print "inside p2v module"
        try:
            recent_ls_news = map(lambda d: d[self.headlineKey(d.keys())], diary["recent_data"])
            recent_news_batch = map(lambda i: recent_ls_news[i:i+self.content_limit], range(0, len(recent_ls_news), self.content_limit))
            categories_news, count = [], 0
            for news_batch in recent_news_batch:
                count = self.callPara2Vec(categories_news, news_batch, count)
                if count >= self.content_limit:
                    break
            diary["recent_data"] = self.mergeP2VCrawl(diary["recent_data"], categories_news)
        except Exception:
            print "Exception : ",traceback.format_exc()
        # del count, recent_ls_news, recent_news_batch

    def interface(self, g_, g_data):
        print "\n+++++++call received++++++++"
        instant = json.loads(g_data.data)
        diary = {}
        diary["company_name"] = instant["company_name"]
        diary["company_id"] = instant["company_id"]
        print "company_name : ",diary["company_name"]
        if not instant["recent_development"]["redis_data"]:
            diary["replica_json"] = {}
            diary["stored_data"] = instant["recent_development"]["stored_data"]
            diary["recent_json"] = instant["recent_development"]["module_data"]["data"]                        # {"data":   "intent_data": }
            diary["recent_data"] = self.removeAmbiguity(diary["recent_json"])
            diary["intent_data"] = instant["recent_development"]["module_data"]["intent_data"]
            diary["crawled_timestamp_dict"] = instant["recent_development"]["crawled_timestamp_dict"]
            if not instant.get('receiver_to_sender', False): self.p2VModule(diary)
            self.saveRecentData(diary,instant)
            map(lambda each_news: diary["replica_json"].setdefault(each_news["category"],[]).append(self.updateData(each_news)),self.get_replica_json(diary["recent_data"]))
            self.cache_obj.storeTabData(
                "recent_development",
                diary["company_id"],
                {"data": diary["replica_json"], "intent_data": diary["intent_data"]},
                diary["replica_json"],
                diary["crawled_timestamp_dict"]
            )
        else:
            diary["recent_json"] = instant["recent_development"]["redis_data"]["company_data"]
            diary["replica_json"] = diary["recent_json"]["data"]
            diary["recent_data"] =  sum(diary["replica_json"].values(),[])  if diary["replica_json"] else []
            diary["intent_data"] = diary["recent_json"]["intent_data"]
            diary["stored_data"] = []
        self.post_office(diary,instant)
        print "DONE WITH THE JOB"
        return ""

if __name__ == '__main__':
    RecentDevSender().gm_worker.work()
