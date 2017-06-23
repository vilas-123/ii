# import gearman
import json
import spacy
from spacy.symbols import *
import re
import traceback
from nltk.corpus import stopwords
from nltk.stem.porter import *


class TellSpecificWorker(object):

    def __init__(self):
        print "\n Loading spacy...."
        # self.gearman_worker = gearman.GearmanWorker(["localhost:4730"])
        # self.gearman_worker.register_task("tell_worker", self.main)
        # self.nlp = spacy.load('en')
        self.call_check_relation = {"dobj" : self.checkDobj, "prep" : self.checkPrep, "ccomp" : self.checkCcomp,
        "compoundnn" : self.checkComoundForNoun}
        # "ccompvbz" : self.checkCcompVbz}#"advclvb" : self.checkAdvclVb #yn
        self.blacklist_attr = ["know", "verify", "suggest"]
        #-------
        swot_keys = ["swot", "strength", "security", "threat", "opportunity", "weaknesses", "weak", "deficiency"]
        finance_keys = ["financial", "finance", "year", "annual", "annually", "quarter", "quarterly", "IAT", "Revenue", "IBT", "Net", "Overall", "Income", "earning"]
        overview_keys = ["founded", "created", "opened", "arrived", "foundation", "headquarter", "headoffice", "baseoffice", "mainoffice", "rootbranch", "mainbranch",
        "headbranch", "quarter", "head", "office", "main", "root", "base", "address", "location", "physical", "located", "situated",
        "portal", "site", "web", "url", "website", "internet"]
        strategy_keys = ["strategy", "research", "plan", "competition", "develop", "market", "distributor", "risk"]
        people_keys = []
        ict_keys = []
        #-------
        self.blacklist_attr.extend(swot_keys)
        self.blacklist_attr.extend(finance_keys)
        self.blacklist_attr.extend(overview_keys)
        self.blacklist_attr.extend(strategy_keys)
        self.blacklist_attr.extend(people_keys)
        self.blacklist_attr.extend(ict_keys)
        #-------
        tmp = [ "reports", "analysis", "information", "results", "strategy", "year", "data", "ict", "analytic", "analyse", "details"]
        self.blacklist_attr.extend(tmp)
        self.allowed_verb = []
        self.allowed_noun_for_prep = ["details", "detail", "detailed", "something", "specification", "specifications", "types", "type", "kind", "terms", "term", "tenure", "tenures", "kinds"]
        self.stop_words_list = list(set(stopwords.words('english')))
        self.stop_words_list.extend(["details", "of"])
        self.allowed_verb = ["verify", "suggest"]
        self.time_list = ["year", "date"]
        self.blacklist_attr.extend(self.time_list)
        self.country_list = []
        with open("../helper/country_db.json", "r") as cj:
            country_dict = json.load(cj)
        country_dict = country_dict["country"]
        for key in country_dict:
            self.country_list.append(key.lower())
            self.country_list.extend(map(lambda x : x.lower().strip(), country_dict[key]))
        self.stemmer = PorterStemmer()
        self.blacklist_attr = map(lambda x : self.stemmer.stem(x), self.blacklist_attr)
        # self.time_list = map(lambda x : self.stemmer.stem(x), self.time_list)
        # self.stop_words_list = ["of"]

    def getConjForNoun(self, word):
        try:
            val = ""
            for child in word.children:
                if child.dep_ == "conj" and child.tag_ in ["NNS", "NN", "NNP"]:
                    val = child
        except Exception as e:
            print "\n Error in getConjForNoun : ", e
            print traceback.format_exc()
        return val

    def getConjForAdj(self, word):
        try:
            print "\n inside getConjForAdj word : ", word.text
            val = ""
            for child in word.children:
                if child.dep_ == "conj" and child.tag_ in ["JJ", "JJS"]:
                    val = child
        except Exception as e:
            print "\n Error in get getConjForAdj : ", e
            print traceback.format_exc()
        return val

    # def getNmod(self, word):
    #     try:
    #         print "\n inside getNmod : ", word.text
    #         val = ""

    def getPobj(self, word):
        try:
            rval = ""
            lval = ""
            val = ""
            rights = False
            lefts = False
            for child in word.lefts:
                if child.dep_ == "pobj" and child.tag_ in ["NNS", "NN", "NNP", "JJ", "JJS"]:
                    lefts = True
                    tval = ""
                    lval = child.text
                    # prep_val = ""
                    # prep_val = self.getPrep(child)
                    # if prep_val:
                    #     prep_val = re.sub("\s+", " ", prep_val.strip())
                    #     tval = prep_val
                    # else:
                    # tcs-------s
                    tval = self.getCompound(child)
                    # print "\n op word : ", tval
                    # print "\n ip word : ", child.text
                    # print "\n parent word : ", word.text
                    # raw_input('--------------')
                    if tval and tval != child.text:
                        lval += " " + tval
                    else:
                        if lval != child.text:
                            lval += " " + child.text
                    #tcs-------e
            for child in word.rights:
                if child.dep_ == "pobj" and child.tag_ in ["NNS", "NN", "NNP", "JJ", "JJS"]:
                    rights = True
                    tval = ""
                    rval = child.text
                    # prep_val = ""
                    # prep_val = self.getPrep(child)
                    # if prep_val:
                    #     prep_val = re.sub("\s+", " ", prep_val.strip())
                    #     tval = prep_val
                    # else:
                    # print "\n op word : ", tval
                    # print "\n ip word : ", child.text
                    # print "\n parent word : ", word.text
                    # raw_input('--------------')
                    #tcs-------s
                    tval = self.getCompound(child)

                    if tval and tval != child.text:
                        rval = tval + " " + rval
                    else:
                        if rval != child.text:
                            rval = child.text + " " + rval
                    #tcs-------e
            if lefts and rights:
                # val = lval + " " + word.text + " " + rval #tcs
                val = lval + " " + rval
            if lefts and not rights:
                # val = lval + " " + word.text #tcs
                val = lval
            if rights and not lefts:
                # val = word.text + " " + rval
                val = rval #tcs
            val = re.sub("\s+", " ", val.strip().lower())
        except Exception as e:
            print "\n Error in get Pobj : ", e
            print traceback.format_exc()
        return val

    def getPrep2(self, word):
        try:
            val = ""
            rval = ""
            lval = ""
            rights = False
            lefts = False
            prep_pobj_val = ""

            for child in word.lefts:
                if child.dep_ == "prep" and child.tag_ in ["IN"] and child.text not in ["in", "between", "from"]:
                    lefts = True
                    prep_pobj_val = self.getPobj(child)
                    lval += " " + prep_pobj_val

            for child in word.rights:
                if child.dep_ == "prep" and child.tag_ in ["IN"] and child.text not in ["in", "between", "from"]:
                    rights = True
                    prep_pobj_val = self.getPobj(child)
                    rval = " " + prep_pobj_val

            if lefts and rights:
                # val = lval + " " + rval
                val = lval + " " + word.text + " " + rval
            if lefts and not rights:
                # val = lval
                val = lval + " " + word.text
            if rights and not lefts:
                # val = rval
                val = word.text + " " + rval
            val = re.sub("\s+", " ", val.strip().lower())
        except Exception as e:
            print "\n Error in get prep pobj : ", e
            print traceback.format_exc()
        print "\n get prep results : ", val
        # return val #tcs
        return val

    def getPrep(self, word):
        try:
            val = ""
            rval = ""
            lval = ""
            rights = False
            lefts = False
            prep_pobj_val = ""

            for child in word.lefts:
                if child.dep_ == "prep" and child.tag_ in ["IN"] : #and child.text not in ["in", "between", "from"]
                    lefts = True
                    prep_pobj_val = self.getPobj(child)
                    lval += " " + prep_pobj_val

            for child in word.rights:
                if child.dep_ == "prep" and child.tag_ in ["IN"] : #and child.text not in ["in", "between", "from"]
                    rights = True
                    prep_pobj_val = self.getPobj(child)
                    rval = " " + prep_pobj_val

            if lefts and rights:
                val = lval + " " + rval
                # val = lval + " " + word.text + " " + rval
            if lefts and not rights:
                val = lval
                # val = lval + " " + word.text
            if rights and not lefts:
                val = rval
                # val = word.text + " " + rval
            val = re.sub("\s+", " ", val.strip().lower())
        except Exception as e:
            print "\n Error in get prep pobj : ", e
            print traceback.format_exc()
        print "\n get prep results : ", val
        print "\n input word : ", word.text
        return val #tcs
        # return prep_pobj_val

    def getCompound2(self, word):
        try:
            rval = ""
            lval = ""
            val = ""
            rights = False
            lefts = False
            prep_val = ""
            # if word.text in self.allowed_noun_for_prep:
            # prep_val = self.getPrep(word)
            # print "inside compound : ", word.text, prep_val
            # #-----
            # if prep_val and prep_val != word.text:
            # # prep_val = verb_child.text + " " + prep_val
            #     val = prep_val

            if not val:
                for child in word.lefts:
                    if child.dep_ == "compound" and child.tag_ in ["NNS", "NN", "NNP"]:
                        lefts = True
                        lval += " " + child.text
                            # asked_attr_list.append(child.text)
                    if child.dep_ == "compound" and child.pos == ADJ:
                        lefts = True
                        lval += " " + child.text
                    if child.dep_ == "amod" and child.tag_ in ["JJ", "JJS", "NN", "NNS", "NNP"]:
                        lefts = True
                        lval += " " + child.text
                for child in word.rights:
                    if child.dep_ == "compound" and child.tag_ in ["NNS", "NN", "NNP"]:
                        rights = True
                        lval += " " + child.text
                        print "inside compound : ", word.text
                        rval = child.text + " " + rval #tcs
                        # rval = child.text
                    if child.dep_ == "compound" and child.pos_ in ["ADJ"]:
                        rights = True
                        rval = child.text + " " + rval
                        # rval = child.text #tcs
                    if child.dep_ == "amod" and child.tag_ in ["JJ", "JJS", "NN", "NNS", "NNP"]:
                        rights = True
                        rval = child.text + " " + rval #tcs
                        # rval = child.text
                if lefts and rights:
                    # val = lval + " " + rval
                    val = lval + " " + word.text + " " + rval #tcs
                if lefts and not rights:
                    # val = lval
                    val = lval + " " + word.text #tcs
                if rights and not lefts:
                    # val = rval
                    val = word.text + " " + rval #tcs
            val = re.sub("\s+", " ", val.strip().lower())
        except Exception as e:
            print "\n Error in get Compound 2 : ", e
            print traceback.format_exc()
        print "\n get compound 2 results : ", val
        return val

    def getCompound(self, word):
        try:
            print "\n inside compound :"
            rval = ""
            lval = ""
            val = ""
            rights = False
            lefts = False
            prep_val = ""
            # if word.text in self.allowed_noun_for_prep:
            # prep_val = self.getPrep(word)
            # print "inside compound : ", word.text, prep_val
            # #-----
            # if prep_val and prep_val != word.text:
            # # prep_val = verb_child.text + " " + prep_val
            #     val = prep_val

            if not val:
                for child in word.lefts:
                    if child.dep_ == "compound" and child.tag_ in ["NNS", "NN", "NNP"]:
                        lefts = True
                        tlval = ""
                        tlval = self.getCompound2(child)
                        if tlval and child.text != tlval:
                            lval += " " + tlval
                        else:
                            lval += " " + child.text
                            # asked_attr_list.append(child.text)
                    if child.dep_ == "compound" and child.pos == ADJ:
                        lefts = True
                        lval += " " + child.text
                    if child.dep_ == "amod" and child.tag_ in ["JJ", "JJS", "NN", "NNS", "NNP"]:
                        lefts = True
                        lval += " " + child.text
                for child in word.rights:
                    if child.dep_ == "compound" and child.tag_ in ["NNS", "NN", "NNP" ]:
                        trval = ""
                        rights = True
                        trval = self.getCompound2(child)
                        if trval and trval != child.text:
                            rval += " " + trval
                        else:
                            rval += " " + child.text
                        print "inside compound : ", word.text
                        rval = child.text + " " + rval #tcs
                        # rval = child.text
                    if child.dep_ == "compound" and child.pos_ in ["ADJ"]:
                        rights = True
                        rval = child.text + " " + rval
                        # rval = child.text #tcs
                    if child.dep_ == "amod" and child.tag_ in ["JJ", "JJS", "NN", "NNS", "NNP"]:
                        rights = True
                        rval = child.text + " " + rval #tcs
                        # rval = child.text

                if lefts and rights:
                    val = lval + " " + rval
                    # val = lval + " " + word.text + " " + rval #tcs
                if lefts and not rights:
                    val = lval
                    # val = lval + " " + word.text #tcs
                if rights and not lefts:
                    val = rval
                    # val = word.text + " " + rval #tcs
            val = re.sub("\s+", " ", val.strip().lower())
        except Exception as e:
            print "\n Error in get Compound : ", e
            print traceback.format_exc()
        print "\n get compound results : ", val
        return val

    def getAmod(self, word):
        try:
            rval = ""
            lval = ""
            val = ""
            rights = False
            lefts = False
            possible_tags = ["JJ", "JJS", "NN", "NNP", "NNS"]
            for child in word.lefts:
                if child.dep_ == "amod" and child.tag_ in possible_tags:
                    lefts = True
                    tval = ""
                    tval = self.getConjForAdj(child)
                    if tval:
                        lval += " " + child.text + " and " + tval.text
                    else:
                        lval += " " + child.text

            for child in word.rights:
                if child.dep_ == "amod" and child.tag_ in possible_tags:
                    rights = True
                    tval = ""
                    tval = self.getConjForAdj(child)
                    if tval:
                        rval = child.text + " and " + tval.text + " " + rval
                    else:
                        rval = child.text + " " + rval

            if lefts and rights:
                val = lval + " " + word.text + " " + rval
            if lefts and not rights:
                val = lval + " " + word.text
            if rights and not lefts:
                val = word.text + " " + rval
            val = re.sub("\s+", " ", val.strip().lower())
        except Exception as e:
            print "\n Error in getAdj : ", e
            print traceback.format_exc()
        return val

    def getAcl(self, word):
        try:
            possible_tags = ["VBG"]
            asked_attr_list = []
            tval = ""
            for child in word.children:
                if child.dep_ == "acl" and child.tag_ in possible_tags:
                    tval = child.text
                    print "\n inside get Acl : ", word.text, child.text
                    for verb_child in child.children:
                        if verb_child.dep_ == "dobj" and verb_child.tag_ in ["NN", "NNS", "NNP"]:
                            asked_attr_list = self.checkDobj(verb_child)
                            asked_attr_list = map(lambda x : word.text + " " + tval + " " + x, asked_attr_list)
        except Exception as e:
            print "\n Error in getAcl : ", e
            print traceback.format_exc()
        return asked_attr_list

    def checkComoundForNoun(self, word):
        try:
            check_flag = False
            if word.tag_ in ["VB"] and word.dep_ == "compound":
                print "\n inside checkComoundForNoun : "
                check_flag = True
        except Exception as e:
            print "\n Error in checkComoundForNoun : ", e
            print traceback.format_exc()
        return check_flag

    def checkPrep(self, word):
        try:
            asked_attr_list = []
            if word.dep_ == "prep" and word.tag_ in ["IN"] and word.text not in ["in"]: #yn
                print "\n inside prep : "
                for verb_child in word.children:
                    if verb_child.dep_ == "pobj" and verb_child.tag_ in ["NN", "NNS", "NNP"]:
                        print "\n inside pobj : "
                        conj_nn = self.getConjForNoun(verb_child)
                        if conj_nn:
                            comp_nn = self.getCompound(conj_nn)
                            if comp_nn and self.stemmer.stem(comp_nn) not in self.blacklist_attr:
                                asked_attr_list.append(comp_nn)
                            elif self.stemmer.stem(conj_nn.text) not in self.blacklist_attr:
                                asked_attr_list.append(conj_nn.text)
                        comp_nn = self.getCompound(verb_child)
                        if comp_nn and self.stemmer.stem(comp_nn) not in self.blacklist_attr:
                            asked_attr_list.append(comp_nn)
                        elif self.stemmer.stem(verb_child.text) not in self.blacklist_attr:
                            val = self.getAmod(verb_child)
                            if val and val != verb_child.text:
                                print "\n inside prep pcomp noun amod : "+val
                                if self.stemmer.stem(val) not in self.blacklist_attr:
                                    asked_attr_list.append(val)
                            if verb_child.text.lower() not in val.lower():
                                prep_val = ""
                                prep_val = self.getPrep(verb_child)
                                if prep_val and self.stemmer.stem(prep_val) not in self.blacklist_attr and prep_val not in self.country_list :
                                    prep_val = re.sub("\s+", " ", prep_val.strip())
                                    if self.stemmer.stem(prep_val.strip().lower()) not in asked_attr_list:
                                        asked_attr_list.append(prep_val)
                                else:
                                    if self.stemmer.stem(verb_child.text) not in asked_attr_list:
                                        asked_attr_list.append(verb_child.text)
                                # asked_attr_list.append(verb_child.text)
        except Exception as e:
            print "Error in check prep adp : ", e
            print traceback.format_exc()
        return asked_attr_list

    # def checkCcompVbz(self, word):  #yn
    #     try:
    #         asked_attr_list = []
    #         if word.dep_ == "ccomp" and word.tag_ in ["VBZ"] and word.text not in self.blacklist_attr:
    #             asked_attr_list.extend(self.checkVerb(word, "dobj"))
    #     except Exception as e:
    #         print "\n Error in check ccomp vbz : ", e
    #         print traceback.format_exc()
    #     return asked_attr_list

    # def checkAdvclVb(self, word): #yn
    #     try:
    #         asked_attr_list = []
    #         if word.dep_ == "advcl" and word.tag_ in ["VB"] and word.text not in self.blacklist_attr:
    #              asked_attr_list.append(word.text)
    #     except Exception as e:
    #         print "\n Error in check checkAdvclVb : ", e
    #         print traceback.format_exc()
    #     return asked_attr_list

    def checkCcomp(self, word):
        try:
            val = ""
            asked_attr_list = []
            if word.dep_ == "ccomp" and word.tag_ in ["VBG"] and word.text not in self.blacklist_attr:
                print "\n inside ccomp : ",
                asked_attr_list = self.checkVerb(word, "dobj")
        except Exception as e:
            print "\n Error in check ccomp verb : ", e
            print traceback.format_exc()
        return asked_attr_list

    def checkDobj(self, word):
        try:
            asked_attr_list = []
            # tval = ""
            # tcompound = ""
            if word.dep_ == "dobj" and word.tag_ in ["NNS", "NN", "NNP"]:
                # or word.dep == oprd
            #     print "\n inside dobj : ", word.text
            #     for child in word.subtree:
            #         if child.text != word.text:
            #             tval += " " + child.text
            #
            # tval = re.sub("\s+", " ", tval.strip())
            # if tval:
            #     asked_attr_list.append(tval)
                # print "???????????? : ", word.text,
                if not asked_attr_list:
                    conj_nn = self.getConjForNoun(word)
                    if conj_nn:
                        comp_nn = self.getCompound(conj_nn)
                        if comp_nn and self.stemmer.stem(comp_nn) not in self.blacklist_attr:
                            print "\n inside conj compound"
                            asked_attr_list.append(comp_nn)
                            # break
                        elif self.stemmer.stem(conj_nn.text) not in self.blacklist_attr:
                            print "\n inside conj"
                            asked_attr_list.append(conj_nn.text)
                            # break
                    print "1"*5,asked_attr_list
                    comp_nn = self.getCompound(word)

                    if comp_nn and self.stemmer.stem(comp_nn) not in self.blacklist_attr:
                        print "\n inside compound"
                        asked_attr_list.append(comp_nn)
                    print "2"*5,asked_attr_list
                        # break
                    # if word.text not in self.blacklist_attr and word.text in self.allowed_noun_for_prep:
            #major        # if self.stemmer.stem(word.text) not in self.blacklist_attr:
                    print "\n inside dobj noun : "
                    prep_val = ""
                    prep_val = self.getPrep(word)
                    if prep_val:
                        print "\n inside dobj prep"
                        prep_val = re.sub("\s+", " ", prep_val.strip())
                        if self.stemmer.stem(prep_val.strip().lower()) not in asked_attr_list:
                            asked_attr_list.append(prep_val)
                #------
                    print "3"*5,asked_attr_list
                    if not asked_attr_list and self.stemmer.stem(word.text) not in self.blacklist_attr:
                        asked_attr_list.extend(self.getAcl(word))
                    print "4"*5,asked_attr_list
                    # duplicate_flag = True
                    # for attr in asked_attr_list:
                    #     if word.text in attr:
                    #         duplicate_flag = False
                    #
                    # if duplicate_flag:
                    #     prep_val = ""
                    #     prep_val = self.getPrep(word)
                    #     if prep_val:
                    #         prep_val = re.sub("\s+", " ", prep_val.strip())
                    #         if prep_val.strip().lower() not in asked_attr_list:
                    #             asked_attr_list.append(prep_val)
                    #     else:
                    #         asked_attr_list.append(word.text)

                    # if not asked_attr_list and word.text not in self.blacklist_attr:
                        # print "\n <<<----------->>>", word.text
                        # asked_attr_list.append(word.text)

        except Exception as e:
            print "\n Error in check dobj noun : ", e
            print traceback.format_exc()
        return asked_attr_list


    def checkVerb(self, word, relation):
        try:
            asked_attr_list = []
            for verb_child in word.children:
                asked_attr_list = self.call_check_relation[relation](verb_child)
                if asked_attr_list:
                    break
        except Exception as e:
            print "\n Error in check Verb : ", e
            print traceback.format_exc()
        return asked_attr_list

    def checkNoun(self, word, relation):
        try:
            check_flag = False
            asked_attr_list = []
            for child in word.children:
                check_flag = self.call_check_relation[relation](child)
                if check_flag:
                    conj_nn = self.getConjForNoun(word)
                    if conj_nn:
                        comp_nn = self.getCompound(conj_nn)
                        if comp_nn and self.stemmer.stem(comp_nn) not in self.blacklist_attr:
                            asked_attr_list.append(comp_nn)
                        elif self.stemmer.stem(conj_nn.text) not in self.blacklist_attr:
                            asked_attr_list.append(conj_nn.text)
                    comp_nn = self.getCompound(word)
                    if comp_nn and self.stemmer.stem(comp_nn) not in self.blacklist_attr:
                        asked_attr_list.append(comp_nn)
                    if self.stemmer.stem(word.text) not in self.blacklist_attr:
                        asked_attr_list.append(word.text)
                    break
        except Exception as e:
            print "\n Error in check noun : ", e
            print traceback.format_exc()
        return asked_attr_list

    def removeBlacklistElements(self, asked_attr_list):
        try:
            tmp_asked_attr_list = []
            for word in asked_attr_list:
                if self.stemmer.stem(word) not in self.blacklist_attr:
                    tmp_asked_attr_list.append(word)
            asked_attr_list = tmp_asked_attr_list
        except Exception as e:
            print "\n Error in removeBlacklistElements : ", e
        return asked_attr_list

    def checkTellRules(self, doc):
        try :
            # tmp_asked_attr_list = []
            val = ""
            asked_attr_list = []
            if not asked_attr_list:
                for word in doc:
                    if word.tag_ in ["VB"]:
                        print "verb VB dobj : ", word.text
                        asked_attr_list = self.checkVerb(word, "dobj")
                        if asked_attr_list:
                            asked_attr_list = self.removeBlacklistElements(asked_attr_list)
                            break

            if not asked_attr_list:
                for word in doc:
                    if word .tag_ in ["VB"]:
                        print "verb VB prep : ", word.text
                        asked_attr_list = self.checkVerb(word, "prep")
                        if asked_attr_list:
                            asked_attr_list = self.removeBlacklistElements(asked_attr_list)
                            break

            if not asked_attr_list:
                for word in doc:
                    if word.tag_ in ["VB"]:
                        print "verb VB ccomp : ", word.text
                        asked_attr_list = self.checkVerb(word, "ccomp")
                        if asked_attr_list:
                            asked_attr_list = self.removeBlacklistElements(asked_attr_list)
                            break

            if not asked_attr_list:
                for word in doc:
                    if word.tag_ in ["NN", "NNS", "NNP"]:
                        print "\n noun : ", word.text
                        asked_attr_list = self.checkNoun(word, "compoundnn")
                        if asked_attr_list:
                            asked_attr_list = self.removeBlacklistElements(asked_attr_list)
                            break

            if not asked_attr_list:
                for word in reversed(doc):
                    if word.tag_ in ["IN"] and word.dep_ == "prep":
                        print "\n prep : ", word.text
                        val = self.getPobj(word)
                        if val:
                            asked_attr_list.append(val)
                        if asked_attr_list:
                            asked_attr_list = self.removeBlacklistElements(asked_attr_list)
                            break

            # if not asked_attr_list:   #yn
            #     for word in doc[1:]:
            #         if word.tag_ in ["VBG"]:
            #             print "\n verb VBG : ", word.text
            #             asked_attr_list = self.checkVerb(word, "advclvb")

            # if not asked_attr_list:   #yn
            #     word = doc[0]
            #     if word.tag_ in ["VBZ"]:
            #         print "\n verb VBZ : ", word.text
            #         asked_attr_list = self.checkVerb(word, "ccompvbz") #does

            # if tmp_asked_attr_list:
            #     asked_attr_list.extend(tmp_asked_attr_list)
        except Exception as e:
            print "\n Error in checkWhRules : ", e
            print traceback.format_exc()
        return asked_attr_list

    def removeStopwords(self, sentence):
        try:
            for stop_word in self.stop_words_list:
                if sentence.startswith(stop_word):
                    sentence.lstrip(stop_word)
                if sentence.endswith(stop_word):
                    sentence.rstrip(stop_word)
        except Exception as e:
            print "\n Error in removeStopwords : ", traceback.format_exc()
        return sentence

    def checkVerbExist(self, doc):
        try:
            flag = False
            for word in doc:

                if word.text not in ["swot"] and word.pos == VERB:
                    flag = True
                    break
        except Exception as e:
            print "\n Error in checkVerbExist : ", traceback.format_exc()
        return flag

    def noVerbHandler(self, doc):
        try:
            val = ""
            for word in doc:
                if word.tag_ in ["IN"] and word.dep_ == "prep":
                    val = self.getPobj(word)
        except Exception as e:
            print "\n Error in noVerbHandler : ", traceback.format_exc()
        return val

    def main(self, json_data):
        try:
            val = ""
            verb_flag = True
            asked_attr_list = []
            tmp_asked_attr_list = []
            # json_data = json.loads(gearman_job.data)
            query = json_data['sentence'].lower().strip()
            print query
            doc = json_data["doc"]
            # doc = self.nlp(query)
            if json_data["isquestion"]:
                print "\n call check tell Rules"
                asked_attr_list = self.checkTellRules(doc)
            else:
                print "\n call checkVerbExist"
                verb_flag = self.checkVerbExist(doc)
                if not verb_flag:
                    print "\n call noVerbHandler"
                    val = self.noVerbHandler(doc)
                    if val:
                        asked_attr_list.append(val)
            asked_attr_list = map(lambda x : re.sub("\s+", " ", x.strip().lower()), asked_attr_list)
            # asked_attr_list = map(lambda x : self.removeStopwords(x), asked_attr_list)
            # for word in asked_attr_list:
            #     if self.stemmer.stem(word) not in self.blacklist_attr:
            #         tmp_asked_attr_list.append(word)
            asked_attr_list = self.removeBlacklistElements(asked_attr_list)
            # if len(asked_attr_list) > 1:
            #     asked_attr_list = []
            print asked_attr_list
            print "*"*50
        except Exception as e:
            print "\n Error in main : ", e
            print traceback.format_exc()
        return {"focus_word" : asked_attr_list}

# if __name__ == "__main__":
#     TellSpecificWorker().gearman_worker.work()
#"dobj_noun","prep_adp","pcomp_noun","attr_noun","nsubj_noun","ccomp_verb","pobj_noun","pobj_verb","pcomp_verb"
