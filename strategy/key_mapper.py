from strategy.scrap_edgar_new import ScrapEdgarNew
from strategy.pdf_to_json import PdfToJson
from nltk.tokenize import sent_tokenize
from nltk.stem import PorterStemmer
from nltk.corpus import stopwords
from fuzzywuzzy import fuzz
from copy import deepcopy
import traceback
import gearman
import json
import time
import dill
import pdb
import re
import os

class KeyMapper(object):
    def __init__(self):
        # self.word2vec_data = ""
        # self.loadWord2vec()
        # with open("./web/config.json") as filename:
        #     self.config = json.load(filename)
        # with open("./common/worker_name.config") as worker_names:
        #     self.worker_names = json.load(worker_names)
        # with open("data/caller_tags.json") as fr:
        #     self.tag_mapper = json.load(fr)
        self.pdfDataExtractor = PdfToJson()
        self.scrapedgar = ScrapEdgarNew()
        with open("./training_data/helper_data/10k_mapper.json", "r") as fr:
            self.tenk_keys = json.load(fr)
        with open("./training_data/helper_data/20f_mapper.json", "r") as fr:
            self.twf_keys = json.load(fr)
        self.req_keys = ["strength", "weakness", "strategy", "threat", "opportunity"]
        # with open("data/abbrev.json", "r") as fr:
        #     self.abbrev_data = json.load(fr)
        # with open("./training_data/phrase_data/strategy_feature_list.json", "r") as fr:
        #     self.strategy_phrases = json.load(fr)
        # with open("./training_data/phrase_data/strength_feature_list.json", "r") as fr:
        #     self.strength_phrases = json.load(fr)
        # with open("./training_data/phrase_data/weakness_feature_list.json", "r") as fr:
        #     self.weakness_phrases = json.load(fr)
        # with open("./training_data/phrase_data/opportunity_feature_list.json", "r") as fr:
        #     self.opportunity_phrases = json.load(fr)
        # with open("./training_data/phrase_data/threat_feature_list.json", "r") as fr:
        #     self.threat_phrases = json.load(fr)
        self.stemmer = PorterStemmer()
        self.stop_words = stopwords.words()
        self.extract_data_calling_dict = {
                                            "sec" : self.scrapedgar.extract_tags,
                                            "ask_search" : self.pdfDataExtractor.main
                                        }
        # self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])

    def sentenceMaker(self, data):
        try:
            for each in data:
                for val in data[each]:
                    if "text" in val:
                        val["sentences"] = sent_tokenize(val["text"])
        except Exception as e:
            print "\nError in sentenceMaker", traceback.format_exc(), e
        # print json.dumps(data, indent = 4)
        return data

    def dataFilter(self, data, req_key, source_key):
        output_dict = {}
        source = {
                    "10k" : self.tenk_keys,
                    "20f" : self.twf_keys
                }
        try:
            temp_data = []
            if "data" in data.keys():
                req_data = data["data"]
                data_keys = data["data"].keys()
            if req_key in self.req_keys and req_key in source[source_key] and source_key in source:
                matched_keys = filter(lambda x: x.lower() in data_keys, source[source_key][req_key])
                # print "matched_keys--------->  ", matched_keys
                # output_dict[req_key] = {}
                for each in matched_keys:
                    output_dict[each] = req_data[each]
            # output_dict[req_key] = self.sentenceMaker(output_dict[req_key])
            # self.callLsiWmd(output_dict[req_key])
            # print json.dumps(output_dict, indent = 4)
        except Exception as e:
            print "\nError in dataFilter", traceback.format_exc(), e
        return output_dict


    def run(self, data_dict, company_name, stripped_comp_name, url, crawler_source_name, link , download_flag,download_path =""):
        try:
            print "Inside Key Mapper"
            data_to_send_dict = {"data" : {}, "source_link": ""}
            output_dict = {}
            # crawler_source_name = "ask_search"
            # extracted_data_dict = self.extract_data_calling_dict[crawler_source_name](url, data_dict)
            if crawler_source_name == "ask_search":
                extracted_data_dict = self.extract_data_calling_dict[crawler_source_name](data_dict, link , download_flag,download_path)
            elif crawler_source_name == "sec":
                extracted_data_dict = self.extract_data_calling_dict[crawler_source_name](url, data_dict)
            if "data" in extracted_data_dict and extracted_data_dict["data"]:
                if crawler_source_name == "sec":
                    extracted_data_dict["data"] = self.sentenceMaker(extracted_data_dict["data"])
                    to_check_url = extracted_data_dict["source_link"]
                    if to_check_url: to_check_url = to_check_url[0]
                    source = ""
                    if "10k" in to_check_url:
                        source = "10k"
                    elif "20f" in to_check_url:
                        source = "20f"
                    if source:
                        for req_key in ["strength", "weakness", "opportunity", "threat", "strategy"]:
                            output_dict[req_key] = self.dataFilter(extracted_data_dict, req_key, source)
                        data_to_send_dict["data"] = output_dict
                        data_to_send_dict["source_link"] = extracted_data_dict["source_link"]
                    # output_dict[req_key] = self.phraseMatch(output_dict[req_key], req_key)
                else:
                    data_to_send_dict["data"] = extracted_data_dict["data"]
                    data_to_send_dict["source_link"] = extracted_data_dict["source_link"]
        except Exception as e:
            print "\nError in run", traceback.format_exc(), e
        return data_to_send_dict

    def phraseMatch(self, data, req_key):
        phrase = {
                    "strategy" : self.strategy_phrases,
                    "strength" : self.strength_phrases,
                    "weakness" : self.weakness_phrases,
                    "opportunity" : self.opportunity_phrases,
                    "threat" : self.threat_phrases
                    }
        req_phrase = phrase.get(req_key)
        final_dict = {}
        try:
            headings = []
            for key in data:
                temp_list = []
                for each_val in data[key]:
                    if "sentences" in each_val:
                        matched_sentences = []
                        output_data = {}
                        for each_sentence in each_val["sentences"]:
                            stemmed_sentence = " ".join([self.stemmer.stem(i) for i in each_sentence.split()])
                            for each_phrase in req_phrase:
                                if each_phrase in stemmed_sentence:
                                    matched_sentences.append(each_sentence)
                                    break
                        if matched_sentences:
                            tok_head = " ".join([self.stemmer.stem(i) for i in each_val["heading"].split()])
                            # for i in req_phrase:
                            #     if i in tok_head:
                            #         headings.append(each_val["heading"])
                            #         break
                            output_data["text"] = matched_sentences
                            output_data["heading"] = each_val["heading"]
                            temp_list.append(output_data)
                if temp_list:
                    final_dict[key] = temp_list

            # print "----->>>>>===>>>>>>\n\n"
            # print json.dumps(final_dict, indent = 4)
        except Exception as e:
            print traceback.format_exc(), e
        return final_dict

if __name__ == "__main__":

    key_mapper_obj = KeyMapper()
    with open("nucor corp.json", "r") as fr:
        data = json.load(fr)
    # key_mapper_obj.dataFilter(data, "strength, source")
    key_mapper_obj.run(data, "weakness", "NUCOR", "NUCOR")
