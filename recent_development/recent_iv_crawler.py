import gearman
import json
from helper.cleaner import Cleaner
from common.iv_api import InsideViewApi

class RectDevIvCrawler():
    
    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        # with open("./common/worker_name.config") as worker_names:
        #     self.worker_names = json.load(worker_names)
        self.cleaner_obj = Cleaner()
        self.iv_api_obj  = InsideViewApi()
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task("rect_dev_iv_crawler", self.extractRecentDevelopmentIv)
        
    def getCID(self, company_name, company_dict):
        try:
            cid = ""
            city = company_dict.get("city", "")
            stripped_country = company_dict.get("stripped_country", "")

            resp_json, resp_json_target = self.iv_api_obj.getDetails(company_name)
            companies = resp_json_target.get("companies", [])
            for company_res in companies:
                city_res = str(company_res.get("city", "")).lower()
                stripped_country_res = nameChanger(str(company_res.get("country", "")))
                company_name_res = self.cleaner_obj.synonymsMatch(str(company_res.get("name", "")), True)
                print city_res, stripped_country_res, company_name_res
                if city.strip() == city_res.strip() and stripped_country.strip() == stripped_country_res.strip() and company_name.strip() == company_name_res.strip():
                    cid = company_res.get("id", "")
                    break
            print "cid", cid
        except:
            print traceback.format_exc()
        return cid

    def addData(self, recent_development_data, year, desc):
        if year not in recent_development_data:
            recent_development_data[year] = [desc]
        elif year in recent_development_data:
            recent_development_data[year].append(desc)

        return recent_development_data
    
    def extractRecentDevelopmentIV(self,gjob, gdata):
        company_dict = json.loads(gdata.data)
        company_name = ""
        iv_json = {}
        news_data = {}
        company_dict_new = {}
        cid = ""
        data_dict["data"] = {}
        data_dict["crawler_type"] = "recent_development"
        data_dict["crawler_name"] = "iv"
        data_dict["fresh_data"] = False
        company_data_dict = data_dict["company_data"]
        
        if company_data_dict:
            company_name = company_data_dict[0]["company_name"]
            company_id = company_data_dict[0]["id"]
        
        req_obj = { "collection_name": self.config["recent_development_collection"], "company_id": company_id }

        for record in self.mongo_obj.getCompanyData(req_obj):
            if "source_name" in ["iv"]:
                data_from_mongo = record["company_data"]
                data_dict["data"] = data_from_mongo
                break
            
        if not data_from_mongo:
            data_dict["fresh_data"] = True
        
            try:
                if len(company_dict) > 0:
                    if "stripped_name" in company_dict[0] and company_dict[0]["stripped_name"]:
                        company_name = company_dict[0]["stripped_name"]
                        company_dict_new = company_dict[0]
        
                if company_name:
                    cid = self.getCID(company_name, company_dict_new)
        
                if cid:
                    news_data = self.iv_api_obj.getNews(cid)
                    print "news_data\n\n\n", news_data
                    if "companyNews" in news_data:
                        for news_dict in news_data["companyNews"]:
                            year = ""
                            try:
                                year = re.search('(\d{4})', news_dict["publicationDate"].split('T')[0]).group()
                                iv_json = self.addData(iv_json, year, news_dict["title"])
                            except:
                                pass
            except Exception as e :
                print e
        self.gm_client.submit_job(str(self.worker_names["recent_development_accumulator"]), data=json.dumps(data_dict), background = True, wait_until_complete=False)
if __name__ == '__main__':
    print "waiting for request:\n"
    robj = RectDevIvCrawler()
    robj.gm_worker.work()