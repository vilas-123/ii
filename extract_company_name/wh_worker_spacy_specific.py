import gearman
import json
import spacy
from spacy.symbols import *
import re
import traceback
from nltk.stem.porter import *

class WhSpecificWorker(object):

    def __init__(self):
        print "\n Loading spacy...."
        # self.gearman_worker = gearman.GearmanWorker(["localhost:4730"])
        # self.gearman_worker.register_task("wh_worker", self.main)
        # self.nlp = spacy.load('en')
        self.call_check_relation = {"attr" : self.checkAttr, "nsubj" : self.checkNsubj,
        "xcomp" : self.checkXcomp, "dobj" : self.checkDobj, "detnn" : self.checkDetForNoun,
        "depnn" : self.checkDepForNoun, "dobjnn" : self.checkDobjForNoun, "pobj" : self.checkPobj,
        "ccomp" : self.checkCcomp, "advmodadv" : self.checkAdvmodAdv, "advmodnn" : self.checkAdvmodForNoun}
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
        #-------
        self.blacklist_attr.extend(swot_keys)
        self.blacklist_attr.extend(finance_keys)
        self.blacklist_attr.extend(overview_keys)
        self.blacklist_attr.extend(strategy_keys)
        self.blacklist_attr.extend(people_keys)
        self.blacklist_attr.extend(ict_keys)
        #-------
        tmp = [ "reports", "analysis", "information", "results", "strategy", "year", "data", "analytic", "analyse", "details"]
        self.blacklist_attr.extend(tmp)
        self.allowed_verb = ["verify", "suggest"]
        self.allowed_noun_for_prep = ["types", "type", "kind", "terms", "term", "tenure", "tenures", "kinds"]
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
            possible_tags = ["JJ", "JJS"]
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

    def checkNsubj(self, word):
        try:
            asked_attr_list = []
            possible_tags = ["NNS", "NN", "NNP"]
            tmp = ""
            if word.dep_ == "nsubj" and word.tag_ in possible_tags:
                print "\n inside Nsubj : ", word.text
                # if not asked_attr_list:
                    # asked_attr_list.append(" ".join([child.text for child in word.subtree]))
                tmp = self.getPrep(word)
                if tmp and self.stemmer.stem(tmp) not in self.blacklist_attr and tmp not in self.country_list:
                    asked_attr_list.append(tmp)

                if not asked_attr_list:
                    conj_nn = self.getConjForNoun(word)
                    if conj_nn:
                        print "\n conj_nn ???????", conj_nn
                        comp_nn = self.getCompound(conj_nn)
                        if comp_nn and self.stemmer.stem(comp_nn) not in self.blacklist_attr:
                            print "\n comp_nn ???????", comp_nn
                            asked_attr_list.append(comp_nn)
                        elif self.stemmer.stem(conj_nn.text) not in self.blacklist_attr:
                            print "\n conj_nn.text ???????", conj_nn.text
                            asked_attr_list.append(conj_nn.text)
                    comp_nn = self.getCompound(word)
                    if comp_nn and self.stemmer.stem(comp_nn) not in self.blacklist_attr:
                        print "\n ??????? comp_nn ", comp_nn
                        asked_attr_list.append(comp_nn)
                    else:
                        if self.stemmer.stem(word.text) not in self.blacklist_attr:
                            asked_attr_list.append(word.text)

                if not asked_attr_list:
                    print "\n call getprep for : ", word.text
                    # if word.text in self.allowed_noun_for_prep:
                    val = self.getPrep(word)
                    if val and val != word.text and self.stemmer.stem(val) not in self.blacklist_attr and val not in self.country_list:
                        print "\n inside Nsubj prep : "+val
                        asked_attr_list.append(val)
                            # asked_attr_list.append(val)

                if not asked_attr_list:
                    print "\n call getAmod for : ", word.text
                    val = self.getAmod(word)
                    if val and val != word.text and self.stemmer.stem(val) not in self.blacklist_attr and val not in self.country_list:
                        print "\n inside Nsubj amod : "+val
                        asked_attr_list.append(val)

                # if not asked_attr_list:
                #     print "\n call getcompound for : ", word.text
                #     val = self.getCompound(word)
                #
                #     if val and val != word.text:
                #         print "\n inside Nsubj compound : "+val
                #         asked_attr_list.append(val)

                if not asked_attr_list and self.stemmer.stem(word.text) not in self.blacklist_attr:
                    print "\n word.text : ", word.text
                    asked_attr_list.append(word.text)
        except Exception as e:
            print "\n Error in checkNsubj : ", e
            print traceback.format_exc()
        return asked_attr_list

    def checkPobj(self, word):
        try:
            asked_attr_list = []
            if word.dep_ == "pobj" and word.tag_ in ["NN", "NNS", "JJ", "JJS", "NNP"]: #and adp_child.text not in self.blacklist_attr:
                print "\n inside pobj : "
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
                elif self.stemmer.stem(word.text) not in self.blacklist_attr:
                    asked_attr_list.append(word.text)
        except Exception as e:
            print "\n Error in check pobj noun : ", e
            print traceback.format_exc()
        return asked_attr_list

    def checkDobj(self, word):
        try:
            asked_attr_list = []
            tmp = ""
            if word.dep_ == "dobj" and word.tag_ in ["NNS", "NN", "NNP"]:
                # or word.dep == oprd
                print "\n inside dobj : ", word.text
                tmp = self.getPrep(word)
                if tmp and self.stemmer.stem(tmp) not in self.blacklist_attr and tmp not in self.country_list:
                    asked_attr_list.append(tmp)

                # for verb_child in word.children:
                #     if verb_child.dep_ == "amod" and verb_child.pos == VERB and verb_child.text not in self.blacklist_attr:
                #         asked_attr_list.append(verb_child.text)
                #         print "\n inside amod :"
                #         break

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
                    comp_nn = self.getCompound(word)
                    if comp_nn and self.stemmer.stem(comp_nn) not in self.blacklist_attr:
                        print "\n inside compound"
                        asked_attr_list.append(comp_nn)
                        # break
                    # elif word.text not in self.blacklist_attr and word.text in self.allowed_noun_for_prep:
            #-------->    # elif self.stemmer.stem(word.text) not in self.blacklist_attr:
                if not asked_attr_list:
                        print "\n inside verb_child"
                        prep_val = ""
                        prep_val = self.getPrep(word)
                        if prep_val and self.stemmer.stem(prep_val) not in self.blacklist_attr and prep_val not in self.country_list:
                            # prep_val = verb_child.text + " " + prep_val
                            prep_val = re.sub("\s+", " ", prep_val.strip())
                            asked_attr_list.append(prep_val)
                        elif not asked_attr_list and self.stemmer.stem(word.text) not in self.blacklist_attr:
                            asked_attr_list.append(word.text)

        except Exception as e:
            print "\n Error in check dobj noun : ", e
            print traceback.format_exc()
        return asked_attr_list


    def checkAttr(self, word):
        try:
            asked_attr_list = []
            possible_tags = ["NNS", "NN", "NNP"]
            tmp = ""
            if word.dep_ == "attr" and word.tag_ in possible_tags and self.stemmer.stem(word.text) not in self.blacklist_attr:

                print "\n inside attr : ", word.text
                tmp = self.getPrep(word)
                if tmp and self.stemmer.stem(tmp) not in self.blacklist_attr and tmp not in self.country_list:
                    asked_attr_list.append(tmp)

                if not asked_attr_list:
                    conj_nn = self.getConjForNoun(word)
                    if conj_nn:
                        comp_nn = self.getCompound(conj_nn)
                        if comp_nn and self.stemmer.stem(comp_nn) not in self.blacklist_attr:
                            print "\n inside conj compound"
                            asked_attr_list.append(comp_nn)
                        elif self.stemmer.stem(conj_nn.text) not in self.blacklist_attr:
                            print "\n inside conj"
                            asked_attr_list.append(conj_nn.text)
                    comp_nn = self.getCompound(word)
                    if comp_nn and self.stemmer.stem(comp_nn) not in self.blacklist_attr:
                        print "\n inside compound"
                        asked_attr_list.append(comp_nn)
                    if not asked_attr_list and self.stemmer.stem(word.text) not in self.blacklist_attr:
                        val = self.getAmod(word)
                        if val and self.stemmer.stem(val) not in self.blacklist_attr:
                            asked_attr_list.append(val)
                        if word.text.lower() not in val.lower() and self.stemmer.stem(word.text) not in self.blacklist_attr:
                            asked_attr_list.append(word.text)
        except Exception as e:
            print "\n Error in checkAttr : ", e
            print traceback.format_exc()
        return asked_attr_list

    def checkDobjForNoun(self, word):
        try:
            check_flag = False
            if word.tag_ in ["WP"] and word.dep_ == "dobj":
                print "\n inside DobjForNoun : ",word.text
                check_flag = True
        except Exception as e:
            print "\n Error in checkDetForNoun : ", e
            print traceback.format_exc()
        return check_flag

    def checkDepForNoun(self, word):
        try:
            check_flag = False
            print "\n inside checkDepForNoun : ", word.tag_, word.dep_
            if word.tag_ in ["IN"] and word.dep_ == "dep":
                print "\n inside checkDepForNoun : ",word.text
                check_flag = True
        except Exception as e:
            print "\n Error in checkDepForNoun : ", e
            print traceback.format_exc()
        return check_flag

    def checkDetForNoun(self, word):
        try:
            check_flag = False
            if word.tag_ in ["WP", "WDT"] and word.dep_ == "det":
                print "\n inside checkDetForNoun : ",word.text
                check_flag = True
        except Exception as e:
            print "\n Error in checkDetForNoun : ", e
            print traceback.format_exc()
        return check_flag

    def checkCcomp(self, word):
        try:
            asked_attr_list = []
            if word.dep_ == "ccomp" and word.tag_ in ["VBN"] and self.stemmer.stem(word.text) not in self.blacklist_attr:
                print "\n inside ccomp : ", word.text
                asked_attr_list.append(word.text)
        except Exception as e:
            print "\n Error in check xcomp verb : ", e
            print traceback.format_exc()
        return asked_attr_list


    def checkXcomp(self, word):
        try:
            asked_attr_list = []
            if word.dep_ == "xcomp" and word.tag_ in ["VB"] and self.stemmer.stem(word.text) not in self.blacklist_attr:
                print "\n inside xcomp : ", word.text
                asked_attr_list.append(word.text)
        except Exception as e:
            print "\n Error in check xcomp verb : ", e
            print traceback.format_exc()
        return asked_attr_list

    def checkAdvmodAdv(self, word):
        try:
            check_flag = False
            print "\n inside checkAdvmodAdv : ", word.tag_, word.dep_
            if word.tag_ in ["WRB"] and word.dep_ == "advmod":
                print "\n inside checkAdvmodAdv : ",word.text
                check_flag = True
        except Exception as e:
            print "\n Error in checkAdvmodAdv : ", e
            print traceback.format_exc()
        return check_flag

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


    def checkAdp(self, word, relation):
        try:
            print "\n inside check adp : "
            asked_attr_list = []
            for adp_child in word.children:
                asked_attr_list = self.call_check_relation[relation](adp_child)
                if asked_attr_list:
                    break
        except Exception as e:
            print "\n Error in check adp : ", e
            print traceback.format_exc()
        return asked_attr_list

    def checkNoun(self, word, relation):
        try:
            asked_attr_list = []
            check_flag = False
            print "\n inside checkNoun for relation : ", relation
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

    def checkAdvmodForNoun(self, word):
        try:
            check_flag = False
            if word.tag_ in ["WRB"] and word.dep_ == "advmod":
                print "\n inside checkAdvmodForNoun : ",word.text
                check_flag = True
        except Exception as e:
            print "\n Error in checkAdvmodForNoun : ", e
            print traceback.format_exc()
        return check_flag

    def checkVerbNoun(self, word):
        try:
            asked_attr_list = []
            for child in word.lefts:
                if child.dep_ in ["nsubj","dobj"] and child.tag_ in ["WP"] and word.text in self.allowed_verb and child.text in ["who", "what"] and self.stemmer.stem(word.text) not in self.blacklist_attr:
                    asked_attr_list.append(word.text)
        except Exception as e:
            print "\n Error in checkVerbNoun : ", e
            print traceback.format_exc()
        return asked_attr_list

    def checkAdv(self, word, relation):
        try:
            asked_attr_list= []
            check_flag = False
            print "\n inside checkAdv for relation : ", relation
            for child in word.children:
                check_flag = self.call_check_relation[relation](child)
                if check_flag and self.stemmer.stem(word.text) not in self.blacklist_attr:
                    asked_attr_list.append(word.text)
        except Exception as e:
            print "\n Error in checkAdv : ", e
            print traceback.format_exc()
        return asked_attr_list

    # def checkBlacklist(self, word = ""):
    #     try:
    #         if self.stemmer.stem(word) not in self.blacklist_attr:
    #             return word
    #     except Exception as e:
    #         print "\n Error in checkBlacklist : ", e
    #         print traceback.format_exc()
    #     return ""

    def checkWhRules(self, doc):
        try :
            # {"RB" : ["advmodadv"], "VBN" : ["advmodadv"], "VBP" : ["nsubj", "dobj", "attr"],
            # "VB" :  ["dobj", "nsubj", "attr", "xcomp"], "VBZ" : ["nsubj", "dobj", "attr", "xcomp","ccomp"],
            #  "VBN" : ["nsubj", "ccomp"], "NN" : ["dobjnn", "detnn", "depnn", "advmodnn"],
            #  "NNS" : ["dobjnn", "detnn", "depnn", "advmodnn"], "IN" : ["pobj"]}

            tmp_asked_attr_list = []
            # flag = False
            asked_attr_list = []
            kl = []
            # if not asked_attr_list:
            for word in doc:
                if word.tag_ in ["VB"] and not asked_attr_list:
                    print "Root verb VB : ", word.text
                    # vb_relation_priority_que = ["verbnoun"]
                    # for relation in vb_relation_priority_que:
                    tmp_asked_attr_list = self.checkVerbNoun(word)
                    if tmp_asked_attr_list:
                        flag = True
                        break
                    # if tmp_asked_attr_list:
                    #     break

            if not asked_attr_list or tmp_asked_attr_list:
                for word in doc:
                    if word.tag_ in ["RB", "VBN"] and not asked_attr_list:
                        print "\n Check rules RB : ", word.text
                        rb_relation_priority_que = ["advmodadv"]
                        for relation in rb_relation_priority_que:
                            kl = self.checkAdv(word, relation)
                            for w in kl:
                                if w and self.stemmer.stem(w) not in self.blacklist_attr:
                                    asked_attr_list.append(w)
                            # asked_attr_list.extend(self.checkVerb(word, relation))
                            if asked_attr_list:
                                break
                        if asked_attr_list:
                            break

            if not asked_attr_list or tmp_asked_attr_list:
                for word in doc:
                    if word.tag_ in ["VBP"] and not asked_attr_list:
                        print "Root verb VBP : ", word.text
                        vbp_relation_priority_que = ["nsubj", "dobj", "attr"]
                        for relation in vbp_relation_priority_que:
                            kl = self.checkVerb(word, relation)
                            for w in kl:
                                if w and self.stemmer.stem(w) not in self.blacklist_attr:
                                    asked_attr_list.append(w)
                            if asked_attr_list:
                                break
                        if asked_attr_list:
                            break

                    elif word.tag_ in ["VB"] and not asked_attr_list:
                        print "Root verb VB : ", word.text
                        vb_relation_priority_que = ["dobj", "nsubj", "attr", "xcomp"] #
                        for relation in vb_relation_priority_que:
                            kl = self.checkVerb(word, relation)
                            for w in kl:
                                if w and self.stemmer.stem(w) not in self.blacklist_attr:
                                    asked_attr_list.append(w)
                            # asked_attr_list.extend(self.checkVerb(word, relation))
                            if asked_attr_list:
                                break

                    elif word.tag_ in ["VBZ"] and not asked_attr_list:
                        print "Root verb VBZ : ", word.text
                        vbz_relation_priority_que = ["nsubj", "dobj", "attr", "xcomp","ccomp"]
                        for relation in vbz_relation_priority_que:
                            kl = self.checkVerb(word, relation)
                            for w in kl:
                                if w and self.stemmer.stem(w) not in self.blacklist_attr:
                                    asked_attr_list.append(w)
                            # asked_attr_list.extend(self.checkVerb(word, relation))
                            if asked_attr_list:
                                break

                    elif word.tag_ in ["VBN"] and not asked_attr_list:
                        print "Root verb VBN : ", word.text
                        vbn_relation_priority_que = ["nsubj", "ccomp"]
                        for relation in vbn_relation_priority_que:
                            kl = self.checkVerb(word, relation)
                            for w in kl:
                                if w and self.stemmer.stem(w) not in self.blacklist_attr:
                                    asked_attr_list.append(w)
                            # asked_attr_list.extend(self.checkVerb(word, relation))
                            if asked_attr_list:
                                break


            if not asked_attr_list or tmp_asked_attr_list:
                for word in doc:
                    if word.tag_ in ["NN","NNS", "NNP"] and not asked_attr_list:
                        print "\n Check rules Noun : ", word.text
                        nn_relation_priority_que = ["dobjnn", "detnn", "depnn", "advmodnn"]
                        for relation in nn_relation_priority_que:
                            kl = self.checkNoun(word, relation)
                            for w in kl:
                                if w and self.stemmer.stem(w) not in self.blacklist_attr:
                                    asked_attr_list.append(w)
                            # asked_attr_list.extend(self.checkNoun(word, relation))
                            if asked_attr_list:
                                break
                        if asked_attr_list:
                            break


            if not asked_attr_list or tmp_asked_attr_list:
                for word in doc:
                    if word.tag_ in ["IN"] and not asked_attr_list:
                        print "Root preposition IN : ", word.text
                        in_relation_priority_que = ["pobj"]
                        for relation in in_relation_priority_que:
                            kl = self.checkAdp(word, relation)
                            for w in kl:
                                if w and self.stemmer.stem(w) not in self.blacklist_attr:
                                    asked_attr_list.append(w)
                            # asked_attr_list.extend(self.checkAdp(word, relation))
                            if asked_attr_list:
                                break
                        if asked_attr_list:
                            break

            # if tmp_asked_attr_list:
            #     asked_attr_list.extend(tmp_asked_attr_list)
        except Exception as e:
            print "\n Error in checkWhRules : ", e
            print traceback.format_exc()
        return asked_attr_list

    def main(self, json_data):
        try:
            asked_attr_list = []
            doc = json_data["doc"]
            # json_data = json.loads(gearman_job.data)

            query = json_data['sentence'].lower().strip()
            print query
            # doc = self.nlp(query)
            # doc = json_data['sentence']
            asked_attr_list = self.checkWhRules(doc)
            asked_attr_list = map(lambda x : re.sub("\s+", " ", x.strip().lower()), asked_attr_list)
            tmp_asked_attr_list = []
            for word in asked_attr_list:
                if self.stemmer.stem(word) not in self.blacklist_attr:
                    tmp_asked_attr_list.append(word)
            asked_attr_list = tmp_asked_attr_list
            print asked_attr_list
            print "*"*50
            # if len(asked_attr_list) > 1:
            #     asked_attr_list = []
        except Exception as e:
            print "\n Error in main : ", e
            print traceback.format_exc()
        return {"focus_word" : asked_attr_list}

# if __name__ == "__main__":
#     WhSpecificWorker().gearman_worker.work()
#prep,pcomp,dative,acomp
