import re
import json
import traceback
from datetime import datetime
from pymongo import MongoClient

class Competitor(object):

    def __init__(self):
        mongo_conn = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        self.competitor_collection = mongo_conn["tata_sfdc_data"]["competitor_data"]
        self.competitor_helper_collection = mongo_conn["tata_sfdc_data"]["competitor_helper_data"]
        self.user_inputs_collection = mongo_conn["tata_sfdc_data"]["opportunity_user_inputs"]
        self.ppt_path = "docs/CI_Scan_Live.pdf"

    def get_competitors(self, opp_data):
        competitors_data = {}
        region_questions = {"India":5,"APAC":18,"Europe":35,"Americas":51}
        try:
            data_doc = {}
            all_product_names = self.get_current_lob_products(opp_data)
            for product in all_product_names:
                mongo_mapping = self.competitor_helper_collection.find_one({},{"product_names_mapping":{"$elemMatch":{"sfdc_product":{"$regex":"^" + re.escape(product) + "$","$options":"i"}}}})
                if mongo_mapping and mongo_mapping.get("product_names_mapping",[]):
                    product_name = mongo_mapping["product_names_mapping"][0]["competitor_product"]
                    competitors = self.competitor_collection.distinct("company_name", {"product_name": product_name})
                    if "TATA Communications" in competitors: competitors.remove("TATA Communications")
                    if competitors:
                        data_doc[product] = competitors
            if data_doc:
                competitors_data["detailed_view"] = {
                    "heading":"Check out likely competitors for this opportunity.",
                    "data": data_doc
                    }
            question_doc = list(self.competitor_helper_collection.aggregate([
                {"$project": {
                    "questions": {
                        "$map": {
                            "input": {"$filter": {
                                        "input": "$market_movements_questions",
                                        "as": "item",
                                        "cond": {"$eq": ["$$item.Region",opp_data["region"]]}
                                        }},
                            "as": "q_doc",
                            "in": {"file_path":self.ppt_path, "question": "$$q_doc.Questions","page_num": "$$q_doc.Slide Number"}
                            }
                        }
                    }
                }
                ]))
            if question_doc and question_doc[0].get("questions",[]):
                competitors_data["market_movements_questions"] = {
                    "heading":"Get up to speed with what the competition is up to in your region.",
                    "data": question_doc[0]["questions"]
                    }
            if opp_data["region"] in region_questions:
                competitors_data["region_question"] = {
                    "heading":"See how Tata Communications portfolio compares to top competitors in {}.".format(opp_data["region"]),
                    "page_num": region_questions[opp_data["region"]],
                    "file_path":self.ppt_path
                    }
            competitors_data["competitors_list"] = self.get_new_competitors(opp_data["opportunity_id"])
        except Exception as e:
            print "Error in get_competitors:\n", traceback.format_exc(), e
        # print json.dumps(competitors_data, indent=4)
        return competitors_data

    def get_new_competitors(self, opportunity_id):
        new_competitors = []
        try:
            mongo_list = list(self.user_inputs_collection.aggregate([
                {"$match":{"opportunity_id": opportunity_id}},
                {"$project":{
                    "competitors_list":{
                        '$filter': {
                            'input': '$competitors',
                            'as': 'item',
                            'cond': {'$eq': ["$$item.new_competitor",True]}
                            }
                        }
                    }}]))
            if mongo_list and mongo_list[0].get("competitors_list",[]):
                new_competitors = filter(lambda x:not x.get("cleared_by",{}), mongo_list[0]["competitors_list"])
            new_competitors = sorted(new_competitors, key=lambda x:datetime.utcfromtimestamp(x["time"] / 1000), reverse=True)
        except Exception as e:
            print "Error in get_new_competitors:\n", traceback.format_exc(),e
        return new_competitors

    def competitor_comparison(self, data_dict):
        comparison_doc = {}
        try:
            print data_dict
            competitor_name = data_dict["competitor_name"]
            product = data_dict["product_name"]
            mongo_mapping = self.competitor_helper_collection.find_one({},{"product_names_mapping":{"$elemMatch":{"sfdc_product":{"$regex":"^" + re.escape(product) + "$","$options":"i"}}}})
            product_name = mongo_mapping["product_names_mapping"][0]["competitor_product"]

            tatacom_info = self.competitor_collection.find_one({"product_name": product_name,"company_name": "TATA Communications"},{"_id":0})
            competitor_info = self.competitor_collection.find_one({"product_name": product_name,"company_name": competitor_name},{"_id":0})
            comparison_doc["comparison_data"] = [tatacom_info, competitor_info]
            mongo_doc = list(self.competitor_helper_collection.aggregate([
                {"$project":{
                    "questions":{
                        '$filter': {
                            'input': '$gartner_reports',
                            'as': 'item',
                            'cond': {'$eq': ["$$item.competitor_name",competitor_name]}
                            }
                        }
                    }}
                ]))
            if mongo_doc and mongo_doc[0].get("questions", []):
                comparison_doc["gartner_reports"] = mongo_doc[0]["questions"][0]["report"]
        except Exception as e:
            print "Error in competitor_comparison:\n", traceback.format_exc(),e
        return comparison_doc

    def get_current_lob_products(self, data_dict):
        all_product_names = []
        try:
            current_lob = data_dict["updated_lob"]
            lob_products_mapping = data_dict["lob_products_mapping"]
            all_product_names = lob_products_mapping.get(current_lob,[]) + lob_products_mapping.get("unidentified_lob",[]) if current_lob else data_dict["product_names"]
        except Exception as e:
            print "Error in get_current_lob_products:\n", traceback.format_exc(), e
        return all_product_names
