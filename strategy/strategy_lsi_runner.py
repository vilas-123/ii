from training_data.scripts.clean_query import QueryCleaner
from nltk.stem import PorterStemmer, WordNetLemmatizer
from nltk.corpus import stopwords
from collections import Counter
from nltk import word_tokenize
import traceback
import gearman
import pickle
import json
import re
import os

class StrategyRunnerLsi(object):
    def __init__(self):
        self.all_trained_data = {}
        self.word_counter = {}
        self.stop_words = stopwords.words()
        self.wnl = WordNetLemmatizer()
        self.max_num_docs_lsi = 15
        self.clean_query = QueryCleaner()
        self.max_ans_list = 30
        self.min_sent_size = 2
        self.small_factor_mul = 30
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["strategy_lsi_runner"]), self.process_answer )
        self.strategy_trained_lsi_pickle_path = './training_data/lsi_models/strategy_trained_lsi.pickle'

    def lsi_or_wmd(self, query, flag_wmd, data_flag):
        final_ans = []
        print "flag_wmd=====>>   ", flag_wmd
        if flag_wmd:
            docs_lsi = self.run_lsi(data_flag, query)
            print "docs_lsi====>  ", len(docs_lsi)
            if docs_lsi: final_ans.extend(docs_lsi[0: self.max_num_docs_lsi])
        else:
            lsi_result = self.run_lsi(data_flag, query)
            print "docs_lsi====>  ", len(lsi_result)
            final_ans = lsi_result[0: self.max_ans_list]
        return final_ans

    def word_token(self, tokens, lemma=False):
        tokens = tokens.decode("utf-8")
        tokens = re.sub(r"([\w].)([\~\!\@\#\$\%\^\&\*\(\)\-\+\[\]\{\}\/\"\'\:\;])([\s\w].)", "\\1 \\2 \\3", tokens)
        tokens = re.sub(r"\s+", " ", tokens)
        if lemma:
            return [self.wnl.lemmatize(token) for token in word_tokenize(tokens.lower()) if token not in self.stop_words and token.isalpha()]
        else:
            return [token for token in word_tokenize(tokens.lower()) if token not in self.stop_words and token.isalpha()]

    def getAtd(self):
        if os.path.exists(self.strategy_trained_lsi_pickle_path):
            with open(self.strategy_trained_lsi_pickle_path, 'rb') as data:
                self.all_trained_data = pickle.load(data)

    def checfForAtd(self):
        self.getAtd()
        if not self.all_trained_data:
            atd_getter = self.gm_client.submit_job(str(self.worker_names["strategy_lsi_trainer"]), json.dumps({}))
            if atd_getter.complete:
                print atd_getter.result
                print type(atd_getter.result)
                self.getAtd()

    def run_lsi(self, data_flag, query):
        similar_docs = []

        bypass_flag = False

        query_tokens = self.word_token(query, lemma=True)

        query_tokens_count = sorted(zip(query_tokens, [self.word_counter[tok] if tok in self.word_counter else 0 for tok in query_tokens]), key=lambda x: x[1], reverse=True)
        query_tokens_count = [(w,c) for w,c in query_tokens_count if c != 0]
        # if len(query_tokens_count) > 2:
        #     n_query_tokens = []
        #     for q in range(len(query_tokens_count)):
        #         if query_tokens_count[q][1] > self.small_factor_mul * query_tokens_count[-1][1]:
        #             n_query_tokens.append(query_tokens_count[q][0])
        #             bypass_flag = True
        #             break

        if not bypass_flag:
            query_corpus = self.all_trained_data[data_flag]["dictionary"].doc2bow(query_tokens)
            query_vec = self.all_trained_data[data_flag]["lsi"][query_corpus]
            sims_lsi = self.all_trained_data[data_flag]["lsi_index"][query_vec]
            sims_lsi = sorted(enumerate(sims_lsi), key=lambda item: -item[1])
            similar_docs = [(s, self.all_trained_data[data_flag]["dataset"][ind]) for (ind, s) in sims_lsi if len(self.all_trained_data[data_flag]["dataset"][ind].split()) > self.min_sent_size]
        # print("similar_docs_lsi", similar_docs)
        print "\n\tRunning LSI :: "
        return similar_docs

    def process_answer(self, gjob, gdata):
        ltr_lsi_ans = []
        try:
            print "-----------> Inside strategy runner Lsi <---------"
            self.checfForAtd()
            if self.all_trained_data and not self.word_counter:
                self.word_counter = dict(Counter(self.all_trained_data["all"]["word_corpus"]))
            json_data = json.loads(gdata.data)
            data = json_data["data"]
            flag_wmd = json_data["flag_wmd"]
            to_return_dict = {}
            to_return_list = []
            
            if "data_for_runners" in data:
                for index, each_list in enumerate(data["data_for_runners"]):
                    for each_sentence in each_list:
                        print each_sentence
                        mod_query = self.clean_query.cleanData(each_sentence, data["company_name"])
                        if mod_query:
                            to_return_list.append((each_sentence,self.callProcess(mod_query, flag_wmd),index))
                        else:
                            to_return_list.append((each_sentence,[],index))
                        raw_input("----------------")
            json_data["lsi_output"] = to_return_list
            json_data["runner_name"] = "lsi"
        except Exception as e:
            print traceback.format_exc(), e

    def callProcess(self, query, flag_wmd):
        ltr_lsi_ans = []
        try:
            data_flag = 'variations'
            query_ele = [wrd for wrd in query.split() if wrd not in self.stop_words]
            final_ans = self.lsi_or_wmd(query, flag_wmd, data_flag)

            lsi_res_var = [final_ans[i] for i in range(0, len(final_ans)) if final_ans[i][0] >= 0.3 ]
            print "\n---lsi_res_var = ",lsi_res_var
            if lsi_res_var: ltr_lsi_ans = lsi_res_var
            else:
                data_flag = 'all'
                print "\n\n>>>", data_flag
                final_ans = self.lsi_or_wmd(query, flag_wmd, data_flag)
                print "final_ans--->> ",  final_ans
                lsi_res_all = [final_ans[i] for i in range(0, len(final_ans)) if final_ans[i][0] >= 0.3 ]
                print "\n---lsi_res_all ::", lsi_res_all
                if lsi_res_all: ltr_lsi_ans = lsi_res_all
            print ltr_lsi_ans
        
        except Exception as e:
            print traceback.format_exc(), e
        return ltr_lsi_ans

if __name__ == "__main__":
    stg_run_obj = StrategyRunnerLsi()
    stg_run_obj.gm_worker.work()
    # str_run_obj.process_answer("we are the best")
