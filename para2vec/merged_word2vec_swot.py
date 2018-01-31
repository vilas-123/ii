import traceback
import pickle
import gearman
# import spacy
import nltk, os
import traceback
import numpy as np
from tqdm import tqdm
import many_stop_words
from scipy.spatial.distance import cosine
from collections import Counter

import subprocess
import time
import json
import traceback

MIN_WORD_TH = 1
MAX_RESULTS = 45
STRATEGY_TH = 0.06
SWOT_TH = 0.04
OVERVIEW_TH = 0.09
NEWSLETTERS_TH = 0.075

stop_words = many_stop_words.get_stop_words("en")
flatten = lambda l: [item for sublist in l for item in sublist]
flatten_lll = lambda l: [subsubitem for sublist in l for item in sublist for subitem in item for subsubitem in subitem]
sent_tokenize = nltk.sent_tokenize
gm_client = gearman.GearmanClient(['localhost:4730'])

# nlp = spacy.load('spacy_35_md')

def normalize(word_vec):
    norm=np.linalg.norm(word_vec)
    if norm == 0:
       return word_vec
    return word_vec/norm

def filter_counter(word_counter, train=True):
    if train: return Counter(el for el in word_counter.elements() if word_counter[el] >= MIN_WORD_TH)
    else: return Counter(el for el in word_counter.elements())

def word_tokenize(tokens):
    global stop_words
    # sent_nlp = nlp(tokens)
    # word_token = []
    # for word in sent_nlp:
    #     # if ('NN' in word.tag_ or 'VB' in word.tag_ or 'JJ' in word.tag_) and not word.is_stop:
    #     if not word.is_stop:
    #         word_token.append(word.text)
    return [token.replace("''", '"').replace("``", '"') for token in nltk.word_tokenize(tokens) if token.lower() not in stop_words and token.isalpha()]

def save_pvs(pvs, file_path):
    with open(file_path, "wb") as pf:
        pickle.dump(pvs, pf)

def get_glove_args():
    home = os.path.expanduser("~")
    glove_dir = os.path.join(home, "data", "glove")
    glove_corpus, glove_vec_size = "6B", 100
    return (glove_dir, glove_corpus, glove_vec_size)

def read_dataset():
    dataset = []
    dataset_overview = []
    dataset_newsletters = []
    with open("merged_dump.pkl", "rb") as o_f:
        dataset = pickle.load(o_f)
    with open("overview_dump.pkl", "rb") as o_f:
        dataset_overview = pickle.load(o_f)
    with open("newsletters_dump.pkl", "rb") as o_f:
        dataset_newsletters = pickle.load(o_f)
    # dataset = dataset[0:10]
    # print("dataset", dataset)
    return dataset, dataset_overview, dataset_newsletters

def get_glove_vec(glove_dir, glove_corpus, glove_vec_size, word_counter):
    glove_path = os.path.join(glove_dir, "glove.{}.{}d.txt".format(glove_corpus, glove_vec_size))
    sizes = {'6B': int(4e5), '42B': int(1.9e6), '840B': int(2.2e6), '2B': int(1.2e6)}
    total = sizes[glove_corpus]
    word2vec_dict = {}
    with open(glove_path, 'r', encoding='utf-8') as fh:
        for line in tqdm(fh, total=total):
            array = line.lstrip().rstrip().split(" ")
            word = array[0]
            vector = list(map(float, array[1:]))
            vector = list(normalize(vector))
            if word in word_counter:
                word2vec_dict[word] = vector
            elif word.capitalize() in word_counter:
                word2vec_dict[word.capitalize()] = vector
            elif word.lower() in word_counter:
                word2vec_dict[word.lower()] = vector
            elif word.upper() in word_counter:
                word2vec_dict[word.upper()] = vector

    print("{}/{} of word vocab have corresponding vectors in {}".format(len(word2vec_dict), len(word_counter), glove_path))
    return word2vec_dict

def gearman_word2vec(word_counter):
    request = {"word_counter": word_counter}
    completed_job_req = gm_client.submit_job("get_word2vec", json.dumps(request))
    if completed_job_req.state == "COMPLETE":
        # print "callQuestionBot->",completed_job_req.result
        word2vec_dict = json.loads(completed_job_req.result)
    else:
        print completed_job_req.state
        word2vec_dict = {}
    return word2vec_dict

def word_count(dataset):
    para_tokens_tree = list(map(lambda x: (x[0], word_tokenize(x[1])), dataset))
    para_tokens_ = flatten([para for _, para in para_tokens_tree])
    word_counter = Counter(para_tokens_)
    return (para_tokens_tree, word_counter)

def create_doc_vecs(para_tokens_tree, glove_dict):
    _, _, glove_vec_size = get_glove_args()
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

