import gearman
import json
import spacy
from spacy.symbols import *
import re
import traceback

class TellSpecificWorker(object):

    def __init__(self):
        print "\n Loading spacy...."
        self.gearman_worker = gearman.GearmanWorker(["localhost:4730"])
        self.gearman_worker.register_task("yn_worker", self.main)
        self.nlp = spacy.load('en')
        self.call_check_relation = {"nsubjvbp" : self.checkNsubjVbp,"ccompvbz" : self.checkCcompVbz, "dobj" : self.checkDobj,
        "nsubjvbz": self.checkNsubjVbz, "advclvb" : self.checkAdvclVb}
        # ,  "prep" : self.checkPrep, "ccomp" : self.checkCcomp
        # "compoundnn" : self.checkComoundForNoun}
        # "ccompvbz" : self.checkCcompVbz}# #yn
        self.blacklist_attr = []
        self.allowed_verb = []
        self.allowed_noun_for_prep = ["details", "detail", "detailed", "something", "specification", "specifications"]

    def getConjForNoun(self, word):
        try:
            val = ""
            for child in word.children:
                if child.dep_ == "conj" and child.tag_ in ["NNS", "NN"]:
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
    def checkNsubj(self, word):
        try:
            asked_attr_list = []
            possible_tags = ["NNS", "NN"]
            if word.dep_ == "nsubj" and word.tag_ in possible_tags and word.text not in self.blacklist_attr:
                print "\n inside Nsubj : ", word.text
                # if not asked_attr_list:
                    # asked_attr_list.append(" ".join([child.text for child in word.subtree]))

                if not asked_attr_list:
                    conj_nn = self.getConjForNoun(word)
                    if conj_nn:
                        print "\n conj_nn ???????", conj_nn
                        comp_nn = self.getCompound(conj_nn)
                        if comp_nn and comp_nn not in self.blacklist_attr:
                            print "\n comp_nn ???????", comp_nn
                            asked_attr_list.append(comp_nn)
                        elif conj_nn.text not in self.blacklist_attr:
                            print "\n conj_nn.text ???????", conj_nn.text
                            asked_attr_list.append(conj_nn.text)
                    comp_nn = self.getCompound(word)
                    if comp_nn and comp_nn not in self.blacklist_attr:
                        print "\n ??????? comp_nn ", comp_nn
                        asked_attr_list.append(comp_nn)
                    else:
                        asked_attr_list.append(word.text)

                if not asked_attr_list:
                    print "\n call getprep for : ", word.text
                    if word.text in self.allowed_noun_for_prep:
                        val = self.getPrep(word)
                        if val and val != word.text:
                            print "\n inside Nsubj prep : "+val
                            asked_attr_list.append(val)

                if not asked_attr_list:
                    print "\n call getAmod for : ", word.text
                    val = self.getAmod(word)
                    if val and val != word.text:
                        print "\n inside Nsubj amod : "+val
                        asked_attr_list.append(val)

                # if not asked_attr_list:
                #     print "\n call getcompound for : ", word.text
                #     val = self.getCompound(word)
                #
                #     if val and val != word.text:
                #         print "\n inside Nsubj compound : "+val
                #         asked_attr_list.append(val)

                if not asked_attr_list:
                    print "\n word.text : ", word.text
                    asked_attr_list.append(word.text)
        except Exception as e:
            print "\n Error in checkNsubj : ", e
            print traceback.format_exc()
        return asked_attr_list

    def getPobj(self, word):
        try:
            rval = ""
            lval = ""
            val = ""
            rights = False
            lefts = False
            for child in word.lefts:
                if child.dep_ == "pobj" and child.tag_ in ["NNS", "NN"]:
                    lefts = True
                    tval = ""
                    # prep_val = ""
                    # prep_val = self.getPrep(child)
                    # if prep_val:
                    #     prep_val = re.sub("\s+", " ", prep_val.strip())
                    #     tval = prep_val
                    # else:
                    tval = self.getCompound(child)
                    if tval:
                        lval += " " + tval
                    else:
                        lval += " " + child.text

            for child in word.rights:
                if child.dep_ == "pobj" and child.tag_ in ["NNS", "NN"]:
                    rights = True
                    tval = ""
                    # prep_val = ""
                    # prep_val = self.getPrep(child)
                    # if prep_val:
                    #     prep_val = re.sub("\s+", " ", prep_val.strip())
                    #     tval = prep_val
                    # else:
                    tval = self.getCompound(child)
                    if tval:
                        rval = tval + " " + rval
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
                val = lval + " " + word.text + " " + rval
            if lefts and not rights:
                val = lval + " " + word.text
            if rights and not lefts:
                val = word.text + " " + rval
            val = re.sub("\s+", " ", val.strip().lower())
        except Exception as e:
            print "\n Error in get prep pobj : ", e
            print traceback.format_exc()
        return val

    def getCompound(self, word):
        try:
            rval = ""
            lval = ""
            val = ""
            rights = False
            lefts = False
            prep_val = ""
            if word.text in self.allowed_noun_for_prep:
                prep_val = self.getPrep(word)
                print "inside compound : ", word.text, prep_val

                if prep_val and prep_val != word.text:
                # prep_val = verb_child.text + " " + prep_val
                    val = prep_val

            if not val:

                for child in word.lefts:
                    if child.dep_ == "compound" and child.tag_ in ["NNS", "NN"]:
                        lefts = True
                        lval += " " + child.text
                            # asked_attr_list.append(child.text)
                    if child.dep_ == "compound" and child.pos == ADJ:
                        lval += " " + child.text
                    if child.dep_ == "amod" and child.tag_ in ["JJ", "JJS"]:
                        lval += " " + child.text
                for child in word.rights:
                    if child.dep_ == "compound" and child.tag_ in ["NNS", "NN"]:
                        rights = True
                        print "inside compound : ", word.text
                        rval = child.text + " " + rval
                    if child.dep_ == "compound" and child.pos == ADJ:
                        rval = child.text + " " + rval
                    if child.dep_ == "amod" and child.tag_ in ["JJ", "JJS"]:
                        rval = child.text + " " + rval
                if lefts and rights:
                    val = lval + " " + word.text + " " + rval
                if lefts and not rights:
                    val = lval + " " + word.text
                if rights and not lefts:
                    val = word.text + " " + rval
            val = re.sub("\s+", " ", val.strip().lower())
        except Exception as e:
            print "\n Error in get Compound : ", e
            print traceback.format_exc()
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
                        if verb_child.dep_ == "dobj" and verb_child.tag_ in ["NN", "NNS"]:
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
                    if verb_child.dep_ == "pobj" and verb_child.tag_ in ["NN", "NNS"]:
                        print "\n inside pobj : "
                        conj_nn = self.getConjForNoun(verb_child)
                        if conj_nn:
                            comp_nn = self.getCompound(conj_nn)
                            if comp_nn and comp_nn not in self.blacklist_attr:
                                asked_attr_list.append(comp_nn)
                            elif conj_nn.text not in self.blacklist_attr:
                                asked_attr_list.append(conj_nn.text)
                        comp_nn = self.getCompound(verb_child)
                        if comp_nn and comp_nn not in self.blacklist_attr:
                            asked_attr_list.append(comp_nn)
                        elif verb_child.text not in self.blacklist_attr:
                            val = self.getAmod(verb_child)
                            if val and val != verb_child.text:
                                print "\n inside prep pcomp noun amod : "+val
                                asked_attr_list.append(val)
                            if verb_child.text.lower() not in val.lower():
                                prep_val = ""
                                prep_val = self.getPrep(verb_child)
                                if prep_val:
                                    prep_val = re.sub("\s+", " ", prep_val.strip())
                                    if prep_val.strip().lower() not in asked_attr_list:
                                        asked_attr_list.append(prep_val)
                                else:
                                    asked_attr_list.append(verb_child.text)
                                # asked_attr_list.append(verb_child.text)
        except Exception as e:
            print "Error in check prep adp : ", e
            print traceback.format_exc()
        return asked_attr_list

    def checkCcompVbz(self, word):  #yn
        try:
            asked_attr_list = []
            if word.dep_ == "ccomp" and word.tag_ in ["VBZ"] and word.text not in self.blacklist_attr:
                asked_attr_list.extend(self.checkVerb(word, "dobj"))
        except Exception as e:
            print "\n Error in check ccomp vbz : ", e
            print traceback.format_exc()
        return asked_attr_list

    def checkAdvclVb(self, word): #yn
        try:
            asked_attr_list = []
            if word.dep_ == "advcl" and word.tag_ in ["VB"] and word.text not in self.blacklist_attr:
                 asked_attr_list.append(word.text)
        except Exception as e:
            print "\n Error in check checkAdvclVb : ", e
            print traceback.format_exc()
        return asked_attr_list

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

            if word.dep_ == "dobj" and word.tag_ in ["NNS", "NN"]:
                # or word.dep == oprd
                print "\n inside dobj : ", word.text
                # for verb_child in word.children:
                #     if verb_child.dep_ == "amod" and verb_child.pos == VERB and verb_child.text not in self.blacklist_attr:
                #         asked_attr_list.append(verb_child.text)
                #         print "\n inside amod :"
                #         break
                if not asked_attr_list:
                    conj_nn = self.getConjForNoun(word)
                    if conj_nn:
                        comp_nn = self.getCompound(conj_nn)
                        if comp_nn and comp_nn not in self.blacklist_attr:
                            print "\n inside conj compound"
                            asked_attr_list.append(comp_nn)
                            # break
                        elif conj_nn.text not in self.blacklist_attr:
                            print "\n inside conj"
                            asked_attr_list.append(conj_nn.text)
                            # break
                    comp_nn = self.getCompound(word)
                    if comp_nn and comp_nn not in self.blacklist_attr:
                        print "\n inside compound"
                        asked_attr_list.append(comp_nn)
                        # break
                    if word.text not in self.blacklist_attr and word.text in self.allowed_noun_for_prep:
                        print "\n inside dobj noun : "
                        prep_val = ""
                        prep_val = self.getPrep(word)
                        if prep_val:
                            prep_val = re.sub("\s+", " ", prep_val.strip())
                            if prep_val.strip().lower() not in asked_attr_list:
                                asked_attr_list.append(prep_val)

                    if not asked_attr_list and word.text not in self.blacklist_attr:
                        asked_attr_list.extend(self.getAcl(word))

                    duplicate_flag = True
                    for attr in asked_attr_list:
                        if word.text in attr:
                            duplicate_flag = False

                    if duplicate_flag:
                        prep_val = ""
                        prep_val = self.getPrep(word)
                        if prep_val:
                            prep_val = re.sub("\s+", " ", prep_val.strip())
                            if prep_val.strip().lower() not in asked_attr_list:
                                asked_attr_list.append(prep_val)
                        else:
                            asked_attr_list.append(word.text)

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
            for verb_child in word.lefts:
                asked_attr_list = self.call_check_relation[relation](verb_child)
                if asked_attr_list:
                    if word.text not in ["is", "are", "going"]:
                        asked_attr_list.append(word.text)
                    break

            if not asked_attr_list:
                for verb_child in word.rights:
                    asked_attr_list = self.call_check_relation[relation](verb_child)
                    if word.text not in ["is", "are", "going"]:
                        asked_attr_list.append(word.text)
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
                        if comp_nn and comp_nn not in self.blacklist_attr:
                            asked_attr_list.append(comp_nn)
                        elif conj_nn.text not in self.blacklist_attr:
                            asked_attr_list.append(conj_nn.text)
                    comp_nn = self.getCompound(word)
                    if comp_nn and comp_nn not in self.blacklist_attr:
                        asked_attr_list.append(comp_nn)
                    if word.text not in self.blacklist_attr:
                        asked_attr_list.append(word.text)
                    break
        except Exception as e:
            print "\n Error in check noun : ", e
            print traceback.format_exc()
        return asked_attr_list

    def checkNsubjVbp(self, word):
        try:
            asked_attr_list = []
            if word.dep_ == "nsubj" and word.tag_ in ["NNS", "NN"]:
                print "\n inside nsubj : ", word.text
                # for verb_child in word.children:
                #     if verb_child.dep_ == "amod" and verb_child.pos == VERB and verb_child.text not in self.blacklist_attr:
                #         asked_attr_list.append(verb_child.text)
                #         print "\n inside amod :"
                #         break
                if not asked_attr_list:
                    conj_nn = self.getConjForNoun(word)
                    if conj_nn:
                        comp_nn = self.getCompound(conj_nn)
                        if comp_nn and comp_nn not in self.blacklist_attr:
                            print "\n inside nsubj conj compound"
                            asked_attr_list.append(comp_nn)
                            # break
                        elif conj_nn.text not in self.blacklist_attr:
                            print "\n inside nsubj conj"
                            asked_attr_list.append(conj_nn.text)
                            # break
                    comp_nn = self.getCompound(word)
                    if comp_nn and comp_nn not in self.blacklist_attr:
                        print "\n inside nsubj compound"
                        asked_attr_list.append(comp_nn)
                        # break
                    if word.text not in self.blacklist_attr and word.text in self.allowed_noun_for_prep:
                        print "\n inside nsubj noun : "
                        prep_val = ""
                        prep_val = self.getPrep(word)
                        if prep_val:
                            prep_val = re.sub("\s+", " ", prep_val.strip())
                            if prep_val.strip().lower() not in asked_attr_list:
                                asked_attr_list.append(prep_val)

                    if not asked_attr_list and word.text not in self.blacklist_attr:
                        asked_attr_list.extend(self.getAcl(word))

                    duplicate_flag = True
                    for attr in asked_attr_list:
                        if word.text in attr:
                            duplicate_flag = False

                    if duplicate_flag:
                        prep_val = ""
                        prep_val = self.getPrep(word)
                        if prep_val:
                            prep_val = re.sub("\s+", " ", prep_val.strip())
                            if prep_val.strip().lower() not in asked_attr_list:
                                asked_attr_list.append(prep_val)
                        else:
                            asked_attr_list.append(word.text)
        except Exception as e:
            print "\n Error in checkNsubj : ", e
            print traceback.format_exc()
        return asked_attr_list

    def getAcl(self, word):
        try:
            possible_tags = ["VBN"]
            asked_attr_list = []
            tval = ""
            for child in word.children:
                if child.dep_ == "acl" and child.tag_ in possible_tags:
                    asked_attr_list.append(child.text)
        except Exception as e:
            print "\n Error in getAcl : ", e
            print traceback.format_exc()
        return asked_attr_list

    def checkNsubjVbz(self, word):
        try:
            asked_attr_list = []
            if word.dep_ == "nsubj" and word.tag_ in ["NNS", "NN"]:
                print "\n inside nsubj : ", word.text
                # for verb_child in word.children:
                #     if verb_child.dep_ == "amod" and verb_child.pos == VERB and verb_child.text not in self.blacklist_attr:
                #         asked_attr_list.append(verb_child.text)
                #         print "\n inside amod :"
                #         break
                if not asked_attr_list:
                    conj_nn = self.getConjForNoun(word)
                    if conj_nn:
                        comp_nn = self.getCompound(conj_nn)
                        if comp_nn and comp_nn not in self.blacklist_attr:
                            print "\n inside nsubj conj compound"
                            asked_attr_list.append(comp_nn)
                            # break
                        elif conj_nn.text not in self.blacklist_attr:
                            print "\n inside nsubj conj"
                            asked_attr_list.append(conj_nn.text)
                            # break
                    comp_nn = self.getCompound(word)
                    if comp_nn and comp_nn not in self.blacklist_attr:
                        print "\n inside nsubj compound"
                        asked_attr_list.append(comp_nn)
                        # break
                    if word.text not in self.blacklist_attr and word.text in self.allowed_noun_for_prep:
                        print "\n inside nsubj noun : "
                        prep_val = ""
                        prep_val = self.getPrep(word)
                        if prep_val:
                            prep_val = re.sub("\s+", " ", prep_val.strip())
                            if prep_val.strip().lower() not in asked_attr_list:
                                asked_attr_list.append(prep_val)

                    if not asked_attr_list and word.text not in self.blacklist_attr:
                        asked_attr_list.extend(self.getAcl(word))

                    duplicate_flag = True
                    for attr in asked_attr_list:
                        if word.text in attr:
                            duplicate_flag = False

                    if duplicate_flag:
                        prep_val = ""
                        prep_val = self.getPrep(word)
                        if prep_val:
                            prep_val = re.sub("\s+", " ", prep_val.strip())
                            if prep_val.strip().lower() not in asked_attr_list:
                                asked_attr_list.append(prep_val)
                        else:
                            asked_attr_list.append(word.text)
        except Exception as e:
            print "\n Error in checkNsubj : ", e
            print traceback.format_exc()
        return asked_attr_list


    def checkAttr(self, word):
        try:
            asked_attr_list = []
            possible_tags = ["NNS", "NN"]
            if word.dep_ == "attr" and word.tag_ in possible_tags and word.text not in self.blacklist_attr:
                print "\n inside attr : ", word.text
                conj_nn = self.getConjForNoun(word)
                if conj_nn:
                    comp_nn = self.getCompound(conj_nn)
                    if comp_nn and comp_nn not in self.blacklist_attr:
                        print "\n inside conj compound"
                        asked_attr_list.append(comp_nn)
                    elif conj_nn.text not in self.blacklist_attr:
                        print "\n inside conj"
                        asked_attr_list.append(conj_nn.text)
                comp_nn = self.getCompound(word)
                if comp_nn and comp_nn not in self.blacklist_attr:
                    print "\n inside compound"
                    asked_attr_list.append(comp_nn)
                if not asked_attr_list and word.text not in self.blacklist_attr:
                    val = self.getAmod(word)
                    if val:
                        asked_attr_list.append(val)
                    if word.text.lower() not in val.lower():
                        asked_attr_list.append(word.text)
        except Exception as e:
            print "\n Error in checkAttr : ", e
            print traceback.format_exc()
        return asked_attr_list

    def checkYnRules(self, doc, query):
        try :
            tmp_asked_attr_list = []
            asked_attr_list = []

            # if doc[0].text in ["can", "could", "would", "will", "are", "is", "do", "does"]:
            flag = False
            for word in doc[1:]:
                if word.tag_ in ["VBP", "VB", "VBG"] and word.dep_ in ["ROOT"]:
                    for lchild in word.lefts:
                        if lchild.tag_ in ["MD", "VBP"] and lchild.dep_ == "aux":
                            for child in word.children:
                                if child.tag_ in ["NN", "NNS"] and child.dep_ == "nsubj":
                                    print "\n inside aux nsubj : "
                                    asked_attr_list.extend(self.checkNsubj(child))
                                    asked_attr_list.append(word.text)
                                    if asked_attr_list:
                                        flag = True
                                if child.tag_ in ["NN", "NNS"] and child.dep_ == "dobj":
                                    print "\n inside aux dobj : "
                                    asked_attr_list.extend(self.checkDobj(child))
                                    if asked_attr_list:
                                        flag = True
                                if child.tag_ in ["IN"] and child.dep_ == "prep":
                                    print "\n inside aux prep : "
                                    asked_attr_list.extend(self.checkPrep(child))
                                    asked_attr_list.append(word.text)
                                    if asked_attr_list:
                                        flag = True
                                if child.tag_ in ["VB"] and child.dep_ == "xcomp":
                                    print "\n inside aux xcomp : "
                                    for xcomp_child in child.children:
                                        if xcomp_child.tag_ in ["NN", "NNS"] and xcomp_child.dep_ == "dobj":
                                            asked_attr_list.append(child.text)
                                            asked_attr_list.extend(self.checkDobj(xcomp_child))
                                            if asked_attr_list:
                                                flag = True
                                                break
                                if flag:
                                    break
                        if flag:
                            break
                    if flag:
                        break


            if doc[0].text in ["do", "does"] and doc[0].tag_ in ["VBZ"] and doc[0].dep_ == "ROOT" and not asked_attr_list:
                flag = False
                for rchild in doc[0].rights:
                    if rchild.tag_ in ["VBZ"] and rchild.dep_ == "ccomp":
                        relation_priority_que = ["dobj"]
                        for relation in relation_priority_que:
                            for child in rchild.children:
                                if child.dep_ == relation and child.tag_ in ["NN", "NNS"]:
                                    print "\n inside ccomp dobj : "
                                    asked_attr_list.extend(self.checkDobj(child))
                                    if asked_attr_list:
                                        flag = True
                                        break
                            if flag:
                                break
                        if flag:
                            break

            if doc[0].text in ["is", "are"] and doc[0].dep_ == "ROOT" and doc[0].tag_ in ["VBZ", "VBP"] and not asked_attr_list:
                flag = False
                for child in doc[0].children:
                    if child.tag_ in ["NN", "NNS", "CD"] and child.dep_ in ["nsubj", "pobj", "attr"]:
                        for nn_child in child.children:
                            if nn_child.tag_ in ["DT"] and nn_child.dep_ == "det" and nn_child.text in ["any"] and child.dep_ == "pobj":
                                asked_attr_list.append(child.text)
                            if nn_child.tag_ in ["VBG"] and nn_child.dep_ == "acl":
                                for vbg_child in nn_child.children:
                                    if vbg_child.tag_ in ["VB"] and vbg_child.dep_ == "advcl":
                                        print "\n inside nsubj,pobj,attr acl advcl: "
                                        asked_attr_list.append(vbg_child.text)
                                        asked_attr_list.extend(self.checkAttr(child))
                                        if asked_attr_list:
                                            flag = True
                                            break
                            if nn_child.tag_ in ["VBN"] and nn_child.dep_ == "acl":
                                print "\n inside nsubj,pobj,attr acl : "
                                asked_attr_list.append(child.text)
                                asked_attr_list.append(nn_child.text)
                                if asked_attr_list:
                                    flag = True
                            if nn_child.tag_ in ["JJ"] and nn_child.dep_ == "amod":
                                for jj_child in nn_child.children:
                                    if jj_child.tag_ in  ["IN"] and jj_child.dep_ == "prep":
                                        print "\n inside nsubj,pobj,attr amod prep: "
                                        asked_attr_list.extend(self.checkPrep(jj_child))
                                        asked_attr_list.append(jj_child.text)
                                        asked_attr_list.append(nn_child.text)
                                        asked_attr_list.append(child.text)
                                        if asked_attr_list:
                                            flag = True
                                            break
                            if flag:
                                break
                        if flag:
                            break



                #     if word.tag_ in ["VBZ"] and word.dep_ in ["ccomp"]:
                #         vbz_relation_priority_que = ["dobj"]
                #         for relation in vbz_relation_priority_que:
                #             asked_attr_list = self.checkVerb(word, relation)
                #             if asked_attr_list:
                #                 break
                #
                # for word in doc:
                #     if word.tag_ in ["VBZ"] and word.dep_ in ["ROOT"]:
                #         vbz_relation_priority_que = ["nsubj_acl"]
                #         for relation in vbz_relation_priority_que:
                #             asked_attr_list = self.checkVerb(word, relation)
                #             if asked_attr_list:
                #                 break


            # if doc[0].text in ["can", "could", "would", "will"]:  #can make more accurate
            #     for word in doc[1:]:
            #         if word.tag_ in ["VBP"]:
            #             asked_attr_list = self.checkVerb(word, "nsubjvbp")
            #             if asked_attr_list:
            #                 break
            #
            # if not asked_attr_list and doc[0].tag_ in ["VBZ"]:
            #     print "\n verb VBZ : ", doc[0].text
            #     asked_attr_list = self.checkVerb(doc[0], "ccompvbz") #does
            #     if doc[0].text in asked_attr_list:
            #         asked_attr_list.remove(doc[0].text)
            #
            # if not asked_attr_list and doc[0].text in ["is", "are"] and doc[0].tag_ in ["VBZ", "VBP"]:
            #     print "\n is or are verb VBZ : "
            #     asked_attr_list = self.checkVerb(doc[0], "nsubjvbz")
            #
            # if not asked_attr_list:   #yn
            #     for word in doc[1:]:
            #         if word.tag_ in ["VBG"]:
            #             print "\n verb VBG : ", word.text
            #             asked_attr_list = self.checkVerb(word, "advclvb")
            #             if asked_attr_list:
            #                 for child in doc[0].rights:
            #                     if child.dep_ == "attr" and child.tag_ in ["NN","NNS"]:
            #                         asked_attr_list.append(child.text)
            #                         break
            #                 break

            if tmp_asked_attr_list:
                asked_attr_list.extend(tmp_asked_attr_list)
        except Exception as e:
            print "\n Error in checkYnRules : ", e
            print traceback.format_exc()
        return asked_attr_list

    # def checkYnRules(self, doc, query):
    #     try:
    #         tmp_asked_attr_list = []
    #         asked_attr_list = []
    #         val = ""
    #         pos = ""
    #         count = 0
    #         for word in doc[1:]:
    #             if word.pos_ == "NOUN" or word.pos_ == "VERB":
    #                 if count == 0:
    #                     pos = word.pos_
    #                     count += 1
    #                 val += " " + word.text
    #                 if (word.pos_ == "NOUN" or word.pos_ == "VERB") and word.pos_ != pos:
    #                     break
    #         asked_attr_list.append(val)
    #         # for word in doc[1:]:
    #         #     if word.tag_ in ["NN", "NNS"]:
    #         #         for child in word.children:
    #         #             if child.pos_ in ["VERB"]:
    #         #                 asked_attr_list.append(word.text)
    #         #                 asked_attr_list.append(child.text)
    #         #
    #         # if not asked_attr_list:
    #         #     for word in doc[1:]:
    #         #         if word.pos_ in ["VERB"]:
    #         #             for child in word.children:
    #         #                 if child.pos_ in ["NN", "NNS"]:
    #         #                     asked_attr_list.append(word.text)
    #         #                     asked_attr_list.append(child.text)
    #     except Exception as e:
    #         print "\n Error in checkYnRules : ", e
    #         print traceback.format_exc()
    #     return asked_attr_list

    def main(self, job, gearman_job):
        try:
            asked_attr_list = []
            json_data = json.loads(gearman_job.data)
            query = json_data['sentence'].lower().strip()
            print query
            doc = self.nlp(query)
            asked_attr_list = self.checkYnRules(doc, query)
            asked_attr_list = map(lambda x : re.sub("\s+", " ", x.strip().lower()), asked_attr_list)
            print asked_attr_list
            print "*"*50
        except Exception as e:
            print "\n Error in main : ", e
            print traceback.format_exc()
        return json.dumps({"focus_word" : asked_attr_list})

if __name__ == "__main__":
    TellSpecificWorker().gearman_worker.work()
#"dobj_noun","prep_adp","pcomp_noun","attr_noun","nsubj_noun","ccomp_verb","pobj_noun","pobj_verb","pcomp_verb"
