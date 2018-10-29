import json
import time
import MySQLdb
import traceback
from datetime import datetime
from gearman import GearmanWorker, GearmanClient
from common.mongo_get_store import MongoGetStore
from helper.company_logo_crawler import LogoCrawler
from trigger_sfdc.opportunity_mailer import OpportunityMailer
from socketIO_client import SocketIO
socketIO = SocketIO('localhost', 9054, transports=['websocket'])

class UserInputs(object):

    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        self.mail_obj = OpportunityMailer()
        self.mongo_obj = MongoGetStore()
        self.logo_crawler = LogoCrawler()
        self.db = MySQLdb.connect("localhost", "root", str(self.config["mysql_password"]), "tataDb", charset='utf8', use_unicode=True)
        self.db.ping(True)
        self.cursor = self.db.cursor()

        self.sfdeals_collection = self.mongo_obj.sfdc_db["SFDeals"]
        self.mailer_collection = self.mongo_obj.sfdc_db["OpportunityMailer"]
        self.asmi_statements_collection = self.mongo_obj.source_db["opportunity_asmi_statements"]
        self.analyst_recommendations_collection = self.mongo_obj.source_db["opportunity_analyst_recommendations"]
        self.gm_client = GearmanClient([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker = GearmanWorker([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker.register_task("emailer_worker", self.main)
        self.socket_name_mapping = {
            "emailer_list": "send_emailer_list",
            "emailer_preview": "send_emailer_preview",
            "emailer_data": "send_emailer_data",
            "save_emailer": "send_emailer_preview"
            }

    def send_emailer_list(self, json_data):
        print "\tcall for emailer_list"
        mail_list = []
        try:
            mongo_doc = list(self.mailer_collection.aggregate([
                {"$match":{"data_received.analyst_email":json_data["email"]}},
                {"$group":{
                    "_id":"$data_received.analyst_email",
                    "emailers":{
                        "$push":{
                            "userName":"$data_received.opp_owner_name",
                            "user_email": "$data_received.opp_owner_email",
                            "time":{"$multiply":["$sent_time",1000]},
                            "mail_id": "$id",
                            }}
                    }}
                ]))

            mongo_doc = mongo_doc[0] if mongo_doc else {}
            mail_list = mongo_doc.get("emailers",[])
            if mail_list:
                fetch_query = "SELECT * FROM emailTracker WHERE id in ({mail_ids})".format(mail_ids="'" + "','".join(map(lambda x:str(x["mail_id"]), mail_list)) + "'")
                self.cursor.execute(fetch_query)
                sql_results = self.cursor.fetchall()
                sql_results = {i[0]:i for i in sql_results}
                self.db.commit()
                for each in mail_list:
                    sql_entry = sql_results.get(each["mail_id"],[])
                    each["status"] = sql_entry[1] if sql_entry else "no"
                    each["status"] = "Unread" if each["status"] == "no" else "Read"
        except Exception as e:
            print "Error in send_emailer_list:\n", traceback.format_exc(), e
        emailer_data = {
            "socket_id": json_data["uId"],
            "data": mail_list
            }
        socketIO.emit(str(self.socket_name_mapping["emailer_list"]), emailer_data)
        print "\temailer_list sent..!!"

    def send_emailer_preview(self, json_data):
        print "\tcall for emailer_preview"
        preview_data = {}
        preview = ""
        try:
            mail_id = json_data["emailer_id"]
            mongo_doc = self.mailer_collection.find_one({"id": mail_id},{"html_text":1,"_id":0})
            if mongo_doc and mongo_doc.get("html_text",""):
                preview = mongo_doc["html_text"]
            preview_data["emailer_id"] = mail_id
            preview_data["html"] = preview
        except Exception as e:
            print "Error in send_emailer_preview:\n", traceback.format_exc(), e
        emailer_data = {
            "socket_id": json_data["uId"],
            "data": preview_data
            }
        socketIO.emit(str(self.socket_name_mapping["emailer_preview"]), emailer_data)
        print "\temailer_preview sent..!!"

    def send_emailer_data(self, json_data):
        print "\tcall for emailer_data"
        all_statements = {}
        try:
            mongo_doc = self.asmi_statements_collection.find_one({"opportunity_id": json_data["opportunityId"]},{"_id":0})
            if mongo_doc:
                for widget, statements in mongo_doc.get("statements",{}).items():
                    for each_statement in statements:
                        each_statement["widget_name"] = widget
                        all_statements.setdefault("asmi_statements",[]).append(each_statement)

            mongo_doc = self.analyst_recommendations_collection.find_one({"opportunity_id": json_data["opportunityId"]},{"_id":0})
            if mongo_doc and mongo_doc.get("recommendations",[]):
                all_statements["analyst_recommendations"] = mongo_doc["recommendations"]
        except Exception as e:
            print "Error in send_emailer_data:\n", traceback.format_exc(),e
        emailer_data = {
            "socket_id": json_data["uId"],
            "data": all_statements
            }
        socketIO.emit(str(self.socket_name_mapping["emailer_data"]), emailer_data)
        print "\temailer_data sent..!!"

    def save_emailer(self, json_data):
        print "\tcall for save_emailer"
        preview_html = ""
        try:
            data_for_preview = {}
            opportunity_id = json_data["opportunityId"]
            filtered_data = dict(filter(lambda x:x[0] in ["analyst_recommendations","asmi_statements","widgets"], json_data.items()))
            account_id = self.sfdeals_collection.find_one({"Id": opportunity_id})["AccountId"]
            redirection_link = "https://asmiuat.com/ui/v2/#/show-opportunities/{account_id}/{opportunity_id}".format(account_id=account_id, opportunity_id=opportunity_id)
            for key, data_list in filtered_data.items():
                modified_data = []
                for item in data_list:
                    if key == "widgets":
                        modified_data.append({"name": item, "redirection_link": redirection_link})
                    if key in ["asmi_statements", "analyst_recommendations"]:
                        data_to_add = {
                            "statement": item["statement"],
                            "widget_name": item.get("widget_name",""),
                            "redirection_link":redirection_link
                            }
                        if key == "analyst_recommendations":
                            data_to_add.update({
                                "date": datetime.strftime(datetime.utcfromtimestamp(item["time"]),"%d %B, %Y"),
                                "added_by": item["analyst_name"]
                                })
                        modified_data.append(data_to_add)
                data_for_preview[key] = modified_data
            data_for_preview["asmi_statement_count"] = len(data_for_preview.get("asmi_statements",[]))
            data_for_preview["analyst_recommendations_count"] = len(data_for_preview.get("analyst_recommendations",[]))
            mongo_doc = list(self.sfdeals_collection.aggregate([
                {"$match":{"Id":opportunity_id}},
                {"$lookup": {
                    "from": "SFAccounts",
                    "localField": "AccountId",
                    "foreignField": "Id",
                    "as": "account_data"
                    },
                    },
                {"$project":{
                    "account_name":{"$arrayElemAt":["$account_data.Name",0]},
                    "opportunity_name":"$Name",
                    "opportunity_id":"$Id",
                    "account_id":"$AccountId",
                    "opp_owner_email": "$Opportunity_Owner_Email__c",
                    "opp_owner_name": "$Opportunity_Owner_Name__c",
                    "_id":0
                    }}
                ]))
            data_for_preview.update(mongo_doc[0])
            company_dict = self.mongo_obj.get_company_dict(data_for_preview["account_id"])
            data_for_preview["logo_path"] = self.logo_crawler.get_image_link(company_dict) if company_dict else "logo_images/company.jpg"
            data_for_preview["analyst_name"] = "name"
            data_for_preview["analyst_email"] = json_data["email"]
            data_for_preview["call_type"] = "send" if json_data.get("send", False) else "preview"
            data_for_preview["opp_owner_email"] = "shashank@lightinfosys.com"
            preview_html = self.mail_obj.main(data_for_preview)
        except Exception as e:
            print "Error in save_emailer:\n", traceback.format_exc(), e
        if not json_data.get("send", False):
            emailer_data = {
                "socket_id": json_data["uId"],
                "data": {
                    "emailer_id": "abc",
                    "html": preview_html
                    }
                }
            socketIO.emit(str(self.socket_name_mapping["save_emailer"]), emailer_data)
            print "\tfinal preview sent..!!"

    def save_recommendation(self, json_data):
        try:

            call_type = json_data["operation"]
            opportunity_id = json_data["opportunity_id"]
            document = {
                "statement": json_data["statement"],
                "flag": json_data["flag"],
                "widget_key": json_data["widget_key"],
                "time": json_data["time"],
                "analyst_email": json_data["email"].strip().lower(),
                "analyst_name": ""
                }
            if call_type == "save":
                document["time"] = int(time.time())
                self.analyst_recommendations_collection.update({"opportunity_id": opportunity_id},{"$push":{"recommendations":document}}, upsert=True)
                print "saved Successfully..!!"
            if call_type in ["edit","delete"]:
                mongo_doc = self.analyst_recommendations_collection.find_one({"opportunity_id": opportunity_id})
                statements = mongo_doc.get("recommendations",[]) if mongo_doc else []
                updated_statements = []
                for each in statements:
                    db_doc = dict(filter(lambda x:x[0] in ["analyst_email","widget_key","time"], each.items()))
                    user_doc = dict(filter(lambda x:x[0] in ["analyst_email","widget_key","time"], document.items()))
                    if db_doc != user_doc:
                        updated_statements.append(each)
                    elif call_type == "edit":
                        updated_statements.append(document)
                self.analyst_recommendations_collection.update({"opportunity_id": opportunity_id},{"$set":{"recommendations": updated_statements}})
        except Exception as e:
            print "Error in save_recommendation:\n", traceback.format_exc(), e

    def main(self, gjob, gdata):
    # def main(self, json_data):
        print "Call received"
        try:
            json_data = json.loads(gdata.data)
            print "socket_id: ", json_data["uId"]

            if json_data.get("emailer_list", False):
                self.send_emailer_list(json_data)

            if json_data.get("emailer_preview", False):
                self.send_emailer_preview(json_data)

            if json_data.get("emailer_data", False):
                self.send_emailer_data(json_data)

            if json_data.get("save_emailer", False):
                self.save_emailer(json_data)

            if json_data.get("save_recommendation", False):
                self.save_recommendation(json_data)

        except Exception as e:
            print "Error in main:\n", traceback.format_exc(),e
        print "-------"*15
        return json.dumps({})

if __name__ == '__main__':
    obj = UserInputs()
    # obj.main({"save_emailer":True,"opportunityId":"0060O00000ti34oQAA"})
    # obj.main({"emailer_list":True,"opportunityId":"0060O00000ti34oQAA"})
    # obj.main({"emailer_preview":True,"mail_id":"MS41NDA2MzQ3MjA1ZSsxMl8x"})
    print "Waiting for call.."
    obj.gm_worker.work()