def test(test_para_z, pvs_word_appeard, dataset):
    sorted_results_overall = []
    try:
        sorted_results = []
        para_tokens_tree, word_counter = word_count(test_para_z)
        glove_dir, glove_corpus, glove_vec_size = get_glove_args()
        word_counter = filter_counter(word_counter, False)
        # print("word_counter---->", word_counter)
        if word_counter:
            # glove_dict = get_glove_vec(glove_dir, glove_corpus, glove_vec_size, word_counter)
            glove_dict = gearman_word2vec(word_counter)
            test_pv_word_appeard = create_doc_vecs(para_tokens_tree, glove_dict)
            for single_pv in test_pv_word_appeard:
                test_pv = single_pv[0]
                test_word_appeard = single_pv[1]
                if para_tokens_tree and para_tokens_tree[0]:
                    results = {}
                    for td_i, (pv_wa, dt) in enumerate(zip(pvs_word_appeard, dataset)):
                        pv = pv_wa[0]
                        wa = pv_wa[1]
                        results[td_i] = (cosine(pv, test_pv), wa)
                        # results[td_i] = cos(pv, test_pv[0])
                    sorted_results = sorted(results.items(), key=lambda x: x[1][0])
                    sorted_results_overall.append(sorted_results)
    except Exception as e:
        print e
        print traceback.format_exc()
    return sorted_results_overall

def print_result(sorted_results_overall, test_para_z, overview_flag, newsletters_flag):
    ans_list_overall = {}
    strat_ans_list = []
    swot_ans_list = []
    overview_ans_list = []
    newsletters_ans_list = []
    for sorted_results, test_para in zip(sorted_results_overall, test_para_z):
        if sorted_results:
            swot_found = 0
            strat_found = 0
            overview_found = 0
            newsletter_found = 0
            for (key_, val_) in sorted_results[0:MAX_RESULTS]:
                if val_[0] <= SWOT_TH and not swot_found and (not overview_flag or not newsletters_flag):
                    swot_ans_list.append((test_para[1], dataset[key_][0].replace("_dict", "")))
                    swot_found = 1
                if val_[0] <= STRATEGY_TH and not strat_found and (not overview_flag or not newsletters_flag):
                    if len(dataset) > key_ and dataset[key_][0] == "strategy_dict":
                        if test_para[1] not in [t[0] for t in swot_ans_list]:
                            strat_ans_list.append((test_para[1], dataset[key_][0].replace("_dict", "")))
                            strat_found = 1
                # print "========== ", val_[0]
                if val_[0] <= OVERVIEW_TH and not overview_found and overview_flag and not newsletters_flag:
                    if dataset_overview[key_][0] == "overview_dict":
                        # if test_para[1] not in [t[0] for t in swot_ans_list] and test_para[1] not in [t[0] for t in strat_ans_list]:
                            overview_ans_list.append((test_para[1], dataset_overview[key_][0].replace("_dict", "")))
                            overview_found = 1
                if not newsletter_found and newsletters_flag and not overview_flag: #val_[0] <= NEWSLETTERS_TH and 
                # if val_[0] <= NEWSLETTERS_TH and newsletters_flag and not overview_flag:
                    if dataset_newsletters[key_][0] == "newsletter":
                        # newsletters_ans_list.append((test_para[1], dataset_newsletters[key_][0].replace("_dict", ""), news_cat_indexer[key_]))
                        newsletters_ans_list.append((val_[0], test_para[1], news_cat_indexer[key_]))
                        newsletter_found = 1
    ans_list_overall["strategy"] = strat_ans_list
    ans_list_overall["swot"] = swot_ans_list
    ans_list_overall["overview"] = overview_ans_list
    ans_list_overall["newsletter"] = newsletters_ans_list
    return ans_list_overall

def load_db(dataset, file_path):
    if not os.path.isfile(file_path):
        para_tokens_tree, word_counter = word_count(dataset)
        glove_dir, glove_corpus, glove_vec_size = get_glove_args()
        word_counter = filter_counter(word_counter)
        pvs = []
        if word_counter:
            # print("word_counter----->", len(word_counter))
            # glove_dict = get_glove_vec(glove_dir, glove_corpus, glove_vec_size, word_counter)
            glove_dict = gearman_word2vec(word_counter)
            if file_path == "pvs_e_overview.pkl":
                pvs_word_appeard_overview = create_doc_vecs(para_tokens_tree, glove_dict)
                save_pvs(pvs_word_appeard_overview, file_path)
            elif file_path == "pvs_e_newsletters.pkl":
                pvs_word_appeard_newsletters = create_doc_vecs(para_tokens_tree, glove_dict)
                save_pvs(pvs_word_appeard_newsletters, file_path)
            else:
                pvs_word_appeard = create_doc_vecs(para_tokens_tree, glove_dict)
                save_pvs(pvs_word_appeard, file_path)
                

dataset, dataset_overview, dataset_newsletters = read_dataset()
load_db(dataset, "pvs_e.pkl")
load_db(dataset_overview, "pvs_e_overview.pkl")
load_db(dataset_newsletters, "pvs_e_newsletters.pkl")

with open("pvs_e.pkl", "rb") as pf:
    pvs_word_appeard = pickle.load(pf)
with open("pvs_e_overview.pkl", "rb") as pf:
    pvs_word_appeard_overview = pickle.load(pf)
