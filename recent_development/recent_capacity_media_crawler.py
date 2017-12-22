import requests, json, re
import datetime
import traceback
import gearman
from unidecode import unidecode
from dateutil.parser import parse
from common.mongo_get_store import MongoGetStore
from common.get_proxy import GetProxyClass
from recent_development.relevant_checker import *
from recent_development.news_heading_relevancy import NewsHeadingRelevancy

class CapacityMediaCrawler():
    
    def __init__(self):
        print "\n Inside CapacityMediaCrawler"
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.mongo_obj = MongoGetStore()
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["recent_development_capacity_media"]), self.main)
        self.proxy_dict = GetProxyClass().getProxy()
        self.user_name = "rahul@lightinfosys.com"
        self.password = "Uwlight@123"
        
        self.request_header = {
            "Content-Type" : "application/json",
            "Host" : "search.euromoneyapi.com",
            "Origin" : "http://www.capacitymedia.com",
            "User-Agent" : "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.36"
        }
        
        
        self.search_url = "http://search.euromoneyapi.com/api/Search"
        self.base_url = "http://www.capacitymedia.com/Article/"
    
    def getNews(self,company):
        print (">>>>>>>>",company)
        payload = {
            "facets":[{"name": "dates", "options": ["last week"]}],
            "from":0,
            "site":"capacity_magazine",
            "size":25,
            "subscription":"NotLoggedIn",
            "suggester":True,
            "term":company
        }
        res = requests.post(self.search_url, headers=self.request_header, data=json.dumps(payload))
        try:
            if res.status_code == 200:
                today = datetime.date.today()
                res = res.json()
                res = res.get("hits",{})
                res = res.get("results", [])
                # print json.dumps(res, indent = 4)
                result = list()
                for item in res:
                    title = item.get("snippet", {})                
                    fields = item.get("fields", {})
                    add_flag = False
                    if fields:
                        dates = fields.get("dates", [])
                        if dates:
                            dates = dates[0]
                            date_split=dates.split('T')
                            if date_split:
                                dates = date_split[0]
                                date_split=dates.split('-')
                                if len(date_split)== 3:
                                    someday = datetime.date(int(date_split[0]), int(date_split[1]),int(date_split[2]))
                                    diff = today - someday
                                    if diff.days < 30:add_flag = True
                                    # print(diff.days)
                                    
                        title = fields.get("title", [])
                        if title:
                            title = title[0]
                            title = title.replace("'\'"," ")
                            title = unidecode(title)
                            
                            url_title = re.sub(r"[^\w\s]+","",title)
                            url_title = re.sub(r"\s+"," ",url_title)
                            url_title = url_title.strip()
                            url_title = url_title.replace(" ","-")
                            article_id = item["id"]
                            news_url = self.base_url + article_id + "/" + url_title
                            item["url"] = news_url 
                            # print news_url
                        if add_flag :
                            dates = str(dates)
                            new_date = parse(dates)
                            date = new_date.strftime('%d/%m/%Y')
                            # print date
        #--------------add Validator---------------
                            result.append({"heading":title,"date":date,"link":news_url})
                print (json.dumps(result))
                return result
        except Exception as e:
            print "\n error in getNews : ", traceback.format_exc()
       
    def formatChanger(self, news_list):
        try:
            data_dict = {}
            if news_list:
                for dict_element in news_list:
                    if dict_element:
                        element = ""
                        try:
                            final_news_date = dict_element["date"]
                        except Exception as e:
                            final_news_date = ""
                        if "heading" in dict_element and dict_element["heading"] and "link" in dict_element and dict_element["link"]:
                                    if final_news_date:
                                        if final_news_date.split("/")[-1].strip() not in data_dict:
                                            data_dict[str(final_news_date.split("/")[-1].strip())] = []
                                        element = dict_element["heading"] + " (" + final_news_date + ") Source : " + dict_element["link"]
                                        if element:
                                            data_dict[str(final_news_date.split("/")[-1].strip())].append(element)
                                    else:
                                        element = dict_element["heading"] + " Source : " + dict_element["link"]
                                        now = datetime.datetime.now()
                                        year = now.year
                                        if element:
                                            data_dict[year].append(element)
        except Exception as e:
            print "\n error in format changer : ", traceback.format_exc()
        return data_dict            

    def main(self, gjob, gdata):
        try:
            print "request received for : "
            data_dict = json.loads(gdata.data)
            data_dict["data"] = {}
            data_dict["crawler_type"] = "recent_development"
            data_dict["crawler_name"] = "capacity_media"
            data_dict["fresh_data"] = False
            company_dict = data_dict["company_data"]
            news_dict = {}
            capacitymediadata= {}
            unique_id = data_dict["unique_id"]
            data_from_mongo = data_dict[unique_id].get("capacity_media", {})
            crawl_status = data_dict[unique_id].get("capacity_media_crawl_status", True)

            if company_dict:
                company_name = company_dict[0]["stripped_name"]
                stripped_comp_name = company_dict[0]['stripped_name']
                print company_name
                company_id = company_dict[0]["id"]
            if crawl_status:
                data_dict["fresh_data"] = True
                try:
                    news_list = self.getNews(company_name)
                    capacitymediadata = self.formatChanger(news_list)
                except Exception as e:
                    print "\n Error in capacitymedia crawler : ", traceback.format_exc()
                data_dict["data"] = capacitymediadata
            else:
                data_dict["data"] = data_from_mongo
            try:
                # pass
                # data_dict["data"] = filterNews(data_dict["data"], company_name)
                print ">>Before"
                print json.dumps(data_dict["data"], indent = 4)
                if "data" in data_dict and data_dict["data"]:
                    for key, value  in data_dict["data"].iteritems():
                        data_dict["data"][key] = NewsHeadingRelevancy().main(value,company_name, stripped_comp_name )
                # data_dict["data"] = NewsHeadingRelevancy.main(data_dict["data"],company_name, stripped_comp_name )
                print ">>After"
                print json.dumps(data_dict["data"], indent = 4)
            except Exception:
                print "ERROR in News Selection algorithm", traceback.format_exc()
        except Exception as e:
            print "\n Error in main : ", traceback.format_exc()
        self.gm_client.submit_job(str(self.worker_names["recent_development_accumulator"]), data=json.dumps(data_dict), background = True, wait_until_complete=False)
        return json.dumps({})

if __name__ == '__main__':
    # company_name = raw_input("Enter company Name")
    # CapacityMediaCrawler().getNews(company_name)
    CapacityMediaCrawler() .gm_worker.work()

