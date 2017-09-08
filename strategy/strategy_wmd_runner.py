from nltk.stem import PorterStemmer, WordNetLemmatizer
from training_data.scripts.clean_query import QueryCleaner
from nltk.corpus import stopwords
from nltk import word_tokenize
import traceback
import gearman
import pickle
import json
import dill
import re
import os

class StrategyRunnerWMD(object):
    def __init__(self):
        self.all_trained_data = {}
        self.word2vec_data = ""
        self.word2vec_data = self.loadWord2vec()
        self.stop_words = stopwords.words()
        self.clean_query = QueryCleaner()
        self.wnl = WordNetLemmatizer()
        self.max_num_docs_wmd = 15
        self.min_sent_size = 2
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["strategy_wmd_runner"]), self.process_answer )
        self.strategy_trained_wmd_pickle_path = './training_data/wmd_models/strategy_trained_wmd.pickle'

    def getAtd(self):
        if os.path.exists(self.strategy_trained_wmd_pickle_path):
            with open(self.strategy_trained_wmd_pickle_path, 'rb') as data:
                self.all_trained_data = pickle.load(data)

    def checfForAtd(self):
        self.getAtd()
        if not self.all_trained_data:
            atd_getter = self.gm_client.submit_job(str(self.worker_names["strategy_wmd_trainer"]), json.dumps({}))
            if atd_getter.complete:
                # print atd_getter.result
                # print type(atd_getter.result)
                self.getAtd()
                # self.all_trained_data = pickle.loads(atd_getter.result)

    def loadWord2vec(self):
        word2vec_data = ""
        try:
            if os.path.exists('./training_data/word2vec/word2vec_model.pickle'):
                with open('./training_data/word2vec/word2vec_model.pickle', 'rb') as data:
                    word2vec_data = pickle.load(data)
        except Exception as e:
            print traceback.format_exc()
        return word2vec_data

    def process_answer(self, gjob, gdata):
        try:
            print "----> Inside Strategy Runner Wmd <----"
            if not self.all_trained_data:
                self.checfForAtd()  
            json_data = json.loads(gdata.data)
            data = json_data["data"]
            to_return_dict = {}
            to_return_list = []
            if "data_for_runners" in data:
                for index,each_list in enumerate(data["data_for_runners"]):
                    for each_sentence in each_list:
                        print each_sentence
                        mod_query = self.getModQuery(each_sentence)
                        if mod_query:
                            mod_query = self.clean_query.cleanData(mod_query, data["company_name"])
                            to_return_list.append((each_sentence,self.callProcess(mod_query),index))
                        else:
                            to_return_list.append((each_sentence,[],index))
                        raw_input("----")
            json_data["runner_name"] = "wmd"
            json_data["wmd_output"] = to_return_list
        except Exception as e:
            print "\nError in process question of wmd\n", e, traceback.format_exc()
    
    def getModQuery(self, query):
        query_ele = [wrd for wrd in query.split() if wrd in self.word2vec_data]
        new_query = " ".join(query_ele)
        return new_query

    def callProcess(self, query):
        wmd_ans = []
        try:
            data_flag = 'variations'
            print "\n\n>>>", data_flag
            final_ans = self.lsi_or_wmd(query, data_flag)

            wmd_res_var = [final_ans[i] for i in range(0, len(final_ans)) if final_ans[i][0] >= 0.8 ]
            print "\n---wmd_res_var = ",wmd_res_var
            if wmd_res_var: wmd_ans = wmd_res_var
            else:
                data_flag = 'all'
                print "\n\n>>>", data_flag
                final_ans = self.lsi_or_wmd(query, data_flag)
                print "final_ans", final_ans
                wmd_res_all = [final_ans[i] for i in range(0, len(final_ans)) if final_ans[i][0] >= 0.65 ]
                print "\n---wmd_res_all ::", wmd_res_all
                if wmd_res_all: wmd_ans = wmd_res_all
            print wmd_ans
        except Exception as e:
            print traceback.format_exc(), e
        return wmd_ans
        

    def lsi_or_wmd(self, query, data_flag):
        final_ans = []
        docs_wmd = self.run_wmd(query, data_flag)
        print "docs_wmd------------>", len(docs_wmd)
        if docs_wmd: final_ans.extend(docs_wmd[0: self.max_num_docs_wmd])
        return final_ans

    def run_wmd(self, query, data_flag):
        query_token = self.word_token(query)
        sims_wmd = self.all_trained_data[data_flag]["instance_wmd"][query_token]
        sims_wmd = sorted(enumerate(sims_wmd), key=lambda item: -item[1])
        similar_docs = [(s, self.all_trained_data[data_flag]["dataset_wmd"][ind]) for (ind, s) in sims_wmd if len(self.all_trained_data[data_flag]["dataset_wmd"][ind].split()) > self.min_sent_size]
        similar_docs = similar_docs[0:self.max_num_docs_wmd]
        similar_docs_new = []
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
        print "\n\tRunning WMD :: "
        return similar_docs_new

    def word_token(self, tokens, lemma=False):
        tokens = tokens.decode("utf-8")
        tokens = re.sub(r"([\w].)([\~\!\@\#\$\%\^\&\*\(\)\-\+\[\]\{\}\/\"\'\:\;])([\s\w].)", "\\1 \\2 \\3", tokens)
        tokens = re.sub(r"\s+", " ", tokens)
        if lemma:
            return [self.wnl.lemmatize(token) for token in word_tokenize(tokens.lower()) if token not in self.stop_words and token.isalpha()]
        else:
            return [token for token in word_tokenize(tokens.lower()) if token not in self.stop_words and token.isalpha()]

if __name__ == "__main__":
    stg_obj = StrategyRunnerWMD()
    stg_obj.gm_worker.work()
    # run_obj.process_answer("we are the best.")
