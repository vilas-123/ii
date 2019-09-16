import os
import time
import simplejson as json
from pandas import DataFrame
from datetime import datetime
from pymongo import MongoClient
from common.logger import Logger
from gearman import GearmanClient

class RetrainLightNLU(object):

    def __init__(self):
        self.logger = Logger.init_logger(self.__class__.__name__)
        mongo_conn = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        self.gm_client = GearmanClient(["localhost:4730"])
        self.sfdc_db = mongo_conn["tata_sfdc_data"]
        self.light_nlu_folder_path = "./propensity/competition_view/LightNLU/"
        self.training_data_path = self.light_nlu_folder_path + "training_data/"
        self.deprecated_models_path = self.light_nlu_folder_path + "deprecated_models/"

    def main(self):
        if not os.path.exists(self.training_data_path): os.makedirs(self.training_data_path)
        if not os.path.exists(self.deprecated_models_path): os.makedirs(self.deprecated_models_path)
        current_date = datetime.strftime(datetime.now(),"%d-%b-%Y")
        status_data = []
        for cls_key in ["primary_theme", "secondary_theme", "objective", "business","technology","testimony"]:
            training_status = {
                "Class": cls_key,
                "Result":"-",
                "Time (seconds)": "-",
                "New Sentences":0,
                "Total Examples": 0
                }
            start_time = time.time()
            cls_key_folder = (cls_key + "s") if cls_key in ["primary_theme", "secondary_theme", "objective"] else cls_key
            initial_training_data = {}
            previous_trained_file_path = self.light_nlu_folder_path + cls_key_folder + "/training_data.json"
            with open(previous_trained_file_path, "r") as f:
                initial_training_data = json.load(f)
            new_sentences = self.get_mongo_results(cls_key)
            data_to_train = initial_training_data.get("light_nlu_data",{}).get("common_examples",[]) + new_sentences
            data_to_train = self.get_unique_sentences(data_to_train)

            training_status["Total Examples"] = len(data_to_train)
            training_status["New Sentences"] = len(new_sentences)
            self.logger.info("\n\n{} ==> Training sentences: {}\n".format(cls_key, len(data_to_train)))
            if data_to_train:
                try:
                    data_to_train = data_to_train
                    data_to_train_path = self.training_data_path + "{}_{}.json".format(cls_key, current_date)
                    model_folder = cls_key + "_" + current_date
                    with open(data_to_train_path, "w") as f:
                        json.dump({"light_nlu_data":{"common_examples":data_to_train}}, f, indent=4)
                    self.logger.info("initiating retraining..")
                    os.system("python -m light_nlu.train -c {light_nlu_folder_path}light_nlu_lob.yml  --data {data_to_train_path} -o propensity/competition_view/ --fixed_model_name {model_folder} --project LightNLU --verbose".format(
                        light_nlu_folder_path=self.light_nlu_folder_path,
                        data_to_train_path=data_to_train_path,
                        model_folder=model_folder
                        ))

                    if os.path.exists(self.light_nlu_folder_path + model_folder):
                        self.logger.info("Renaming folders..")
                        os.system("mv {folder}{old_name} {new_name}".format(folder=self.light_nlu_folder_path, old_name=cls_key_folder, new_name=self.deprecated_models_path + cls_key_folder + "_" + current_date))
                        os.system("mv {folder}{old_name} {folder}{new_name}".format(folder=self.light_nlu_folder_path, old_name=model_folder, new_name=cls_key_folder))
                        training_status["Result"] = "Successful"
                    else:
                        training_status["Result"] = "Error"
                except Exception as e:
                    self.logger.error("Error in Training part: {}".format(e), exc_info=True)
                    training_status["Result"] = "Error: {}".format(e)

            training_time = time.time() - start_time
            self.logger.info("\nTotal Time: {}\n".format(training_time))
            training_status["Time (seconds)"] = training_time
            status_data.append(training_status)

        status_data = DataFrame(status_data)
        data_to_send = {
            "html_txt": "Hi,\nPlease find training report below\n{}".format(status_data.to_html(index=False)),
            "toaddrs_dict": {"to":["shashank@lightinfosys.com"],"cc":[]},
            "subject": "Retraining LightNLU models - Learning Dashboard"
            }
        self.gm_client.submit_job('smtp_mailer_worker', json.dumps(data_to_send), background=True)
        print "Email sent successfully..!!"

    def get_mongo_results(self, cls_key):
        user_corrected_data = []
        mongo_key_mapping = {
            "competition_blogs_corrections": "para_text",
            "competition_tweets_corrections": "tweet_text"
            }
        try:
            if cls_key in ["primary_theme", "secondary_theme", "objective"]:
                for collection_name, text_key in mongo_key_mapping.items():
                    mongo_docs = list(self.sfdc_db[collection_name].aggregate([
                        {"$addFields":{
                            "result": {"$objectToArray":"$classification_results.{}".format(cls_key)}
                            }},
                        {"$addFields":{
                            "intent":{"$arrayElemAt":["$result.k",0]}
                            }},
                        {"$match":{"intent":{"$ne":None}}},
                        {"$project":{
                            "_id":0,
                            "intent":{"$toLower":"$intent"},
                            "text":"${}".format(text_key)
                            }}]))
                    user_corrected_data.extend(mongo_docs)

            if cls_key in ["business","technology","testimony"]:
                for collection_name, text_key in mongo_key_mapping.items():
                    mongo_docs = list(self.sfdc_db[collection_name].aggregate([
                        {"$match":{"classification_results":{"$exists":True}}},
                        {"$addFields":{
                            "primary": {"$ifNull":[{"$objectToArray":"$classification_results.primary_theme"},[]]},
                            "secondary": {"$ifNull":[{"$objectToArray":"$classification_results.secondary_theme"},[]]}
                            }},
                        {"$addFields":{
                            "merged_results":{
                                "$filter":{
                                    "input":{"$concatArrays":["$primary","$secondary"]},
                                    "as":"elem",
                                    "cond":{"$and":[{"$ne":["$$elem.v",[]]},{"$eq":["$$elem.k",cls_key]}]}
                                    }}}},
                        {"$addFields": {
                            "merged_results": {
                                "$reduce": {
                                    "input": "$merged_results.v",
                                    "initialValue": [],
                                    "in": {"$concatArrays": ["$$value", "$$this"]}
                                    }}}},
                        {"$match":{"merged_results":{"$ne":[]}}},
                        {"$project":{
                            "_id":0,
                            "text":"${}".format(text_key),
                            "intent":"$merged_results"
                            }}]))
                    user_corrected_data.extend(mongo_docs)
                for each_res in user_corrected_data:
                    each_res["intent"] = "+".join(list(set(map(lambda intent:"_".join(intent.strip().lower().split()), each_res["intent"]))))
        except Exception as e:
            self.logger.error("Error in get_mongo_results: {}".format(e), exc_info=True)
        return user_corrected_data

    def get_unique_sentences(self, combined_sentences):
        unique_sentences = {i["text"].strip().lower(): i for i in combined_sentences}.values()
        return unique_sentences

if __name__ == '__main__':
    obj = RetrainLightNLU()
    obj.main()
