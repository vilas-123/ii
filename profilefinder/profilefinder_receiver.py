import time
import json
import gearman
import traceback
import redis
import base64
from people.mongodb_query import DBQuery
from common.get_proxy import GetProxyClass
from copy import deepcopy
import logging
from helper.cleaner import Cleaner

logging.basicConfig(format='%(pathname)s : %(levelname)s : %(lineno)s : %(message)s', level=logging.CRITICAL)

class ProfileFinder(object):
    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as filename:
            self.worker_config = json.load(filename)
        with open("./people/linkedin_twitter_login.json") as filename:
            self.linkedin_config = json.load(filename)
        self.proxy_dict = GetProxyClass().getProxy()
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=5)
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([str(self.config['gearmanip']) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_config["person_2"]), self.getPerson)
        self.cln_obj = Cleaner()
        self.mongo_obj = DBQuery()
        self.twitter_threshold = 432000   #total seconds in 2 days
        self.blank_profile_threshold = 1296000   #total seconds in 15 days
        self.profile_crawl_threshold = 2592000   #total seconds in 30 days
        self.workers = self.config["profile_sources"]
        print "Inside Reciever"

    def getCompanyOverview(self, company_id):
        print "\n\nhitting Mongo for company OverView ... \n\n"
        company_overview = {}
        try:
            redis_overview = self.redis_obj.get(company_id + "_overview")
            overview_data = json.loads(redis_overview) if redis_overview else {}
            if "company_data" in overview_data and overview_data["company_data"]:
                company_overview = overview_data["company_data"]
        except Exception:
            print traceback.format_exc()
        return company_overview

    def getData(self, data_dict, name, company, company_id):
        data_to_send = {}
        redis_key = company_id + "_person_profile_" + name.strip().lower().replace(" ","_")
        redis_person_profile = self.redis_obj.get(redis_key)
        data_to_send = json.loads(redis_person_profile) if redis_person_profile else {}
        if not data_to_send:
            person_in_db = 0
            if "linkedIn_handle" in data_dict and data_dict["linkedIn_handle"]:
                print "linkedIn handle present in req data"
                db_data = self.mongo_obj.checkPersonExistsByLinkedIn(data_dict["linkedIn_handle"])
                # print db_data
                person_in_db = db_data["count"]
            if not person_in_db:
                db_data = self.mongo_obj.checkPersonExistsByName(name, company)
                person_in_db = db_data["count"]

            if person_in_db:
                print "data found in DB !!!"
                data_to_send = db_data["profile"]

        if "_id" in data_to_send: del data_to_send["_id"]
        return data_to_send


    def getPerson(self, gearman_job, job):
        print "Call Received :: ---------------------->"
        default_output = {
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
            }
        data_dict = json.loads(job.data)
        data_dict["default_output"] = default_output
        company = ""
        company_id = data_dict.get("company_id", "")
        if company_id:
            company = base64.b64decode(company_id).split("_")[0]
            comp_strip_name = self.cln_obj.synonymsMatch(company.lower(), True)
        else : comp_strip_name =''
        data_dict['comp_strip_name'] = comp_strip_name
        data_dict['timestamp'] = str(int(time.time()))
        unique_id = str(data_dict.get('session_id',''))+ "_" + data_dict['timestamp']
        data_dict['unique_id'] = unique_id
        if not "socket_id" in data_dict: data_dict.update({"socket_id": data_dict.get('session_id','')})
        call_from_tatabot = False

        if "channel" in data_dict and data_dict["channel"] and data_dict["channel"] in ["SFB","sfb_online"] : call_from_tatabot = True
        data_dict['call_from_tatabot'] = call_from_tatabot
        if not data_dict.get("company_overview",{}):
            data_dict["company_overview"] = self.getCompanyOverview(company_id)
        name = ""
        if "name" in data_dict and data_dict["name"]:
            name = data_dict["name"]
            name = name.strip()

        data_to_send = {}
        old_data = {}
        current_timestamp = int(time.time())
        try:
            if name and company and company_id:
                data_dict["bypass_crawler"] = False
                crawling_flag = True
                data_to_send = self.getData(data_dict, name, company, company_id)
                if data_to_send:
                    crawled_timestamp = data_to_send.get("crawled_timestamp",0)
                    timestamp_diff = current_timestamp - crawled_timestamp
                    print "Crawled Time difference (in seconds) for Profile in DB: ", timestamp_diff
                    news_crawled_timestamp = data_to_send.get("news_crawled_timestamp",0)
                    news_timestamp_diff = current_timestamp - news_crawled_timestamp
                    print "Crawled Time difference (in seconds) for News, Tweets: ", news_timestamp_diff

                    data_dict["bypass_crawler"] = True
                    if news_timestamp_diff > self.twitter_threshold:
                        data_dict["bypass_crawler"] = False
                        data_dict['twitter_flag'] = True
                    if timestamp_diff > self.profile_crawl_threshold:
                        data_dict["bypass_crawler"] = False
                        data_dict['update_profile'] = True
                    if not data_dict['bypass_crawler']:
                        #temp fix
                        if not isinstance(data_to_send["info"]["contact"]["twitter_id"],list): data_to_send["info"]["contact"]["twitter_id"] = [str(data_to_send["info"]["contact"]["twitter_id"])]
                        data_dict.update({"old_data":deepcopy(data_to_send)})
                        # if call_from_tatabot: data_dict["update_profile"] = True
                    else:
                        print "sending to sender"
                        data_to_send["update_profile"] = False
                        data_dict.update({"unique_id": unique_id,unique_id:{"mongo_data":data_to_send}})
                        crawling_flag = False

                else:
                    blank_profile = self.mongo_obj.checkInBlankCollection(name,company)
                    data_to_send = {}
                    if blank_profile:
                        data_to_send = blank_profile
                        blank_crawled_timestamp = blank_profile.get("crawled_timestamp",0)
                        time_diff = current_timestamp - blank_crawled_timestamp
                        print "Found in tata_people_profile_blank"
                        print "Crawled Time difference (in seconds) for Blank Profile: ", time_diff
                        if time_diff < self.blank_profile_threshold:
                            print "Not crawling"
                            crawling_flag = False
                            data_to_send["update_profile"] = False
                            data_dict["bypass_crawler"] = True
                            data_dict.update({"unique_id": unique_id, unique_id:{"mongo_data":{}}})
                    else:
                        print "Data not found in DB"

                return_data = {}
                if not data_to_send and crawling_flag:
                    return_data.update({"start_crawling": True})
                elif data_to_send and crawling_flag:
                    return_data.update({"update_profile": True})
                    # return_data.update({"person_profile":data_to_send})
                else:
                    return_data.update({"found_in_db_and_updated": True})

                if crawling_flag:
                    for worker in self.workers:
                        self.gm_client.submit_job(str(worker),json.dumps(data_dict),background = True)
                    if return_data.get("update_profile", False):
                        data_dict["bypass_crawler"] = True
                        data_dict.update({"unique_id": unique_id,unique_id:{"mongo_data":data_to_send}})
                        self.gm_client.submit_job('tata_profile_finder_sender',json.dumps(data_dict),background = True)
                else:
                    self.gm_client.submit_job('tata_profile_finder_sender',json.dumps(data_dict),background = True)
        except Exception as e:
            print "ERROR : ",traceback.format_exc()
        print ">>>>>>>>",name,company
        return json.dumps(return_data)

if __name__ == '__main__':
    obj = ProfileFinder()
    try:
        # SocketConnection().connect()
        obj.gm_worker.work()
    except:
        print traceback.format_exc()
