import re
import sys
import json
import spacy
import nltk
import numpy as np
import math
import pickle
from nltk import sent_tokenize
import itertools
from os import listdir
from os.path import isfile, join
import traceback
from nltk.corpus import stopwords
from focus_word_hobbies import Hobbies
from gearman import GearmanClient
from scipy.spatial.distance import cosine

class HobbiesExtraction(Hobbies):
    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("people/hobbies_exraction/hobbies.txt", "r") as hrf:
            self.hobbies_list = hrf.readlines()
            self.hobbies_list = [s.replace("\n", "").lower() for s in self.hobbies_list]
        with open("common/worker_name.config","r") as config_file:
            self.worker_name_config = json.load(config_file)
        self.stopwords = set(stopwords.words('english'))
        self.gm_client = GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])

    def run(self, query):
        hobbies_result = []
        table_data = [["text", "dep_", "head", "tag_", "i"]]
        gjob = self.gm_client.submit_job(str(self.worker_name_config["spacy_worker"]), json.dumps({"query" : unicode(query), "table_headings": table_data}))
        gdata = json.loads(gjob.result)
        table_data = gdata["output"]
        table_data[0] = ["Word", "Dep", "Head", "Pos", "WordIndex"]
        if "neg" not in map(lambda x: x[1], table_data[1:]):
            hobbies_result = self.find_focus_words(table_data)
        return hobbies_result

    def sentence_based_person(self, sentence, person_name):
        try:
            sentence = sentence.lower().strip().replace("\'s", " ")
            sentence = re.sub("\s+", " ", sentence)
            pronoun_list = [ "he", "she" ]
            valid_sentence_flag = False
            person_name_unigrams = person_name.split()
            sentence_unigrams = sentence.split()
            if (set(person_name_unigrams) & set(sentence_unigrams)) or (set(pronoun_list) & set(sentence_unigrams)):
                valid_sentence_flag = True
        except Exception as e:
            print "Error in checkPerson", traceback.format_exc(), e
        return valid_sentence_flag

    def centroid_method(self, data_list):
        hobbies = []
        all_cent_interest = {}
        synonyms_centroid = pickle.load(open('people/hobbies_exraction/synonyms_centroid.pkl', "rb"))
        for sents in data_list:
            pos_sent = nltk.pos_tag(sents.split())
            syns_list = [word for word, tag in pos_sent if tag.startswith("NN") or tag == "VBG"]
            #job_request = self.gm_client.submit_job("centroid_cos", json.dumps({"syns_list" : syns_list}), poll_timeout = 5)
            job_request = False
            if job_request and job_request.complete:
                result = json.loads(job_request.result)
                sent_centroid = np.array(result['centroid'])
                for hobby, cc in synonyms_centroid.items():
                    score = 1 - cosine(cc, sent_centroid)
                    if not math.isnan(score):
                        if hobby not in all_cent_interest:
                            all_cent_interest[hobby] = score
                        else:
                            all_cent_interest[hobby] = (all_cent_interest[hobby] + score) / 2.0
        if all_cent_interest:
            all_cent_interest = sorted(all_cent_interest.items(), key = lambda x: x[1], reverse=True)
            print "all_cent_interest", all_cent_interest[0:5]
            if all_cent_interest[0][1] >= 0.5:
                hobbies = [all_cent_interest[0][0].title()]
        print "hobbies with words centroid -", hobbies
        if not hobbies:
            all_cent_interest = {}
            for sents in data_list:
                #job_request = self.gm_client.submit_job("centroid_cos", json.dumps({"query" : sents}), poll_timeout = 5)
                job_request = False
                if job_request and job_request.complete:
                    result = json.loads(job_request.result)
                    if result and not math.isnan(result[0][1]):
                        for res in result:
                            if not math.isnan(res[1]):
                                cent_class = res[0].split("|")[0].replace("_", ' ')
                                if cent_class not in all_cent_interest:
                                    all_cent_interest[cent_class] = res[1]
                                else:
                                    all_cent_interest[cent_class] = (all_cent_interest[cent_class] + res[1]) / 2.0
            if all_cent_interest:
                all_cent_interest = sorted(all_cent_interest.items(), key = lambda x: x[1], reverse=True)
                print "all_cent_interest", all_cent_interest[0:5]
                if all_cent_interest[0][1] >= 0.65:
                    hobbies = [all_cent_interest[0][0].title()]
            print "hobbies with freebase -", hobbies
        return hobbies

    def getHobbies(self, person_sents):
        hobbies = []
        try:
            for sents in person_sents:
                filter_hobbies = ["loves", "likes", "interest", "interests", "interested", "fond", "enjoys", "hobbies", "hobby"]
                likes_sents = filter(lambda word: word.lower() in sents.lower().split() or word.lower() in self.hobbies_list, filter_hobbies)
                if likes_sents:
                    hob = self.run(sents)
                    hob_filter = filter(lambda x: re.sub(r'[^a-zA-Z ]',' ', x.strip().lower()).strip(), hob)
                    if hob_filter:
                        print sents, "===>", " ".join(hob_filter)
                        hobbies.append(" ".join(hob_filter))
            print "hobbies with rules method -", hobbies
            if not hobbies:
                print "getting hobbies with centroid method.."
                hobbies = self.centroid_method(person_sents)
            hobbies = map(lambda x: re.sub(r'\s+',' ',re.sub(r'[^a-z ]',' ',x.strip().lower())), hobbies)
            hobbies = list(itertools.chain.from_iterable(map(lambda x: filter(None,re.split(r'\b|\b'.join(["and","&","n"]),x)), hobbies)))
            hobbies = filter(None,[" ".join(filter(lambda x:x not in self.stopwords, each.split())) for each in hobbies ])
            hobbies = list(set(hobbies))
            hobbies = map(lambda x: x.title(), hobbies)
        except Exception as e:
            print "Error in getHobbies:\n", traceback.format_exc()
        return hobbies

