import json
import time
import redis
import MySQLdb
import traceback
from copy import deepcopy
from datetime import datetime
from initial_platform import InitialPlatform
from gearman import GearmanWorker, GearmanClient
from common.mongo_get_store import MongoGetStore
from helper.company_logo_crawler import LogoCrawler
from opportunity.competitor_widget import Competitor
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
        self.competitor_obj = Competitor()
        self.landing_page_obj = InitialPlatform()
        self.db = MySQLdb.connect("localhost", "root", str(self.config["mysql_password"]), "tataDb", charset='utf8', use_unicode=True)
        self.db.ping(True)
        self.cursor = self.db.cursor()

        self.sfdeals_collection = self.mongo_obj.sfdc_db["SFDeals"]
        self.mailer_collection = self.mongo_obj.sfdc_db["OpportunityMailer"]
        self.user_inputs_collection = self.mongo_obj.sfdc_db["opportunity_user_inputs"]
        self.user_inputs_propensity = self.mongo_obj.sfdc_db["propensity_user_inputs"]
        self.opportunity_feedback_collection = self.mongo_obj.sfdc_db["opportunity_feedback"]
        self.propensity_feedback_collection = self.mongo_obj.sfdc_db["propensity_feedback"]
        self.gm_client = GearmanClient([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker = GearmanWorker([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker.register_task("emailer_worker", self.main)
        self.socket_name_mapping = {
            "emailer_list": "send_emailer_list",
            "emailer_preview": "send_emailer_preview",
            "emailer_data": "send_emailer_data",
            "save_emailer": "send_emailer_preview"
            }
        self.widget_name_mapping = {
            "Recent news": "newstag",
            "Contact": "contactsTag",
            "Intent": "weeklyTag",
            "Case Studies": "casestudiesTag",
            "Products With Potential to Sell": "icptag",
            "Contracts": "contracts_info_dataTag",
            "Vendor landscape": "contracts_info_dataTag",
            "Competitor Analysis": "competitorTag",
            "Relationship analysis": "relationshipTagTag"
            }
        self.widget_key_mapping = {
            "recent_news": "newstag",
            "contacts": "contactsTag",
            "blended_intent": "weeklyTag",
            "case_studies": "casestudiesTag",
            "predictive_data": "icptag",
            "contracts_info": "contracts_info_dataTag",
            "vendor_data": "contracts_info_dataTag",
            "competitors_data": "competitorTag",
            "relationship_analysis": "relationshipTagTag"
            }
        if self.config["production_server"]:
            # self.server_path = 'http://115.110.89.110:7054'
            self.server_path = "https://asmiuat.com"
        else:
            self.server_path = "http://{}:7054".format(self.config["serverip"])
        self.specific_widget_redirect = "{server_path}/ui/v2/?tUrl={actual_link}?tabname={tab_key}%26source=email%26emailerId={emailer_id}"
        self.default_redirect = "{server_path}/ui/v2/?tUrl={actual_link}?emailerId={emailer_id}"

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
                            "userName":"$toaddrs_dict.to",
                            "user_email": "$data_received.opp_owner_email",
                            "opportunity_name":"$data_received.opportunity_name",
                            "account_name":"$data_received.account_name",
                            "time":"$sent_time",
                            "mail_id": "$id",
                            }}
                    }}
                ]))

            mongo_doc = mongo_doc[0] if mongo_doc else {}
            mail_list = mongo_doc.get("emailers",[])
            for i in mail_list:
                if isinstance(i["userName"], list):
                    i["userName"] = ", ".join(i["userName"])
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
            mail_list = sorted(mail_list, key=lambda x:datetime.utcfromtimestamp(x["time"] / 1000), reverse=True)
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
            mongo_doc = self.user_inputs_collection.find_one({"opportunity_id": json_data["opportunityId"]},{"_id":0})
            if mongo_doc:
                for widget, statements in mongo_doc.get("asmi_statements",{}).items():
                    for each_statement in statements:
                        each_statement["widget_key"] = widget
                        all_statements.setdefault("asmi_statements",[]).append(each_statement)

            mongo_doc = self.user_inputs_collection.find_one({"opportunity_id": json_data["opportunityId"]},{"_id":0})
            if mongo_doc and mongo_doc.get("analyst_recommendations",[]):
                all_statements["analyst_recommendations"] = mongo_doc["analyst_recommendations"]
            deals_doc = self.sfdeals_collection.find_one({"Id": json_data["opportunityId"]},{"Opportunity_Owner_Email__c":1})
            all_statements["to_email"] = deals_doc.get("Opportunity_Owner_Email__c","") if deals_doc else ""
            all_statements["cc_email"] = [json_data["email"]]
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
            data_for_preview["id"] = self.mail_obj.getNewID()

            opp_link = self.server_path + "/ui/v2/%23/show-opportunities/{account_id}/{opportunity_id}".format(account_id=account_id, opportunity_id=opportunity_id)
            default_redirect = self.default_redirect.format(server_path=self.server_path, actual_link=opp_link, emailer_id=data_for_preview["id"])
            for key, data_list in filtered_data.items():
                modified_data = []
                for item in data_list:
                    if key == "widgets":
                        specific_redirect = self.specific_widget_redirect.format(server_path=self.server_path, actual_link=opp_link, tab_key=self.widget_name_mapping[item], emailer_id=data_for_preview["id"]) if item in self.widget_name_mapping else ""
                        modified_data.append({"name": item, "redirection_link": specific_redirect if specific_redirect else default_redirect})
                    if key in ["asmi_statements", "analyst_recommendations"]:
                        specific_redirect = self.specific_widget_redirect.format(server_path=self.server_path, actual_link=opp_link, tab_key=self.widget_key_mapping[item["widget_key"]], emailer_id=data_for_preview["id"]) if item.get("widget_key","") in self.widget_key_mapping else ""
                        data_to_add = {
                            "statement": item["statement"],
                            "widget_name": item.get("widget_name",""),
                            "redirection_link":specific_redirect if specific_redirect else default_redirect
                            }
                        if key == "analyst_recommendations":
                            data_to_add.update({
                                "date": datetime.strftime(datetime.utcfromtimestamp(item["time"]/1000),"%d %B, %Y"),
                                "added_by": item["analyst_name"]
                                })
                        modified_data.append(data_to_add)
                data_for_preview[key] = modified_data
            data_for_preview["asmi_statement_count"] = len(data_for_preview.get("asmi_statements",[]))
            data_for_preview["analyst_recommendations_count"] = len(data_for_preview.get("analyst_recommendations",[]))
            account_deals_info = self.get_account_deals_info(opportunity_id)
            data_for_preview.update(account_deals_info)

            data_for_preview["analyst_name"] = json_data["username"]
            data_for_preview["analyst_email"] = json_data["email"]
            data_for_preview["call_type"] = "send" if json_data.get("send", False) else "preview"
            if json_data.get("send", False):
                address_dict = {"to":json_data["to_email"], "cc":json_data["cc_email"]}
                data_for_preview["toaddrs_dict"] = address_dict
                self.check_missing_company_dicts(json_data, address_dict)
            data_for_preview["server_path"] = self.server_path
            data_for_preview["opportunity_redirection"] = default_redirect
            preview_html = self.mail_obj.main(data_for_preview)
        except Exception as e:
            print "Error in save_emailer:\n", traceback.format_exc(), e
        if not json_data.get("send", False):
            emailer_data = {
                "socket_id": json_data["uId"],
                "data": {
                    "emailer_id": data_for_preview.get("id",""),
                    "html": preview_html
                    }
                }
            socketIO.emit(str(self.socket_name_mapping["save_emailer"]), emailer_data)
            print "\tfinal preview sent..!!"

    def get_account_deals_info(self, opportunity_id):
        data_dict = {}
        try:
            mongo_doc = list(self.sfdeals_collection.aggregate([
                {"$match":{"Id":opportunity_id}},
                {"$lookup": {
                    "from": "SFAccounts",
                    "localField": "AccountId",
                    "foreignField": "Id",
                    "as": "account_data"
                    }
                    },
                {"$unwind": {
                    "path": "$account_data",
                    "preserveNullAndEmptyArrays": False
                    }
                    },
                {"$project":{
                    "account_name":"$account_data.Name",
                    "opportunity_name":"$Name",
                    "opportunity_id":"$Id",
                    "account_id":"$AccountId",
                    "opp_owner_email": "$Opportunity_Owner_Email__c",
                    "opp_owner_name": "$Opportunity_Owner_Name__c",
                    "_id":0
                    }}
                ]))
            data_dict = mongo_doc[0]
            company_dict = self.mongo_obj.get_company_dict(data_dict["account_id"])
            company_logo = self.logo_crawler.get_image_link(company_dict) if company_dict else ""
            data_dict["logo_path"] = company_logo if company_logo else "logo_images/company.jpg"
        except Exception as e:
            print "Error in get_account_deals_info:\n", traceback.format_exc(), e
        return data_dict

    def check_missing_company_dicts(self,json_data, address_dict):
        try:
            data_to_send = {
                "query": "",
                "uId": json_data["uId"],
                "channel": "ui",
                "user_id":json_data["userId"],
                'email_id': json_data["email"],
                'timestamp': int(time.time()*1000),
                'user_type': json_data["user_type"],
                'username': json_data["username"]
                }
            all_emails = list(set(map(lambda x:str(x.strip().lower()),sum(address_dict.values(),[]))))
            for email_id in all_emails:
                data_to_send["timestamp"] += 1
                self.landing_page_obj.get_opp_owner_page(data_to_send, email_id)
        except Exception as e:
            print "Error in check_missing_company_dicts:\n", traceback.format_exc(), e

    def handle_recommendations(self, json_data):
        try:
            opportunity_id = json_data["opportunity_id"]
            recommendations_data = json_data["recommendation_request"]
            call_type = recommendations_data["operation"]
            document = {
                "statement": recommendations_data["statement"],
                "flag": recommendations_data["flag"],
                "widget_key": recommendations_data["widget_key"],
                "time": recommendations_data["time"],
                "email": json_data["email"].strip().lower(),
                "analyst_name": json_data["username"].strip().title()
                }
            if call_type == "save":
                # document["time"] = int(time.time()*1000)
                self.user_inputs_collection.update({"opportunity_id": opportunity_id},{"$push":{"analyst_recommendations":document}}, upsert=True)
                print "saved Successfully..!!"
            if call_type in ["edit","delete"]:
                mongo_doc = self.user_inputs_collection.find_one({"opportunity_id": opportunity_id})
                statements = mongo_doc.get("analyst_recommendations",[]) if mongo_doc else []
                updated_statements = []
                for each in statements:
                    db_doc = dict(filter(lambda x:x[0] in ["email","widget_key","time"], each.items()))
                    user_doc = dict(filter(lambda x:x[0] in ["email","widget_key","time"], document.items()))
                    if db_doc != user_doc:
                        updated_statements.append(each)
                    elif call_type == "edit":
                        updated_statements.append(document)
                self.user_inputs_collection.update({"opportunity_id": opportunity_id},{"$set":{"analyst_recommendations": updated_statements}})
        except Exception as e:
            print "Error in save_recommendation:\n", traceback.format_exc(), e

    def handle_competitors(self, json_data):
        try:
            opportunity_id = json_data["opportunity_id"]
            data_dict = json_data["competitor_request"]
            call_type = data_dict["operation"]
            data_to_save = {
                "competitor_name": data_dict.get("competitor_name",""),
                "product_name": data_dict.get("product_name",""),
                "email": json_data["email"],
                "username": json_data["username"],
                "description": data_dict.get("description",""),
                "time": int(time.time() * 1000)
                }
            if call_type == "clear_data":
                analyst_dict = dict(filter(lambda x:x[0] in ["email", "username", "time"], data_to_save.items()))
                new_competitors = self.competitor_obj.get_new_competitors(opportunity_id)
                for each in new_competitors:
                    self.user_inputs_collection.update(
                        {"opportunity_id": opportunity_id, "competitors": {"$elemMatch": each}},
                        {"$set":{"competitors.$.cleared_by":analyst_dict}})
                print "All competitors cleared by ", json_data["email"], json_data["username"], " for ", opportunity_id
            elif call_type == "get_data":
                comparison_block = self.competitor_obj.competitor_comparison(data_dict)
                data_to_send = {
                    "socket_id": json_data["uId"],
                    "data": comparison_block
                    }
                socketIO.emit("send_competitor_data", data_to_send)
                print "\tcompetitor_comparison sent..!!"
                self.user_inputs_collection.update({"opportunity_id": opportunity_id},{"$push":{"competitors":data_to_save}}, upsert=True)
            elif call_type == "save_data":
                data_to_save.update({"new_competitor": True})
                self.user_inputs_collection.update({"opportunity_id": opportunity_id},{"$push":{"competitors":data_to_save}}, upsert=True)

        except Exception as e:
            print "Error in handle_competitors:\n", traceback.format_exc(), e

    def save_opportunity_requests(self, json_data):
        try:
            opportunity_id = json_data["opportunity_id"]
            data_dict = json_data["request_call"]
            data_to_save = {
                "widget_key": data_dict["widget_key"],
                "email": json_data["email"].strip().lower(),
                "username": json_data["username"],
                "time": int(time.time() * 1000)
                }
            print data_to_save
            self.user_inputs_collection.update({"opportunity_id": opportunity_id},{"$push":{"data_requests":data_to_save}}, upsert=True)

            ######### mailer part ##########
            widget_mapping = {
                "recent_news": "Recent News",
                "chase_content": "Chase Content",
                "contacts": "Contacts",
                "blended_intent": "Blended Intent",
                "case_studies": "Case Studies",
                "predictive_data": "Products With Potential To Sell",
                "contracts_info": "Contracts",
                "vendor_data": "Vendor landscape",
                "competitors_data": "Competitor Analysis",
                "relationship_analysis": "Relationship analysis"
                }
            account_deals_info = self.get_account_deals_info(opportunity_id)
            account_deals_info.update(data_to_save)
            opp_link = self.server_path + "/ui/v2/%23/show-opportunities/{account_id}/{opportunity_id}".format(account_id=account_deals_info["account_id"], opportunity_id=opportunity_id)
            toaddrs_dict = {"to":["shashank@lightinfosys.com"], "cc":["sanjeev.nair2@tatacommunications.com"]}
            # toaddrs_dict = {"to":["marketing.insights@tatacommunications.com"], "cc":[]}
            account_deals_info.update({
                "widget_name": widget_mapping.get(data_to_save["widget_key"], data_to_save["widget_key"].replace("_"," ").title()),
                "opportunity_redirection": self.default_redirect.format(server_path=self.server_path, actual_link=opp_link, emailer_id=""),
                "server_path": self.server_path,
                "toaddrs_dict": toaddrs_dict
                })
            self.mail_obj.send_data_request_mail(account_deals_info)
            self.user_inputs_collection.update(
                {"opportunity_id": opportunity_id, "data_requests": {"$elemMatch": data_to_save}},
                {"$set":{"data_requests.$.toaddrs_dict":toaddrs_dict}})
        except Exception as e:
            print "Error in save_opportunity_requests:\n", traceback.format_exc(), e

    def save_propensity_requests(self, json_data):
        print "Propensity data request"
        try:
            account_id = json_data["account_id"]
            data_dict = json_data["request_call"]
            data_to_save = {
                "widget_key": data_dict["widget_key"],
                "email": json_data["email"].strip().lower(),
                "username": json_data["username"],
                "time": int(time.time() * 1000)
                }
            print data_to_save
            self.user_inputs_propensity.update({"account_id": account_id},{"$push":{"data_requests":data_to_save}}, upsert=True)
        except Exception as e:
            print "Error in save_propensity_requests:\n", traceback.format_exc(), e

    def handle_propensity_account_requests(self, json_data):
        print "Propensity Account Access Request"
        try:
            user_details = {
                "email_id": json_data["email"].strip().lower(),
                "username": json_data["username"],
                "time": int(time.time() * 1000)
                }
            index_name = "account_id_email_index"
            collection_name = "account_access"
            collection = self.mongo_obj.sfdc_db[collection_name]
            if collection_name in self.mongo_obj.sfdc_db.collection_names():
                index_info = collection.index_information()
                if index_name not in index_info.keys():
                    collection.create_index([("account_id", self.mongo_obj.mongo_db_ascending), ("email_id", self.mongo_obj.mongo_db_ascending)], name=index_name, unique=True)
                    print "created index: ", index_name
            else:
                collection.create_index([("account_id", self.mongo_obj.mongo_db_ascending), ("email_id", self.mongo_obj.mongo_db_ascending)], name=index_name, unique=True)
                print "created index: ", index_name

            if json_data.get("account_access_action",{}):
                access_action = json_data["account_access_action"]
                new_access_val = access_action.pop("access")
                user_details.update({"access": new_access_val})
                collection.update_one(
                    access_action,
                    {"$set":{
                        "access": new_access_val,
                        "resolved_by": user_details
                        }
                    })
            else:
                account_id = json_data["account_id"]
                data_to_save = {"account_id": account_id, "access": "requested"}
                data_to_save.update(user_details)

                ######### MAILER PART ###############
                # company_dict = self.mongo_obj.get_company_dict(account_id)
                # company_logo = self.logo_crawler.get_image_link(company_dict) if company_dict else ""
                # json_data["logo_path"] = company_logo if company_logo else "logo_images/company.jpg"
                # json_data["account_name"] = self.mongo_obj.sfdc_db["SFAccounts"].find_one({"Id": account_id})["Name"]
                # toaddrs_dict = {"to":["shashank@lightinfosys.com"], "cc":["sanjeev.nair2@contractor.tatacommunications.com"]}
                # # toaddrs_dict = {"to":["Raunaq.Bathija@tatacommunications.com"], "cc":["shashank@lightinfosys.com"]}
                # json_data.update({
                #     "server_path": self.server_path,
                #     "toaddrs_dict": toaddrs_dict
                #     })
                # self.mail_obj.send_access_requests_mail(json_data)
                ######### MAILER PART ENDS ###############

                collection.insert(data_to_save)
        except Exception as e:
            print "Error in in save_propensity_account_requests:\n", traceback.format_exc(), e

    def handle_follow_requests(self, json_data):
        try:
            email_id = json_data["email"].strip().lower()
            account_id = json_data["account_id"]
            action = json_data["action"]
            account_name = self.mongo_obj.sfdc_db["SFAccounts"].find_one({"Id": account_id})["Name"]
            collection_name = "account_followers"
            collection = self.mongo_obj.sfdc_db[collection_name]
            if action == "follow":
                followed_time = int(time.time() * 1000)
                collection.update(
                    {"email_id": email_id},
                    {"$push":
                        {"followed_accounts":{
                            "account_id": account_id,
                            "account_name": account_name,
                            "followed_time": followed_time
                            }}},
                    upsert=True)
            elif action == "unfollow":
                mongo_doc = collection.find_one({"email_id": email_id})
                followed_accounts = mongo_doc.get("followed_accounts",[]) if mongo_doc else []
                followed_accounts = filter(lambda x: x["account_id"] != account_id, followed_accounts)
                if followed_accounts:
                    collection.update({"email_id": email_id},{"$set":{"followed_accounts": followed_accounts}})
                else:
                    collection.delete_one({"email_id": email_id})

                if json_data.get("call_from","") == "landing_page":  # Section to refresh landing page
                    data_to_send = deepcopy(json_data)
                    data_to_send.update({
                        "user_id": json_data["userId"],
                        "email_id": json_data["email"],
                        "filters": json_data.get("filters",{}),
                        "channel": "ui",
                        "page": "propensity_page"
                        })
                    for each in ["userId","email","account_id","follow_request","action"]:
                        if each in data_to_send:
                            del data_to_send[each]
                    self.gm_client.submit_job("landing_page_data", json.dumps(data_to_send), background=True)
                    print "\tSubmitted job to refresh Landing Page"

            print "\t", email_id, action,"===>", account_name, account_id
        except Exception as e:
            print "Error in handle_follow_requests: \n", traceback.format_exc(), e

    def save_feedback(self, json_data):
        try:
            delete_keys = ["uId", "userId", "user_type"]
            for key in delete_keys:
                if key in json_data:
                    del json_data[key]
            json_data["time"] = int(time.time() * 1000)
            if json_data.get("product_feedback",{}):
                data_to_save = json_data.pop("product_feedback")
                data_to_save.update(dict(filter(lambda x:x[0] in ["email", "username", "time"], json_data.items())))
                self.user_inputs_propensity.update({"account_id": json_data["account_id"]},{"$push":{"product_feedback":data_to_save}}, upsert=True)
                print "Product feedback saved Successfully..!!"
            elif json_data.get("page","") == "propensity":
                self.propensity_feedback_collection.insert(json_data)
                print "Propensity Feedback saved Successfully..!!"
            else:
                self.opportunity_feedback_collection.insert(json_data)
                print "Opportunity Feedback saved Successfully..!!"
        except Exception as e:
            print "Error in save_opportunity_feedback:\n", traceback.format_exc(),e

    def save_closed_clicks(self, json_data):
        redis_obj = redis.StrictRedis(host='localhost', port=6379, db=5)
        try:
            closed_clicks = []
            doc = {
                "account_id": json_data["account_id"],
                "opportunity_id": json_data.get("opportunity_id",""),
                "timestamp": int(time.time())
                }
            key_name = json_data["email"].strip().lower() + "_feedback_closed_" + ("propensity" if json_data.get("page","") == "propensity" else "opportunity")
            if key_name in redis_obj.keys():
                closed_clicks = json.loads(redis_obj.get(key_name))
            closed_clicks.append(doc)
            redis_obj.setex(key_name, 80000, json.dumps(closed_clicks))
        except Exception as e:
            print "Error in save_closed_clicks:\n", traceback.format_exc(), e
        del redis_obj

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

            ######## Opportunity and Propensity Page Requests starts ############
            if json_data.get("competitor_request", {}):
                self.handle_competitors(json_data)

            if json_data.get("recommendation_request", {}):
                self.handle_recommendations(json_data)

            if json_data.get("request_call", {}):
                if json_data.get("page","") == "propensity":
                    self.save_propensity_requests(json_data)
                else:
                    self.save_opportunity_requests(json_data)

            if json_data.get("page","") == "propensity" and (json_data.get("account_request", False) or json_data.get("account_access_action",{})):
                self.handle_propensity_account_requests(json_data)

            if json_data.get("follow_request", False):  # account follow request on Propensity page
                self.handle_follow_requests(json_data)

            if json_data.get("feedback_data", {}) or json_data.get("product_feedback",{}):
                self.save_feedback(json_data)

            if json_data.get("feedback_close", False):
                self.save_closed_clicks(json_data)

            ######## Opportunity and Propensity Page Requests Ends ############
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
    # obj.handle_follow_requests({
    #     "follow_request":True,
    #     "email":"rahul.sharma1@tatacommunications.com",
    #     "account_id":"0012000000yOfbvAAC",
    #     "action":"follow"})
