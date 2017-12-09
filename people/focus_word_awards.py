#!/usr/bin/env python
# -*- coding: utf-8 -*
import re
import nltk
import datefinder
from nltk.corpus import stopwords

class FocusWord():

    def __init__(self):
        self.stopwords = set(stopwords.words('english'))

    def extract_attribute(self, table_data):
        attributes_primary = [data[0] if data[1] == "ROOT" and data[3] in ['VB', 'VBN', "VBZ", "VBD", "VBG", "VBP"] and data[0].lower() not in self.stopwords and data[0].isalpha() else '' for data in table_data[1:]]
        for data_ind, data in enumerate(table_data[1:]):
            if data[0] in attributes_primary:
                if len(table_data[1:]) > (data_ind + 1) and table_data[1:][data_ind + 1][3] == "SYM" and len(table_data[1:]) > (data_ind + 2) and table_data[1:][data_ind + 2][3] in ['VB', 'VBN', "VBZ", "VBD", "VBG", "VBP"]:
                    attributes_primary[data_ind + 1] = table_data[1:][data_ind + 1][0]
                    attributes_primary[data_ind + 2] = table_data[1:][data_ind + 2][0]
        return attributes_primary

    def extract_focus(self, table_data):
        # obj and subj and nouns
        focus_word_primary = [data[0] if ("pobj" in data[1] or "subj" in data[1] or "ROOT") and data[3] in ["NN", "NNP", "NNPS", "NNS", "VBG"] else '' for data in table_data[1:]]

        # with ref to subj find amod, conj, nummod and compound
        for data_ind, data in enumerate(table_data[1:]):
            if data[2] in focus_word_primary and data[1] in ["pobj", "amod", "compound", "conj", "nummod", "cc", "case"] and data[3] in ["NN", "NNP", "NNPS", "NNS", "JJ", "JJS", "JJR", "CD", "CC", "POS"]:
                focus_word_primary[data_ind] = data[0]

        # compound of compound
        for data_ind, data in enumerate(table_data[1:]):
            if data[1] in ["compound","nummod", "advmod"] and data[2] in focus_word_primary and data[3] in ["NN", "NNP", "NNPS", "NNS", "JJ", "JJS", "JJR", "CD"]:
                focus_word_primary[data_ind] = data[0]

        # on conj add DET
        conj_started = 0
        interm_focus = []
        for data_ind, data in enumerate(table_data[1:]):
            if not conj_started and data[3] in ["CC", "DT"] and focus_word_primary[data_ind - 1] != "":
                conj_started = 1
            if conj_started:
                if data[1] in ["conj"] and data[3] not in ["VBD", "VBN"]:
                    # interm_focus.append(data_ind)
                    # for interm in interm_focus:
                    #     focus_word_primary[interm] = table_data[1:][interm][0]

                    focus_word_primary[data_ind] = table_data[1:][data_ind][0]
                    conj_started = 0
                elif data[3] in ["DT"]:
                    interm_focus.append(data_ind)
                    focus_word_primary[data_ind] = table_data[1:][data_ind][0]

        # NN -> to <- NN
        for data_ind, data in enumerate(table_data[1:]):
            if data[3] in ["IN", "SYM"] and data[0] not in ["by", "from"]:
                if focus_word_primary[data_ind - 1] != "" and len(focus_word_primary) > (data_ind + 1) and focus_word_primary[data_ind + 1] != "":
                    focus_word_primary[data_ind] = data[0]

        return focus_word_primary

    def find_focus_words(self, table_data):
        table_data[0].append("Attribute")
        attrib_data = self.extract_attribute(table_data)
        for attrib_index, attrib in enumerate(attrib_data):
            table_data[attrib_index + 1].append(attrib)

        table_data[0].append("Focus")
        focus_words = self.extract_focus(table_data)
        for focus_index, focus in enumerate(focus_words):
            table_data[focus_index + 1].append(focus)

        focus_words_join = "_".join(focus_words)
        focus_words_find = re.findall(r"([^_]+((\_[^_]+)+)?)", focus_words_join)
        focus_words_phrase = [(tup[0].replace("_", " "), ) for tup in focus_words_find]
        # print "\nfocus_words_phrase - {}\n".format(focus_words_phrase)

        return self.extract_awards_attributes(table_data, focus_words_phrase)

    def extract_awards_attributes(self, table_data, focus_words_phrase):
        list_awarded = ["awarded", "recognized", "received", "honored", "earned"]
        list_award = ["award", "awards"]
        award_giver = ["by", "from"]
        awarded = 0
        if any(x.lower() in list_awarded for x in [table_data[row_index][0] for row_index in range(1, len(table_data))]):
            awarded = 1
        if any(x.lower() in list_award for x in [table_data[row_index][0] for row_index in range(1, len(table_data))]):
            awarded = 2

        awards = []
        giver = ""
        year_awarded = ""
        if awarded:
            if awarded == 2:
                for phrase in focus_words_phrase:
                    if set(phrase[0].lower().split()) & set(list_award):
                        awards.append(phrase[0])
            elif awarded == 1:
                for word, word_ind in [(table_data[row_index][0], table_data[row_index][4]) for row_index in range(1, len(table_data))]:
                    if len(awards):
                        break
                    if word.lower() in list_awarded:
                        for phrase in focus_words_phrase:
                            indices = [i for i, x in enumerate([table_data[row_index][0] for row_index in range(1, len(table_data))]) if x == nltk.tokenize.word_tokenize(phrase[0])[0] and i > word_ind]
                            if indices and indices[0] > word_ind:
                                awards.append(phrase[0])
                                break

            if len(awards):
                for word, word_ind in [(table_data[row_index][0], table_data[row_index][4]) for row_index in range(1, len(table_data))]:
                    if giver:
                        break
                    if word.lower() in award_giver:
                        for phrase in focus_words_phrase:
                            indices = [i for i, x in enumerate([table_data[row_index][0] for row_index in range(1, len(table_data))]) if x == nltk.tokenize.word_tokenize(phrase[0])[0] and i > word_ind and i - word_ind <= 2]
                            if indices and indices[0] > word_ind:
                                giver = phrase[0]
                                break
                matched_dates = list(datefinder.find_dates(" ".join([table_data[row_index][0] for row_index in range(1, len(table_data))])))
                if matched_dates:
                    year_awarded = str(matched_dates[0].year)

        result = {"giver": giver, "awards": awards, "year": year_awarded}
        # print "Awards - {}".format(awards)
        return result
