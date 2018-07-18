import re
import json
import MySQLdb
import random
from pymongo import MongoClient
from datetime import datetime
import pytz
import base64
import traceback
from socketIO_client import SocketIO
socketIO = SocketIO('localhost', 9054, transports=['websocket'])

with open("./web/config.json","r") as config_file:
    config = json.load(config_file)

if config["mongo_security_flag"]:
    client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
else:
    client = MongoClient()
source_db = client["tata_company_data"]
user_details_collection = source_db["tata_user_details"]
db = MySQLdb.connect("localhost", "root",config["mysql_password"], "tataDb", charset='utf8', use_unicode=True)
db.ping(True)
cursor = db.cursor()

def getUserDetails(user_id):
    data = {
        "subscribed_company_ids":[],
        "time":"",
        "day":"",
        "type":"",
        "timezone":"",
        "time_diff":"0",
        "utc_time":"",
        "utc_day":""
    }
    user_data = user_details_collection.find_one({"user_id": user_id})
    if user_data and "newsletter_data" in user_data:
        data = user_data["newsletter_data"]
    return data

def updateUserDetails(user_id, subscription_data):
    user_details_collection.update({"user_id": user_id}, {"$set":{"newsletter_data":subscription_data}})

def newsletterSection(redis_data, user_id, user_query, response, json_data):
    subscription_data = getUserDetails(user_id)
    sub_day = subscription_data.get("day","")
    sub_type = subscription_data.get("type","")
    sub_time = subscription_data.get("time","")
    if redis_data["newsletter_subscription"] == "ask_subscription":
        # subscription_data["subscribed_company_ids"].append(redis_data["company_dict"][0]["id"])
        # if not subscription_data.get("user_id",""):
        #     subscription_data["user_id"] = user_id
        #     fetch_query = "SELECT emailId FROM userDb WHERE id = " + str(user_id)
        #     cursor.execute(fetch_query)
        #     sql_results = cursor.fetchall()
        #     db.commit()
        #     if sql_results and sql_results[0] and sql_results[0][0]:
        #         subscription_data["email_id"] = str(sql_results[0][0])
        #     redis_data["newsletter_subscription"] = "ask_type"
        #     response = askQuestion(response, "type")
        if not subscription_data.get("timezone",""):
            subscription_data["time_diff"], subscription_data["timezone"] = getTimezoneDiff(json_data.get("time_zone","Asia/Kolkata"))
            redis_data["newsletter_subscription"] = "ask_type"
            response = askQuestion(response, "type")
        elif not subscription_data["type"]:
            redis_data["newsletter_subscription"] = "ask_type"
            response = askQuestion(response, "type")
        elif subscription_data["type"] == "weekly" and not subscription_data["day"]:
            redis_data["newsletter_subscription"] = "ask_day"
            response = askQuestion(response, "day")
        elif not subscription_data["time"]:
            redis_data["newsletter_subscription"] = "ask_time"
            response = askQuestion(response, "time")

    elif redis_data["newsletter_subscription"] == "ask_type":
        subscription_data["type"] = user_query.strip().lower()
        if subscription_data["type"] == "weekly":
            redis_data["newsletter_subscription"] = "ask_day"
            response = askQuestion(response, "day")
        else:
            redis_data["newsletter_subscription"] = "ask_time"
            response = askQuestion(response, "time")
    elif redis_data["newsletter_subscription"] == "ask_day":
        subscription_data["day"] = user_query.strip().lower()
        subscription_data["utc_day"] = user_query.strip().lower()
        redis_data["newsletter_subscription"] = "ask_time"
        response = askQuestion(response, "time")
    elif redis_data["newsletter_subscription"] == "ask_time":
        subscription_data["time"] = user_query.strip().lower()
        subscription_data = modifyTime(subscription_data)
        redis_data["newsletter_subscription"] = ""
    updateUserDetails(user_id,subscription_data)

    if all(map(lambda x: bool(subscription_data[x]),["type","day","time"])) or (sub_type == "daily" and subscription_data["time"]):
        subscription_data["subscribed_company_ids"].append(redis_data["company_dict"][0]["id"])
        updateUserDetails(user_id,subscription_data)
        resp_day = " "+ subscription_data["day"].title() if sub_type == "weekly" else "day"
        # profile_data = {"user_id":user_id,"add_company_id": redis_data["company_dict"][0]["id"] ,"add_company_name": str(base64.b64decode(redis_data["company_dict"][0]["id"])).split("_")[0] }
        profile_data = getSubscriptions({"user_id":user_id})
        # print json.dumps(profile_data, indent=4)
        socketIO.emit('send_profile_data', profile_data)
        response["response_text"] = random.choice(["You will receive newsletters via mail every{} at {}","You are all set to get newsletters via mail every{} at {}"]).format(resp_day,subscription_data["time"].lower())
        redis_data["newsletter_subscription"] = ""
    # print "NEWSLETTER: ", response
    return redis_data, response

