import json
import time
import MySQLdb
from copy import deepcopy
import pathos.pools as pool
from itertools import islice
from datetime import datetime
from collections import Counter
from common.logger import Logger
from socketIO_client import SocketIO
from gearman import GearmanClient, GearmanWorker
from dateutil.relativedelta import relativedelta
from common.mongo_get_store import MongoGetStore
from helper.company_logo_crawler import LogoCrawler
from opportunity.opportunity_worker import Opportunity
socketIO = SocketIO('localhost', 9054, transports=['websocket'])
from collections import OrderedDict
from common.network_IO_requests import Helper as IO_requests

class InitialPlatform(object):

    def __init__(self):
        self.logger = Logger.init_logger(self.__class__.__name__)
        with open("web/marketing_user.json","r") as mu:
            self.marketing_user = json.load(mu)
        with open("web/config.json","r") as f:
            self.config = json.load(f)
        self.gm_client = GearmanClient([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.mongo_obj = MongoGetStore()
        self.logo_crawler = LogoCrawler()
        self.opportunity_obj = Opportunity()
        self.io_requests = IO_requests()
        self.sfdeals_collection = self.mongo_obj.client["tata_sfdc_data"]["SFDeals"]
        self.sfdc_user_roles = self.mongo_obj.client["tata_sfdc_data"]["sfdc_user_roles"]
        self.sfaccounts_collection = self.mongo_obj.client["tata_sfdc_data"]["SFAccounts"]
        self.triggers_collection = self.mongo_obj.client["tata_sfdc_data"]["SFDCTriggerData"]
        self.propensity_access_collection = self.mongo_obj.client["tata_sfdc_data"]["propensity_access"]
        self.sfdc_hierarchy_level_ranking = self.mongo_obj.client["tata_sfdc_data"]["sfdc_hierarchy_level_ranking"]
        self.resolution_collection = self.mongo_obj.client["tata_compname_resolution"]["tata_sfdc_companies"]
        self.all_icp_companies = self.mongo_obj.client["tata_sfdc_data"]["icp_5000_accounts"].distinct("account_name")
        self.icp_fitment_collection = self.mongo_obj.client["tata_sfdc_data"]["icp_fitment"]
        self.icp_fitment_backend_collection = self.mongo_obj.client["tata_sfdc_data"]["icp_fitment_backend"]
        self.lob_mapping_collection = self.mongo_obj.client["tata_sfdc_data"]["lob_mapping"]
        self.asmi_intro_data_collection = self.mongo_obj.client["User_db"]["asmi_intro_data"]

        self.filters_mapping = {
            "opportunity_owner_regions": "Opportunity_Owner_s_Region__c",
            "opportunity_owner_names": "Opportunity_Owner_Name__c",
            "account_names": "sfdc_name",
            "product_names": "product_type"
            }
        self.db = MySQLdb.connect("localhost", "root", str(self.config["mysql_password"]), "tataDb", charset='utf8', use_unicode=True)
        self.db.ping(True)
        self.cursor = self.db.cursor()
        self.gm_worker = GearmanWorker([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker.register_task("landing_page_data",self.get_insights)
        self.gm_worker.register_task("asmi_intro_data",self.asmi_intro_data)
        self.gm_worker.register_task("update_asmi_intro_data",self.update_asmi_intro_form)

    def get_insights(self, gjob, gdata):
        self.logger.info("Call received")
        json_data = json.loads(gdata.data)
        person_email = json_data["email_id"]
        insights_data = {}
        try:

            self.logger.info("Email: " + person_email)
            self.logger.info("Type: " + json_data["user_type"])

            if json_data["user_type"] == "analyst" and not json_data.get("page","") == "propensity_page":
                filters = json_data.get("filters",{})
                self.get_analyst_page(json_data, filters)
            else:
                if json_data.get("page","") == "propensity_page":
                    self.logger.info("propensity_page call")
                    insights_data = self.get_propensity_companies(json_data)
                else:
                    insights_data = self.get_opp_owner_page(json_data, person_email)

                for i in insights_data.get("companies",[]):
                    if not i["logo_path"]:
                        i["logo_path"] = "logo_images/company.jpg"
                    i["logo_path"] = "../../../" + i["logo_path"]
                insights_data.update({"sId":json_data["uId"], "page":json_data.get("page", ""),"user_id":json_data["user_id"],"user_name":json_data["username"], "home_page":True})
                insights_data["asmi_intro"] = self.get_intro_data(json_data)
                insights_data["marketing_user_email_id"] = self.marketing_user
                insights_data["research_ppt"] = self.get_data_from_reserach(person_email)
                # print json.dumps(insights_data["marketing_user_email_id"])
                # print json.dumps(insights_data["research_ppt"])
                socketIO.emit('landing_page_data', insights_data)
                self.logger.info("Landing page data emitted..!!")
                print "-------"*10
        except Exception as e:
            self.logger.error("Error in get_insights: {}".format(e), exc_info=True)
        return json.dumps({})

    def get_intro_data(self, json_data):
        """asmi_intro:[
                    {
                    question:xyz,
                    suggestions:[],
                    link:http,
                    }

        ] """
        asmi_intro = []
        try:
            ind_icp = self.icp_fitment_collection.distinct("response.overview_header.industry")
            ind_icp_backend = self.icp_fitment_backend_collection.distinct("response.overview_header.industry")
            industry_data = list(set(ind_icp + ind_icp_backend))

            lob_data = self.lob_mapping_collection.distinct("updated_lob")
            if "-" in lob_data: lob_data.remove("-")
            if "Healthcare" in lob_data: lob_data.remove("Healthcare")
            if "-" in industry_data: industry_data.remove("-")
            check_answers_present = self.asmi_intro_data_collection.find_one({"user_id" : json_data["user_id"], "received_ans" : {"$exists" : True}} , {"_id":0})
            """check_answers_present = {"received_ans":[{"question":"Would you like whatsapp updates in the future?","answer":"Yes"}] , "user_id":"1234"}"""

            flag = False
            if check_answers_present:
                chk_ans_present = []
                chk_ans = check_answers_present.get("received_ans",[])
                for d in chk_ans:
                    if not d['answer']:chk_ans_present.append(d)
                    elif isinstance(d['answer'], list):
                        if not d['answer'][0]:
                            chk_ans_present.append(d)
                # chk_ans_present = [d for d in chk_ans if not d['answer']]
                if len(chk_ans_present) == len(check_answers_present['asked_questions']): flag = True



        except Exception as e:
            print("error in fetching data")
            self.logger.error("Error in get_intro_data: {}".format(e), exc_info=True)
        if industry_data and lob_data or flag or json_data.get("update_intro_data_flag",""):
            asmi_intro = [
                {"question":"What accounts do you sell to?",
                "link":"https://asmiuat.com/autocomplete",
                "suggestion":[]},
                {"question":"What industries would you like to focus on?",
                "suggestion":industry_data,
                "link":""},
                {"question":"Which LOB would you like to focus on?",
                "suggestion":lob_data,
                "link":""},
                {"question":"What all competitors have you faced in the past?",
                "link":"https://asmiuat.com/autocomplete_asmi_into_competitors",
                # "link":"https://tatastaging.lightinfosys.com/autocomplete_asmi_into_competitors",
                "suggestion":[]},
                {"question":"Would you like to opt in for Whatsapp updates in the future?<br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;Please note you will be notified when the Whatsapp feature is live.",
                "suggestion":["Yes","No"],
                "link":""}
            ]
        try:
            # if check_answers_present and check_answers_present.get("received_ans",[]):
            #    for answer in check_answers_present.get("received_ans",[]):
            #        if answer["answer"]:
            #            pass
            if not json_data.get("update_intro_data_flag","") and check_answers_present and check_answers_present.get("received_ans",[]) and not flag:
                asmi_intro = []
            if asmi_intro and not (check_answers_present and check_answers_present.get("received_ans",[]) and json_data.get("update_intro_data_flag","")):
                data_to_store = { "user_id" : json_data["user_id"] , "user_name" : json_data["username"] , "timestamp":json_data["timestamp"] , "email_id" : json_data["email_id"],  "asked_questions":asmi_intro}
                self.asmi_intro_data_collection.update({"user_id" : json_data["user_id"]} , data_to_store, upsert =True)
        except Exception as e:
            print("error in fetching data")
            self.logger.error("Error in get_intro_data: {}".format(e), exc_info=True)
        return asmi_intro


    def asmi_intro_data(self,gjob, gdata):
        self.logger.info("Call received in store to mongo")
        json_data = json.loads(gdata.data)
        data_to_send = {"operation":"storeAsmiIntroData",
             "user_id" : json_data["user_id"] ,
             "user_name" : json_data["username"] ,
             "timestamp":json_data["timestamp"] ,
             "email_id" : json_data["email_id"],
             "received_ans":json_data["received_ans"]}

        try:
            result = self.gm_client.submit_job('mongo_writer', json.dumps(data_to_send))
            if result:
                result_dict = json.loads(result.result)
                if 'dump' in result_dict and not result_dict['dump']:
                    print ("FAILED TO SAVE IN MONGO")
                    return ""
        except Exception as e:
            self.logger.error("Error in asmi_intro_data : {}".format(e), exc_info=True)
        return "success"

    def update_asmi_intro_form(self ,gjob, gdata):
        self.logger.info("Call received in update_asmi_intro_form")
        json_data = json.loads(gdata.data)
        asmi_intro_user_form = {}
        asmi_intro = []
        asmi_intro_user_form["question_ans_asmi_intro"] = self.get_intro_data(json_data)
        try:
            answer_present = self.asmi_intro_data_collection.find_one({"user_id" : json_data["user_id"], "received_ans" : {"$exists" : True}} , {"_id":0})
            if answer_present:
                asmi_intro = answer_present["received_ans"]
        except Exception as e:
            # {u'username': u'sanjeev', u'user_id': 4, u'socket_id': u'E9dmFXXjfT1HcXl5AAAD', u'email': u'sanjeev.nair2@contractor.tatacommunications.com', u'timestamp': u'1577974044742'}
            print("error in fetching data")
            self.logger.error("Error in get_intro_data: {}".format(e), exc_info=True)
        asmi_intro_user_form.update({"old_asmi_intro":asmi_intro,"sId":json_data["socket_id"], "page":json_data.get("page", ""),"user_id":json_data["user_id"],"user_name":json_data["username"], "uId":json_data["user_id"]})
        socketIO.emit('asmi_intro_user_form', asmi_intro_user_form)
        self.logger.info("asmi user form data data emitted..!!")
        return "success"

    def get_propensity_companies(self, json_data):
        person_email = json_data["email_id"]
        heading = "Your Accounts"
        insights_data = {"companies": []}
        companies_data = []
        a = time.time()
        try:
            followed_accounts = self.mongo_obj.check_followed_accounts(json_data, [], add_followed_accounts=True)  # to add following accounts
            if json_data["user_type"] == "analyst":
                if followed_accounts:
                    heading = "Accounts You Are Following"
                    insights_data["count"] = len(followed_accounts)
                    companies_data = self.sampling(followed_accounts, json_data.get("filters",{}), "propensity")
                else:
                    companies_data, heading = self.get_trending_companies(json_data)
                    # Commented this section to grant access to all users (removed access_requests flow and masked MRC entries from relationship_analysis on propensity_page)
                    # access_requests = self.mongo_obj.get_access_requests(json_data)
                    # access_requests = self.filter_access_requests(access_requests)
                    # insights_data["access_requests"] = sorted(sum(access_requests.values(),[]), key=lambda x:x.get("time",0), reverse=True)
            else:
                mongo_doc = self.mongo_obj.get_landing_page_data(person_email, "propensity_page")
                companies_data = mongo_doc.get("companies", [])
                person_specific_accounts = filter(lambda x: "resolved_by" not in x, companies_data)
                if not person_specific_accounts:
                    related_email_ids = self.get_related_emails(person_email)
                    or_conditions = [
                        {"Account Owner: Email":{"$in": related_email_ids}},
                        {"Email":{"$in": related_email_ids}}
                        ]
                    person_name_conditions = self.get_acc_manager_condition(json_data, related_email_ids)
                    if person_name_conditions: or_conditions.extend(person_name_conditions)

                    company_names = self.propensity_access_collection.distinct("Account Name",{
                        "Customer Type": {"$nin":["SMB","GVS"]},
                        "$or": or_conditions})
                    valid_company_names = list(set(self.all_icp_companies) & set(company_names))
                    companies_data = list(self.sfaccounts_collection.aggregate([
                        {"$match":{"Name":{"$in":valid_company_names}}},
                        {"$sort":{"LastModifiedDate":-1}},
                        {"$project":{
                            "_id": 0,
                            "account_id": "$Id",
                            "account_name": "$Name"
                            }}
                        ]))
                    company_id_list = map(lambda x:x["account_id"], companies_data)
                    valid_ids = self.mongo_obj.sfdc_rule_validation(company_id_list)
                    companies_data = filter(lambda x:x["account_id"] in valid_ids, companies_data)
                    if companies_data:
                        data_to_save = {"email_id": person_email, "companies": companies_data}
                        self.mongo_obj.save_landing_page_data(data_to_save, "propensity_page")
                        access_requests = self.mongo_obj.get_access_requests({"user_type":"normal","email_id": person_email}).get("granted", [])
                        access_requests = map(lambda x:dict(filter(lambda y:y[0] in ["account_id","account_name", "resolved_by"], x.items())), access_requests)
                        companies_data = access_requests + companies_data

                if companies_data:
                    companies_data = self.mongo_obj.check_followed_accounts(json_data, companies_data, add_followed_accounts=True)  # to add following accounts
                    insights_data["count"] = len(companies_data)
                    companies_data = self.sampling(companies_data, json_data.get("filters",{}), "propensity")
                elif followed_accounts:
                    heading = "Accounts You Are Following"
                    insights_data["count"] = len(followed_accounts)
                    companies_data = self.sampling(followed_accounts, json_data.get("filters",{}), "propensity")
                else:
                    companies_data, heading = self.get_trending_companies(json_data)
                    # Commented this section to grant access to all users (removed access_requests flow and masked MRC entries from relationship_analysis on propensity_page)
                    # companies_data = self.mongo_obj.handle_account_access(json_data, companies_data)
                    #####################################################################################

            p = pool.ThreadPool(4)
            companies_data = p.map(self.get_logo, companies_data)
            for each in companies_data:
                each["v3"] = False
                api_url = "https://tataresearchstag.lightinfosys.com/asmi/redirect_to_v3"
                response = json.loads(self.io_requests.requestHandlerGET("tata_reserach",api_url, params = {"account_id": each["account_id"]})[-1])
                if response and response["status"] == 200:
                    each["v3"] = response["data"]

            insights_data["companies"] = companies_data
            insights_data["heading"] = heading
        except Exception as e:
            self.logger.error("Error in get_propensity_companies: {}".format(e), exc_info=True)
        return insights_data

    def get_acc_manager_condition(self, json_data, related_email_ids):
        match_conditions = []
        if json_data["username"]:
            match_conditions.append({"Account Owner: Manager: Full Name":{"$regex":"^" + json_data["username"] + "$", "$options":"i"}})

        mongo_names = self.propensity_access_collection.distinct("Account Owner: Full Name",{"Account Owner: Email": {"$in": related_email_ids}})
        if mongo_names:
            match_conditions.append({"Account Owner: Manager: Full Name":{"$in":mongo_names}})
        return match_conditions

    def get_related_emails(self, person_email):
        related_email_ids = []
        try:
            mongo_doc = list(self.sfdc_user_roles.aggregate([
                {"$match":{"username": person_email}},
                {"$lookup":{
                    "from": "sfdc_hierarchy_level_ranking",
                    "localField": "role",
                    "foreignField": "role",
                    "as": "hierarchy_doc"
                }},
                {"$project":{
                    "hierarchy_doc":{"$ifNull":[{"$arrayElemAt":["$hierarchy_doc",0]},""]}
                    }}
                ]))
            if mongo_doc and mongo_doc[0].get("hierarchy_doc",{}).get("childs",[]):
                child_ids = mongo_doc[0]["hierarchy_doc"]["childs"]
                designation_list = self.sfdc_hierarchy_level_ranking.distinct("role",{"id":{"$in":child_ids}})
                related_email_ids = self.sfdc_user_roles.distinct("username",{"role":{"$in": designation_list}})
                self.logger.info("\tChild ids (length): {}".format(len(child_ids)))
                self.logger.info("\tRelated Desg (length): {}".format(len(designation_list)))
                self.logger.info("\tRelated Emails (length): {}".format(len(related_email_ids)))
        except Exception as e:
            self.logger.error("Error in get_related_emails: {}".format(e), exc_info=True)
        related_email_ids.append(person_email)
        return related_email_ids

    def get_logo(self, comp_data):
        company_dict = self.mongo_obj.get_company_dict(comp_data["account_id"], comp_data["account_name"])
        comp_data["logo_path"] = self.logo_crawler.get_image_link(company_dict) if company_dict else ""
        return comp_data

    def get_trending_companies(self, json_data):
        trending_companies = []
        account_ids = []
        heading = "Trending Accounts"
        try:
            if json_data["user_type"] == "analyst":
                sql_query = "SELECT accountId, COUNT(*) AS search_count FROM trackv2_logs JOIN userDb ON trackv2_logs.user_id = userDb.id WHERE trackv2_logs.page = 'propensity_page' AND accountId != ''  AND userDb.id = {user_id} GROUP BY trackv2_logs.accountId ORDER BY search_count DESC LIMIT 4".format(user_id=json_data["user_id"])
                account_ids = self.get_sql_results(sql_query)

            if account_ids:
                heading = "Your Most Searched Accounts"
            else:
                sql_query = "SELECT accountId, COUNT(*) AS search_count FROM trackv2_logs WHERE page = 'propensity_page' AND accountId != '' GROUP BY accountId ORDER BY search_count DESC LIMIT 4"
                account_ids = self.get_sql_results(sql_query)

            trending_companies = list(self.sfaccounts_collection.aggregate([
                {"$match":{"Id":{"$in":account_ids}}},
                {"$addFields": {"sort_order": {"$indexOfArray": [account_ids, "$Id"]}}},
                {"$sort": {"sort_order": 1}},
                {"$project":{
                    "_id": 0,
                    "account_id": "$Id",
                    "account_name": "$Name"
                    }}
                ]))
        except Exception as e:
            self.logger.error("Error in get_most_search_companies: {}".format(e), exc_info=True)
        return trending_companies, heading

    def filter_access_requests(self, access_requests):
        try:
            requester_emails = list(set(map(lambda x:x['email_id'], sum(access_requests.values(),[]))))
            sql_query = """SELECT DISTINCT(emailId) FROM `userDb` WHERE emailId in ('{requester_emails}') AND type != 'analyst'""".format(requester_emails="', '".join(requester_emails))
            valid_requesters = map(lambda x:x.strip().lower(), self.get_sql_results(sql_query))
            filtered_requests = {}
            for acc_type, acc_reqs in access_requests.items():
                filtered_requests[acc_type] = filter(lambda x:x["email_id"] in valid_requesters, acc_reqs)
            if filtered_requests:
                access_requests = deepcopy(filtered_requests)
        except Exception as e:
            self.logger.error("Error in filter_access_requests: {}".format(e), exc_info=True)
        return access_requests

    def get_sql_results(self, sql_query):
        self.cursor.execute(sql_query)
        sql_results = self.cursor.fetchall()
        self.db.commit()
        sql_results = map(lambda x:x[0], sql_results)
        return sql_results

    def get_opp_owner_page(self, json_data, person_email):
        insights_data = {}
        try:
            insights_data = self.mongo_obj.get_landing_page_data(person_email, "opportunity_page")
            if not insights_data:
                opportunity_info = self.sfdeals_collection.aggregate([
                    {"$match": {"Opportunity_Owner_Email__c":person_email}},
                    {"$group": {
                        "_id": {"account_id":"$AccountId"},
                        "account_id":{"$first":"$AccountId"},
                        "opportunity_details":{"$push":
                            {
                               "opportunity_stage": "$StageName",
                               "opportunity_bid_category": "$Order_Category__c",
                               "opportunity_type": "$Opportunity_Type_Category__c",
                               "opportunity_name": "$Name",
                               "created_date": "$CreatedDate",
                               "opportunity_owner_region": "$Opportunity_Owner_s_Region__c",
                               "opportunity_tag": "$Opportunity_Tag__c",
                               "opportunity_mrc": {"$ifNull": ["$Opportunity_MRC__c", 0 ]}
                            }
                        }
                        }
                    },
                    {"$lookup": {
                        "from": "SFAccounts",
                        "localField": "_id.account_id",
                        "foreignField": "Id",
                        "as": "account_data"
                        },
                    },
                    {"$unwind": {
                        "path": "$account_data",
                        "preserveNullAndEmptyArrays": False
                        }
                    },
                    {"$project":{
                        "account_name":"$account_data.Name",
                        "opportunity_details":1,
                        "account_id":1,
                        "_id":0
                        }
                    }

                ])
                opportunity_info = list(opportunity_info)
                if opportunity_info:
                    # opportunity owner logs in
                    insights_data["companies"] = self.get_company_stats(opportunity_info, person_email)
                    insights_data["user_statistics"] = self.get_user_stats(insights_data, person_email)
                    # insights_data["all_statistics"] = self.get_general_stats(insights_data)

                    insights_data["email_id"] = person_email
                    self.mongo_obj.save_landing_page_data(insights_data, "opportunity_page")
                    for company in insights_data["companies"]:
                        if "opportunity_details" in company:
                            del company["opportunity_details"]
            self.save_missing_comp_dicts(insights_data, json_data)
        except Exception as e:
            self.logger.error("Error in get_opp_owner_page: {}".format(e), exc_info=True)
        return insights_data

    def get_company_stats(self, opportunity_info, person_email):
        company_specific_stats = []
        try:
            for opp in opportunity_info:
                opp_type_info_dict = {}
                for each in opp["opportunity_details"]:
                    opp_stage = self.opportunity_obj.get_updated_stage(each["opportunity_stage"])
                    opp_type_info_dict.setdefault(opp_stage,Counter({"count":0,"mrc":0}))
                    opp_type_info_dict[opp_stage] += Counter({"count":1,"mrc":each["opportunity_mrc"]})
                opp_type_info_dict = dict(map(lambda x:(x[0],dict(x[1])),opp_type_info_dict.items()))
                opp_type_info_dict["total"] = dict(sum(map(lambda x:Counter(x), opp_type_info_dict.values()), Counter()))
                for o_type in set(self.opportunity_obj.stage_mapping.values()):
                    o_type = o_type.replace(" ","_")
                    if o_type not in opp_type_info_dict:
                        opp_type_info_dict[o_type] = {"count":0,"mrc":0}
                map(lambda x:x[1].setdefault('mrc',0),opp_type_info_dict.items())
                opp_type_info_dict = self.convert_to_million(opp_type_info_dict)
                opp["opportunity_details"] = opp_type_info_dict
                opp["opportunities_in_pipelines"] = opp_type_info_dict.get("opportunities_in_pipelines",{}).get("count",0)
                # del opp["opportunity_details"]
                company_dict = self.mongo_obj.get_company_dict(opp["account_id"], opp["account_name"])
                opp["company_info"] = dict(filter(lambda x:x[0] in ["company_name","city","country"],company_dict.items())) if company_dict else {}
                opp["opportunity_page_flag"] = self.opportunity_obj.get_opportunity_page_flag(opp["account_id"])
                if opp["opportunity_page_flag"]:
                    opp["opportunity_id"] = self.opportunity_obj.get_opportunities(opp["account_id"], person_email)[0]["opportunity_id"]
                opp["logo_path"] = self.logo_crawler.get_image_link(company_dict) if company_dict else ""
                company_specific_stats.append(opp)
            # company_specific_stats = sorted(company_specific_stats, key=lambda x:(x["opportunity_stats"]["opportunities_in_pipelines"],x["opportunity_stats"]["total_opportunities_mrc"],x["opportunity_stats"]["closed_won"]), reverse=True)
        except Exception as e:
            self.logger.error("Error in get_statistics: {}".format(e), exc_info=True)
        return company_specific_stats

    def get_user_stats(self,data, email_id):
        user_specific_stats = {}
        try:
            opportunity_info = {}
            user_data = self.sfdeals_collection.aggregate([
                {"$match": {"Opportunity_Owner_Email__c":email_id}},
                {"$group": {
                    "_id": {"opportunity_stage":"$StageName"},
                    "mrc":{"$sum": "$Opportunity_MRC__c"},
                    "count":{"$sum":1}
                    }
                },
                {"$project":
                    {"opportunity_stage":"$_id.opportunity_stage", "_id":0,"mrc":1,"count":1}}
                ])
            user_data = list(user_data)
            for each_stage in user_data:
                opp_stage = self.opportunity_obj.get_updated_stage(each_stage["opportunity_stage"])
                opportunity_info.setdefault(opp_stage,Counter({"count":0,"mrc":0}))
                opportunity_info[opp_stage] += Counter({"count":each_stage["count"], "mrc":each_stage["mrc"]})
            user_specific_stats["total"] = dict(sum(map(lambda x:Counter(x), opportunity_info.values()), Counter()))
            user_specific_stats["opportunities_in_pipelines"] = dict(opportunity_info.get("opportunities_in_pipelines",{"count":0,"mrc":0}))
            map(lambda x:x[1].setdefault('mrc',0),user_specific_stats.items())
            user_specific_stats = self.convert_to_million(user_specific_stats)
        except Exception as e:
            self.logger.error("Error in get_user_stats: {}".format(e), exc_info=True)
        return user_specific_stats

    def convert_to_million(self, data_dict):
        for key, info in data_dict.items():
            info["mrc"] = round(info["mrc"]/1000000,4)
        return data_dict

    # def get_general_stats(self, data):
    #     general_stats = {}
    #     documents = self.sfdeals_collection.aggregate([
    #         {"$group":{
    #             "_id":"$StageName",
    #             "count":{"$sum":1},
    #             "mrc":{"$sum":"$Opportunity_MRC__c"}
    #             }
    #         },
    #         {"$project":
    #             {"opportunity_stage":"$_id","_id":0,"count":1,"mrc":1}}
    #         ])
    #     documents = list(documents)
    #     if documents:
    #         all_opps = Counter()
    #         for each in documents:
    #             opp_stage = self.opportunity_obj.get_updated_stage(each["opportunity_stage"])
    #             del each["opportunity_stage"]
    #             general_stats.setdefault(opp_stage,Counter(each))
    #             general_stats[opp_stage] += Counter(each)
    #             all_opps += Counter(each)
    #         general_stats = dict(map(lambda x:(x[0], dict(x[1])), general_stats.items()))
    #         general_stats["total"] = dict(all_opps)
    #     return general_stats

    def save_missing_comp_dicts(self, data, json_data):
        try:
            threshold_num = 5
            missing_compdict_docs = filter(lambda x:not x["company_info"], data.get("companies",[]))
            if missing_compdict_docs:
                data_to_send = deepcopy(json_data)
                if len(missing_compdict_docs) > threshold_num:
                    missing_compdict_docs = filter(lambda x:x["opportunity_page_flag"], missing_compdict_docs)
                if len(missing_compdict_docs) > threshold_num:
                    company_list = list(self.resolution_collection.find({"SFAccounts_Id":{"$in":map(lambda x:x["account_id"], missing_compdict_docs)}}))
                    filtered_company_ids = self.mongo_obj.sfdc_rule_validation(company_list)
                    missing_compdict_docs = filter(lambda x:x["account_id"] in filtered_company_ids, missing_compdict_docs)[:threshold_num]

                for comp_dict in missing_compdict_docs:
                    print "Missing: ", dict(filter(lambda x:x[0] in ["account_name","account_id"],comp_dict.items()))
                    data_to_send.update({
                        "query":"",
                        "account_id": comp_dict["account_id"]
                        })
                    data_to_send["timestamp"] +=1
                    self.gm_client.submit_job("tata_chat_worker", json.dumps(data_to_send), background=True)
                print "\tbackground call to generate company dict for ", len(missing_compdict_docs), " accounts"
        except Exception as e:
            self.logger.error("Error in save_missing_comp_dicts: {}".format(e), exc_info=True)

    ############################################  ANALYST PAGE SECTION STARTS ############################################################################
    def get_analyst_page(self, data, filter_inputs):
        analyst_page_data = {}
        main_category = filter_inputs.get("category","new_opportunities")
        try:
            triggers_mapping = {
                "new_owners": {"opportunity_updated.field": "Opportunity_Owner_Name__c"},
                "new_stage_names": {"opportunity_updated.field": "StageName"},
                "new_opportunities": {"opportunity_inserted":True},
                "new_products": {"products_inserted":{"$ne":None}}
            }
            for trigger_type, mongo_query in triggers_mapping.items():
                if main_category == trigger_type:
                    analyst_page_data[trigger_type] = self.get_trigger_data(mongo_query, filter_inputs, all_data=True)
                else:
                    analyst_page_data[trigger_type] = self.get_trigger_data(mongo_query, filter_inputs)
        except Exception as e:
            self.logger.error("Error in get_analyst_page: {}".format(e), exc_info=True)

        self.logger.info(json.dumps({k:v.get("count","") for k,v in analyst_page_data.items()}, indent=4))
        analyst_page_data.update({"sId":data["uId"]})
        socketIO.emit("analyst_landing_page_data", analyst_page_data)
        self.logger.info("Analyst landing page data emitted")
        print "-----"*15
        return analyst_page_data

    def get_trigger_data(self, match_condition, filter_inputs, all_data=False):
        return_data = {"count":0}
        try:
            match_condition.update({"Type": "New Order"})
            filter_condition = self.get_filter_query(filter_inputs)
            filter_match_condition = self.add_dicts(match_condition, filter_condition)
            group_condition = {"_id":None,"count":{"$sum":1}}
            if all_data:
                return_data["opportunities_list"] = []
                group_condition.update({
                    "opportunities_list":{"$push": {
                        "opportunity_name":"$Name",
                        "opportunity_id":"$Id",
                        "account_id":"$AccountId",
                        "account_name":"$sfdc_name",
                        "modified_date":"$LastModifiedDate",
                        "total_mrc":"$Total_MRC__c",
                        "product_names":"$product_type",
                        "data_requests": {"$size":{"$ifNull":[{"$arrayElemAt":["$user_inputs.data_requests",0]},[]]}}
                        }}})

            threshold_date = (datetime.today() - relativedelta(months=3)).replace(hour=0, minute=0, second=0, microsecond=0)
            threshold_date = threshold_date.isoformat() + ".000+0000"
            filter_match_condition.update({"LastModifiedDate":{"$gte": threshold_date}})
            mongo_docs = list(self.triggers_collection.aggregate([
                {"$match":filter_match_condition},
                {"$lookup":{"from":"opportunity_user_inputs","localField":"Id","foreignField":"opportunity_id","as":"user_inputs"}},
                {"$group":group_condition},
                {"$project":{"_id":0}}
                ], allowDiskUse=True))

            if mongo_docs:
                return_data = mongo_docs[0]
                if return_data.get("opportunities_list"):
                    for opp_data in return_data["opportunities_list"]:
                        if not opp_data["total_mrc"]: opp_data["total_mrc"] = 0
                        opp_data["modified_date"] = datetime.strftime(datetime.strptime(opp_data["modified_date"].split("T")[0],"%Y-%m-%d"),"%b %d, %Y")

                    return_data["opportunities_list"] = sorted(return_data["opportunities_list"], key=lambda x:(datetime.strptime(x["modified_date"],"%b %d, %Y"), x["total_mrc"], x["opportunity_name"]), reverse=(False if filter_inputs.get("sortBy","") == "asc" else True))
                    return_data["opportunities_list"] = self.sampling(return_data["opportunities_list"], filter_inputs)
                if all_data:
                    owner_name_condition = dict(filter(lambda x:x[0] in self.filter_keys("opportunity_owner_names"), filter_condition.items()))
                    account_name_condition = dict(filter(lambda x:x[0] in self.filter_keys("account_names"), filter_condition.items()))
                    region_condition = dict(filter(lambda x:x[0] in self.filter_keys("opportunity_owner_regions"), filter_condition.items()))
                    product_condition = dict(filter(lambda x:x[0] in self.filter_keys("product_names"), filter_condition.items()))
                    return_data["filters"] = {
                        "opportunity_owner_regions": self.triggers_collection.distinct("Opportunity_Owner_s_Region__c", self.add_dicts(match_condition,region_condition)),
                        "opportunity_owner_names": self.triggers_collection.distinct("Opportunity_Owner_Name__c", self.add_dicts(match_condition, owner_name_condition)),
                        "account_names": self.triggers_collection.distinct("sfdc_name", self.add_dicts(match_condition, account_name_condition)),
                        "product_names": self.triggers_collection.distinct("product_type", self.add_dicts(match_condition, product_condition))
                        }
        except Exception as e:
            self.logger.error("Error in get_trigger_data: {}".format(e), exc_info=True)
        return return_data

    def get_filter_query(self, filter_inputs):
        query = {}
        try:
            for key, value in filter_inputs.items():
                if key in self.filters_mapping and value:
                    query[self.filters_mapping[key]] = value
        except Exception as e:
            self.logger.error("Error in get_filter_query: {}".format(e), exc_info=True)
        return query

    def filter_keys(self, key_name):
        return dict(filter(lambda x:x[0] != key_name, self.filters_mapping.items())).values()

    def sampling(self, data_list, filter_inputs, page="opportunity"):
        offset = filter_inputs.get("offset",0)
        limit = filter_inputs.get("limit",10) if page == "opportunity" else filter_inputs.get("limit",16)
        return list(islice(islice(data_list, offset, None), limit))

    def add_dicts(self, dict1, dict2):
        result_dict = deepcopy(dict1)
        result_dict.update(dict2)
        return result_dict

    def get_data_from_reserach(self, email_id):
        response = json.loads(self.io_requests.requestHandlerGET("tata_reserach","https://tataresearchstag.lightinfosys.com/asmi/get_requests",params = {"requester_email": email_id})[-1])
        if response and response["status"] == 200:
            return  {"data" : response["data"]}
        return {"data":[]}

if __name__ == '__main__':
    obj = InitialPlatform()
    obj.logger.info("Waiting for call at initial_platform..")
    obj.gm_worker.work()
