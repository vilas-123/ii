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
        self.gm_worker.register_task(str(self.worker_names["recent_sender"]), self.interface)

    def readJson(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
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
            diary["recent_data"] = selected_data
            diary["recent_data"].sort(key=lambda x: datetime.datetime.strptime(x["date"], "%d/%m/%Y").date(), reverse=True)
        except Exception as e:
            print "BLACK LIST MODULE : ", e
    
    def removeAmbiguity(self, recent_data):
        recent_comp = []
        recent_unique = []
        source_priority = ["kable", "agent3", "bloomberg", "prnews","money_control", "hindu_news", "telecoms", "telecompaper", "nojitter","press_release","capacity_media"]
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
        if diary["stored_data"] and not (instant.get('bypass_crawler', False) or instant.get("feedback_flag", False)):
            diary["recent_data"] = self.mergeMongoToRecent(diary["recent_data"], diary["stored_data"]["company_data"]["data"])
        # diary["recent_data"] = sorted(diary["recent_data"], key= lambda news_dict:news_dict["score"],reverse= True)[:50]
        self.blackListModule(diary)
        self.mongo_obj.storeRecentDev({
            "collection_name": self.config["recent_development_collection"],
            "crawled_timestamp" : time.time(),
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

    def sfbMerchant(self, instant, diary):
        try:
            channel = instant['channel']
            update_flag = False
            ppt_found_flag = instant.get("ppt_found", False)
            feedback_flag = instant.get("feedback_flag", False)
            acmlr_endmost_call = instant.get('endmost', False)
            bypass_crawler = instant.get('bypass_crawler', False)
            skip_newsletter_call = instant.get('skip_newsletter_call', False)

            if "bypass_crawler" not in instant:
                update_flag = self.data_analyzer_obj.recentDevAnalyzer(diary.get("stored_data",{}), diary["recent_data"], "recent_development")

            bot_data_dict = {"timestamp" : instant["timestamp"],
                "socket_id": instant["socket_id"],
                "query": instant["query"],
                "company_name": diary["company_name"],
                "data": {"data":diary["replica_json"],"intent_data" :diary["intent_data"]},
                "replica_data": diary["replica_json"],
                "company_id": diary["company_id"],
                "tab_name": "recent_development",
                "company_dict": instant["company_data"],
                "channel": channel,
                "query_details": instant.get("query_details",{})}

            heatmap_dict = {"timestamp" : instant["timestamp"],
                "socket_id": instant["socket_id"],
                "unique_id":instant["socket_id"]+"_"+str(instant["timestamp"]),
                "query": instant["query"],
                "company_name": diary["company_name"],
                "data": {"news":diary["replica_json"],"intent_data" :diary["intent_data"]},
                "replica_data": diary["replica_json"],
                "company_id": diary["company_id"],
                "tab_name": "recent_development",
                "company_data": instant["company_data"],
                "channel": channel,
                "crawler_name":"recent_development",
                "query_details": instant.get("query_details",{})}

            # if ("bypass_crawler" in instant and instant["bypass_crawler"]):
            #     update_flag = True
            if (not ppt_found_flag and not "ppt_flag" in instant) and (bypass_crawler or acmlr_endmost_call) and not skip_newsletter_call:
                intent_data_graph = diary.get('intent_data',{})
                intent_data_graph = intent_data_graph.get('intent_data_graph',{})
                data_for_ppt = {
                    "data" : {"recent_data":diary['recent_data'],"intent_data_graph": diary["intent_data"].get("intent_data_graph",{})},
                    "company_data": instant["company_data"],
                    "ppt_name" : instant["timestamp"],
                    "tab_label" : "recent_development",
                    "channel" : channel,
                    "socket_id" : instant["socket_id"],
                    "req_obj_kable" : instant["req_obj_kable"],
                    "req_obj_iv" : instant["req_obj_iv"],
                    "req_obj_discover" : instant["req_obj_discover"],
                    "feedback_flag": feedback_flag,
                    "update_flag": update_flag,
                    "query_details": instant.get("query_details",{})
                    }

                self.intentChart(diary["intent_data"].get("intent_data_graph",{}), diary["company_id"], diary["company_name"])
                self.gm_client.submit_job(str(self.worker_names["tata_ppt"]), json.dumps(data_for_ppt), background= True)
            
            data_status = False
            if any(recent_development for recent_development in diary["recent_data"]) :
                data_status = True
                if channel in ["SFB","sfb_online"]:
                    if "ppt_flag" in instant:

                        socketIO.emit('platform_tab_data_bot', bot_data_dict)
                        print "\n\n\n---------SOCKET CALL----------","BOT"
                else:
                    socketIO.emit('tata_recent_development', {'recent_development_data': { "company_data" : {"data":diary["replica_json"],"intent_data" :diary["intent_data"]}},
                                                            "replica": {"company_data": diary["replica_json"], "company_name" : diary["company_name"] },
                                                            "company_name": diary["company_name"],
                                                            "timestamp" : instant["timestamp"],
                                                            "source_name" : "kable",
                                                            "sId" : instant["socket_id"],
                                                            "company_id": diary["company_id"]})
                    
                    
                    print "\n\n\n---------SOCKET CALL----------","PLATFORM"

            elif channel not in ["SFB","sfb_online"]:
                socketIO.emit('tata_recent_development', {'recent_development_data': {}, "sId" : instant["socket_id"],"company_id": diary["company_id"]})
                print "\n\n\n---------SOCKET CALL----------","PLATFORM"


            elif update_flag:
                if "ppt_flag" in instant:
                    socketIO.emit('platform_tab_data_bot', bot_data_dict)
            if (bypass_crawler or acmlr_endmost_call) and not skip_newsletter_call:
                self.gm_client.submit_job('tata_heatmap_accumulator',json.dumps(heatmap_dict), background=True)
                print 'data sent to heatmap'
                
            if ((bypass_crawler or acmlr_endmost_call) and not skip_newsletter_call) and diary["company_id"] and  channel =='ui' :
                # coverage_channel = 'ui'
                # if instant.get('company_coverage',False) : coverage_channel='coverage'
                # if instant.get('query','') : self.gm_client.submit_job('tata_coverage_mongo_operations', json.dumps({'query':instant.get('query',''),'company_id': diary["company_id"],"company_name": diary["company_name"],'tab':'recent_devlopment','data_status': data_status,'channel' : coverage_channel}), background= True)
                
                coverage_data = {'query':instant.get('query',''),'company_id': diary["company_id"],"company_name": diary["company_name"],'tab':'recent_devlopment','data_status': data_status,'channel' : 'ui'}
                if instant.get('company_coverage',False) :
                    coverage_data['channel'] ='coverage'
                    coverage_data['source_file_name'] = instant.get("source_file_name","")
                self.gm_client.submit_job('tata_coverage_mongo_operations',json.dumps(coverage_data),background= True)
                
        except Exception:
            print "SFB RELATED : ", traceback.format_exc()

    def newsletterMerchant(self, instant, diary):
        newsletter = self.getWeeklyNews(diary["recent_data"])
        channel = instant['channel']
        acmlr_endmost_call = instant.get('endmost', False)
        bypass_crawler = instant.get('bypass_crawler', False)
        skip_newsletter_call = instant.get('skip_newsletter_call', False)
        try:
            if channel == "newsletter" and (bypass_crawler or acmlr_endmost_call) and not skip_newsletter_call:
                print "--------CALLED NEWSLETTER------ \n\n\n"
                news_to_send = {"company_data": instant["company_data"],
                                "recent_development": newsletter,
                                "subscribers": instant.get("subscribers", [])}
                self.gm_client.submit_job("newsletter_gather", json.dumps(news_to_send), background=True)
            elif channel == "newsletter" and (bypass_crawler):
                print "\n\n\n---------SKIPPED SENDER's DIRECT REQUEST----------"
            if channel == "analyst_newsletter" and (bypass_crawler or acmlr_endmost_call) and not skip_newsletter_call:
                print "--------CALLED ANALYST NEWSLETTER------ \n\n\n"
                news_to_send = {
                    "company_data": instant["company_data"],
                    "threads": instant["threads"],
                    "socket_id": instant["socket_id"],
                    "recipient_id": instant["recipient_id"],
                    "recent_development": newsletter,
                    "newsletter_id": instant["newsletter_id"],
                    "accumulate_id": instant["accumulate_id"],
                    # "newsletter_companys" : instant["newsletter_companys"],
                    'newsletter_time' : instant['newsletter_time'],
                    "emitOnSocket" : instant["emitOnSocket"]
                }
                self.gm_client.submit_job("tata_analyst_newsletter_accumulator", json.dumps(news_to_send), background=True)
            elif channel == "analyst_newsletter" and (bypass_crawler):
                print "\n\n\n---------SKIPPED SENDER's DIRECT REQUEST----------"

        except Exception:
            print "NEWSLETTER RELATED : ", traceback.format_exc()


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
        print "call received ......"
        instant = json.loads(g_data.data)
        diary = {}
        data_changed = []
        channel = instant["channel"]
        unique_id = instant["unique_id"]
        company_dict = instant["company_data"]
        acmlr_endmost_call = instant.get('endmost', True)
        bypass_crawler = instant.get('bypass_crawler', False)
        skip_newsletter_call = instant.get('skip_newsletter_call', False)
        if company_dict:
            diary["company_name"] = company_dict[0]["company_name"]
            diary["company_id"] = company_dict[0]["id"]

        if not instant["platform_redis_data"]:
            diary["replica_json"] = {}
            diary["stored_data"] = instant.get("stored_data",{})
            diary["recent_json"] = instant[unique_id]                        # {"data":   "intent_data": }
            diary["recent_data"] = self.removeAmbiguity(filter(None,diary["recent_json"]["data"]))
            diary["intent_data"] = diary["recent_json"]["intent_data"]
            diary["crawled_timestamp_dict"] = diary["recent_json"]["crawled_timestamp_dict"]
            if not (instant.get('bypass_crawler', False) or instant.get("feedback_flag", False)):
                self.p2VModule(diary)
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
            diary["recent_json"] = instant["platform_redis_data"]["company_data"]
            diary["replica_json"] = diary["recent_json"]["data"]
            diary["recent_data"] =  sum(diary["replica_json"].values(),[])  if diary["replica_json"] else []
            diary["intent_data"] = diary["recent_json"]["intent_data"]
            diary["stored_data"] = {}


        try:
            if channel in ["newsletter","analyst_newsletter"]:
                self.newsletterMerchant(instant, diary)
            if channel not in ["newsletter","analyst_newsletter"]:
                self.sfbMerchant(instant, diary)
        except Exception:
            print traceback.format_exc()

        return ""




if __name__ == '__main__':
    RecentDevSender().gm_worker.work()
