import os
import re
from copy import deepcopy
import nltk
import json
import subprocess
import time
import pickle
import snowballstemmer
from unidecode import unidecode
import many_stop_words
from nltk import word_tokenize
from gensim import corpora, models, similarities
from gensim.models import Word2Vec
from gensim.models.keyedvectors import KeyedVectors
from gensim.similarities import WmdSimilarity
from collections import Counter
from dump_ngrams import DBQuery
from nltk.stem import PorterStemmer, WordNetLemmatizer
from nltk.corpus import stopwords
import gearman
import traceback
import dill
import random
import base64
from sklearn.feature_extraction.text import CountVectorizer
from bigram import Grams
from socketIO_client import SocketIO
socketIO = SocketIO('localhost', 8054, transports=['websocket'])

class Model(object):
    def __init__(self):
        with open("../worker_name.config","r") as config_file:
            self.worker_name_config = json.load(config_file)
        self.first_init = 0
        self.wnl = WordNetLemmatizer()
        self.min_sent_size = 2
        self.max_num_docs_lsi = 15
        self.max_num_docs_wmd = 15
        self.max_ans_list = 30
        self.num_topics_lsi = 100
        self.small_factor_mul = 30
        super(Model, self).__init__()
        self.randomResp = ["I am sorry pal, unfortunately I did not find any information from my knowledge base.", "That was a tough one. I dont have any thing available.", "Sorry I dont have information available with me."]
        self.gm_worker = gearman.GearmanWorker(['localhost:4730'])
        self.gm_worker.register_task("lsi_wmd_worker_sharepoint", self.getAnswer)
        self.gm_client = gearman.GearmanClient(['localhost:4730'])
        self.db_query = DBQuery()
        self.gm = Grams()
        print("Model init")
        self.build_date = "30_oct_2017"

class Helper(object):
    def __init__(self):
        # self.stop_words = many_stop_words.get_stop_words("en")
        self.stop_words = stopwords.words()
        self.snow_stemmer = snowballstemmer.stemmer('english')
        super(Helper, self).__init__()
        print("Helper init")

    def word_token(self, tokens, lemma=False):
        wordnet = False
        tokens = tokens
        tokens = re.sub(r"([\w].)([\~\!\@\#\$\%\^\&\*\(\)\-\+\[\]\{\}\/\"\'\:\;])([\s\w].)", "\\1 \\2 \\3", tokens)
        tokens = re.sub(r"\s+", " ", tokens)
        if lemma:
            if wordnet:
                return [self.wnl.lemmatize(token) for token in word_tokenize(tokens.lower()) if token not in self.stop_words and token.isalpha()]
            else:
                return [self.snow_stemmer.stemWord(token) for token in tokens.lower().split() if token not in self.stop_words and token.isalpha()]
        else:
            return [token for token in word_tokenize(tokens.lower()) if token not in self.stop_words and token.isalpha()]

    def read_dataset(self, file_name, dont_touch_wmd=False):
        print "FILE_NAME : ",file_name
        dataset = []
        with open(file_name) as o_f:
            data_pkl = dill.load(o_f)
            for d_i, dd_p in enumerate(data_pkl):
                dataset_tmp = []
                for d_p in dd_p:
                    if len(nltk.word_tokenize(d_p.strip())) >= 5:
                        dataset_tmp.append((d_p.strip(), d_i))
                if dataset_tmp:
                    dataset.append(dataset_tmp)
                else:
                    dataset.append([('', d_i)])
            # dataset = o_f.readlines()
            dataset = [(di, re.sub(r"\s+", " ", i.replace("\n",""))) for dii in dataset for i, di in dii]
            # dataset = [(di, d) for di, d in dataset if d.strip()]
            # dataset = list(set(dataset))

        if not dont_touch_wmd:
            dataset_wmd = []
            for di, dtset in dataset:
                dataset_wmd.extend(re.split(r"(?<=[^\d]),", dtset))
            dataset_wmd = list(set(dataset_wmd))
            corpus_wmd = list(map(lambda sent: self.word_token(sent), dataset_wmd))
        corpus_lsi = list(map(lambda sent: self.word_token(sent[1], lemma=True), dataset))
        if not dont_touch_wmd:
            word_corpus = [item for subitem in corpus_wmd for item in subitem]
        if not dont_touch_wmd:
            return (dataset, corpus_wmd, corpus_lsi, word_corpus, dataset_wmd)
        else:
            return (dataset, [], corpus_lsi, [], [])

    def modified_lsi_corpus(self, query_tokens, data_flag):
        new_dataset = []
        new_corpus_lsi = []
        for words in query_tokens:
            for c_i, dset in enumerate(self.all_trained_data[data_flag]["corpus_lsi"]):
                if words in dset and dset not in new_corpus_lsi:
                    new_corpus_lsi.append(dset)
                    new_dataset.append(self.all_trained_data[data_flag]["dataset"][c_i])
        # new_corpus_lsi = list(set(new_corpus_lsi))
        # new_dataset = list(set(new_dataset))
        return (new_dataset, new_corpus_lsi)

