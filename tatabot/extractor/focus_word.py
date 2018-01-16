#!/usr/bin/env python
# -*- coding: utf-8 -*
import re
import traceback

class FocusWord():
    def extract_attribute(self, table_data):
        attributes_primary = [data[0] if data[1] == "ROOT" and data[3] in ['VB', 'VBN', "VBZ", "VBD", "VBG", "VBP"] and data[0].lower() not in self.stopwords and data[0].isalpha() else '' for data in table_data[1:]]
        for data_ind, data in enumerate(table_data[1:]):
            if data[0] in attributes_primary:
                if len(table_data[1:]) > (data_ind + 1) and table_data[1:][data_ind + 1][3] == "SYM" and len(table_data[1:]) > (data_ind + 2) and table_data[1:][data_ind + 2][3] in ['VB', 'VBN', "VBZ", "VBD", "VBG", "VBP"]:
                    attributes_primary[data_ind + 1] = table_data[1:][data_ind + 1][0]
                    attributes_primary[data_ind + 2] = table_data[1:][data_ind + 2][0]
        return attributes_primary

    def delete_wrong_focus(self, focus_word_primary, table_data):
        # import pdb;pdb.set_trace()
        for data_ind, data in enumerate(focus_word_primary[::-1]):
            data_ind = (len(focus_word_primary) - 1) - data_ind
            if data_ind > 0 and not focus_word_primary[data_ind - 1] and (table_data[1:][data_ind - 1][3] not in ["IN", "DT", ".", "VB", "VBZ", "VBG", "VBP", "VBD"] and (table_data[1:][data_ind - 1][3] not in ["VBZ", "JJ","WRB","PRP"] and table_data[1:][data_ind - 1][1] not in ["aux", "amod"]) and (table_data[1:][data_ind - 1][3] not in ["CC"] and table_data[1:][data_ind - 1][0].lower() not in ["or", "and"])):
                for foc_ind, foc in enumerate(focus_word_primary[data_ind:]):
                    if foc:
                        print "Deleting", focus_word_primary[data_ind + foc_ind]
                        focus_word_primary[data_ind + foc_ind] = ''
                    else:
                        break
        return focus_word_primary, table_data

    def deletePrimaryFocus(self, focus_word_primary, table_data):
        try:
            for f_ind, focus_word in enumerate(focus_word_primary):
                # focus_dep = []
                if focus_word:
                    for t_ind, data in enumerate(table_data[1:]):
                        if data[2] == focus_word and data[1] in ["prep"] and data[4] in ["ADP"]:
                            focus_word_primary[f_ind] = ""
                        # focus_dep.append(data[1])
                # if len(focus_dep) == 1 and "prep" in focus_dep:
                    # focus_word_primary[f_ind] = ""
        except Exception as e:
            print "\n Error in deletePrimaryFocus : ", traceback.format_exc(), e
        return focus_word_primary

    def extract_focus(self, table_data):
        # obj and subj and nouns
        # import pdb;pdb.set_trace()
        focus_word_primary = [data[0] if (data[1] in ["pobj", "subj", "ROOT", "nmod", "advmod", "npadvmod", "poss", "conj", "nsubj","compound","dative","nsubjpass","acl"]) and data[3] in ["NN", "NNP", "NNPS", "NNS", "JJ", "CD"] and not data[0].isdigit() else '' for data in table_data[1:]]
        # import pdb;pdb.set_trace()
        focus_word_primary = self.deletePrimaryFocus(focus_word_primary, table_data)
        # import pdb;pdb.set_trace()
        focus_word_primary = [data[0] if (data[1] in ["pobj", "subj", "ROOT","nsubj"]) and data[3] in ["RB"] else focus_word_primary[data_ind] for data_ind, data in enumerate(table_data[1:])]
        # import pdb;pdb.set_trace()
        focus_word_primary = [data[0] if (data[1] in ["ccomp", "compound"]) and data[3] in ["NNP"] else focus_word_primary[data_ind] for data_ind, data in enumerate(table_data[1:])]
        # print "-", focus_word_primary
        ##focus_word_primary = []
        ##for data in table_data[1:]:
        ##    if ("pobj" in data[1] or "compound" in data[1]) and data[3] in ["NN", "NNP", "NNS"]:
        ##        focus_word_primary.append(data[0])
        ##    else:
        ##        focus_word_primary.append("")


        # with ref to obj and subj find amod, conj, nummod and compound
        # import pdb;pdb.set_trace()
        for data_ind, data in enumerate(table_data[1:]):
            if data[2] in focus_word_primary and data[1] in ["compound", "conj", "nummod", "advmod", "npadvmod", "amod", "appos"] and data[3] in ["NN", "NNP", "NNPS", "NNS", "JJ", "JJS", "JJR", "CD", "CC", "UH"]:
                focus_word_primary[data_ind] = data[0]
        # print "--", focus_word_primary
        # import pdb;pdb.set_trace()
        # compound of compound
        for data_ind, data in enumerate(table_data[1:]):
            if data[1] in ["compound", "punct", "prep", "cc", "amod"] and data[2] in focus_word_primary and data[3] in ["NN", "NNP", "NNPS", "NNS", "JJ", "JJS", "JJR", "HYPH", "IN", "CC"]:
                focus_word_primary[data_ind] = data[0]
        # import pdb;pdb.set_trace()
        # compound of compound
        for data_ind, data in enumerate(table_data[1:]):
            if data[1] in ["compound"] and data[3] in ["NN", "NNP", "NNPS", "NNS", "JJ", "JJS", "JJR"] and ((data_ind > 0 and table_data[1:][data_ind - 1][1] in ["compound"] and table_data[1:][data_ind - 1][3] in ["NN", "NNP", "NNPS", "NNS", "JJ", "JJS", "JJR"]) or (len(table_data[1:]) > (data_ind + 1) and table_data[1:][data_ind + 1][1] in ["compound"] and table_data[1:][data_ind + 1][3] in ["NN", "NNP", "NNPS", "NNS", "JJ", "JJS", "JJR"])):
                focus_word_primary[data_ind] = data[0]
        # print "---", focus_word_primary
        # import pdb;pdb.set_trace()
        # only compound with NNP and NNPS
        for data_ind, data in enumerate(table_data[1:]):
            if data[1] in ["compound"] and data[3] in ["NNP", "NNPS"]:
                focus_word_primary[data_ind] = data[0]
        # print "----", focus_word_primary
        # import pdb;pdb.set_trace()
        focus_word_primary, table_data = self.delete_wrong_focus(focus_word_primary, table_data)
        # import pdb;pdb.set_trace()
        # on conj add DET
        #conj_started = 0
        #interm_focus = []
        #for data_ind, data in enumerate(table_data[1:]):
        #    if not conj_started and data[3] in ["CC"] and focus_word_primary[data_ind - 1] != "":
        #        conj_started = 1
        #    if conj_started:
        #        if data[1] in ["conj"]:
        #            for interm in interm_focus:
        #                focus_word_primary[interm] = table_data[1:][interm][0]
        #            conj_started = 0
        #        elif data[3] in ["DT"]:
        #            interm_focus.append(data_ind)

        # NN -> to <- NN
        #for data_ind, data in enumerate(table_data[1:]):
        #    if data[3] in ["IN", "SYM"]:
        #        if focus_word_primary[data_ind - 1] != "" and len(focus_word_primary) >volkswagon overview (data_ind + 1) and focus_word_primary[data_ind + 1] != "":
        #            focus_word_primary[data_ind] = data[0]

        # print "=====", focus_word_primary
        return focus_word_primary

    def find_focus_words(self, table_data, org_query):
        table_data[0].append("Attribute")
        attrib_data = self.extract_attribute(table_data)
        for attrib_index, attrib in enumerate(attrib_data):
            table_data[attrib_index + 1].append(attrib)

        table_data[0].append("Focus")
        # if len(org_query.split()) > 2:
        focus_words = self.extract_focus(table_data)
        # else:
        #     focus_words = [i.strip().lower() for i in org_query.split()]
        for focus_index, focus in enumerate(focus_words):
            table_data[focus_index + 1].append(focus)
        focus_words_join = "_".join(focus_words)
        # focus_words_find = re.findall(r"([A-Za-z0-9]+((\_[A-Za-z0-9]+)+)?)", focus_words_join)
        focus_words_find = re.findall(r"([^_]+((\_[^_]+)+)?)", focus_words_join)
        # focus_words_phrase = [(tup[0].replace("_", " "), self.main(tup[0].replace("_", " "))) for tup in focus_words_find]
        focus_words_phrase = [self.main(tup[0].replace("_", " ")) for tup in focus_words_find]
        focus_words_phrase = [ phrase for phrase in focus_words_phrase if phrase and phrase[0]]
        # print "\nfocus_words_phrase - {}\n".format(focus_words_phrase)
        return table_data, focus_words_phrase