if __name__ == "__main__":
    hobbies = []
    with open("hobbies.txt", "r") as hrf:
        hobbies_list = hrf.readlines()
        hobbies_list = [s.replace("\n", "").lower() for s in hobbies_list]
    heobj = HobbiesExtraction()
    mypath = "repersonprofiles"
    onlyfiles = [f for f in listdir(mypath) if isfile(join(mypath, f)) and f.endswith("json")]
    if sys.argv[1] == "0":
        while True:
            hobbies = []
            data_list = []
            sents = raw_input("Enter input: ")
            data_list.append(sents)
            hob = heobj.run(sents)
            hob_filter = filter(lambda x: x, hob)
            if hob_filter:
                hobbies.append(" ".join(hob_filter))
            print "hobbies with rules method -", hobbies
            # if not hobbies:
            #     heobj.centroid_method(data_list)
            heobj.centroid_method(data_list)
    else:
        for files in onlyfiles:
            hobbies = []
            data_list = []
            print "\nfile - {}".format(files)
            with open(mypath + "/" + files, "r") as rf:
                pers_data = json.load(rf)
                news_blog = pers_data["news_blog"]
                person_name = " ".join(files.split("_")[0:2])
                data_list = heobj.extract_personal_sents(news_blog, person_name)
                for sents in data_list:
                    filter_hobbies = ["loves", "likes", "interest", "interests", "interested", "fond", "enjoys", "hobbies", "hobby"]
                    likes_sents = filter(lambda word: word.lower() in sents.lower().split() or word.lower() in hobbies_list, filter_hobbies)
                    if likes_sents:
                        hob = heobj.run(sents)
                        hob_filter = filter(lambda x: x, hob)
                        if hob_filter:
                            hobbies.append(" ".join(hob_filter))
            print "hobbies with rules method -", hobbies
            if not hobbies:
                heobj.centroid_method(data_list)
            raw_input("------")
