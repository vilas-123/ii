import gearman
import json, traceback
import datetime
from common.mongo_get_store import MongoGetStore
from common.bloombergCompanyInfo import BloombergCrawl
from dateutil.parser import parse
from recent_development.relevant_checker import *
from recent_development.news_heading_relevancy import NewsHeadingRelevancy

class RectDevBlmbergCrawler():
    
    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.mongo_obj = MongoGetStore()
        self.blmbrg_obj = BloombergCrawl()
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["recent_development_bloomberg"]), self.extractBlmbrg)

    def addBlmbrgData(self,  blmbrg_data):
        all_appended_news = []
        blmbrg_recent = {}
        today = datetime.datetime.now()
        try:
            for news in blmbrg_data:
                if "source_link" in news: continue
                
                nyear = news["date"].split("/")[-1]
               
               
                format1 = news["date"]
                date_list = format1.split("/")
                format2 = " ".join(date_list)
                format3 = parse(format2)
                final_date = format3.strftime('%d/%m/%Y')
                
                if "ago" in nyear or "am" in nyear or "pm" in nyear:
                    now = datetime.datetime.now()
                    nyear = str(now.year)
                    
                if "link" in news and news["link"] :
                    link = news["link"]
                else:
                    link = "bloomberg"
                # print final_date
                # print today.date()
                diff =today.month -final_date.month
                # print diff
                # import pdb;pdb.set_trace()
                if diff.days < 30:
                    if "headline" in news and news["headline"] and news["headline"] not in all_appended_news:
                        string = news["headline"] + ". ( " +final_date +" ) Source : " + link
                        if nyear not in blmbrg_recent:
                            blmbrg_recent[nyear] = [string]
                        else:
                            blmbrg_recent[nyear].append(string)
                        all_appended_news.append(news["headline"])
                
        except:
            pass
        return blmbrg_recent
    
    def extractBlmbrg(self, gjob, gdata ):
        print "request received for : "
        data_dict = json.loads(gdata.data)
        data_dict["data"] = {}
        data_dict["crawler_type"] = "recent_development"
        data_dict["crawler_name"] = "bloomberg"
        data_dict["fresh_data"] = False
        company_dict = data_dict["company_data"]
        country_code = ""
        ticker_list = []
        blmbrg_data = {}
        unique_id = data_dict["unique_id"]
        data_from_mongo = data_dict[unique_id].get("bloomberg", {})
        crawl_status = data_dict[unique_id].get("bloomberg_crawl_status", True)
        
        
        if company_dict:
            stripped_comp_name = company_dict[0]['stripped_name']
            company_name = company_dict[0]["company_name"]
            print company_name
            company_id = company_dict[0]["id"]
            ticker_list.extend(company_dict[0]["ticker"].split(","))
            ticker_list = list(set(ticker_list))
            country_code = company_dict[0]["stripped_country"]

            
        if crawl_status:
            data_dict["fresh_data"] = True
            try:
                print "ticker_list ", ticker_list
                if "us" in country_code.lower():
                    for news_type in ["company_news", "press_releases"]:
                        data_found = False
                        for each in ticker_list:
                            each = each.strip()
                            blmbrg_intermediate_data = self.blmbrg_obj.run(company_name, each, "US", type = news_type)
                            if len(blmbrg_intermediate_data)>1:
                                print "data found in bloomberg"
                                data_found = True
                                break
                        if data_found:
                            blmbrg_data = self.addBlmbrgData(blmbrg_intermediate_data)
                            
                            break
                        # data_sent = dict(company_name = company_name, ticker_list = ticker_list, country_code = "US", type = news_type)
                        # blmbrg_intermediate_data = json.loads(self.gm_client.submit_job("bloomberg_request",json.dumps(data_sent)).result)
                        # if len(blmbrg_intermediate_data) > 1:
                        #     blmbrg_data = self.addBlmbrgData(blmbrg_intermediate_data)
                        #     print "blmbrg_data", blmbrg_data
                        #     break
                else:
                    print "not searching as the company is not from USA"
            except Exception as e:
                print e
            data_dict["data"] = blmbrg_data
            # print blmbrg_data
        else:
            data_dict["data"] = data_from_mongo
        try:
            # pass
            # data_dict["data"] = filterNews(data_dict["data"], stripped_comp_name)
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
        self.gm_client.submit_job(str(self.worker_names["recent_development_accumulator"]), data=json.dumps(data_dict), background = True, wait_until_complete=False)
        return json.dumps({})
        
if __name__ == '__main__':
    print "waiting for request:\n"
    robj = RectDevBlmbergCrawler()
    robj.gm_worker.work()