def askQuestion(response, ques_type):
    ques_mapping = {
        "type":{"ques": random.choice(["Would you like to receive newsletters on weekly or daily basis?","Would you like a weekly or daily subscription?"]),"buttons":["weekly","daily"]},
        "day": {"ques": random.choice(["On which day would you like to receive newsletter?","Which day of the week would you like to get the newsletter?"]),"buttons":["Monday", "Tuesday", "Wednesday", "Thursday","Friday","Saturday","Sunday"]},
        "time":{"ques": "Please select time to receive newsletter.","buttons":["9 A.M.","12 P.M.","3 P.M.","6 P.M.","9 P.M."]}
    }
    response["response_text"] = ques_mapping[ques_type]["ques"] + createButtons(ques_mapping[ques_type]["buttons"])
    return response

def createButtons(button_list):
    button_html = " "
    for option in button_list:
        button_html += '''<input class= 'company_list' comp-data= ' '''+ option + ''' ' selection-type= 'newsletter_question' comp-name= ' ''' +str(option).title() + ''' ' type="button" value = ' ''' +option+ ''' ' />'''
    return button_html

def modifyTime(data):
    total_day_minutes = 1440
    weekdays = ["monday", "tuesday", "wednesday", "thursday","friday", "saturday", "sunday"]
    timezone = (int(data["time_diff"][:3]) * 60) + int(data["time_diff"][0]+data["time_diff"][3:])
    # timezone = (int(data["time_diff"][:3]) * 60) + int(data["time_diff"][3:])
    day = data["day"]
    time = int(re.findall(r'\d{1,2}',data["time"])[0])
    cleantime = re.sub(r'[^a-zA-Z0-9]','',data["time"])
    if cleantime.endswith("pm") and time!=12: time += 12
    actual_time = (time*60)-timezone
    if actual_time < 0:
        actual_time = total_day_minutes + actual_time
        if day: data["utc_day"] = weekdays[weekdays.index(day) - 1]
    if actual_time >= total_day_minutes:
        actual_time = actual_time % total_day_minutes
        if day: data["utc_day"] = weekdays[(weekdays.index(day) + 1) % len(weekdays)]
    mod_time = str((actual_time/60).__format__("2"))+":"+str((actual_time%60).__format__("2"))
    mod_time = mod_time.replace(' ','0')
    if mod_time == "00:00": mod_time = "24:00"
    data["utc_time"] = mod_time
    return data

def getTimezoneDiff(timezone_name):
    time_diff = "+0530" #time difference for timezone "Asia/Kolkata"
    try:
        time_diff = datetime.now(pytz.timezone(timezone_name)).strftime('%z')
    except Exception as e:
        print "Got Unexpected Timezone: ", timezone_name, e
        print "setting Asia/Kolkata as default timezone.."
        timezone_name = "Asia/Kolkata"
    return time_diff, timezone_name

def getSubscriptions(data):
    profile_data = {}
    try:
        user_profile = user_details_collection.find_one({"user_id":data["user_id"]})
        if user_profile:
            profile_data["name"] = " ".join(filter(None,[user_profile["firstName"], user_profile["lastName"]])).strip().title()
            profile_data["userId"] = data["user_id"]
            profile_data["profileImg"] = "web/images/icon-person1.png"
            profile_data["subs_comp"] = {comp_id: base64.b64decode(comp_id).split("_")[0] for comp_id in user_profile.get("newsletter_data",{}).get("subscribed_company_ids",[])}
    except Exception as e:
        print "Error in getSubscriptions:\n", traceback.format_exc(),e
    return profile_data


def askNewsletterSub(redis_data, response_text):
    try:
        user_id = redis_data["query_details"]["user_id"]
        subscription_data = getUserDetails(user_id)
        option = "Subscribe to newsletter"
        button = '''<input class= 'company_list' comp-data= ' '''+ option + ''' ' selection-type= 'newsletter_question' comp-name= ' ''' +str(option).title() + ''' ' type="button" value = ' ''' +option+ ''' ' />'''
        if redis_data['company_dict'] and redis_data['company_dict'][0]["id"] not in subscription_data["subscribed_company_ids"]:
            newsltter_resp = "If you want to get recent developments in your inbox "
            response_text = response_text + "<br><br>" + newsltter_resp + button
            redis_data["newsletter_subscription"] = "ask_subscription",
    except Exception as e:
        print "Error in askNewsletterSub:\n", traceback.format_exc(), e
    return redis_data, response_text
