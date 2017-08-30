import random, os, pickle
import json, re, gearman
import requests,traceback
from bs4 import BeautifulSoup
from common.get_proxy import GetProxyClass
import time,datetime
from dateutil import relativedelta
import pymongo
from common.mongo_get_store import MongoGetStore
from fuzzywuzzy import fuzz
from recent_development.agent3_script import Agent3Functions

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
        mongo_client = pymongo.MongoClient("localhost", 27017)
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
        
        # self.session = self.agent3Login()
        
        # self.saveCompaniesMapping()
        # self.fetchData()
        # self.readData()
    
    
    
    def saveCompaniesMapping(self):
        companies_map = self.callApiCompaniesMapping()
        if companies_map:
            [i.update({"crawled_time" : int(time.time())}) for i in companies_map]
            bulk_op = self.mongo_db["agent3CompaniesMap"].initialize_ordered_bulk_op()
            for item in companies_map:
                bulk_op.find({'id': item["id"]}).upsert().update({'$set':item})
            bulk_op.execute()
            # cursor = self.mongo_db["agent3CompaniesMap"].distinct("id")
    
    def callApiCompaniesMapping(self):
        company_map = []
        try:
            url = "https://tata.agent3.net/api/accounts/all"
            res = self.session.get(url, headers=self.headers, proxies = self.proxy_dict, timeout = 10)
            company_map = res.json()
            company_map = company_map.get("results", [])
        except Exception:
            print "\nError in getCompaniesMapping\n",traceback.format_exc()
        return company_map
    
    def getNews(self, company_id):
        from_date = (datetime.date.today() - relativedelta.relativedelta(months=+1)).strftime("%Y-%m-%d") + "T15:42:29.218Z"
        to_date = datetime.datetime.now().strftime("%Y-%m-%d") + "T15:42:29.218Z"
        res = []
        try:
            url = "https://tata.agent3.net/api/accounts/" + company_id +"/articles?limit=20&orderDirection=Descending&dateFrom=" + from_date + "&dateTo=" + to_date
            res = self.session.get(url, headers=self.headers, proxies = self.proxy_dict, timeout = 20)
            res = res.json()
            res = res.get("articles", [])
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
        output = {}
        news_list = []
        try:
            
            for item in news:
                date = item["publishedDate"].split("T")[0]
                year = date.split("-")[0]
                date = date.replace("-","/")
                date = "(" + date + ")"
                news_string = item["displayTextSmall"] + ' ' + date + ' Source :' + item["sourceUrl"]
                news_list.append(news_string)
                output[year] = news_list
        except Exception:
            print "Error in convertToFormat",traceback.format_exc()
        return output

    def updateCompanyMapp(self):
        doc = self.mongo_db["agent3CompaniesMap"].find_one()
        if doc and "crawled_time" in doc:
            last_crawl_time = doc["crawled_time"]
            time_now = int(time.time())
            time_diff = datetime.timedelta(seconds = time_now - last_crawl_time)
            time_diff = time_diff.days
            if time_diff > 7:
                self.saveCompaniesMapping()
        else:
            self.saveCompaniesMapping()
            
            
    def matchName(self, stripped_comp_name, comp_id_list):
        top_scorer = {}
        comp = ' ' + self.cleanString(stripped_comp_name) + ' '
        
        for agent_dict in comp_id_list:
            agent_comp = ' ' + agent_dict["name"] + ' '
            score = fuzz.token_sort_ratio(comp, agent_comp)
            agent_dict.update({"score" : score})
        comp_id_list = sorted(comp_id_list, key=lambda x:x["score"], reverse = True)
        # score_list = [i for i in score_list if i[1] > 90]
        top_scorer_temp = comp_id_list[0]
        if top_scorer_temp["score"] > 90:
            top_scorer = top_scorer_temp
        return top_scorer
    
    def cleanString(self, comp_name):
       comp_name = comp_name.lower().strip()
       comp_name = re.sub(r"&", "and", comp_name)
       comp_name = re.sub(r"[^a-z\d]", " ", comp_name)
       comp_name = re.sub(r"\s+", " ", comp_name)
       comp_name = comp_name.strip()
       return comp_name
    
    
    def getMatchedId(self, stripped_comp_name):
        
        output = {
            "matched_id" : "",
            "agent3_comp_name" : "" 
                  }
        try:
            matched_id = ""
            cursor = self.mongo_db["agent3CompaniesMap"].find()
            comp_id_list = []
            for item in cursor:
                curr_dict = {}
                curr_dict["id"] = item["id"]
                curr_dict["name"] = self.cleanString(item["name"])
                comp_id_list.append(curr_dict)
            matched_dict = self.matchName(stripped_comp_name, comp_id_list)
            if matched_dict:
                output["matched_id"] = matched_dict["id"]
                output["agent3_comp_name"] = matched_dict["name"]
                
        except Exception:
            print "ERROR in getMatchedId", traceback.format_exc()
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
        if crawl_status:
            data_dict["fresh_data"] = True
            try:
                self.session = pickle.loads(data_dict["req_obj_agent3"])
                # #temporary fix for demo
                # self.session = self.agent3_obj.getSession()                
                self.updateCompanyMapp()
                agent3_out = self.getMatchedId(stripped_comp_name) #funtion to match company and return agent3Id
                agent3_id = agent3_out["matched_id"]
                agent3_comp_name = agent3_out["agent3_comp_name"]
                if agent3_comp_name and agent3_id:
                    print "company matched found on agent 3 : ",agent3_comp_name
                else:
                    print "company match not found on agent 3"
                # self.topics_map = self.updateTopicsMapp()
                self.agent3_obj.topics_map = self.agent3_obj.updateTopicsMapp(self.session) # don't remove this call as this ensures auto update
                trending_data = self.agent3_obj.getTrending(agent3_id, agent3_comp_name, self.agent3_obj.interest_ids, self.session)
                # trending_data = trending_data.get("topic_data",{})
                
                #conflict

                #self.agent3_obj.session = self.session
                #self.agent3_obj.topics_map = self.agent3_obj.updateTopicsMapp() # don't remove this call as this ensures auto update
                #trending_data = self.agent3_obj.getTrending(agent3_id, agent3_comp_name, self.agent3_obj.interest_ids)
                #trending_data = trending_data.get("topic_data",{})

                trending_data = self.agent3_obj.selectNotificationData(trending_data)
                trending_data = self.agent3_obj.frameSentencesForTrending(trending_data)
                print "trending data : ",trending_data
                news = self.getNews(agent3_id)
                news = self.convertToFormat(news)
                news["intent_data"] = trending_data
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
