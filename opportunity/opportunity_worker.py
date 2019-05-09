import re
import json
import time
import redis
import MySQLdb
import urllib
import traceback
from copy import deepcopy
from bs4 import BeautifulSoup
from pymongo import MongoClient
from unidecode import unidecode
from datetime import datetime, timedelta
from gearman import GearmanClient, GearmanWorker
from common.mongo_get_store import MongoGetStore
from opportunity.competitor_widget import Competitor
from opportunity.generate_excel import get_excel_file

class Opportunity(object):

    def __init__(self):
        with open("web/config.json","r") as f:
            self.config = json.load(f)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.db = MySQLdb.connect("localhost", "root", str(self.config["mysql_password"]), "tataDb", charset='utf8', use_unicode=True)
        self.db.ping(True)
        self.cursor = self.db.cursor()

        if self.config["mongo_security_flag"]:
            mongo_conn = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        else:
            mongo_conn = MongoClient()
        self.mongo_obj = MongoGetStore()
        self.competitor_obj = Competitor()

        # uri = "mongodb://ASMI:" + urllib.quote("KL5z2VnnfU") + "@52.170.90.238:27003/?authSource=admin"
        # production_client = MongoClient(uri)
        # production_sfdc_database = production_client.ASMI
        # if production_sfdc_database.collection_names(): print("\t##### Connected to Production Server MongoDB #####")
        # self.maroon_scores_collections = production_sfdc_database["predictive"]
        self.maroon_scores_collections = mongo_conn["tata_sfdc_data"]["maroonScore"]

        self.sfdeals_collection = mongo_conn["tata_sfdc_data"]["SFDeals"]
        self.sfaccounts_collection = mongo_conn["tata_sfdc_data"]["SFAccounts"]
        self.lob_mapping_collection = mongo_conn["tata_sfdc_data"]["lob_mapping"]
        self.chase_content_collection = mongo_conn["tata_sfdc_data"]["ChaseContent"]
        self.cust_reference_collection = mongo_conn["tata_sfdc_data"]["CustomerRefrences"]
        self.user_inputs_collection = mongo_conn["tata_sfdc_data"]["opportunity_user_inputs"]
        self.unidentified_lob_collection = mongo_conn["tata_sfdc_data"]["unidentified_lob"]
        self.opportunity_feedback_collection = mongo_conn["tata_sfdc_data"]["opportunity_feedback"]

        self.gm_client = GearmanClient([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker = GearmanWorker([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker.register_task("opportunity_page_call",self.main)
        self.stage_mapping = {
            'qualified opportunity': 'opportunities in pipelines',
            'closed duplicate': 'closed duplicate',
            'closed dropped': 'closed dropped',
            'short listed': 'opportunities in pipelines',
            'identified opportunity': 'opportunities in pipelines',
            'verbal agreement': 'opportunities in pipelines',
            'proposal sent': 'opportunities in pipelines',
            'closed won - order accepted': 'closed won',
            'closed lost': 'closed dropped',
            'closed won- cof received': 'closed won',
            'closed won - order accepted': 'closed won',
            'closed won - cof received': 'closed won',
            'closed won - order processing': 'closed won',
            'shortlisted': 'opportunities in pipelines',
            'closed drop': 'closed dropped',
            }
        with open("opportunity/region_mapping.json") as f:
            self.region_mapping = json.load(f)

    def main(self,gjob,gdata):
        print "Call received..!!"
        json_data = json.loads(gdata.data)
        json_data["opportunity_data"] = {}
        opp_data = {}
        try:
            email_id = json_data["email_id"]
            account_id = json_data["account_id"]
            selected_lob = json_data.get("selected_lob","")
            account_name = self.sfaccounts_collection.find_one({"Id":account_id},{"Name":1,"_id":0})["Name"]
            opportunity_id = json_data.get("opportunity_id","")
            account_opportunities = self.get_opportunities(account_id, email_id, opportunity_id)
            if not opportunity_id:
                opportunity_id = account_opportunities[0]["opportunity_id"]

            print "\taccount_id: ", account_id
            print "\topportunity_id: ", opportunity_id
            if selected_lob: print "\tselected_lob: ", selected_lob

            opp_data = self.get_opp_data(opportunity_id, selected_lob)
            opp_data["opportunities_list"] = account_opportunities
            opp_data["opportunity_id"] = opportunity_id
            opp_data["account_id"] = account_id
            ########### widgets section ###################
            opp_data["contacts"] = self.get_contacts(account_id, account_name)
            opp_data["chase_content"] = self.get_chase_content(opp_data)
            opp_data["case_studies"] = self.get_case_studies(opp_data)
            opp_data["predictive_data"] = self.get_predictive_data(account_id)
            opp_data["competitors_data"] = self.competitor_obj.get_competitors(opp_data)
            opp_data["data_requests"] = self.add_data_requests(json_data)
            opp_data["ask_feedback"] = self.track_feedback(json_data)
            ########## widget section ends ################
            # print json.dumps({x: opp_data[x] for x in opp_data if x not in ["opportunities_list","contacts","contracts_info","predictive_data","competitors_data", "data_requests", "case_studies"]}, indent=4)
            self.call_workers(json_data, account_id, opp_data)
        except Exception as e:
            print "Error in main:\n", traceback.format_exc(), e

        json_data["opportunity_data"]["sfdc_widgets"] = opp_data
        self.gm_client.submit_job("opportunity_page_accumulator", json.dumps(json_data), background=True)
        print "Call to opportunity_accumulator"
        print "------"*15
        return json.dumps({})

    def call_workers(self, json_data, account_id, opp_data):
        try:
            data_dict = deepcopy(json_data)
            company_dict = self.mongo_obj.get_company_dict(account_id)
            if company_dict:
                data_to_send = {
                    "user_id":data_dict.get("user_id",1),
                    "company_data": [company_dict],
                    "socket_id": data_dict["uId"],
                    "channel":data_dict["channel"],
                    "timestamp": str(data_dict["timestamp"]),
                    "ppt_found": False,
                    "feedback_flag": data_dict.get("feedback_flag", False),
                    "query": data_dict.get("query",""),
                    "redirect_page_data": opp_data,
                    "redirect_page_name": "opportunity_page"
                    }
                self.gm_client.submit_job(str(self.worker_names["recent_development"]), json.dumps(data_to_send), background=True)
                self.gm_client.submit_job(str(self.worker_names["geographic"]), json.dumps(data_to_send), background=True)
                self.gm_client.submit_job(str(self.worker_names["ict"]), json.dumps(data_to_send), background=True)
                self.gm_client.submit_job("vendor_insights", json.dumps(data_to_send), background=True)
                self.gm_client.submit_job("get_blended_intent", json.dumps(data_to_send), background=True)
            else:
                print "\t Warning: company_dict not present, redirecting through company name identification."
                if "opportunity_flag" in data_dict: del data_dict["opportunity_flag"]
                if "opportunity_data" in data_dict: del data_dict["opportunity_data"]
                data_dict["redirect_page_name"] = "opportunity_page"
                data_dict["redirect_page_data"] = opp_data
                self.gm_client.submit_job(str(self.config["chat_worker"]), json.dumps(data_dict), background=True)
        except Exception as e:
            print "Error in call_workers:\n", traceback.format_exc(),e

    def get_updated_stage(self, stagename):
        stagename = unidecode(stagename.strip().lower())
        stagename = self.stage_mapping[stagename]
        stagename = stagename.replace(" ","_")
        return stagename

    def get_opportunity_page_flag(self, account_id):
        # Used in initial_platform.py and finalizer.py
        flag_val = False
        try:
            account_deals_count = list(self.sfdeals_collection.aggregate([
                {"$match": {"AccountId":account_id}},
                {"$group": {
                    "_id": {"stage_name":"$StageName"},
                    "stage_name":{"$first":"$StageName"},
                    "count": {"$sum":1}
                    }
                }
                ]))
            vaild_opps = filter(lambda x:self.get_updated_stage(x["stage_name"]) == "opportunities_in_pipelines", account_deals_count)
            flag_val = bool(sum(map(lambda x:x['count'],vaild_opps)))
        except Exception as e:
            print "Error in get_opportunity_page_flag:\n", traceback.format_exc(), e
        return flag_val

    def get_opportunities(self, account_id, email_id, current_opp_id=""):
        opportunity_list = []
        user_opportunities = []
        other_opportunities = []
        try:
            account_deals = list(self.sfdeals_collection.aggregate([
                {"$match":{"AccountId":account_id}},
                {"$project":{
                    "opportunity_name":"$Name",
                    "stage_name":"$StageName",
                    "mrc": {"$ifNull":["$Total_MRC__c",0]},
                    "owner_name": "$Opportunity_Owner_Name__c",
                    "owner_email": "$Opportunity_Owner_Email__c",
                    "modified_date":"$LastModifiedDate",
                    "opportunity_id":"$Id",
                    "_id":0,
                    }
                    }
                ]))
            for each in account_deals:
                each["stage_name"] = self.get_updated_stage(each["stage_name"])
                if each["owner_email"] == email_id:
                    user_opportunities.append(each)
                else:
                    other_opportunities.append(each)
            user_opportunities = sorted(user_opportunities, key=lambda x:(x["stage_name"],x["modified_date"], x["mrc"]), reverse=True)
            other_opportunities = sorted(other_opportunities, key=lambda x:(x["stage_name"],x["modified_date"], x["mrc"]), reverse=True)
            opportunity_list = user_opportunities + other_opportunities
            opportunity_list = filter(lambda x:x["stage_name"] == "opportunities_in_pipelines", opportunity_list)
            # insights_data = {
            #     "total_count":len(opportunity_list),
            #     "total_mrc": round(sum(map(lambda x:x["mrc"], opportunity_list))/1000000,4),
            #     "user_opportunities_count": len(user_opportunities),
            #     "user_opportunities_mrc": round(sum(map(lambda x:x["mrc"],user_opportunities))/1000000,4)
            #     }
            opportunity_list = map(lambda x:dict(filter(lambda x:x[0] in ["opportunity_id","opportunity_name"], x.items())),opportunity_list)
            all_opp_ids = map(lambda x:x["opportunity_id"], opportunity_list)
            if current_opp_id and current_opp_id not in all_opp_ids:
                opportunity_list.insert(0, {
                    "opportunity_id":current_opp_id,
                    "opportunity_name":self.sfdeals_collection.find_one({"Id":current_opp_id})["Name"]
                    })
        except Exception as e:
            print "Error in get_opportunities:\n", traceback.format_exc(), e
        return opportunity_list

    def get_opp_data(self, opportunity_id, selected_lob=""):
        deals_data = self.sfdeals_collection.aggregate([
            {"$match":{"Id":opportunity_id}},
            {"$project":{
                "bid_category": {"$ifNull":["$Order_Category__c",""]},
                "db_region": {"$ifNull":["$Opportunity_Owner_s_Region__c",""]},
                "db_stage_name": {"$ifNull":["$StageName",""]},
                "owner_name": {"$ifNull":["$Opportunity_Owner_Name__c",""]},
                "owner_email": {"$ifNull":["$Opportunity_Owner_Email__c",""]},
                "total_mrc": {"$ifNull":["$Total_MRC__c",0]},
                "opportunity_name": {"$ifNull":["$Name",""]},
                "campaign": {"$ifNull":[{"$arrayElemAt":["$Campaign.records.Name",0]},""]},
                "product_info_list":{"$ifNull": ["$Products_Services__r.records",[]]},
                "service_info_list":{"$ifNull": ["$Service_Records__r.records",[]]},
                "copf_info_list":{"$ifNull": ["$COPF_ID__r.records",[]]},
                "_id":0
                }
                }
            ])
        data_dict = list(deals_data)[0]
        data_dict["total_mrc"] = round(data_dict["total_mrc"]/1000000,4)
        data_dict.update({
            "region":self.region_mapping[data_dict["db_region"]],
            "stage_name_updated": self.get_updated_stage(data_dict["db_stage_name"]),
            "stage_name": self.get_clean_stagename(data_dict["db_stage_name"]),
            "product_names":[],
            "product_type": "",
            "updated_lob": "",
            "lob_names": [],
            "lob_products_mapping":{}
            })
        lob_products_dict = {}
        for each in data_dict["product_info_list"]:
            product_dict = dict(filter(lambda x:x[1], each.items()))
            mapped_lob = self.get_updated_lob(product_dict)
            if not mapped_lob: mapped_lob = "unidentified_lob"
            lob_products_dict.setdefault(mapped_lob,[]).append(product_dict.get("Product_Type__c",""),)

        if lob_products_dict:
            data_dict["lob_products_mapping"] = lob_products_dict
            filtered_lob_products_dict = dict(filter(lambda x:x[0] != "unidentified_lob",lob_products_dict.items()))
            all_products = list(set(sum(lob_products_dict.values(),[])))
            default_lob = selected_lob if selected_lob else (sorted(filtered_lob_products_dict.items(),key=lambda x:len(x[1]), reverse=True)[0][0] if filtered_lob_products_dict else "")
            data_dict["lob_names"] = filtered_lob_products_dict.keys()
            data_dict["product_names"] = all_products

            data_dict["updated_lob"] = default_lob
            data_dict["product_type"] = filtered_lob_products_dict[default_lob][0] if default_lob else all_products[0]

        del data_dict["product_info_list"]
        del data_dict["service_info_list"]
        del data_dict["copf_info_list"]
        return data_dict

    def get_clean_stagename(self, stagename):
        clean_stagename = self.get_updated_stage(stagename)
        if clean_stagename == "opportunities_in_pipelines":
            if stagename.strip().lower() == "short listed":
                stagename = "shortlisted"
            clean_stagename = re.sub(r' \bopportunity\b','', stagename, flags=re.I).strip().lower()
        return clean_stagename

    def get_updated_lob(self, product_dict):
        product_type, product_lob = product_dict.get("Product_Type__c",""),product_dict.get("Product_Line_of_Business__c",""),
        lob_name = ""
        try:
            mongo_doc = self.lob_mapping_collection.find_one({
                "product_service_type":{"$regex":r"^" + re.escape(product_type) + r'$', "$options":"i"},
                "sfdc_lob":{"$regex":r"^" + re.escape(product_lob) + r'$', "$options":"i"}
                })
            partial_match = self.lob_mapping_collection.find_one({"product_service_type":{"$regex":r"^" + re.escape(product_type) + r'$', "$options":"i"}})
            if mongo_doc:
                lob_name = mongo_doc["updated_lob"]
            elif product_type and partial_match:
                lob_name = partial_match["updated_lob"]
            if lob_name in ["-"]:
                lob_name = ""
            if not lob_name:
                # print "####### LOB NOT FOUND", product_type, product_lob
                self.track_missing_lob(product_type, product_lob)
        except Exception as e:
            print "Error in get_updated_lob:\n", traceback.format_exc(), e
        return lob_name

    def track_missing_lob(self, product_type, product_lob):
        try:
            mongo_doc = self.unidentified_lob_collection.find_one({"product_type":product_type,"product_lob":product_lob})
            if not mongo_doc:
                self.unidentified_lob_collection.insert({"product_type":product_type,"product_lob":product_lob})
        except Exception as e:
            print "Error in track_missing_lob:\n", traceback.format_exc(),e

    def get_contacts(self,account_id, account_name):
        contacts_data = {}
        statement = ""
        contact_list = []
        try:
            mongo_doc = self.sfaccounts_collection.aggregate([
                {"$match":{"Id":account_id, "Contacts.records":{"$ne":None}}},
                {"$project":
                    {"contact_list":
                        {"$map":
                            {"input": "$Contacts.records",
                            "as": "contact_info",
                            "in": {
                                "Name": {"$ifNull":["$$contact_info.Name",""]},
                                "Id": {"$ifNull":["$$contact_info.Id",""]},
                                "Title": {"$ifNull":["$$contact_info.Title",""]},
                                "Email": {"$ifNull":["$$contact_info.Email",""]},
                                "Description": {"$ifNull":["$$contact_info.Description",""]}
                            }
                            }
                        }
                    }
                }
                ])
            mongo_doc = list(mongo_doc)
            if mongo_doc:
                contact_list = mongo_doc[0]["contact_list"]
                suffix = " It would be apt to get in touch with him/her for this opportunity if we are not connected to him/her already."
                if account_name:
                    for each in contact_list:
                        if each["Name"] and each["Title"]:
                            statement = "{person_name} is the {desg} at {company_name}.".format(person_name=each["Name"],desg=each["Title"],company_name=account_name) + suffix
                            break
                    else:
                        if contact_list:
                            statement = "{person_name} is working at {company_name}.".format(person_name=each["Name"],company_name=account_name) + suffix
            if contact_list:
                contacts_data.update({
                    "count": len(contact_list),
                    "contacts_list": contact_list,
                    "excel_path": get_excel_file(account_id, account_name, contact_list)
                    # "statement": "We have found {number} contacts for {company_name}.".format(number=str(len(contact_list)), company_name=account_name)
                    # "statement": statement
                    })
        except Exception as e:
            print "Error in get_contacts:\n", traceback.format_exc(),e
        return contacts_data

    def get_chase_content(self, data_dict):
        chase_content = []
        try:
            all_product_names = self.competitor_obj.get_current_lob_products(data_dict)
            for product_name in all_product_names:
                stage_name = data_dict["stage_name"]
                db_content = self.chase_content_collection.find_one({"$or":[
                        {"product":{"$regex":r"^" + re.escape(product_name) + r"$", "$options":"i"}},
                        {"sfdc_product":{"$regex":r"^" + re.escape(product_name) + r"$", "$options":"i"}}
                    ]},{"_id":0})
                if db_content:
                    db_content = {k.strip().lower():v for k,v in db_content.items()}
                    db_content = db_content[stage_name]
                    db_content = filter(lambda x:x.get("link",""), db_content)
                    chase_content.extend(db_content)
        except Exception as e:
            print "Error in get_chase_content:\n", traceback.format_exc(),e
        return chase_content

    def get_case_studies(self, data_dict):
        case_studies_data = {}
        case_studies = []
        try:
            all_product_names = self.competitor_obj.get_current_lob_products(data_dict)
            for product_name in all_product_names:
                mongo_docs = list(self.cust_reference_collection.aggregate([
                    {"$match":{
                        'Region': {'$options': 'i', '$regex': '^'+ re.escape(data_dict["region"]) + r'$'},
                        'Products': {'$options': 'i', '$regex': '^'+ re.escape(product_name) + r'$'},
                        'Links to case studies / testimonials':{"$ne":[]}
                        }},
                    {"$project":{
                        "customer_name":"$Customer",
                        "customer_quotes":"$Customer quote.Customer quote",
                        "case_studies_links":"$Links to case studies / testimonials",
                        "chase_links":"$Chase Links",
                        "_id":0
                        }}
                    ]))
                for study_doc in mongo_docs:
                    study_doc["text_quote"] = ""
                    study_doc["video_quote"] = ""
                    study_doc["chase_link"] = study_doc["chase_links"][0] if study_doc["chase_links"] else ""
                    for i in study_doc["customer_quotes"]:
                        if i.startswith("http"):
                            study_doc["video_quote"] = i
                        else:
                            study_doc["text_quote"] = i
                    del study_doc["customer_quotes"]
                    case_studies.append(study_doc)
            if case_studies:
                case_studies_data['case_links'] = case_studies
        except Exception as e:
            print "Error in get_case_studies:\n", traceback.format_exc(), e
        return case_studies_data

    def get_predictive_data(self, account_id):
        predictive_data = {}
        predictions = []
        try:
            mongo_doc = list(self.maroon_scores_collections.aggregate([
                {"$match":{"SFDC Id":account_id}},
                {"$project":{
                    "products":{
                        "$filter":{
                            "input":"$$ROOT.products",
                            "as":"product_data",
                            "cond":{"$in":["$$product_data.maroonScore",["A","B","C"]]}
                            }}
                    }
                },
                {"$project":
                    {"product_list":
                        {"$map":{
                            "input": "$products",
                            "as": "products",
                            "in": {
                                "product_name": {"$ifNull":["$$products.ProductName",""]},
                                "score": {"$ifNull":["$$products.maroonScore",""]},
                                "insights": {
                                    "$filter":{
                                        'input': '$$products.insights',
                                        'as': 'statements',
                                        'cond': {'$in':["Green","$$statements"]}
                                    }}
                                }
                            }
                        }
                    }
                }
                ],allowDiskUse=True))
            if mongo_doc:
                predictions = mongo_doc[0]["product_list"]
                for each in predictions:
                    each["insights"] = list(set(map(lambda x:x[1], each["insights"])))[:5]
                    each["insights"] = filter(None,map(lambda x:self.clean_html(x), each["insights"]))
                predictions = sorted(predictions, key=lambda x:x["score"])
            if predictions:
                predictive_data["product_list"] = predictions
        except Exception as e:
            print "Error in get_predictive_data:\n", traceback.format_exc(),e
        return predictive_data

    def add_data_requests(self, json_data):
        data_requests = {}
        mongo_doc = {}
        try:
            opportunity_id = json_data["opportunity_id"]
            if json_data["user_type"] == "analyst":
                mongo_doc = self.user_inputs_collection.find({"opportunity_id": opportunity_id},{"data_requests":1})
            else:
                mongo_doc = self.user_inputs_collection.find({"opportunity_id": opportunity_id,"$nor":[{"data_requests":{"$elemMatch":{"email":{"$nin":[json_data["email_id"].strip().lower()]}}}}]},{"_id":0,"data_requests":1})
            if mongo_doc:
                for m_doc in mongo_doc:
                    if m_doc.get("data_requests",[]):
                        for req in m_doc["data_requests"]:
                            data_requests.setdefault(req["widget_key"],[]).append(req)
        except Exception as e:
            print "Error in add_data_requests:\n", traceback.format_exc(),e
        return data_requests

    def track_feedback(self, json_data):
        ask_feedback = True
        current_timestamp = int(time.time())
        try:
            mongo_check = False
            current_date = datetime.utcnow()
            mongo_doc = list(self.opportunity_feedback_collection.find({"email": json_data["email_id"]},{"_id":0}))
            if mongo_doc:
                last_feedback_date = datetime.utcfromtimestamp(max(map(lambda x:int(x["time"]), mongo_doc)) / 1000)
                if datetime.strftime(current_date,"%d-%b-%Y") == datetime.strftime(last_feedback_date,"%d-%b-%Y") or (current_date - timedelta(hours=2)) <= last_feedback_date:
                    ask_feedback = False
                    mongo_check = True

            if not ask_feedback and not mongo_check:
                fetch_query = "SELECT DATE(from_unixtime(createdOn)),COUNT(*) FROM trackv2_logs where opportunityId='{opp_id}' GROUP BY DATE(from_unixtime(createdOn))".format(opp_id=json_data["opportunity_id"])
                self.cursor.execute(fetch_query)
                sql_results = self.cursor.fetchall()
                self.db.commit()
                if len(sql_results) >= 5:
                    ask_feedback = True

            if ask_feedback:
                redis_obj = redis.StrictRedis(host='localhost', port=6379, db=5)
                key_name = json_data["email_id"] + "_feedback_closed_opportunity"
                all_closed_feedbacks = json.loads(redis_obj.get(key_name)) if key_name in redis_obj.keys() else []
                recent_timestamp = max(map(lambda x:x.get("timestamp",0), all_closed_feedbacks)) if all_closed_feedbacks else 0
                if current_timestamp - recent_timestamp <= 3600:
                    ask_feedback = False
                del redis_obj
        except Exception as e:
            print "Error in track_feedback:\n", traceback.format_exc(), e
        return ask_feedback

    def clean_html(self, statement):
        clean_statement = ""
        try:
            soup_obj = BeautifulSoup(statement,"lxml")
            clean_statement = unidecode(soup_obj.text)
        except Exception as e:
            print "Error in clean_html:\n", traceback.format_exc(), e
        return clean_statement

if __name__ == '__main__':
    obj = Opportunity()
    # data = {"account_id": "0012000000CFgarAAD", "opportunity_id": "0062000000Z4aHeAAJ","uId":"TEST", "email_id": "anuj.grover@tatacommunications.com"}
    # obj.main(data)
    obj.gm_worker.work()
