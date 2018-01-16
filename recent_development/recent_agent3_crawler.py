import random, os, pickle
import json, re, gearman
import requests,traceback
from bs4 import BeautifulSoup
from common.get_proxy import GetProxyClass
import time,datetime
from dateutil import relativedelta
from pymongo import MongoClient
from common.mongo_get_store import MongoGetStore
from fuzzywuzzy import fuzz
from common.agent3_script import Agent3Functions
from dateutil.parser import parse
from recent_development.relevant_checker import *
from recent_development.news_heading_relevancy import NewsHeadingRelevancy

class Agent3Crawler(object):
    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.mongo_obj = MongoGetStore()
        self.agent3_obj = Agent3Functions()
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["recent_development_agent3"]), self.extractAgent3)

        self.username = "tanvi.anand@tatacommunications.com"
        self.passwd = "Coldplay2017"
        if self.config["mongo_security_flag"]:
            mongo_client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        else:
            mongo_client = MongoClient()
        # mongo_client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        MONGO_DB = "tata_company_data"
        self.mongo_db = mongo_client[MONGO_DB]

        self.proxy_dict = GetProxyClass().getProxy()
        user_agents_list = [
                "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.36",
                # "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.36",
                # "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/41.0.2227.0 Safari/537.36"

                ]
        self.user_agent = random.choice(user_agents_list)
        self.headers = {
            'Connection':'close',
            "User-Agent": self.user_agent
            }


    def getNews(self, company_id):
        from_date = (datetime.date.today() - relativedelta.relativedelta(months=+1)).strftime("%Y-%m-%d") + "T12:01:26.576Z"
        to_date = datetime.datetime.now().strftime("%Y-%m-%d") + "T12:01:26.576Z"
        res = []
        # payload = {
        #     "type":"account",
        #     "focusAreas":[
        #         "66u4jlvKh0qt5_g2Xl1yzQ",
        #         "98ENl-w4DUC5onwXMkOZmQ",
        #         "CdkPUdrYjUiZDh-xvgOAVw",
        #         "GmZgbcFFEEqKlehqobcHiQ",
        #         "UXwmWeINVU6_TPeFbRPI-g",
        #         "ZcGaI0hrS0O9WdjZe02qvg",
        #         "bMMwyMAq7EKS6B72W815Ww",
        #         "cy2na9Dv4EGpSxvvFi2kUA",
        #         "hLe4NssfsEetHm5_vaOtTw",
        #         "nMqDwk9h-kSsF1gUNxmOfA",
        #         "tD4SKK-nSkeoR5R1mKyaFA",
        #         "tx_OwrjFjk6Lt1yfg_dpAg",
        #         "u3BwK7LVzUGGZeeKML4R5g",
        #         "vkd_vYIeMEKcOqWNYLGYhw",
        #         "w_BxT9QWVEKec8w6ISPjOg"
        #         ],
        #         "competitors":[],
        #         "executives":[]
        #     }
        try:
            # news_url = "https://tata.agent3.net/api/focusAreas/" + company_id + "/news?limit=100&orderDirection=Descending&dateFrom=" + from_date + "&dateTo=" + to_date
            url = "https://tata.agent3.net/api/accounts/" + company_id +"/articles?limit=50&orderDirection=Descending&dateFrom=" + from_date + "&dateTo=" + to_date
            res = self.session.get(url, headers=self.headers, proxies = self.proxy_dict, timeout = 20)
            res = res.json()
            res = res.get("articles", [])
            res = filter(lambda x : False if "twitter.com" in x["sourceUrl"] else True, res )
            if not res:
                print "no news found for last 30 days"
        except Exception:
            print "ERROR in getNews",traceback.format_exc()
        return res


    def start(self):
        try:
            # news = self.getNews("Buexlr8vpEWbNnjFosVHdQ")
            self.dumpNews()
            self.session.close()
        except Exception:
            self.session.close()
            print "Error in start()\n",traceback.format_exc()

    def convertToFormat(self,news):
        today = datetime.datetime.now()
        output = {}
        news_list = []
        try:
            for item in news:
                date = item["publishedDate"].split("T")[0]
                date = str(date)
                date = date.split("-")
                year = date[0]
                new_date = " ".join(date)
                format1 = parse(new_date)
                # print format1.month
                # print today.month
                # print("...............................")
                #
                date = format1.strftime('%d/%m/%Y')
                date = "(" + date + ")"
                print date
                news_string = item["displayTextSmall"] + ' ' + date + ' Source :' + item["sourceUrl"]
                news_list.append(news_string)
                output[year] = news_list
        except Exception:
            print "Error in convertToFormat",traceback.format_exc()
        return output



    def extractAgent3(self, gearmanjob, gearmandata ):
        print "call received........\n"
        data_dict = json.loads(gearmandata.data)
        recent_development_data = {}
        data_dict["data"] = {}
        data_dict["crawler_type"] = "recent_development"
        data_dict["crawler_name"] = "agent3"
        data_dict["fresh_data"] = False
        company_dict = data_dict["company_data"]
        company_name , company_id = "",""
        unique_id = data_dict["unique_id"]
        data_from_mongo = data_dict[unique_id].get("agent3", {})
        crawl_status = data_dict[unique_id].get("agent3_crawl_status", True)
        stripped_comp_name = ""
        if company_dict:
            company_name = company_dict[0]["company_name"]
            company_id = company_dict[0]["id"]
            stripped_comp_name = company_dict[0]["stripped_name"]
            search_term = company_dict[0]["search_term"]
        if crawl_status:
            data_dict["fresh_data"] = True
            try:
                key_value=data_dict.get("req_obj_agent3"," ")
                if key_value:
                    self.session = pickle.loads(data_dict["req_obj_agent3"])
                # #temporary fix for demo
                # self.session = self.agent3_obj.getSession()

                agent3_out = self.agent3_obj.getMatchedId(stripped_comp_name, search_term, self.session) #funtion to match company and return agent3Id
                agent3_id = agent3_out["matched_id"]
                agent3_comp_name = agent3_out["agent3_comp_name"]
                if agent3_comp_name and agent3_id:
                    print "company matched found on agent 3 : ",agent3_comp_name
                else:
                    print "company match not found on agent 3"
                # self.topics_map = self.updateTopicsMapp()
                self.agent3_obj.topics_map = self.agent3_obj.updateTopicsMapp(self.session) # don't remove this call as this ensures auto update
                trending_data = []
                graph_data = {}
                news = {
                    "intent_data" : [],
                    "intent_data_graph" : {}
                }
                if agent3_id:
                    trending_data = self.agent3_obj.getTrending(agent3_id, agent3_comp_name, self.agent3_obj.interest_ids, self.session)
                    # trending_data = trending_data.get("topic_data",{})
                    trending_data, graph_data = self.agent3_obj.selectNotificationData(trending_data)
                    trending_data = self.agent3_obj.frameSentencesForTrending(trending_data)
                    print "trending data : ",trending_data
                    news = self.getNews(agent3_id)

                    # x = time.time()

                    #get redirected url (to solve ct.moreover issue)
                    # for i,v_dict in enumerate(news):
                    #     redirected_url = v_dict["sourceUrl"]
                    #
                    #     try:
                    #         redirected_url = self.session.get(redirected_url).url
                    #     except Exception as e:
                    #         print "error in getting redirected url using original"
                    #
                    #     v_dict["sourceUrl"] = redirected_url
                    # print ">>>>",time.time() - x
                    news = self.convertToFormat(news)
                    try:
                        print ">>Before"
                        print json.dumps(news, indent = 4)
                        # news = filterNews(news, stripped_comp_name)
                        if news:
                            for key, value  in news.iteritems():
                                if key not in ["intent_data", "intent_data_graph"]:
                                    news[key] = NewsHeadingRelevancy().main(value,company_name, stripped_comp_name )
                        # news = NewsHeadingRelevancy.main(news,company_name, stripped_comp_name )
                    except Exception:
                        print "ERROR in News Selection algorithm", traceback.format_exc()

                    print ">>After"
                    print json.dumps(news, indent = 4)
                    news["intent_data"] = trending_data
                    news["intent_data_graph"] = graph_data
                data_dict["data"] = news
                # if news:
                #     print "got news : ",news
            except Exception as e:
                print "Exception in recent agent3", traceback.format_exc()
        else:
            data_dict["data"] = data_from_mongo
            print "Got data from mongo ..."
        # print json.dumps(news, indent = 4)
        self.gm_client.submit_job(str(self.worker_names["recent_development_accumulator"]), data=json.dumps(data_dict), background = True)
        return json.dumps(news)


if __name__ == '__main__':
    # obj = Agent3Crawler()
    # obj.start()
    obj = Agent3Crawler()
    print "waiting for call..."
    obj.gm_worker.work()
    print "dgfsgdf"
