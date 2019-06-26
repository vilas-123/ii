import traceback
from datetime import datetime
from pymongo import MongoClient
from unidecode import unidecode
from light_nlu.model import Interpreter
from keyword_classifier import KeywordClassifier

class CompetitionClassifier():

    def __init__(self):
        mongo_conn = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        self.sfdc_db = mongo_conn["tata_sfdc_data"]
        self.tweets_classification_collection = self.sfdc_db["competition_tweets_classification"]
        self.blogs_classification_collection = self.sfdc_db["competition_blogs_classification"]
        self.primary_theme_model = Interpreter.load('./propensity/competition_view/LightNLU/primary_themes')
        self.secondary_theme_model = Interpreter.load('./propensity/competition_view/LightNLU/secondary_themes')
        self.objective_model = Interpreter.load('./propensity/competition_view/LightNLU/objectives')
        self.keyword_classifier = KeywordClassifier()

    def classify_text(self, text_obj, json_data):
        try:
            old_results = text_obj.get("classification_results",{})
            if json_data["section"] == "twitter":
                input_text = text_obj["tweet_text"]
                data_to_save = {
                    "tweet_id_str": text_obj["id_str"],
                    "tweet_id": text_obj["id"],
                    "tweet_text": input_text
                    }
                result_dict = self.get_results(input_text, old_results)
                if result_dict:
                    data_to_save["classification_results"] = result_dict
                    text_obj["classification_results"] = result_dict
                    self.tweets_classification_collection.update({"tweet_id_str": data_to_save["tweet_id_str"]}, data_to_save, upsert=True)
            else:
                input_text = text_obj["text"]
                data_to_save = {
                    "para_id": text_obj["id"],
                    "para_text": input_text
                    }
                result_dict = self.get_results(input_text, old_results)
                if result_dict:
                    data_to_save["classification_results"] = result_dict
                    text_obj["classification_results"] = result_dict
                    self.blogs_classification_collection.update({"para_id": data_to_save["para_id"]}, data_to_save, upsert=True)
        except Exception as e:
            print "Error in tweets_classification:\n", traceback.format_exc(), e
        return text_obj

    def get_results(self, input_text, old_results):
        result_dict = {}
        try:
            if not old_results.get("lob",{}):
                lob_resp = self.keyword_classifier.keywordClassification(input_text)
                if lob_resp:
                    result_dict["lob"] = lob_resp

            nlu_query = unidecode(input_text).decode('utf-8')
            if not old_results.get("primary_theme",""):
                primary_resp = self.primary_theme_model.parse(nlu_query)
                if primary_resp.get("intent",{}).get("confidence",0) >= 0.9:
                    result_dict["primary_theme"] = primary_resp["intent"]["name"]

            if not old_results.get("secondary_theme",""):
                secondary_resp = self.secondary_theme_model.parse(nlu_query)
                if secondary_resp.get("intent",{}).get("confidence",0) >= 0.9:
                    result_dict["secondary_theme"] = secondary_resp["intent"]["name"]

            if not old_results.get("objective",""):
                objective_resp = self.objective_model.parse(nlu_query)
                if objective_resp.get("intent",{}).get("confidence",0) >= 0.9:
                    result_dict["objective"] = objective_resp["intent"]["name"]
        except Exception as e:
            print "Error in get_results:\n", traceback.format_exc(), e
        return result_dict

if __name__ == '__main__':
    obj = CompetitionClassifier()