class LsiWmd(Helper, Model):
    def __init__(self):
        super(LsiWmd, self).__init__()
        self.model_data = self.load_w2v()
        self.all_trained_data = {}
        self.companies_list = json.load(open("companies_list_" + self.build_date + ".json"))
        self.sharepoint_excel = json.load(open("sharepoint_excel.json"))
        self.companies = [comp_data["companies"] for comp_data in self.companies_list]
        files_stack = [comp_data["corpus"] for comp_data in self.companies_list if os.path.exists(comp_data["corpus"])]
        if os.path.exists("all_trained_data_" + self.build_date + ".pkl"):
            self.all_trained_data = dill.load(open("all_trained_data_" + self.build_date + ".pkl"))
        else:
            for file_name in files_stack:
                self.load_data_set(file_name)
            dill.dump(self.all_trained_data, open("all_trained_data_" + self.build_date + ".pkl", "w"))
        # self.word_counter = dict(Counter(self.all_trained_data["all"]["word_corpus"]))
        print("LsiWmd init")

    def load_data_set(self, file_name):
        if file_name not in self.all_trained_data:
            dataset, corpus_wmd, corpus_lsi, word_corpus, dataset_wmd = self.read_dataset(file_name)
            if len(corpus_lsi) > 10:
                # print("dataset", len(dataset))
                # print("corpus_wmd", len(corpus_wmd))
                # print("corpus_lsi", len(corpus_lsi))
                # print("word_corpus", len(word_corpus))
                # print("dataset_wmd", len(dataset_wmd))
                self.all_trained_data[file_name] = {}
                self.all_trained_data[file_name]["dataset"] = dataset
                self.all_trained_data[file_name]["corpus_wmd"] = corpus_wmd
                self.all_trained_data[file_name]["corpus_lsi"] = corpus_lsi
                self.all_trained_data[file_name]["word_corpus"] = word_corpus
                self.all_trained_data[file_name]["dataset_wmd"] = dataset_wmd
                instance_wmd = self.train_wmd(corpus_wmd)
                self.all_trained_data[file_name]["instance_wmd"] = instance_wmd
                dictionary, lsi, lsi_index = self.train_lsi(file_name, dataset, corpus_lsi)
                self.all_trained_data[file_name]["dictionary"] = dictionary
                self.all_trained_data[file_name]["lsi"] = lsi
                self.all_trained_data[file_name]["lsi_index"] = lsi_index

    def load_w2v(self):
        model = dill.load(open("word2vec_model100000.pkl"))
        self.word2vec_data = model
        # job_request = self.gm_client.submit_job("word2vec_worker", "")
        # if job_request.complete:
        #     # model = dill.loads(job_request.result)
        #     model = dill.load(open("word2vec_model.pkl"))
        # if not os.path.exists('/home/swanand/tensorflow11.3.5/tensorcode/play_embed/play_embed/word2vec/GoogleNews-vectors-negative300.bin.gz'):
        #     raise ValueError("SKIP: You need to download the google news model")
        # model = KeyedVectors.load_word2vec_format('/home/swanand/tensorflow11.3.5/tensorcode/play_embed/play_embed/word2vec/GoogleNews-vectors-negative300.bin.gz', limit=10000, binary=True)
        # # model.init_sims(replace=True)
        # self.word2vec_data = model
        return model

    def train_wmd(self, corpus_wmd):
        instance_wmd = WmdSimilarity(corpus_wmd, self.model_data)
        return instance_wmd

    def train_lsi(self, data_flag, dataset, corpus_lsi, query_tokens=[]):
        # self.num_topics_lsi = 250
        if data_flag == 'all':
            self.num_topics_lsi = 250

        dictionary = corpora.Dictionary(corpus_lsi)
        lsi_corpus = [dictionary.doc2bow(text) for text in corpus_lsi]
        tfidf = models.TfidfModel(lsi_corpus)
        corpus_tfidf = tfidf[lsi_corpus]
        len_tfidf_corpus = len(corpus_tfidf)
        # print("leng-", self.len_tfidf_corpus)
        lsi = models.LsiModel(corpus_tfidf, id2word=dictionary, num_topics = self.num_topics_lsi)
        lsi_index = similarities.MatrixSimilarity(lsi[lsi_corpus])
        # print "lsi_index..", lsi_index
        if query_tokens:
            return (dictionary, lsi, lsi_index, dataset, corpus_lsi)
        else:
            return (dictionary, lsi, lsi_index)

    def run_wmd(self, query, data_flag):
        query_token = self.word_token(query)
        similar_docs_new = []
        try:
            if data_flag in self.all_trained_data:
                sims_wmd = self.all_trained_data[data_flag]["instance_wmd"][query_token]
                sims_wmd = sorted(enumerate(sims_wmd), key=lambda item: -item[1])
                similar_docs = [(s, self.all_trained_data[data_flag]["dataset_wmd"][ind]) for (ind, s) in sims_wmd if len(self.all_trained_data[data_flag]["dataset_wmd"][ind]) > 1 and len(self.all_trained_data[data_flag]["dataset_wmd"][ind][1].split()) > self.min_sent_size]
                similar_docs = similar_docs[0:self.max_num_docs_wmd]
                for (s, sent_comma) in similar_docs:
                    gotit = ""
                    for dt in self.all_trained_data[data_flag]["dataset_wmd"]:
                        if sent_comma in dt:
                            gotit = dt
                            break
                    if gotit:
                        similar_docs_new.append((s, gotit))
                    else:
                        similar_docs_new.append((s, sent_comma))
                # print "\n\tRunning WMD :: "
        except Exception:
            print traceback.format_exc()
            for (ind, s) in sims_wmd:
                print "-", self.all_trained_data[data_flag]["dataset_wmd"][ind]
                if len(self.all_trained_data[data_flag]["dataset_wmd"][ind][1].split()) > self.min_sent_size:
                    print (s, self.all_trained_data[data_flag]["dataset_wmd"][ind])
        return similar_docs_new

    def run_lsi(self, data_flag, query):
        similar_docs = []
        try:
            if data_flag in self.all_trained_data:
                query_tokens = self.word_token(query, lemma=True)
                query_corpus = self.all_trained_data[data_flag]["dictionary"].doc2bow(query_tokens)
                query_vec = self.all_trained_data[data_flag]["lsi"][query_corpus]
                sims_lsi = self.all_trained_data[data_flag]["lsi_index"][query_vec]
                sims_lsi = sorted(enumerate(sims_lsi), key=lambda item: -item[1])
                similar_docs = [(s, self.all_trained_data[data_flag]["dataset"][ind]) for (ind, s) in sims_lsi if len(self.all_trained_data[data_flag]["dataset"][ind]) > 1 and len(self.all_trained_data[data_flag]["dataset"][ind][1].split()) > self.min_sent_size]
                # print("similar_docs_lsi", similar_docs)
                # print "\n\tRunning LSI :: "
        except Exception:
            print traceback.format_exc()
            pass

        return similar_docs

    def merge_similar_docs(self, similar_docs_wmd, similar_docs_lsi, similar_docs_lsi_train):
        ans_list = []
        lsi_docs = [doc for (score, doc) in similar_docs_lsi[0:self.max_num_docs_lsi]]
        for probable_ans in lsi_docs: print(" -lsi", probable_ans)
        lsi_docs_train = [doc for (score, doc) in similar_docs_lsi_train[0:self.max_num_docs_lsi]]
        for probable_ans in lsi_docs_train: print(" -ltr", probable_ans)
        wmd_docs = [doc for (score, doc) in similar_docs_wmd[0:self.max_num_docs_wmd]]
        for probable_ans in wmd_docs: print(" -wmd", probable_ans)
        ans_list.extend(wmd_docs)
        ans_list.extend(lsi_docs)
        ans_list.extend(lsi_docs_train)
        ans_list = list(set(ans_list))
        return ans_list

    def lsi_or_wmd(self, query, flag_wmd, data_flag):
        final_ans = []
        wmd_final_ans = []
        lsi_final_ans = []
        self.lsi_results = []
        self.wmd_results = []
        if flag_wmd: ## call lsi + wmd
            # print "\nLSI + WMD :::"
            # final_ans = self.run_both(query)
            docs_lsi = self.run_lsi(data_flag, query)
            if docs_lsi:
                final_ans.extend(docs_lsi[0: self.max_num_docs_lsi])
                self.lsi_results = docs_lsi[0: self.max_num_docs_lsi]
                lsi_final_ans = docs_lsi[0: self.max_num_docs_lsi]
            docs_wmd = self.run_wmd(query, data_flag)
            if docs_wmd:
                final_ans.extend(docs_wmd[0: self.max_num_docs_wmd])
                self.wmd_results = docs_wmd[0: self.max_num_docs_wmd]
                wmd_final_ans = docs_wmd[0: self.max_num_docs_wmd]

        else: ## call lsi only
            lsi_result = self.run_lsi(data_flag, query)
            # print "\nLSI only :::"
            final_ans = lsi_result[0: self.max_ans_list]
            self.lsi_results = lsi_result[0: self.max_ans_list]
            lsi_final_ans = lsi_result[0: self.max_ans_list]
        # print "LSI Or WMD RESULT  ::", final_ans
        return (final_ans, wmd_final_ans, lsi_final_ans)

    def scoreMapping(self, wmd_final_ans, lsi_final_ans):
        pass

    def process_answer(self, query, company, matched_companies):
        ## step 1: call ltr, threshold = 0.9
        ltr_lsi_wmd_ans = []
        ltr_best_res = []
        if not ltr_best_res:
            for data_flag, pptx, content_tag, link in matched_companies:
                # data_flag = 'variations'
                # print "\n\n>>>", data_flag
                # ## check if each word in query is in word2vec_data
                query_ele = [wrd for wrd in query.split() if wrd not in self.stop_words]
                flag_wmd = True
                for wrd in query_ele:
                    if wrd not in self.word2vec_data: flag_wmd = False
                final_ans, wmd_final_ans, lsi_final_ans = self.lsi_or_wmd(query, flag_wmd, data_flag)

                # print "wmd_final_ans", wmd_final_ans
                # print "lsi_final_ans", lsi_final_ans

                wmd_res_var = [wmd_final_ans[i] for i in range(0, len(wmd_final_ans)) if wmd_final_ans[i][0] >= 0.45 ]
                wmd_res_var = [( ( res[0]*10000)/45, res[1], pptx, link) for res in wmd_res_var]
                lsi_res_var = [lsi_final_ans[i] for i in range(0, len(lsi_final_ans)) if lsi_final_ans[i][0] >= 0.55 ]
                lsi_res_var = [( ( res[0]*10000)/55, res[1], pptx, link) for res in lsi_res_var]

                if not wmd_res_var and not lsi_res_var:
                    wmd_res_var = [wmd_final_ans[i] for i in range(0, len(wmd_final_ans)) if wmd_final_ans[i][0] >= 0.25 ]
                    wmd_res_var = [( ( res[0]*10000)/25, res[1], pptx, link) for res in wmd_res_var]
                    lsi_res_var = [lsi_final_ans[i] for i in range(0, len(lsi_final_ans)) if lsi_final_ans[i][0] >= 0.3 ]
                    lsi_res_var = [( ( res[0]*10000)/30, res[1], pptx, link) for res in lsi_res_var]
                lsi_wmd_res_var = []
                lsi_wmd_res_var.extend(wmd_res_var)
                lsi_wmd_res_var.extend(lsi_res_var)
                lsi_wmd_res_var = sorted(lsi_wmd_res_var, key=lambda x: x[0], reverse=True)
                ltr_lsi_wmd_ans.extend(lsi_wmd_res_var)
                # print "\n---lsi_wmd_res_var = ",lsi_wmd_res_var

        return ltr_lsi_wmd_ans

    def find_answer_cols(self, query, company, matched_companies, ngrams):
        newmatched_companies = []
        final_res = []
        with open("content_tags_synnonyms.json") as rf:
            content_tags = json.load(rf)
        found_transaction = []
        for grm in ngrams:
            for tag in content_tags:
                for tags in content_tags[tag]:
                    stm_grm = list(map(lambda x: self.snow_stemmer.stemWord(x), nltk.word_tokenize(grm)))
                    stm_tags = list(map(lambda x: self.snow_stemmer.stemWord(x), nltk.word_tokenize(tags)))
                    if list(set(stm_grm)) == list(set(stm_tags)):
                        found_transaction.append(tag)
        found_transaction = set(found_transaction)
        if found_transaction:
            for data_flag, pptx, content_tag, link in matched_companies:
                if set(found_transaction) & set(content_tag):
                    final_res.append([100, "Information is available in the below ppt", pptx, link])
                    newmatched_companies.append((data_flag, pptx, content_tag, link))
        return newmatched_companies
    
    
    
    def organizeOnScore(self,dependencies):
        query = dependencies["query"]
        result = dependencies["result"]
        query_tokens = self.gm.create_list_str(dependencies["query"])
        try:
            organizeResult = sorted(result, key=lambda x: self.db_query.generateScore(query_tokens,x),reverse=True)
            print "SORTING DONE"
            organizeResult = filter(lambda each: self.db_query.generateScore(query_tokens,each) > self.db_query.threshold,organizeResult)
            print "FILTERATION DONE"
        except Exception:
            print traceback.format_exc()
        return organizeResult
    
    
    
    # def query_token(self,tokens):
    #     tokens = tokens.decode("utf-8")
    #     tokens = re.sub(r"([\w].)([\~\!\@\#\$\%\^\&\*\(\)\-\+\[\]\{\}\/\"\'\:\;])([\s\w].)", "\\1 \\2 \\3", tokens)
    #     tokens = re.sub(r"\s+", " ", tokens)
    #     tokens = tokens.lower()
    #     return filter(lambda token: len(token) > 1 and token not in self.stop_words and token.isalpha() ,tokens.split(" "))

    def getAnswer(self, gearman_job, query):
        final_res = []
        try:
            data = json.loads(query.data)
            query = data["query"]
            company = ""
            if "company" in data:
                company = data["company"]
            elif "company_data" in data and data["company_data"] and "company_name" in data["company_data"][0] and "id" in data["company_data"][0] :
                company = data["company_data"][0]["company_name"]
                company_id = data["company_data"][0]["id"]
                data["company_id"] = company_id
            if not query and company:
                query = company
            print "QUERY : ", query, "*"*8 ,"COMPANY : ", company
            q_company = nltk.word_tokenize(company.lower())
            query_tokens = nltk.word_tokenize(query)
            qt_len = len(query_tokens)
            if qt_len > 5 : qt_len = 5
            bigram_vectorizer = CountVectorizer(ngram_range=(1, qt_len),token_pattern=r'\b\w+\#?\b', min_df=1,strip_accents=False)
            ngrams = bigram_vectorizer.fit_transform([query]).toarray()
            ngrams = bigram_vectorizer.get_feature_names()
            ngrams =  sorted(ngrams, key=lambda x: len(x.split()),reverse=True)
            ngrams = [g for g in ngrams if nltk.word_tokenize(g)[-1] not in self.stop_words and nltk.word_tokenize(g)[0] not in self.stop_words]

            matched_comp_flg = 0
            matched_companies = filter(lambda x: any([(x[0], xx) for xx in x[1] if xx in q_company]), enumerate(self.companies))
            if not matched_companies:
                print "company not in Account"
                matched_companies = filter(lambda x: any([(x[0], xx) for xx in x[1] if xx in ngrams]), enumerate(self.companies))

                # if not matched_companies:
                #     print "company not in Tokens"
                #     matched_companies = filter(lambda x: any([(x[0], xx) for xx in x[1] if xx in (ngrams + q_company)]), enumerate([comp_data["file_tokenz"] for comp_data in self.companies_list]))

                if not matched_companies:
                    print "company not in query"
                    bigrams = self.gm.create_bigrams(query)
                    qr_bigrams = list(map(lambda x: " ".join(x).lower(), bigrams))
                    # matched_companies = filter(lambda x: any([(x[0], xx) for xx in x[1] if xx in q_company]), enumerate([comp_data["tokenz"] for comp_data in self.companies_list]))
                    matched_companies = filter(lambda x: any([(x[0], xx) for xx in x[1] if xx in qr_bigrams]), enumerate([comp_data["tokenz"] for comp_data in self.companies_list]))
                    matched_comp_flg = 1
            if len(matched_companies) > 3:
                matched_comp_flg = 2
            matched_companies = [(self.companies_list[i[0]]["corpus"], self.companies_list[i[0]]["pptx"], self.companies_list[i[0]]["content_tag"], self.companies_list[i[0]]["link"]) for i in matched_companies]
            # print "\n====", query, matched_companies, "\n====", matched_comp_flg
            newmatched_companies = self.find_answer_cols(query, company, matched_companies, ngrams)
            if newmatched_companies:
                matched_companies = newmatched_companies
            if not final_res:
                final_res = self.process_answer(query, company, matched_companies)
            if final_res:
                final_res = sorted(final_res, key = lambda x: x[0], reverse = True)

                lsi_files = []
                final_res_unique = []
                for lsi_wmd in final_res:
                    if lsi_wmd[2] not in lsi_files:
                        lsi_files.append(lsi_wmd[2])
                        final_res_unique.append(lsi_wmd)
                final_res = final_res_unique

                if matched_comp_flg == 1:
                    final_res = final_res[0:2]
                elif matched_comp_flg == 2:
                    final_res = final_res[0: 9 if(len(final_res)>=9) else len(final_res)]
                else:
                    final_res = [final_res[0]]
        except Exception:
            print traceback.format_exc()
        dependencies = {
            "query" : query,
            "result" : deepcopy(final_res)
        }
        organizeResult = self.organizeOnScore(dependencies)

        self.merchant(organizeResult, data)
        return json.dumps(organizeResult)

    def responseSFB(self,sharepoint_result):
        response = ""
        limit = 10
        for result in sharepoint_result:
            limit -= 1
            if result[0] != 0:
                response +=  "\n\n" + result[1][1] + "\n\n" + result[3] + '\n\n'
            else:
                response +=  "\n\n"+ result[1][1] + "\n\n"
            if not limit : break
        return response
    
    def hyperLink(self,result):
        hyper_link = ""
        try:
            prop_file = result[2].replace("sharepoint/test_propensity/", "")
            pdf_file = "test_pdf_files/" + prop_file
            data_type = "pptx" if ".ppt" in prop_file else "normal"
            wo_extension = os.path.splitext(pdf_file)[0]
            wo_extension = wo_extension + ".pdf#page=" + str(result[1][0] + 1)
            hyper_link = 'Preview - <a href="javascript:void(0)" class="iframe_open" data_type="'+data_type+'"data_file="' + wo_extension + '">'+prop_file+'</a>'
        except Exception:
            print traceback.format_exc()
        return hyper_link
    
    def responseBOT(self,sharepoint_result,data):
        query =  data["query"]
        query_id =  str(data["query_id"])
        company_name = data.get("company","")
        if (not company_name) and ("company_data" in data and data["company_data"] and "company_name" in data["company_data"][0]) : company_name = data["company_data"][0]["company_data"]
        company_id = data.get("_id","")
        response = ""
        limit = 10
        for result in sharepoint_result:
            limit -= 1
            if result[0] != 0:
                hyper_link = self.hyperLink(result)
                response += "<hr><b>" + result[1][1] + " </b><br><b>" + hyper_link + " </b><br><br> " + result[3] + ' &nbsp;&nbsp;<div class="like-btn1"><a data-companyid="'+company_id+'" data-company="'+company_name+'" data-query="'+ query+ '" data-qid="'+query_id+'" href="" class="up-btn" data-value="sharepoint" data-toggle="modal" data-target="#feedback_modal" data-key="CA" data-type="CA"><img style="height:20px;width:20px" src="images/upvote.png" styel=""></a><a data-companyid="'+company_id+'" data-company="'+company_name+'" data-query="'+ query+'" data-qid="'+query_id+'" href="" class="down-btn1" data-value="sharepoint" data-toggle="modal" data-target="#feedback_modal" data-key="CA" data-type="CA"><img style="height:20px;width:20px" src="images/downvote.png"></a></div>'
            else:
                response += result[1][1] + " <br><br>"
            if not limit : break
        return response
    
    def responseUI(self,sharepoint_result):
        response = []
        limit = 10
        for result in sharepoint_result:
            limit -= 1
            if result[0] != 0:
                hyper_link = self.hyperLink(result)
                response.append([ result[1][1] , hyper_link ,result[3] ])
            else:
                response.append([result[1][1],"",""])
            if not limit : break
        return response

    def merchant(self, sharepoint_result, data):
        data["source_caller"] =  data["channel"]
        data["response_text"] = [] if data["source_caller"] in ["ui"] else ""
        data["channel"] = "sharepoint"
        channel = data["source_caller"]
        print "CALLED BY ..... ",channel
        try:
            if channel in ["sfb_online"]:
                data["response_text"] = self.responseSFB(sharepoint_result)
            elif channel in ["ui"]:
                data["response_text"] = self.responseUI(sharepoint_result)
            elif channel in ["SFB"]:
                data["response_text"] = self.responseBOT(sharepoint_result,data)
        except Exception:
            traceback.format_exc()
        if channel in ["sfb_online","SFB"]:
            print "DATA SENT TO DECIDER"
            self.gm_client.submit_job(str(self.worker_name_config["decider"]), json.dumps(data), background = True)
        elif channel in ["ui"]:
            print "DATA SENT TO UI"
            temp = {}
            temp["company_id"] = data["company_id"]
            temp["data"] = data["response_text"]
            temp["sId"] = data["socket_id"]
            socketIO.emit("platform_sharepont", temp)   #need to add this in config and its functionality in app.js

if __name__ == '__main__':
    lsi_wmd_obj = LsiWmd()
    lsi_wmd_obj.gm_worker.work()
    # data = {
    #     "channel" : "ui",
    #     "query" :  "genpact limited",
    #     "company" : "genpact limited",
    #     "query_id" : 24
    # }
    # lsi_wmd_obj.getAnswer(data)

