import os
import nltk
import json
import pickle
import traceback
import numpy as np
import pandas as pd
from tqdm import tqdm
import many_stop_words
from collections import Counter
from gearman import GearmanClient, GearmanWorker
from scipy.spatial.distance import cosine
from socketIO_client import SocketIO
socketIO = SocketIO('localhost', 9054, transports=['websocket'])

class CompetitorAnalysis():

    def __init__(self):
        self.MIN_WORD_TH = 1
        self.MAX_RESULTS = 45
        # self.OVERVIEW_TH = 0.09
        # self.NEWSLETTERS_TH = 0.075
        self.gm_client = GearmanClient(["localhost:4730"])
        self.gm_worker = GearmanWorker(["localhost:4730"])
        self.stop_words = many_stop_words.get_stop_words("en")
        self.flatten = lambda l: [item for sublist in l for item in sublist]
        self.dataset = self.read_dataset()
        self.pvs_word_appeard = self.load_db()
        self.gm_worker.register_task("classify_competition_data", self.main)

    def filter_counter(self, word_counter, train=True):
        if train: return Counter(el for el in word_counter.elements() if word_counter[el] >= self.MIN_WORD_TH)
        else: return Counter(el for el in word_counter.elements())

    def word_tokenize(self, tokens):
        # sent_nlp = nlp(tokens)
        # word_token = []
        # for word in sent_nlp:
        #     # if ('NN' in word.tag_ or 'VB' in word.tag_ or 'JJ' in word.tag_) and not word.is_stop:
        #     if not word.is_stop:
        #         word_token.append(word.text)
        return [token.replace("''", '"').replace("``", '"') for token in nltk.word_tokenize(tokens) if token.lower() not in self.stop_words and token.isalpha()]

    def save_pvs(self, pvs, file_path):
        with open(file_path, "wb") as pf:
            pickle.dump(pvs, pf)

    def get_glove_args(self):
        home = os.path.expanduser("~")
        glove_dir = os.path.join(home, "data", "glove")
        glove_corpus, glove_vec_size = "6B", 100
        return (glove_dir, glove_corpus, glove_vec_size)

    def gearman_word2vec(self, word_counter):
        request = {"word_counter": word_counter}
        completed_job_req = self.gm_client.submit_job("get_word2vec", json.dumps(request))
        if completed_job_req.state == "COMPLETE":
            # print "callQuestionBot->",completed_job_req.result
            word2vec_dict = json.loads(completed_job_req.result)
        else:
            print completed_job_req.state
            word2vec_dict = {}
        return word2vec_dict

    def word_count(self, dataset):
        para_tokens_tree = list(map(lambda x: (x[0], self.word_tokenize(x[1])), dataset))
        para_tokens_ = self.flatten([para for _, para in para_tokens_tree])
        word_counter = Counter(para_tokens_)
        return (para_tokens_tree, word_counter)

    def create_doc_vecs(self, para_tokens_tree, glove_dict):
        _, _, glove_vec_size = self.get_glove_args()
        paras_vec = []
        for p_i, paras in enumerate(tqdm(para_tokens_tree, total=len(para_tokens_tree))):
            para_vec_list = []
            word_appeard = []
            for word in paras[1]:
                if word in glove_dict and word.lower() not in word_appeard:
                    word_appeard.append(word.lower())
                    para_vec_list.append(np.array(glove_dict[word]))
            if para_vec_list:
                paras_vec.append((np.mean(para_vec_list, 0), word_appeard, paras[0]))
            else:
                paras_vec.append((np.zeros(glove_vec_size), word_appeard, paras[0]))
        return paras_vec

    def read_dataset(self):
        picklepath = "./competitor_dump.pkl"
        if not os.path.isfile(picklepath):
            self.generate_data()
        with open("competitor_dump.pkl", "rb") as o_f:
            dataset = pickle.load(o_f)
        return dataset

    def load_db(self, update=False):
        file_path = "pvs_e_competitor.pkl"
        if not os.path.isfile(file_path) or update:
            para_tokens_tree, word_counter = self.word_count(self.dataset)
            word_counter = self.filter_counter(word_counter)
            if word_counter:
                print("word_counter----->", len(word_counter))
                glove_dict = self.gearman_word2vec(word_counter)
                pvs_word_appeard = self.create_doc_vecs(para_tokens_tree, glove_dict)
                self.save_pvs(pvs_word_appeard, file_path)
        else:
            with open(file_path, "rb") as pf:
                pvs_word_appeard = pickle.load(pf)
        return pvs_word_appeard

    def generate_data(self):
        dataset = []
        themes_mapping = {"business use case":"business","analyst testimony":"testimony"}

        file1 = pd.ExcelFile("/home/shashank/Downloads/Theme and Objective - IOT.xlsx")
        first_df = file1.parse("Final Themes")
        first_df = first_df.rename(columns=dict(map(lambda x:(x,x.strip().lower()), first_df.columns)))

        file2 = pd.ExcelFile("/home/shashank/Downloads/Competition _view100.xlsx")
        second_df = file2.parse("Themes", skiprows=3)
        second_df = second_df.rename(columns=dict(map(lambda x:(x,x.strip().lower()), second_df.columns)))
        second_df["primary themes"] = second_df.apply(self.get_column_name, axis=1)

        for df in [first_df, second_df]:
            df = df[["primary themes", "text"]]
            df['primary themes'] = df['primary themes'].apply(lambda x:x.strip().lower().split("-")[0].strip())
            df['primary themes'] = df['primary themes'].apply(lambda x:themes_mapping.get(x,x))
            dataset.extend(map(lambda x:tuple(x), df.values))

        np.random.shuffle(dataset)
        train_dataset, test_dataset = dataset[:100], dataset[100:]
        print "train_dataset: ", Counter(map(lambda x:x[0], train_dataset))
        print "test_dataset: ", Counter(map(lambda x:x[0], test_dataset))
        with open("competitor_dump.pkl","w") as f:
            pickle.dump(train_dataset,f)
        with open("competitor_dump_test.pkl","w") as f:
            pickle.dump(test_dataset,f)
        print "Saved file successfully..!!"

    def get_column_name(self, row):
        valid_columns = ["technology","business","testimony"]
        row_dict = row.to_dict()
        row_dict = dict(filter(lambda x:x[0] in valid_columns, row_dict.items()))
        colname = sorted(row_dict.items(), key=lambda x:x[1], reverse=True)[0][0]
        return colname

    def test(self, test_para_z):
        sorted_results_overall = []
        try:
            sorted_results = []
            para_tokens_tree, word_counter = self.word_count(test_para_z)
            word_counter = self.filter_counter(word_counter, False)
            if word_counter:
                glove_dict = self.gearman_word2vec(word_counter)
                test_pv_word_appeard = self.create_doc_vecs(para_tokens_tree, glove_dict)
                for single_pv in tqdm(test_pv_word_appeard):
                    test_pv = single_pv[0]
                    if para_tokens_tree and para_tokens_tree[0]:
                        results = {}
                        for td_i, (pv_wa, dt) in enumerate(zip(self.pvs_word_appeard, self.dataset)):
                            pv = pv_wa[0]
                            wa = pv_wa[1]
                            results[td_i] = (cosine(pv, test_pv), wa, dt)
                            # results[td_i] = cos(pv, test_pv[0])
                        sorted_results = sorted(results.items(), key=lambda x: x[1][0])
                        sorted_results_overall.append(sorted_results)
        except Exception as e:
            print e
            print traceback.format_exc()
        return sorted_results_overall

    def update_training_data(self, data_dict):
        try:
            text = data_dict["text"]
            corrected_label = data_dict["corrected_results"]["primary_theme"]
            with open("competitor_dump.pkl", "rb") as o_f:
                self.dataset = pickle.load(o_f)
            self.dataset.append((corrected_label, text))
            with open("competitor_dump.pkl","w") as f:
                pickle.dump(self.dataset,f)
            self.pvs_word_appeard = self.load_db(update=True)
        except Exception as e:
            print "Error in update_training_data:\n", traceback.format_exc(), e

    def main(self, gearman_worker, gearman_job):
        print "call received...>!!!!!!!"
        data_to_send = {}
        try:
            data_dict = json.loads(gearman_job.data)
            print data_dict
            if data_dict.get("text","") and data_dict.get("corrected_results",{}).get("primary_theme",""):
                self.update_training_data(data_dict)
            if data_dict.get("text",""):
                test_para_z = [('', data_dict["text"])]
                print "Total Sents", len(test_para_z)
                sorted_results_overall = self.test(test_para_z)
                primary_theme = sorted_results_overall[0][0][1][2][0]
                all_vals = list(set(map(lambda x:x[1][2][0], sorted_results_overall[0])))
                data_to_send["results"] = {"primary_theme": primary_theme}
                data_to_send["all_values"] = {"primary_theme": all_vals}
                data_to_send["socket_id"] = data_dict["socket_id"]
                socketIO.emit('classify_competition_data', data_to_send)
                print "Emitted to ui"
        except Exception as e:
            print "Error in main:\n", traceback.format_exc(), e
        return json.dumps({})

if __name__ == '__main__':
    obj = CompetitorAnalysis()
    print "Waiting for call.."
    obj.gm_worker.work()
    # obj.main({"text":"technology"})
