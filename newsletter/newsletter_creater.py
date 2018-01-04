import re,os
import gearman
import redis
from pymongo import MongoClient
from datetime import datetime
from common.get_proxy import GetProxyClass
import pickle
import time
import traceback
import json
from time import sleep
from tatabot.telegram_alarm.telegram_alarm import TelegramAlarm
from common.mongo_get_store import MongoGetStore
from SocketServer import BaseServer

# class RequestHandler():
#     
# socketserver = BaseServer(9999, RequestHandler)


class NewsLetterCreator(object):
    
    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task("newsletter", self.mainCreater )
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=14)
        self.mongo_obj = MongoGetStore()
        self.proxy_dict = GetProxyClass().getProxy()
        self.req_obj_discover = ""
        self.req_obj_iv = ""
        self.req_obj_kable = ""
        self.req_obj_agent3 = ""
        self.telegram_alarm = TelegramAlarm()
        with open("./newsletter/track_accounts_map.json", "r") as cf:
            self.all_comp = json.load(cf)
        
        self.categories = [
                                "news of the week", 
                                "product / infrastructure updates", 
                                "m & a / partnership", 
                                "strategic insights",   
                                "awards & recognition", 
                                "financial highlights", 
                            ]
        self.para2vec_data = []    
    
    def mainCreater(self, gjob, gdata):
        try:
            
            json_data = json.loads(gdata.data)
            recent_data = json_data["company_data"]
            company_name = json_data["company_name"]
            print "call received for : ",company_name
            if not os.path.exists('newsletter/companywiseoutput'):
                os.mkdir('newsletter/companywiseoutput')
            with open('newsletter/companywiseoutput/' + company_name + '.json','w') as f:
                json.dump(json_data,f, indent = 4)
                
            print "-"*30
            print ">>>>>>>",company_name
            print "-"*30
            crawler_calls = json_data["crawler_calls"]
            bypass_crawler = json_data["bypass_crawlers"]
            all_received_sources = json_data["all_received_sources"]
            
            print "crawler_calls: ", crawler_calls, "\n bypass_crawler: ", bypass_crawler, "\n all_received_sources:", all_received_sources
            
            for k,v in recent_data.iteritems():
                if k.isdigit():
                    v = [i+"@company@"+company_name for i in v]
                    recent_data[k] = v
            redis_data = self.redis_obj.get("NEWSLETTER")
            if redis_data:
                redis_data = json.loads(redis_data)
            else:
                redis_data = {}
            if (not ( bypass_crawler and crawler_calls)) or (len(all_received_sources) == len(self.config["recent_sources"])):
                if company_name not in redis_data:
                    redis_data[company_name] = {}
                redis_data[company_name]["recent_data"] = recent_data
                # import pdb
                # pdb.set_trace()
                self.redis_obj.setex("NEWSLETTER", 360, json.dumps(redis_data))
                all_comps = [i.lower() for i in self.all_comp.keys()]
                all_redis_comps = [i.lower() for i in redis_data.keys()]
                
                print "All keys >>>>>>>>",len(all_comps)
                print "redis keys >>>>>>>>",len(redis_data.keys())
                print "pending : ",list(set(all_comps) - set(all_redis_comps))
                if len(redis_data.keys()) == len(self.all_comp.keys()):
                    print "All data captured"
                    companies = redis_data.keys()
                    print companies
                    # raw_input("----")
                    if companies:
                        for company in companies:
                            news = redis_data[company].get('recent_data', {})
                            # news_keys = news.keys()
                            # del_news_keys = [i for i in a if i.isdigit()]
                            for k,v in news.iteritems():
                                if k.isdigit():
                                    
                                    # print v
                                    self.para2vec_data += v
                                    print "total news : ",len(self.para2vec_data)
                        # print self.para2vec_data
                        # raw_input("---")
                        print "total news : ",len(self.para2vec_data)
                        # raw_input("---")
                        self.para2vec_data = [i for i in self.para2vec_data if i and i[0]]
                        self.callPara2Vec(self.para2vec_data)
                    self.redis_obj.flushdb()
        except Exception as er2:
            print er2, traceback.format_exc()
        # print json.dumps(redis_data, indent = 4)
        return json.dumps({})

    def getNewsArticle(self, url):
        article = Article(url)
        article.download()
        article.parse()
        article.nlp()
        return article.summary

    def callPara2Vec(self, newsdata):
        newsdata = [i.strip().lower() for i in newsdata]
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
            item = re.sub("\s+", "", item)
            date = ""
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
            
            if date:
                dates.append(date)
            else:
                print "no date in ::: ",item
                
                try:
                    dates.append(datetime(2017, 10, 18, 0, 0))
                except Exception:
                    print traceback.format_exc()
                    import pdb
                    pdb.set_trace()
                    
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
        with open("newsletter/urls.json","w") as f:
            json.dump(urls, f, indent=4)
        newsdata = [re.sub(r"\([\d]+\/[\d]+\/[\d]+\).*" ,"", i).strip() for i in newsdata]
        newsdata = [[re.sub(r"source :.*" ,"", i).strip()] for i in newsdata]
        send_to_para2vec = { "newsletters_flag": True , "p2v_data" : { "swot_strategy_data" : { "newsletters": []}}}
        send_to_para2vec["p2v_data"]["swot_strategy_data"]["newsletters"] = newsdata
        # print "#@#"*50
        # print "sent :: "
        # print json.dumps(send_to_para2vec["p2v_data"]["swot_strategy_data"]["overview"], indent =4 )
        # print "#@#"*50
        print "request to para2vec submitted"
        job = self.gm_client.submit_job("swot_strat", json.dumps(send_to_para2vec))
        res = json.loads(job.result)
        res = res.get("newsletter",[])
        res = sorted(res, key = lambda x:x[0])
        print json.dumps(res,indent=4)
        print len(res)
        #flatten newsdata
        newsdata = [i[0] for i in newsdata]
        newsletter = {}
        comp_added = {}
        for item in res:
            category = item[2]
            score = item[0]
            if category in self.categories:
                if category not in newsletter:
                    newsletter[category] = []
                if category not in comp_added:
                    comp_added[category] = []
                if len(newsletter[category]) < 5:
                    index = newsdata.index(item[1])
                    url = urls[index]
                    date = dates[index]
                    # comp_rel_flag = next((comp for comp in self.all_comp if comp in item[1]), False)
                    #
                    if date > datetime(2017, 12, 11, 0, 0) and "ct.moreover.com" not in url and not url.endswith(".pdf") and companys[index] not in comp_added[category]:
                        # summary = self.gm_client.submit_job("news_article_worker",json.dumps({"url":url}))
                        # summary = json.loads(summary.result)
                        # summary = summary["summary"]
                        if companys[index] not in comp_added[category]:
                            
                            comp_added[category].append(companys[index])
                            comp_added[category] = list(set(comp_added[category]))
                        if not len(newsletter[category]) >= 3:
                            newsletter[category].append({
                                "heading" : item[1],
                                "url": url,
                                "date" : date.strftime('%d-%b-%Y'),
                                "relevancy_distance" : score,
                                "company" : companys[index]
                                # "summary" : summary
                                                         })
                if newsletter.keys() == 6:
                    vals = [True if len(v) == 3 else False for v in newsletter.itervalues() ]
                    if all(vals):
                        break
        if "news of the week" in newsletter:
            newsletter["news of the week"] = newsletter["news of the week"][0]
        print "*"*30
        print json.dumps(newsletter, indent = 4)
        print "*"*30
        with open("newsletter/newsletter_output.json","w") as f:
            json.dump(newsletter,f,indent=4)
            
    
if __name__ == '__main__':
    obj = NewsLetterCreator()
    print "Working.."
    obj.gm_worker.work()