with open("pvs_e_newsletters.pkl", "rb") as pf:
    pvs_word_appeard_newsletters = pickle.load(pf)
with open("category_indexer.json") as f:
    news_cat_indexer = json.load(f)
def swot_strat(gearman_worker, gearman_job):
    try:
        caller_tags = {"strategy":"make_strategy_data","swot":"make_swot_data"}
        print "call received...>!!!!!!!"
        overview_flag = False
        newsletters_flag = False
        send_overview_newsletter_data = {}
        ans_list_overall = {}
        to_process_data = []
        json_data = json.loads(gearman_job.data)
        if "p2v_data" in json_data:
            data = json_data["p2v_data"]
            if "overview_flag" in json_data:
                overview_flag = json_data["overview_flag"]
                del(json_data["overview_flag"])
            elif "newsletters_flag" in json_data:
                newsletters_flag = json_data["newsletters_flag"]
                del(json_data["newsletters_flag"])
            del(json_data["p2v_data"])
            lll = []
            if data.has_key("swot_strategy_data"):
                lll.append(data["swot_strategy_data"].values())
            list_combilned = list(set(flatten_lll(lll)))
            test_para_z = [('', each_sentence) for each_sentence in list_combilned]
            print "Total Sents", len(test_para_z), " overview flag : ", overview_flag, " newsletter flag : ", newsletters_flag
            if overview_flag:
                sorted_results_overall = test(test_para_z, pvs_word_appeard_overview, dataset_overview)
            elif newsletters_flag:
                sorted_results_overall = test(test_para_z, pvs_word_appeard_newsletters, dataset_newsletters)
            else:
                sorted_results_overall = test(test_para_z, pvs_word_appeard, dataset)
            ans_list_overall = print_result(sorted_results_overall, test_para_z, overview_flag, newsletters_flag)
            
        if overview_flag:
            send_overview_newsletter_data["overview"] = ans_list_overall["overview"]
        elif newsletters_flag :
            send_overview_newsletter_data["newsletter"] = ans_list_overall["newsletter"]
        else:
            for each in data:
                to_send_data = {}
                if each in ["strategy","swot"]:
                    to_send_data = data[each]
                    to_send_data["data"] = {}
                    to_send_data[each+"_output"] = ans_list_overall[each]
                    to_send_data["crawler_type"] = each
                    to_send_data["crawler_name"] = "annual_report_" + each
                    to_send_data["fresh_data"] = True
                    to_send_data["data"]["source_link"] = data["data"]["source_link"]
                    if each == "strategy":
                        gm_client.submit_job("make_strategy_data", json.dumps(to_send_data), background = True)
                    elif each == "swot":
                        gm_client.submit_job("make_swot_data", json.dumps(to_send_data), background = True)    

        # if "dependency_flag" in data and data["dependency_flag"]:
        #     print "Making SWOT Call.....!!"
        #     data["swot_output"] = ans_list_overall["swot"]
        #     gm_client.submit_job("make_swot_data", json.dumps(data), background = True)
        # elif "dependency_flag" in data and not data["dependency_flag"]:
        #     print "Making Strategy Call...!!!!"
        #     data["strategy_output"] = ans_list_overall["strategy"]
        #     gm_client.submit_job("make_strategy_data", json.dumps(data), background = True)
        # else:
        #     print "Making SWOT and Strategy Call...!!!"
        #     data["swot_output"] = ans_list_overall["swot"]
        #     gm_client.submit_job("make_swot_data", json.dumps(data), background = True)
        #     del(data["swot_output"])
        #     data["strategy_output"] = ans_list_overall["strategy"]
        #     gm_client.submit_job("make_strategy_data", json.dumps(data), background = True)

    except Exception as e:
        print "#001 : ",  e
        print traceback.format_exc()
    return json.dumps(send_overview_newsletter_data)

gm_worker = gearman.GearmanWorker(['localhost:4730'])
gm_worker.register_task("swot_strat", swot_strat)

gm_worker.work()
# if __name__ == '__main__':
    # dataset, dataset_overview, dataset_newsletters = read_dataset()
    # load_db(dataset, "pvs_e.pkl")
    # load_db(dataset_overview, "pvs_e_overview.pkl")
    # load_db(dataset_newsletters, "pvs_e_newsletters.pkl")
    # overview_flag = False
    # newsletters_flag = False
    # while True:
    #     with open("pvs_e.pkl", "rb") as pf:
    #         pvs_word_appeard = pickle.load(pf)
    #     with open("pvs_e_overview.pkl", "rb") as pf:
    #         pvs_word_appeard_overview = pickle.load(pf)
    #     with open("pvs_e_newsletters.pkl", "rb") as pf:
    #         pvs_word_appeard_newsletters = pickle.load(pf)
    #         
    #     test_para = raw_input("\n\nType your question: ")
    #     test_para_z = [('', test_para) for i in range(0,1)]
    #     sorted_results_overall = test(test_para_z, pvs_word_appeard, dataset)
    #     ans_list_overall = print_result(sorted_results_overall, test_para_z, overview_flag)
