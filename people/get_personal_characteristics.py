from nltk.tokenize import sent_tokenize
from nltk import word_tokenize
from nltk import pos_tag
from nltk import RegexpParser
import string
from vaderSentiment import SentimentIntensityAnalyzer
import traceback
import json
import re


class GetPersonalCharacteristics(object):

    def __init__(self):
        self.vader_sentiment_obj = SentimentIntensityAnalyzer()

    def selectSentence(self, sentence_with_tags, each_sentence, person_name):
        person_name = person_name.strip().lower()
        positive_sentence = ""
        sentence_found = ""
        list_phrases = []
        grammar = """TAG_1: {<PRP><VBZ><DT>?<.*>*}
                     TAG_2: {<NNP><VBZ><DT>?<.*>*}"""
        cp = RegexpParser(grammar)
        chunktree = cp.parse(sentence_with_tags)
        for inner_tree in chunktree.subtrees():
            for each_tree in inner_tree.subtrees():
                if each_tree.label() == "TAG_1" or (each_tree.label() == "TAG_2" and set([filter(lambda x:x[1] == "NNP", each_tree.leaves())[0][0].strip().lower()]) < set(person_name.split())):
                    skillphrase = list(each_tree.leaves())
                    list_phrases.append((each_tree.label(), " ".join([x[0] for x in skillphrase])))
                    word_list = [word[0] for word in skillphrase]
                    sentence_found = "".join([" "+i if not i.startswith("'") and i not in string.punctuation else i for i in word_list]).strip()
            if sentence_found:
                vadar_sentiment_dict = self.vader_sentiment_obj.polarity_scores(sentence_found)
                if vadar_sentiment_dict["pos"] > 0.3:
                    positive_sentence = sentence_found
                break
        return positive_sentence

    def main(self, personal_data, person_name):
        print "Getting personal attributes.."
        list_sentence = []
        try:
            first_secound_person_list = ["i","me","my","we","it"]
            if "comments" in personal_data and "received" in personal_data["comments"]:
                personal_data_comments = personal_data["comments"]["received"]
                for each_comment in personal_data_comments:
                    if "comment" in each_comment:
                        for each_sentence in sent_tokenize(each_comment["comment"]):
                            tagged_sentence = pos_tag(word_tokenize(each_sentence))
                            # print tagged_sentence
                            for each_tag in pos_tag(word_tokenize(each_sentence)):
                                if len(each_tag) == 2 and each_tag[1] == "PRP" and each_tag[0].lower() in first_secound_person_list:
                                    tagged_sentence = ""
                            if tagged_sentence:
                                positive_sentence = self.selectSentence(tagged_sentence, each_sentence, person_name)
                                if positive_sentence:
                                    list_sentence.append(positive_sentence)
        except Exception as e:
            print "Error in GetPersonalCharacteristics:\n", traceback.format_exc()
        personal_data["personal_attributes"] = list_sentence
        return personal_data

if __name__ == '__main__':
    obj = GetPersonalCharacteristics()
    with open("linkedin_testing/tom_pallack|sito_mobile.json") as personal_data_obj:
        personal_data = json.load(personal_data_obj)
    list_sentence = obj.main(personal_data["info"],"tom pallack")
    print list_sentence["personal_attributes"]
