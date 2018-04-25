import json
import pdb
import sys
import gearman
from common.get_proxy import GetProxyClass
from common.mongo_get_store import MongoGetStore
from people.ask_search_person import GetAskData
from people.hobbies_exraction.getHobbies import HobbiesExtraction
import traceback
from people.ask_search_person import GetAskData
from copy import deepcopy
class ProfileAskCrawler(object):
    
    def __init__(self ):
        self.proxy_dict = GetProxyClass().getProxy()
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.mongo_obj = MongoGetStore()
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task("profile_finder_AskSearch", self.profileAskCrawler)
        self.ask_search_obj = GetAskData()
        self.hobbies_obj = HobbiesExtraction()
    
    def profileAskCrawler(self,gjob,gdata):
        print "call received"
        ask_data={}
        try:
            data_dict = json.loads(gdata.data)
            data_to_send ={"info" : {
                        "profile":{"name":"", "company":"","exec_summary":"", "influencer":0, "position":"", "img_url":""},
                        "contact":{"website" : [],"address_dict" : {"building":"","street" : "","locality":"","city" : "","state" : "","zip" : "","country" : ""},"mobile" : [],"twitter_id" : [],"linkedin" : "","phone" : [],"address" : "","email" : [],"fax": []},
                        "education":[],
                        "experience":[],
                        "volunteer_experience":[],
                        "certifications":[],
                        "skills" : [],
                        "twitter_details": {},
                        "membership":[],
                        "publications": [],
                        "honors":[],
                        "projects":[],
                        "languages":[],
                        "comments": {"received":[],"given":[]},
                        "interests":{"influencers":[],"companies":[],"groups":[],"schools":[]},
                        "company_overview": {},
                        "news":[],
                        "existing_customer": False,
                        "excel_info":{},
                        "linkedin_activity":[],
                        "personal_attributes":[],
                        "triplets":[],
                        "wikidata":{},
                        "patents":[]
            }}
            
            data_dict.update({"crawler_type":'profile',"crawler_name":'profile_finder_AskSearch',"fresh_data":False,"data":{}})
            twitter_flag = data_dict.get('twitter_flag',False)          
            name = data_dict["name"]
            company = data_dict["company"]
            if not twitter_flag:
                ask_data = self.ask_search_obj.searchData(name,company)
                person_sents = self.ask_search_obj.extract_personal_sents(name, ask_data.get("news_blog",[]))
                data_to_send = self.ask_search_obj.extractAwards(person_sents, data_to_send)
                data_to_send["info"]["hobbies"] = self.hobbies_obj.getHobbies(person_sents)
                data_to_send["info"]["ask_search_data"] = deepcopy(ask_data)

                if "wikipedia" in ask_data and ask_data["wikipedia"]:
                    wikidata = self.ask_search_obj.getWikiData(ask_data["wikipedia"])
                    if wikidata : data_to_send["info"]["wikidata"] = deepcopy(wikidata)
   
                data_dict["data"] = data_to_send
                data_dict["fresh_data"] = True
            
            del data_dict["default_output"]
            
            self.gm_client.submit_job("tata_profile_finder_accumulator", json.dumps(data_dict), background= True)
            print "call to accumulator"
        except:
            print traceback.format_exc()
        return ""
    
if __name__ == '__main__':
    ProfileAskCrawler().gm_worker.work()