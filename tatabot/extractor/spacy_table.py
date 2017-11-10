#!/usr/bin/env python
# -*- coding: utf-8 -*-

import spacy
import json
import re,time
import traceback
import sys
from nltk import Tree
from nltk.corpus import stopwords
from terminaltables import AsciiTable
from nltk.stem import WordNetLemmatizer
import gearman,pickle
from pprint import pprint
from tatabot.extractor.company_name_matcher import CompanyNameFinder
from tatabot.extractor.focus_word import FocusWord

class DepTree(FocusWord, CompanyNameFinder):
    def __init__(self):
        st = time.time()
        print "loading spacy..."
        # with open("qa_accenture.json") as fqa:
        #     self.qa_json = json.load(fqa)
        super(DepTree, self).__init__()
        self.nlp = spacy.load('en_md', entity=False, matcher=False)
        self.gm_worker = gearman.GearmanWorker(['localhost:4730'])
        self.gm_worker.register_task(str("tata_spacy_worker"), self.run)

        self.generator = [ "ancestors", "children", "conjuncts", "lefts", "rights", "subtree", ]

        self.function = ["check_flag", "is_ancestor", "is_ancestor_of", "nbor", "similarity" ]

        self.spacy_obj = ["vocab"]
        self.stopwords = set(stopwords.words('english'))
        self.variable = ["cluster", "dep", "dep_", "doc", "ent_id", "ent_id_", "ent_iob", "ent_type", "ent_type_",
        "has_vector", "head", "i", "idx", "is_alpha", "is_ascii", "is_bracket", "is_digit", "is_left_punct", "is_lower",
        "is_oov", "is_punct", "is_quote", "is_right_punct", "is_space", "is_stop", "is_title", "lang", "lang_",
        "left_edge", "lemma", "lemma_", "lex_id", "like_email", "like_num", "like_url", "lower", "lower_", "n_lefts",
        "n_rights", "norm", "norm_", "orth", "orth_", "pos", "pos_", "prefix", "prefix_", "prob", "rank",
        "right_edge", "sentiment", "shape", "shape_", "string", "suffix", "suffix_", "tag", "tag_", "text",
        "text_with_ws", "vector", "vector_norm", "whitespace_"]
        print "loading complete ..."
        print ">>>",time.time() - st
        
    def to_nltk_tree(self, node):
        return Tree(node.orth_, [self.to_nltk_tree(child) for child in node.children])

    def to_nltk_tree_pos(self, node):
        return Tree(self.tok_format(node), [self.to_nltk_tree_pos(child) for child in node.children])

    def to_nltk_tree_dep(self, node):
        return Tree(self.dep_format(node), [self.to_nltk_tree_dep(child) for child in node.children])

    def tok_format(self, tok):
        return "_".join([tok.orth_, tok.tag_])

    def dep_format(self, tok):
        return "_".join([tok.orth_, tok.dep_])

    def display(self, doc):
        print "original Tree".center(40, "*")
        [self.to_nltk_tree(sent.root).pretty_print() for sent in doc.sents]
        print "POS Tree".center(40, "*")
        [self.to_nltk_tree_pos(sent.root).pretty_print() for sent in doc.sents]
        print "Dep Tree".center(40, "*")
        [self.to_nltk_tree_dep(sent.root).pretty_print() for sent in doc.sents]

    def run(self, job, gearman_job):
        data_to_send = {"output":""}
        try:
            print "\n\n-=-=-= Spacy Focus Word Worker Called =-=-=-"
            json_data = json.loads(gearman_job.data)
            print "\n data in run => ", json_data, "\n"
            query = json_data["query"]
            query = re.sub(r"\s+", " ", query)
            doc = self.nlp(unicode(query))
            # table_data = json_data["table_headings"]
            table_data = self.get_words(doc, query)
            data_to_send = {"output" : table_data}
            
        except Exception as e:
            print "\n Error in run : ", traceback.format_exc()
        print "call returned",pprint(data_to_send["output"])
        return json.dumps(data_to_send)

    def displayTable(self, table_data):
        try:
            table = AsciiTable(table_data)
            print table.table.decode('utf-8')
            print ("-+- " * 50) + "\n"
        except Exception as e:
            print "\n Error in dispayTable : ", traceback.format_exc(), e

    def getVariableValue(self, word, heading):
        try:
            value = ""
            # import pdb; pdb.set_trace()
            value = eval("word." + heading)
        except Exception as e:
            print "\n Error in getVariableValue : ", traceback.format_exc(), e
        return value

    def get_words(self, doc, sent):
        org_query = sent
        print "query", sent
        parse = dict()
        parse["sent"] = sent
        parse["parse"] = []

        table_data = [["Word", "Dep", "Head", "Pos", "Pos_t"]]
        for w in doc:
            # print dir(w)
            parse_list = [str(w), str(w.dep_), str(w.head), str(w.tag_), str(w.pos_)]
            table_data.append(parse_list)

        # table_data, focus_word = self.find_focus_words(table_data, org_query)
        table = AsciiTable(table_data)
        print table.table.decode('utf-8')
        print ("-+- " * 50) + "\n"
        # return focus_word
        return table_data
    
    # def get_words(self, doc, sent, table_headings):
    #     try:
    #         print "query", sent
    #         parse = dict()
    #         parse["sent"] = sent
    #         parse["parse"] = []
    #         table_data = table_headings
    # 
    #         for index, w in enumerate(doc):
    #             parse_list = []
    #             for heading in table_headings[0]:
    #                 if heading in self.variable:
    #                     parse_list.append(str(self.getVariableValue(w, heading)))
    #             table_data.append(parse_list)
    #         self.displayTable(table_data)
    #     except Exception as e:
    #         print "\n error in get_words : ", traceback.format_exc(), e
    #     return table_data

if __name__ == '__main__':
    ch = DepTree()
    print "waiting ..."
    ch.gm_worker.work()
    
