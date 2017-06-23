import redis
import json
import re
import traceback
import operator
from copy import deepcopy
import gearman
import random
import nltk
from nltk.corpus import stopwords
from nltk.stem.porter import *

class QuestionIdentifier(object):

    def __init__(self):
        self.debug = 0
        print "\n inside question identifier : "
        self.q_starts_list = ["who ","whether ","whom ","whose ","how ", "when ", "what ", "where ","why ","which ","if ","is ","are ",
            "has ","was ","were ","have ","had ","do ","does ","did ","shall ","should ","won't ","might ","must ",
            "whome "] # "can ", "could ", "will ", "would "

        self.q_phrase_list =  ["i just want to know ", "i want ", "tell me ", "i would like to know ", "i want to know ", "can you ", "can you tell me ", "can you share ", "can this ",
        "could you ", "could you tell me ", "could you share ", "could this ", "would you ", "would you tell me ", "would you share ", "would this ",
        "will you ", "will you tell me ", "will you share ", "will this ", "can ", "could ", "would ", "will ", "show me ", "give me " , "i want details ", "do ", "did ", "did ", "can ", "show ", "give ", "display "]

        self.q_phrase_word_list = ["who ", "whether ", "whom ", "whose ", "how ", "when ", "what ", "where ", "why ", "which ", "can ", "could ", "do ", "does ", "did ", "shall ", "should ", "whome "]

        self.q_in_list = ["why can ", "why this ", "when this ", "why will ", "why would ", "why won ", "why is ", "why was ", "why should ", "why could ", "why can ", "why has ", "why had ", "why do ", "why shall ", "why did ",
                "where can ", "where will ", "where would ", "where is ", "where was ", "where should ", "where could ", "where can ", "where has ", "where had ", "where do ", "where shall ", "where did ",
                "which will ", "which would ", "which is ", "which was ", "which should ", "which could ", "which can ", "which shall ",
                "who can ", "who will ", "who would ", "who won ", "who is ", "who was ", "who should ", "who could ", "who can ", "who has ", "who had ", "who do ", "who did ",
                "what can ", "what will ", "what would ", "what is ", "what was ", "what should ", "what could ", "what has ", "what had ", "what do ", "what shall ", "what did ",
                "when can ", "when will ", "when would ", "when is ", "when was ", "when should ", "when could ", "when has ", "when had ", "when do ", "when shall ", "when did ",
                "how can ", "how will ", "how would ", "how is ", "how was ", "how should ", "how could ", "how can ", "how has ", "how had ", "how do ", "how shall ", "how did ", "how many ", "how much ",
                "what time ", "what date ", "what day ", "how long ", "what place ", "what location ", "how come "]

        # self.yn_list = ["is ","are ","can ","will ","would ","could ","has ","have ","had ","do ","did ","does ","shall ",
        # "should ","won't ","might ","must ", "whether "]
        self.question_type_dict = { "location" : ["where ", "where can ", "where will ", "where would ", "where is ",
                "where was ", "where should ", "where could ", "where can ", "where has ", "where had ", "where do ",
                "where shall ", "where did "],
        "person" : ["who ", "whom ", "whose ", "who can ", "who will ", "who would ", "who won ",
                "who is ", "who was ", "who should ", "who could ", "who can ", "who has ", "who had ",
                "who do ", "who did "],
        "time" : ["when ", "what time ", "what date ","what day ", "how long ", "when can ",
                "when will ", "when would ", "when is ", "when was ", "when should ", "when could ", "when has ",
                "when had ", "when do ", "when shall ", "when did "] ,
        "reason" : ["why ", "how come ", "why can ", "why will ", "why would ", "why won ", "why is ",
                "why was ", "why should ", "why could ", "why can ", "why has ", "why had ", "why do ", "why shall ",
                "why did "],
        "yes_no" : ["is ","are ","will ","would ","could ","has ","have ","had ","do ","did ","does ","shall ",
                "should ","won't ","might ","must ", "can you ", "can you tell me ", "can you share ", "can this ",
                "could you ", "could you tell me ", "could you share ", "could this ", "would you ", "would you tell me ", "would you share ", "would this ",
                "will you ", "will you tell me ", "will you share ", "will this ", "could ", "would ", "will "]}

        self.how_phrase_list = ["how can ", "how will ", "how would ", "how is ", "how was ", "how should ", "how could ", "how can ", "how has ", "how had ", "how do ", "how shall ",
        "how did ", "how many ", "how much ", "how long ", "how come "]
        self.gm_client = gearman.GearmanClient(['localhost:4730'])
        self.stopwords_list = stopwords.words('english')
        self.stopwords_list.remove("the")

        self.blacklist_attr = ["know", "verify", "suggest", "overview"]
        tmp = [ "reports", "analysis", "information", "results", "strategy", "year", "data", "ict", "analytic", "analyse", "details",
        "swot", "financial", "description", "specification", "overview", "specs", "statement", "information", "info", "summary","brief"]
        # #-------
        # swot_keys = ["swot", "strength", "security", "threat", "opportunity", "weaknesses", "weak", "deficiency"]
        # finance_keys = ["financial", "finance", "year", "annual", "annually", "quarter", "quarterly", "IAT", "Revenue", "IBT", "Net", "Overall", "Income", "earning"]
        # overview_keys = ["founded", "created", "opened", "arrived", "foundation", "headquarter", "headoffice", "baseoffice", "mainoffice", "rootbranch", "mainbranch",
        # "headbranch", "quarter", "head", "office", "main", "root", "base", "address", "location", "physical", "located", "situated",
        # "portal", "site", "web", "url", "website", "internet"]
        # strategy_keys = ["strategy", "plan", "competition", "research", "develop", "market", "distributor", "risk"]
        # people_keys = []
        # ict_keys = []
        # #-------
        self.time_list = ["year", "date"]
        self.blacklist_attr.extend(self.time_list)
        self.blacklist_attr.extend(tmp)
        # #-------
        # self.blacklist_attr.extend(swot_keys)
        # self.blacklist_attr.extend(finance_keys)
        # self.blacklist_attr.extend(overview_keys)
        # self.blacklist_attr.extend(strategy_keys)
        # self.blacklist_attr.extend(people_keys)
        # self.blacklist_attr.extend(ict_keys)
        # #-------
        self.stemmer = PorterStemmer()
        self.blacklist_attr = map(lambda x : self.stemmer.stem(x), self.blacklist_attr)


    def getBigrams(self, tmp_sentence):
        try:
            bigram_list = []
            bigrm = list(nltk.bigrams(tmp_sentence.split()))
            for b in bigrm:
                bl = list(b)
                bigram_list.append(" ".join(bl))
            bigram_list = map(lambda x : x + " ", bigram_list)
        except Exception as e:
            print "Error in Bigrams : ", e
            print traceback.format_exc()
        return bigram_list

    def startsWithAndIn(self, sentence):
        try:
            self.question_dict["sentence"] = sentence
            #giving higher priority to bigrams to get question word how many,how much over how
            for bigram in self.q_in_list:
                if sentence.startswith(bigram):
                    self.question_dict["isquestion"] = True
                    self.question_dict["question_word"] = bigram
                    break
            #If bigram fails using unigram match
            if not self.question_dict["isquestion"]:
                for word in self.q_starts_list:
                    if sentence.startswith(word):
                        self.question_dict["isquestion"] = True
                        self.question_dict["question_word"] = word
                        break

            #to cover tell me, i would like to know etc phrases
            if not self.question_dict["isquestion"]:
                for phrase in self.q_phrase_list:
                    # tmp_val = ""
                    if sentence.startswith(phrase):
                        self.question_dict["question_word"] = phrase
                        if self.question_dict["question_word"]:
                            tmp_sentence = sentence.replace(self.question_dict["question_word"], " ")
                            tmp_sentence = tmp_sentence.strip()
                            for word in tmp_sentence.split(" "):
                                if word in self.q_phrase_word_list:
                                    self.question_dict["question_word"] = word
                            bigrams_list = self.getBigrams(tmp_sentence)
                            for bigram in bigrams_list:
                                if bigram in self.q_in_list:
                                    self.question_dict["question_word"] = bigram
                if self.question_dict["question_word"]:
                    self.question_dict["isquestion"] = True

            if not self.question_dict["isquestion"]:
                for word in self.q_in_list:
                    if word in sentence:
                        self.question_dict["isquestion"] = True
                        self.question_dict["question_word"] = word
                        break
        except Exception as e:
            print "\n Error in get starts with and in : ", e
            print traceback.format_exc()

    def questionTypeFinder(self):
        try:
            for key in self.question_type_dict:
                if self.question_dict["question_word"] in self.question_type_dict[key]:
                    self.question_dict["answer_type"] = key
            if not self.question_dict["answer_type"]:
                self.question_dict["answer_type"] = "general"
        except Exception as e:
            print "\n Error in question type finder : ", e
            print traceback.format_exc()

    def getQuestionFocusWord(self):
        try:
            print "\n inside question identifier : "
            # print raw_input("-------")
            if self.question_dict["isquestion"]:
                # data = json.dumps({'query': self.question_dict["sentence"]})
                if self.question_dict["question_word"] in self.q_phrase_list:
                    print "\n call tell me : "
                    self.question_dict["call_type"] = "tell"
                    data = json.dumps(self.question_dict)
                    completed_job_request = self.gm_client.submit_job("doc_creator", data)

                # elif self.question_dict["answer_type"] == "yes_no":
                #     print "\n call yes_no : "
                #     completed_job_request = self.gm_client.submit_job("yn_worker", data)
                else:
                    print "\n call wh : "
                    self.question_dict["call_type"] = "wh"
                    data = json.dumps(self.question_dict)
                    completed_job_request = self.gm_client.submit_job("doc_creator", data)
            data = json.loads(completed_job_request.result)
            self.question_dict["focus_word"] = data["focus_word"]
            print json.dumps(self.question_dict, indent = 4)
        except Exception as e:
            print "\n Error in question type finder : ", e
            print traceback.format_exc()

    def removeStopwords(self, attr = ""):
        try:
            for word in self.stopwords_list:
                if attr.startswith(word + " "):
                    attr = " ".join(attr.split()[1:])
                    break
        except Exception as e:
            print "\n Error in removeStopwords : ", traceback.format_exc()
        return attr

    def removeBlacklistElements(self, phrase = ""):
        try:
            new_phrase = ""
            new_phrase_list = []
            new_phrase_list = map(lambda x : self.stemmer.stem(x), phrase.split())
            if new_phrase_list:
                if new_phrase_list[0] in self.blacklist_attr:
                    phrase = " ".join(phrase.split()[1:])
                    new_phrase_list = new_phrase_list[1:]
                if new_phrase_list:
                    if new_phrase_list[-1] in self.blacklist_attr:
                        phrase = " ".join(phrase.split()[:-1])
            phrase = phrase.lower().strip()
        except Exception as e:
            print "\n Error in removeStopwords : ", traceback.format_exc()
        return phrase

    def main(self, sentence = ""):
        try:
            sentence = sentence.lower().strip()
            sentence = re.sub("\s+", " ", sentence)
            print "\n inside question identifier  Main : "
            self.question_dict = {"isquestion" : False, "question_word" : "", "question_type" : "" , "answer_type" : "", "focus_word" : [], "sentence" : sentence}
            self.startsWithAndIn(sentence)
            print "\n inside question identifier startsWithAndIn : "
            print "\n isquestion : ", self.question_dict["isquestion"]
            if self.question_dict["isquestion"]:
                self.questionTypeFinder()
                self.getQuestionFocusWord()
            else:
                self.question_dict["call_type"] = "tell"
                data = json.dumps(self.question_dict)
                completed_job_request = self.gm_client.submit_job("doc_creator", data)
                # completed_job_request = self.gm_client.submit_job("tell_worker", data)

                data = json.loads(completed_job_request.result)
                self.question_dict["focus_word"] = data["focus_word"]
            self.question_dict["focus_word"] = map(lambda x : self.removeStopwords(x), self.question_dict["focus_word"])
            self.question_dict["focus_word"] = map(lambda x : self.removeBlacklistElements(x), self.question_dict["focus_word"])
            self.question_dict["focus_word"] = list(filter(None, self.question_dict["focus_word"]))
            if len(self.question_dict["focus_word"]) > 1:
                self.question_dict["focus_word"] = []
            print json.dumps(self.question_dict, indent = 4)
        except Exception as e:
            print "\n Error in main : ", e
            print traceback.format_exc()
        return self.question_dict

if __name__ == "__main__":
    obj = QuestionIdentifier()
    query = raw_input("Enter your query : ")
    obj.main(query)
