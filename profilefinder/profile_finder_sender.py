import json
import pdb
import sys
import pickle
import re
import  gearman
import redis
from copy import deepcopy
from common.get_proxy import GetProxyClass
from common.crawl_status_provider import cleanData
import traceback
from socketIO_client import SocketIO
from common.platform_redis import PlatfromCacheDb
from common.update_sourcelink import SourceLink
from tatabot.telegram_alarm.telegram_alarm import TelegramAlarm
socketIO = SocketIO('localhost', 9054, transports=['websocket'])
from people.mongodb_query import DBQuery
from ppt.profile_ppt import PersonProfile
from ppt.tcsppt import GenPPT
import time
from people.ask_search_person import GetAskData
from people.hobbies_exraction.getHobbies import HobbiesExtraction
import socket

class ProfileFinderSender(object):

    def __init__(self ):
        print("Profile Finder Sender Running ....!")
        self.proxy_dict = GetProxyClass().getProxy()
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.tcsppt_obj = GenPPT()
        self.ppt_obj = PersonProfile()
        self.threshold = -5
        self.mongo_obj = DBQuery()
        self.proxy_dict = GetProxyClass().getProxy()
        self.ask_search_obj = GetAskData()
        self.hobbies_obj = HobbiesExtraction()
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=12)
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task("tata_profile_finder_sender", self.main )
        self.telegram_alarm = TelegramAlarm()
        
    def botPPTgen(self, ppl_data, data_dict):
        link = ""
        resp = ""
        session_id = data_dict["session_id"]
        ppl_name = data_dict["name"]
        ppl_data = json.loads(ppl_data)
        if "data_info" in ppl_data:
            ppt_data = ppl_data["data_info"]
        else:
            ppt_data = ppl_data

        if "company_id" not in ppt_data or not ppt_data["company_id"]:
            ppt_data["company_id"] = data_dict.get("company_id", "")

        ppt_flag, link = self.personPptExistenceVerifier(ppl_name, ppt_data["company_id"])
        if ppl_data and not ppt_flag:
            if "company" in ppl_data and not ppl_data["company"]:
                ppl_data["company"] = "direct_person"
            link = self.ppt_obj.run(ppt_data)

        if link and not ppt_flag:
            url_link = "docs/" + "".join(str(link).partition("profile_ppts")[1:]).replace(" ","%20")
            ppt_name_show = url_link.split("/")[-1]
            heading = '<h3 class="documentHeading">Please get the Report here :</h3>'
            msg = "<div class='document_msg'><a href='javascript:void(0)' class='docName iframe_open' data_file=" + re.sub("pptx?$","pdf", url_link) + ">" + str(ppt_name_show) + '</a><div class="downloadDoc"><a href="' + url_link + '"></a></div><div class="clear"></div></div>'
            resp = heading + msg
        if not link and not resp:
            resp = "Sorry, I couldn't find information for " + ppl_name
        data_to_decider = data_dict["query"]
        data_to_decider["response_text"] = resp
        data_to_decider["send_to_ui"] = True
        self.gm_client.submit_job("tatabot_response_decider", json.dumps(data_to_decider), background = True)

    def personPptExistenceVerifier(self, name, company_id):
        flag = False
        ppt_link = ""
        try:
            if self.config["mongo_security_flag"]:
                mongo_obj = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
            else:
               mongo_obj = MongoClient()
            # mongo_obj = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
            coll_obj = mongo_obj["tata_company_data"]["person_ppt"]
            name = re.sub("[^A-Za-z0-9]","_",name.strip().lower())
            return_value = coll_obj.find_one(dict(name = name, company_id = company_id))
            mongo_obj.close()
            if return_value and "link" in return_value and os.path.exists(return_value["link"]):
                flag = True
                ppt_link = return_value["link"]
                if not os.path.exists(re.sub('pptx?$','pdf',ppt_link)):
                    self.tcsppt_obj.savePDF(ppt_link)
        except Exception as e:
            print "Error in personPptExistenceVerifier:\n", traceback.format_exc()
        return flag, ppt_link
        
    def mergeOldData(self, data_to_send, old_data):
        final_data = {}
        ignore_keys_list = ["link","period","description","institute_logo","location","company_industry","company_logo","relationship","authority_logo","contributors","inventors","image_link","linkedin_link","num_likes","num_comments","num_shares"]
        outer_keys = old_data.keys()
        crawled_timestamp = old_data.get("crawled_timestamp",int(time.time()))
        if "info" in outer_keys: outer_keys.remove("info")
        if "crawled_timestamp" in outer_keys: outer_keys.remove("crawled_timestamp")
        for key in outer_keys:
            final_data[key] = old_data[key]
        crawled_data = deepcopy(data_to_send["info"])
        db_data = deepcopy(old_data["info"])
        try:
            for section, details in crawled_data.items():
                if isinstance(details, dict):
                    for k,v in details.items():
                        if not v and (isinstance(v, str) or isinstance(v, unicode)):
                            if section in db_data and db_data[section] and k in db_data[section] and db_data[section][k]:
                                crawled_data[section][k] = db_data[section][k]
                        elif isinstance(v, list):
                            if section in db_data and db_data[section] and k in db_data[section] and db_data[section][k]:
                                if isinstance(db_data[section][k][0],str) or isinstance(db_data[section][k][0],unicode):
                                    crawled_data[section][k].extend(db_data[section][k])
                                    crawled_data[section][k] = list(set(crawled_data[section][k]))
                                elif isinstance(db_data[section][k][0], dict):
                                    old_data_keys = db_data[section][k][0].keys()
                                    for ignore_key in ignore_keys_list:
                                        if ignore_key in old_data_keys: old_data_keys.remove(ignore_key)
                                    to_compared_dicts = [{k:v for k,v in d.items() if k in old_data_keys} for d in crawled_data[section][k]]
                                    newly_added_keys = []
                                    if section in crawled_data and crawled_data[section] and k in crawled_data[section] and crawled_data[section][k]:
                                        newly_added_keys = list(set(crawled_data[section][k][0].keys()) - set(old_data_keys))
                                    for each_dict in db_data[section][k]:
                                        for ignore_key in ignore_keys_list:each_dict.pop(ignore_key,None)
                                        if each_dict not in to_compared_dicts:
                                            each_dict.update({k:"" for k in newly_added_keys})
                                            crawled_data[section][k].append(each_dict)
                        elif isinstance(v, dict):
                            if k in ["most_retweeted", "hashtags_most_used"]:
                                if section in db_data and db_data[section] and k in db_data[section] and db_data[section][k]:
                                    retweet_hasgtag_data = deepcopy(db_data[section][k])
                                    retweet_hasgtag_data.update(crawled_data[section][k])
                                    crawled_data[section][k] = deepcopy(retweet_hasgtag_data)
                            for v, inner_v in v.items():
                                if not inner_v and (isinstance(inner_v, str) or isinstance(inner_v, unicode)):
                                    if section in db_data and db_data[section] and k in db_data[section] and db_data[section][k] and v in db_data[section][k] and db_data[section][k][v]:
                                        crawled_data[section][k][v] = db_data[section][k][v]

                if isinstance(details, list):
                    if section in db_data and db_data[section]:
                        if isinstance(db_data[section][0], str) or isinstance(db_data[section][0], unicode):
                            crawled_data[section].extend(db_data[section])
                            crawled_data[section] = list(set(crawled_data[section]))
                        elif isinstance(db_data[section][0], dict):
                            old_data_keys = db_data[section][0].keys()
                            for ignore_key in ignore_keys_list:
                                if ignore_key in old_data_keys: old_data_keys.remove(ignore_key)
                            to_compared_dicts = [{k:v for k,v in d.items() if k in old_data_keys} for d in crawled_data[section]]
                            newly_added_keys = []
                            if section in crawled_data and crawled_data[section] and k in crawled_data[section] and crawled_data[section]:
                                newly_added_keys = list(set(crawled_data[section][0].keys()) - set(old_data_keys))
                            for each_dict in db_data[section]:
                                for ignore_key in ignore_keys_list:each_dict.pop(ignore_key,None)
                                if each_dict not in to_compared_dicts:
                                    each_dict.update({k:"" for k in newly_added_keys})
                                    crawled_data[section].append(each_dict)
            crawled_timestamp = int(time.time())
            print "---- Successfully merged old data with recently crawled data ----"
        except Exception as e:
            print "Error in merging:\n", traceback.format_exc()
            crawled_data = db_data
        final_data["info"] = crawled_data
        final_data["crawled_timestamp"] = crawled_timestamp
        return final_data

    def telegramAlert(self,error):
        error_dict = {"worker_name" : "tata_profile_finder_sender", "error_desc" : str(error)}
        if self.config["production_server"] :  self.telegram_alarm.telegramAlert(error_dict)

    def main(self, gjob, gdata):
        try:
            print "call received ..."
            profile_name =''
            data_dict = json.loads(gdata.data)
            unique_id = data_dict["unique_id"]
            timestamp = data_dict["timestamp"]
            data_dict = cleanData(data_dict, unique_id)
            acmlr_endmost_call = data_dict.get("endmost", False)
            bypass_crawler  = data_dict.get("bypass_crawler", False)
            company = data_dict.get("company","")
            company_id = data_dict.get("company_id",'')
            name = data_dict.get("name",'')
            socket_id = data_dict["socket_id"]
            call_from_tatabot = data_dict.get("call_from_tatabot",False)
            crawled_data = data_dict.get(unique_id, {})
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
            if bypass_crawler:
                data_to_send = crawled_data.get('mongo_data', {})
                emit_result = data_to_send
            elif not bypass_crawler and acmlr_endmost_call:
                bloomberg_data = crawled_data.get('profile_finder_bloomberg', {})
                linkdin_data = crawled_data.get('profile_finder_LinkedIn', {})
                ask_data = crawled_data.get('profile_finder_AskSearch', {})                
                old_data = data_dict.get('old_data', {})
                if linkdin_data and "info" in linkdin_data and bloomberg_data and "info" in bloomberg_data:
                    data_to_send = self.mergeOldData(linkdin_data, bloomberg_data)                   
                if bloomberg_data and not linkdin_data : data_to_send = bloomberg_data
                if linkdin_data and not bloomberg_data : data_to_send = linkdin_data               
                if ask_data and data_to_send:
                    person_sents = self.ask_search_obj.extract_personal_sents(name, ask_data["news_blog"])
                    data_to_send = self.ask_search_obj.extractAwards(person_sents, data_to_send)
                    data_to_send["info"]["hobbies"] = self.hobbies_obj.getHobbies(person_sents)
                    data_to_send["info"]["ask_search_data"] = deepcopy(ask_data)
   
                    if "wikipedia" in ask_data and ask_data["wikipedia"]:
                        wikidata = self.ask_search_obj.getWikiData(ask_data["wikipedia"])
                        if wikidata : data_to_send["info"]["wikidata"] = deepcopy(wikidata)
                      
                if old_data and data_to_send.get('info',{}):
                    if data_to_send['info']['news'] and old_data['info']['news'] : old_data['info']['news'] = []
                    data_to_send = self.mergeOldData(data_to_send, old_data)

                if not data_dict.get('twitter_flag',False) :data_to_send.update({"crawled_timestamp":int(time.time()),"news_crawled_timestamp":int(time.time())})
                else  :
                    if old_data:c_timestamp = old_data['crawled_timestamp']
                    else:c_timestamp = int(time.time())
                    data_to_send.update({"crawled_timestamp":c_timestamp,"news_crawled_timestamp":int(time.time())})

                profile_name = data_to_send.get('info',{})
                profile_name = profile_name.get('profile',{})
                profile_name = profile_name.get('name','')

                if data_to_send and "info" in data_to_send and profile_name :
                    self.mongo_obj.insert(data_to_send)
                    emit_result = data_to_send
                else :                   
                    data_to_send.update({"name":name,"company":company})
                    print "no data found for :",name,",",company
                    print "\nEntering data to blank collection in mongo"
                    data_to_send["crawled_timestamp"] = int(time.time())
                    self.mongo_obj.insertBlankProfile(data_to_send)
                    emit_result = {}
        except Exception as e:
                print "Exception in tata_profile_finder sender", e
                self.telegramAlert(e)                   
        
        if "_id" in data_to_send.keys():del data_to_send['_id']
        try:
            if "background" not in data_dict and profile_name:
                data_to_send["company_id"] = company_id
                ppt_link = self.ppt_obj.run(data_to_send)
                if ppt_link.strip():
                    data_to_send["ppt_link"] = ppt_link
        except Exception, e:
            print traceback.format_exc()
        
        if "channel" in data_dict and data_dict["channel"] == "ui_p":
            ip = ""
            try:
                ip = socket.gethostbyname(socket.gethostname())
            except:
                print "socketError"
            #if ip in ["10.0.1.4", "127.0.1.1", "10.133.215.3"]:
            if ip:
                print "emitting to :",ip
                socketIO = SocketIO('localhost', 9054, transports=['websocket'])
                socketIO.emit('tata_profile', {'profile_data': emit_result, "sId" : data_dict["socket_id"]})
                socketIO.disconnect()
                del socketIO

        if "background" in data_dict and profile_name:
            output = { "data_info" : data_to_send, "company": company, "name" : name}
            self.botPPTgen(json.dumps(output), data_dict)

        if call_from_tatabot and not "person_ppt_call" in data_dict:
            if not data_to_send:
                data_to_send["name"] = name
                data_to_send["company"] = company
            feature_data = {
                "query": data_dict.get("query",''),
                "person_info": data_to_send,
                "session_id": data_dict["session_id"],
                "redis_data": data_dict.get("redis_data",{}),
                "send_to_ui" : True
            }
            print "submitting to tata_person_features"
            # import pdb;pdb.set_trace()
            self.gm_client.submit_job( "tatabot_person_features",json.dumps( feature_data ), background = True)
        # import pdb;pdb.set_trace()
        print ">>>>>>>>",name,company
        return json.dumps({})

            
if __name__ == '__main__':
    ProfileFinderSender().gm_worker.work()
