import json
import time
import pickle
import random
import datetime
import traceback

import gearman
from dateutil import relativedelta
from dateutil.parser import parse
from pymongo import MongoClient

from common.agent3_script import Agent3Functions
from common.get_proxy import GetProxyClass
from common.mongo_get_store import MongoGetStore
from recent_development.keymodification import KeyModification
from recent_development.news_heading_relevancy import NewsHeadingRelevancy


class Agent3Crawler(object):
    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.mongo_obj = MongoGetStore()
        self.agent3_obj = Agent3Functions()
        self.keymodification = KeyModification()
        self.gm_client = gearman.GearmanClient([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker = gearman.GearmanWorker([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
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
            'Connection': 'close',
            "User-Agent": self.user_agent
            }

    def getNews(self, company_id, agent3_last_crawl):
        to_date = datetime.datetime.now().strftime("%Y-%m-%d") + "T12:01:26.576Z"
        if agent3_last_crawl:
            from_date = datetime.datetime.fromtimestamp(agent3_last_crawl).strftime('%Y-%m-%d') + "T12:01:26.576Z"
        else:
            from_date = (datetime.date.today() - relativedelta.relativedelta(months=+12)).strftime("%Y-%m-%d") + "T12:01:26.576Z"
        res = []
        try:
            url = "https://tata.agent3.net/api/accounts/" + company_id + "/articles?limit=200&orderDirection=Descending&dateFrom=" + from_date + "&dateTo=" + to_date
            res = self.session.get(url, headers=self.headers, proxies=self.proxy_dict, timeout=20)
            res = res.json()
            res = res.get("articles", [])
            res = filter(lambda x: False if "twitter.com" in x["sourceUrl"] else True, res)
            # import pdb; pdb.set_trace()
            # print "received response in agent3 :: \n", res
            if not res:
                print "no news found form : ", from_date
        except Exception:
            print "ERROR in getNews", traceback.format_exc()
        return res

    # def start(self):
    #     try:
    #         self.dumpNews()
    #         self.session.close()
    #     except Exception:
    #         self.session.close()
    #         print "Error in start()\n",traceback.format_exc()

    def convertToFormat(self,news):
        # import pdb; pdb.set_trace()
        news_list = []
        try:
            for item in news:
                news_dict = {}
                date = item["publishedDate"].split("T")[0]
                date = str(date)
                date = date.split("-")
                year = date[0]
                new_date = " ".join(date)
                format1 = parse(new_date)
                date = format1.strftime('%d/%m/%Y')
                news_dict = {"heading": item["displayTextSmall"], "date": date, 'link':item["sourceUrl"], "snippet": item["displayTextMedium"]}
                news_list.append(news_dict)
        except Exception:
            print "Error in convertToFormat",traceback.format_exc()
        return news_list

    def extractAgent3(self, gearmanjob, gearmandata ):
        print "call received........\n"
        data_dict = json.loads(gearmandata.data)
        data_dict["data"] = {}
        data_dict["crawler_type"] = "recent_development"
        data_dict["crawler_name"] = "agent3"
        company_dict = data_dict["company_data"]
        company_name, company_id = "", ""
        unique_id = data_dict["unique_id"]
        agent3_last_crawl = data_dict[unique_id].get("agent3_last_crawl", 0)
        stripped_comp_name = ""
        if company_dict:
            company_name = company_dict[0]["company_name"]
            stripped_comp_name = company_dict[0]["stripped_name"]
            search_term = company_dict[0]["search_term"]
        try:
            key_value = data_dict.get("req_obj_agent3", " ")
            if key_value:
                self.session = pickle.loads(data_dict["req_obj_agent3"])
            agent3_out = self.agent3_obj.getMatchedId(stripped_comp_name, search_term, self.session)  # funtion to match company and return agent3Id
            agent3_id = agent3_out["matched_id"]
            agent3_comp_name = agent3_out["agent3_comp_name"]
            if agent3_comp_name and agent3_id:
                print "company matched found on agent 3 : ", agent3_comp_name
            else:
                print "company match not found on agent 3"
            self.agent3_obj.topics_map = self.agent3_obj.updateTopicsMapp(self.session)  # don't remove this call as this ensures auto update
            trending_data = []
            graph_data = {}
            news = []
            print "to find agent3 id", agent3_id
            if agent3_id:
                trending_data = self.agent3_obj.getTrending(agent3_id, agent3_comp_name, self.agent3_obj.interest_ids, self.session)
                # trending_data = trending_data.get("topic_data",{})
                trending_data, graph_data = self.agent3_obj.selectNotificationData(trending_data)
                trending_data = self.agent3_obj.frameSentencesForTrending(trending_data)
                print "trending data : ", trending_data
                news = self.getNews(agent3_id, agent3_last_crawl)
                news = self.convertToFormat(news)
                try:
                    print ">>Before count :", len(news)
                    if news:
                        news = map(
                                lambda d: self.keymodification.changeKeys(d, "agent3", time.time()),
                                NewsHeadingRelevancy().main(news, company_name, stripped_comp_name)
                        )
                except Exception:
                    print "ERROR in News Selection algorithm", traceback.format_exc()
                print ">>After count :", len(news)
            data_dict["data"] = news
            data_dict["fresh_data"] = True if news else False
            data_dict["intent_data"] = {
                "intent_data": trending_data,
                "intent_data_graph": graph_data
            }
            data_dict[unique_id]["crawled_timestamp_dict"] = {"agent3": time.time() if data_dict["data"] else agent3_last_crawl}
        except Exception:
            print "Exception in recent agent3"
            print traceback.format_exc()

        print len(data_dict['data'])
        print data_dict['data']
        self.gm_client.submit_job(str(self.worker_names["recent_development_accumulator"]), data=json.dumps(data_dict), background=True)
        return json.dumps(news)


if __name__ == '__main__':
    # obj = Agent3Crawler()
    # obj.start()
    obj = Agent3Crawler()
    print "waiting for call..."
    obj.gm_worker.work()
