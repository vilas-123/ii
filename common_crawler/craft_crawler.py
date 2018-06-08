import json
import re
import gearman
import requests
import traceback
from common.network_IO_requests import Helper
from pymongo import MongoClient

class CraftCrawler(Helper):
    """docstring fo GetCraftData."""
    def __init__(self):
        super(CraftCrawler,self).__init__()
        self.i = 0
        self.craft_path = "craft_finance_data"
        self.headers = {
                    'accept': "*/*",
                    'accept-encoding': "gzip, deflate",
                    'accept-language': "en-US,en;q=0.8,mr;q=0.6",
                    'connection': "keep-alive",
                    'content-type': "application/json; charset=UTF-8",
                    'user-agent':"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/60.0.3112.113 Safari/537.36",
                    'x-requested-with': "XMLHttpRequest",
                    'cache-control': "no-cache",
                    'postman-token': "da29b90b-9e1d-3dda-c68b-7f6085f91c0d"
                    }
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task("craft_crawler", self.run )
        if self.config["mongo_security_flag"]: self.client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        else: self.client = MongoClient()
        self.craft_mongo_collection = self.client.tata_company_data.craft_crawler_data
    
    def requestCraftData(self, company_name):
        craft_json = {}
        data = {}
        try:
            url = "https://craft.co/" +  "-".join(company_name.split())
            _,status_code,response_from_craft = self.requestHandler("craft",url,15,self.headers,False,False)            
            craft_json = re.search(r'\s*__NEXT_DATA__\s+=\s+(\{.*\})', response_from_craft)
            if craft_json :
                craft_json = json.loads(craft_json.groups()[0])
                data = craft_json.get('props',{}).get('initialState', {}).get('company', {})

        except Exception as e:
            print traceback.format_exc()
            url = ''
        return data,url

    def craftMongoUpdate(self,search_company_name,company_id,company_name):
        print "craftMongoUpdate"
        result = {}
        try:
            craft_data,url = self.requestCraftData(search_company_name) if search_company_name else ({},{},"","")
            if craft_data :                
                document = {'company_id' : company_id,
                            'company_name':company_name ,
                            'crawled_timestamp': self.current_milli_time(),
                            'source_link' : [url] if url else [],
                            'craft_data' :craft_data}
                # result = self.craft_mongo_collection.insert(document)
                result = self.craft_mongo_collection.update({"company_id": company_id}, document, upsert = True)               
        except Exception :
            print traceback.format_exc()
        if result.get('ok',1):
            # print result
            if result.get('upserted',''): print 'Inserted craft data for company_id ----------',company_id
            elif result.get('updatedExisting',False) and result.get('nModified',0) == 1: print 'Recrawled and updated craft data for company_id ----------',company_id
            result = self.craft_mongo_collection.find_one({"company_id": company_id},{'_id':0})
            
        return result

    def run(self, gearman_job, gearman_data):
        print "in craft crawler run"
        data_dict =  json.loads(gearman_data.data)
        data_dict["crawler_name"] = "craft"
        company_data = data_dict.get('company_data',[])
        company_name = ''; company_id = ''
        data_dict["data"] = {}
        mongo_response ={}
        crawl_flag = False
        
        if company_data:
            company_data = data_dict["company_data"][0]
            company_name = company_data.get("stripped_name",'')
            company_id = company_data.get("id",'')
            search_company_name = company_data["site_link"]["craft"]["slug"] if "craft" in company_data["site_link"] and "slug" in company_data["site_link"]["craft"] else ""
        
        if company_id :
            mongo_response = self.craft_mongo_collection.find_one({"company_id": company_id})
            if not mongo_response : crawl_flag = True
            else:
                crawled_timestamp = mongo_response.get('crawled_timestamp',0)
                crawl_flag = True
        
        if crawl_flag and search_company_name and company_name and company_id : result = self.craftMongoUpdate(search_company_name, company_id, company_name)
        else : result = self.craft_mongo_collection.find_one({"company_id": company_id},{'_id':0})
        
        return json.dumps(result)

if __name__ == "__main__":
    try:
        obj = CraftCrawler()
        print "waiting..."
        obj.gm_worker.work()
    except Exception as e:
        print e
