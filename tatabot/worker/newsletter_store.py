import json
import MySQLdb
from pymongo import MongoClient

with open("./web/config.json","r") as config_file:
    config = json.load(config_file)
client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
source_db = client["tata_company_data"]
source_collection = source_db["newsletter_user_subscription"]
db = MySQLdb.connect("localhost", "root", str(config["mysql_password"]), "tataDb", charset='utf8', use_unicode=True)
db.ping(True)
cursor = db.cursor()

def getUserDetails(user_id):
    user_id = 4
    data = source_collection.find_one({"user_id": user_id})
    if not data:
        data = {
            "user_id":"",
            "email_id":"",
            "subscribed_company_ids":[],
            "time":"",
            "day":"",
            "type":""
        }
    return data

def updateUserDetails(user_data):
    source_collection.update({"user_id" : user_data['user_id']}, user_data, upsert = True)

def newsletterSection(redis_data, user_id, user_query, response):
    user_id = 4
    subscription_data = getUserDetails(user_id)
    sub_day = subscription_data.get("day","")
    sub_type = subscription_data.get("type","")
    sub_time = subscription_data.get("time","")
    if redis_data["newsletter_subscription"] == "ask_subscription":
        subscription_data["subscribed_company_ids"].append(redis_data["company_dict"][0]["id"])
        if not subscription_data.get("user_id",""):
            subscription_data["user_id"] = user_id
            fetch_query = "SELECT emailId FROM userDb WHERE id = " + str(user_id)
            cursor.execute(fetch_query)
            sql_results = cursor.fetchall()
            db.commit()
            if sql_results and sql_results[0] and sql_results[0][0]:
                subscription_data["email_id"] = str(sql_results[0][0])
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
        redis_data["newsletter_subscription"] = "ask_time"
        response = askQuestion(response, "time")
    elif redis_data["newsletter_subscription"] == "ask_time":
        subscription_data["time"] = user_query.strip().lower()
        redis_data["newsletter_subscription"] = ""

    if all(map(lambda x: bool(subscription_data[x]),["type","day","time"])) or (sub_type == "daily" and subscription_data["time"]):
        resp_day = " "+ subscription_data["day"].title() if sub_type == "weekly" else "day"
        response["response_text"] = "You will receive newsletters via mail every" +  resp_day + " at " + subscription_data["time"].lower()
        
    updateUserDetails(subscription_data)
    return redis_data, response

def askQuestion(response, ques_type):
    ques_mapping = {
        "type":{"ques": "Would you like to receive newsletters on weekly or daily basis?","buttons":["weekly","daily"]},
        "day": {"ques": "On which day would you like to receive newsletter?","buttons":["Monday", "Tuesday", "Wednesday", "Thursday","Friday","Saturday","Sunday"]},
        "time":{"ques": "Please select time to receive newsletter","buttons":["9 A.M.","12 P.M.","3 P.M.","6 P.M.","9 P.M."]}
    }
    response["response_text"] = ques_mapping[ques_type]["ques"] + createButtons(ques_mapping[ques_type]["buttons"])
    return response

def createButtons(button_list):
    button_html = ""
    for option in button_list:
        button_html += '''<input class= 'company_list' comp-data= ' '''+ option + ''' ' selection-type= 'newsletter_question' comp-name= ' ''' +str(option).title() + ''' ' type="button" value = ' ''' +option+ ''' ' />'''
    return button_html