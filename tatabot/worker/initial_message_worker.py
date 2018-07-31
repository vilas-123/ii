from gearman import GearmanWorker, GearmanClient
import random
import MySQLdb
import json
from datetime import datetime
from common.mongo_get_store import MongoGetStore
from common.platform_redis import PlatfromCacheDb
from tatabot.worker.common_scripts import CommonScripts
from heatmap.sfdc_authentication import checkAccess
from pytz import timezone
from pymongo import MongoClient
from copy import deepcopy
import traceback
import base64

class RandomMessage(object):
    #code
    def __init__(self, ):
        self.cache_obj = PlatfromCacheDb()
        self.mongo_store_obj = MongoGetStore()
        self.common_scripts = CommonScripts()
        self.worker = GearmanWorker(["localhost:4730"])
        self.client = GearmanClient(["localhost:4730"])
        self.config = json.load(open('./web/config.json','r'))
        self.worker.register_task(str(self.config["initial_msg_worker"]), self.getString)
        self.worker.register_task("update_user_profile", self.updateUserProfile)
        self.db = MySQLdb.connect("localhost", "root", str(self.config["mysql_password"]) , "tataDb", charset='utf8', use_unicode=True)
        self.db.ping(True)
        self.cursor = self.db.cursor()
        if self.config["mongo_security_flag"]:
            mongo_obj = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        else:
            mongo_obj = MongoClient()
        self.user_collection = mongo_obj["tata_company_data"]["tata_user_details"]

    def generateMessage(self, data):
        last_context_company = ""
        last_context_person = ""
        try:
            user_id = data["user_id"]#change after completion
            fetch_query = "SELECT company, flag, person_name FROM queryDb WHERE  channel = 'bot' and userId = " + str(user_id) + " ORDER BY id DESC"
            self.cursor.execute(fetch_query)
            results = self.cursor.fetchall()
            self.db.commit()
            for query_row in results:
                if query_row[1] == "N" and (query_row[0] or query_row[2]):
                    last_context_company = query_row[0]
                    last_context_person = query_row[2]
                    break
            print "last_context_company: ", last_context_company
            print "last_context_person: ",last_context_person
        except Exception as e:
            print "Exception in generateMessage ", e
        return last_context_company, last_context_person


    def localTime(self, zone='Asia/Kolkata'):
        hour = ""
        try:
            other_zone = timezone(zone)
            other_zone_time = datetime.now(other_zone)
            hour = other_zone_time.strftime('%T').split(":")[0]
        except Exception:
            print "UNEXPECTED TIME ZONE RECEIVED",zone
        return hour

    def addName(self,data):
        try:
            name = ""
            user_id = data["user_id"]
            if user_id:
                query = self.cursor.execute ("select firstName from userDb where id ="+str(user_id))
                results = self.cursor.fetchone()
                if results:
                    name = results[0]
                    name = name.capitalize()
                    print "user name: ",name
        except Exception:
            print "error in addName"
        return name

    def getString(self, gearman, user_data):
        # import pdb; pdb.set_trace()
        data = json.loads(user_data.data)
        self.saveUserDetails(data.get("user_id",0))
        last_context_company, last_context_person = self.generateMessage(data)
        user_name = self.addName(data)
        print "\n data inside initial msg => ",data
        zone = data['timezone']
        redirection_call, data = self.checkRedirection(data)
        text_str = ""
        text_str_list = []

        if last_context_company and last_context_person:
            # text_str_list = ["Do you have any more query related to "+last_context_person+" of "+ last_context_company+" ?" ]
            text_str_list = ["Hi "+ user_name +", As per our last conversation, you asked for "+last_context_person+" of "+ last_context_company+". You can continue to ask me information on any company that comes to mind.","Hey "+ user_name +", I see that we last spoke about "+last_context_person+" of "+ last_context_company+". You can continue to ask me information on any company that comes to mind." ]
        elif last_context_company or last_context_person:
            if last_context_company:
                # text_str_list = ["Are you looking for "+last_context_company+" ?"]
                text_str_list = ["Hi "+ user_name +", As per our last conversation, you asked for "+last_context_company+". You can continue to ask me information on any company that comes to mind.","Hey "+ user_name +", I remember last talking about  "+last_context_company+". You can keep asking me more about the same or any other company."]
            elif last_context_person:
                # text_str_list = ["Do you want to know more about "+ last_context_person]
                text_str_list = ["Hi "+ user_name +", As per our last conversation, you asked for "+ last_context_person+". You can continue to ask me information on any company that comes to mind."]
        else:
            ques_resp = ["You can ask me information on any company that comes to mind.",
                        "Type in any company name and I'll try to fetch some key information for you."]
            text_str_list = ["Hi "+ user_name +", I am ASMI from Tata Communications. I'm here to help you with marketing insights. Type in any company name and I'll try to fetch some key information for you.",
                        "Hi there, I'm ASMI Bot. Welcome to Marketing Insights at Tata Communications. I'm programmed to get company details for you." ]
            if not redirection_call:
                text_str_list = map(lambda x: x + "<br>" + random.choice(ques_resp),text_str_list)


        # text_str_list_sharepoint = ["Hi, I am TATA Sharepoint Bot. I'm here to help you search documents on sharepoint. <br>You can ask me information on any company that comes to mind.",
        #                 "Hi there, I'm TATA Sharepoint Bot. Welcome to Sharepoint Insights at TATACOM. <br>Type in any company name and I'll try to fetch some key information for you." ]
        # if data["token"] == "sharepointbot":
        #     text_str_list = text_str_list_sharepoint
        hour = ""
        local_hour = self.localTime(zone)
        print "TIME ZONE ::",zone,"HOUR ::",local_hour
        if local_hour:
            hour = int(local_hour)
        if not hour:
            text_str = random.choice(text_str_list)
        elif hour >= 4 and hour < 12:
            text_str = "<span>Good Morning.</span><br>" + random.choice(text_str_list)
        elif hour >= 12 and hour < 16:
            text_str = "<span>Good Afternoon. </span><br>" + random.choice(text_str_list)
        elif (hour >= 16 and hour < 24) or (hour >= 0 and hour < 4) :
            text_str = "<span>Good Evening. </span><br>" + random.choice(text_str_list)
        data["response_text"] = text_str

        if redirection_call:
            self.client.submit_job(str(self.config["bot_chat_worker"]), json.dumps(data))
            print "\nCalling chatworker_bot.."
            print "\tcompany_id: ", data["company_id"]
            print "\ttab_name: ", data["tab_name"]
            print "\tquery", data["query"]
        if redirection_call: # or data.get("notification_call",False):
            data["response_text"] = ""
        data = self.getSubscriptions(data)
        if redirection_call and data.get("notification_call",False):
            data = {}
        print "-------"*15
        return json.dumps(data)

    def checkRedirection(self, initial_data):
        """To set company context in redis and process further when when any link is redirected to bot with parameters as company id and tab name."""
        redirection_call = False
        try:
            company_id = initial_data.get("company_id","")
            if company_id:
                comp_dict = self.mongo_store_obj.getCompanyDict(company_id)
                if comp_dict:
                    tab_name, query = self.getTabQuery(initial_data, comp_dict)
                    initial_data["company_dict"] = comp_dict
                    initial_data["tab_name"] = tab_name
                    initial_data['query'] = query
                    initial_data["redirection_resp_flag"] = True
                    redirection_call = True
                else:
                    print "*** Invalid company_id ***", company_id
        except Exception as e:
            print "Error in checkRedirection:\n", traceback.format_exc(),e
        return redirection_call, initial_data

    def getTabQuery(self, initial_data, comp_dict):
        preference_list = ['overview','people','recent_development','geographic','finance','ict','swot','strategy','vendor_landscape']
        tab_query_mapping = {
            "finance": "finance",
            "ict": "ict spendings",
            "people": "key people",
            "swot": "swot",
            "geographic": "geographical presence",
            "overview": "overview",
            "strategy": "strategy",
            "recent_development": "recent news",
            "vendor_landscape": "vendor",
            "research_expansion": "expansion details",
            "research_finance": "financial result",
            "research_locations": "plant location",
            "research_product": "product details",
            "research_shareholding": "shareholding details",
            "research_technology": "technology details",
            "news_letter_intent": "intent chart",
            "heatmap":"heatmap"
            }
        tab_name = initial_data.get("tab_name","")
        addition_needs = {"channel": initial_data["channel"], "sfdc_authentication":checkAccess(initial_data.get('user_id',0))}
        if not tab_name:
            for classifier_label in preference_list:
                platform_cache = self.cache_obj.getTabData(classifier_label, comp_dict["id"])
                if platform_cache:
                    data = platform_cache.get("company_data", {})
                    if classifier_label in ["people","recent_development"]:
                        if classifier_label == "people": data = data.get("people_data",{}).get("company_data",{})
                        people_needed_redis_data = {"fetched_data":{},"person_name":"","company_name":"","company_dict":[comp_dict]}
                        response_text, _, _, _, _ = self.common_scripts.callFeatureFunc[classifier_label](data, people_needed_redis_data, tab_query_mapping[classifier_label], "intial_msg_dummy_socketid",addition_needs, proactive_flag=True)

                    elif classifier_label in ["geographic","heatmap"]:
                        response_text, _, _,_ = self.common_scripts.callFeatureFunc[classifier_label](data, tab_query_mapping[classifier_label], [comp_dict], addition_needs, proactive_flag=True)

                    else:
                        response_text, _, _ = self.common_scripts.callFeatureFunc[classifier_label](data, tab_query_mapping[classifier_label], [comp_dict], addition_needs, proactive_flag=True)
                    if response_text:
                        tab_name = classifier_label
                        print "Found data in cache: ", tab_name
                        break
        if tab_name not in tab_query_mapping: tab_name = "overview"
        query = tab_query_mapping[tab_name]
        return tab_name, query

    def saveUserDetails(self, user_id):
        try:
            if user_id and not self.user_collection.find({"user_id":user_id}).count():
                sql_db = MySQLdb.connect("localhost", "root", str(self.config["mysql_password"]), "tataDb", charset='utf8', use_unicode=True)
                sql_db.ping(True)
                sql_cursor = sql_db.cursor(MySQLdb.cursors.DictCursor)
                fetch_query = "SELECT firstName, lastName, username, type, emailId FROM userDb WHERE id = " + str(user_id)
                sql_cursor.execute(fetch_query)
                sql_results = sql_cursor.fetchall()
                sql_db.commit()
                if sql_results and sql_results[0]:
                    user_details = sql_results[0]
                    user_details.update({"user_id":user_id})
                    self.user_collection.insert_one(user_details)
                    print "user_details saved in mongo"
                elif not self.config["production_server"]:
                    # this case should not happen on production server.
                    # added this to test newsletter questions flow and user profile section
                    user_details = {"firstName":"", "lastName":"", "username":"", "type":"", "emailId":"", "userDb_existence":False}
                    user_details.update({"user_id":user_id})
                    self.user_collection.insert_one(user_details)
                    print "====> BLANK USER saved in mongo <===="
        except Exception as e:
            print "Error in saveUserDetails:\n", traceback.format_exc(), e

    def getSubscriptions(self, data):
        profile_data = {}
        try:
            user_profile = self.user_collection.find_one({"user_id":data["user_id"]})
            if user_profile:
                profile_data["name"] = " ".join(filter(None,[user_profile["firstName"], user_profile["lastName"]])).strip().title()
                profile_data["userId"] = data["user_id"]
                profile_data["profileImg"] = "web/images/icon-person1.png"
                profile_data["subs_comp"] = {comp_id: base64.b64decode(comp_id).split("_")[0] for comp_id in user_profile.get("newsletter_data",{}).get("subscribed_company_ids",[])}
        except Exception as e:
            print "Error in getSubscriptions:\n", traceback.format_exc(),e
        if profile_data: data["profile_data"] = profile_data
        return data

    def updateUserProfile(self, gjob, gdata):
        data = json.loads(gdata.data)
        print "inside updateUserProfile"
        print "-------------------",data
        return_data = {"user_id":"","removed_company_id":""}
        try:
            return_data["user_id"] = data["user_id"]
            user_profile = self.user_collection.find_one({"user_id":int(data["user_id"])},{"_id":0})
            if user_profile:
                subscribed_company_ids = user_profile.get("newsletter_data",{}).get("subscribed_company_ids",[])
                updated_subcribed_ids = data["subscribed_company_ids"]
                removed_company_id = list(set(subscribed_company_ids) - set(updated_subcribed_ids))
                user_profile["newsletter_data"]["subscribed_company_ids"] = updated_subcribed_ids
                self.user_collection.update({"user_id":int(data["user_id"])},user_profile)
                if removed_company_id:
                    return_data["removed_company_id"] = removed_company_id[0]
        except Exception as e:
            print "Error in updateUserProfile:\n", traceback.format_exc(), e
        print "call returned from updateUserProfile", return_data
        return json.dumps(return_data)

if __name__ == '__main__':

    print 'working...'
    RandomMessage().worker.work()
