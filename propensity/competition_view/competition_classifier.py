import traceback
from copy import deepcopy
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
        print "Loading models..."
        self.primary_theme_model = Interpreter.load('./propensity/competition_view/LightNLU/primary_themes')
        self.secondary_theme_model = Interpreter.load('./propensity/competition_view/LightNLU/secondary_themes')
        self.objective_model = Interpreter.load('./propensity/competition_view/LightNLU/objectives')
        self.business_model = Interpreter.load('./propensity/competition_view/LightNLU/business')
        self.technology_model = Interpreter.load('./propensity/competition_view/LightNLU/technology')
        self.testimony_model = Interpreter.load('./propensity/competition_view/LightNLU/testimony')
        self.model_mapping_dict = {
            "business": self.business_model,
            "technology": self.technology_model,
            "testimony": self.testimony_model,
            "primary_theme": self.primary_theme_model,
            "secondary_theme": self.secondary_theme_model
            }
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
                result_dict = self.get_results(input_text, old_results) if not text_obj.get("corrected_by",{}) else old_results
                if result_dict:
                    data_to_save["classification_results"] = result_dict
                    text_obj["classification_results"] = result_dict
                    self.tweets_classification_collection.update({"tweet_id_str": data_to_save["tweet_id_str"]}, data_to_save, upsert=True)

                for each in ["lob","objective","primary_theme","secondary_theme"]:
                    text_obj.setdefault("classification_results",{}).setdefault(each,{})

            else:
                input_text = text_obj["text"]
                data_to_save = {
                    "para_id": text_obj["id"],
                    "para_text": input_text
                    }
                result_dict = self.get_results(input_text, old_results) if not text_obj.get("corrected_by",{}) else old_results
                if result_dict:
                    data_to_save["classification_results"] = result_dict
                    text_obj["classification_results"] = result_dict
                    self.blogs_classification_collection.update({"para_id": data_to_save["para_id"]}, data_to_save, upsert=True)

                for each in ["lob","objective","primary_theme","secondary_theme"]:
                    text_obj.setdefault("classification_results",{}).setdefault(each,{})
        except Exception as e:
            print "Error in tweets_classification:\n", traceback.format_exc(), e
        return text_obj

    def get_results(self, input_text, old_results):
        result_dict = deepcopy(old_results)
        try:
            if not old_results.get("lob",{}):
                lob_resp = self.keyword_classifier.keywordClassification(input_text)
                if lob_resp:
                    result_dict["lob"] = lob_resp

            nlu_query = unidecode(input_text).decode('utf-8')
            for th_type in ["primary_theme", "secondary_theme"]:
                if not old_results.get(th_type,{}):
                    primary_resp = self.model_mapping_dict[th_type].parse(nlu_query)
                    if primary_resp.get("intent",{}).get("confidence",0) >= 0.9:
                        theme = primary_resp["intent"]["name"]
                        result_dict.setdefault(th_type,{}).setdefault(theme,[])
                        sub_theme_resp = self.model_mapping_dict[theme].parse(nlu_query)
                        if sub_theme_resp.get("intent",{}).get("confidence",0) >= 0.6:
                            sub_theme = sub_theme_resp["intent"]["name"].replace("_"," ").split("+")
                            result_dict[th_type][theme].extend(sub_theme)

            if not old_results.get("objective",{}):
                objective_resp = self.objective_model.parse(nlu_query)
                if objective_resp.get("intent",{}).get("confidence",0) >= 0.9:
                    result_dict.setdefault("objective",{}).setdefault(objective_resp["intent"]["name"],[])
        except Exception as e:
            print "Error in get_results:\n", traceback.format_exc(), e
        return result_dict

if __name__ == '__main__':
    obj = CompetitionClassifier()
