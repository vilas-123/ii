import sys # sys.setdefaultencoding() does not exist, here!
reload(sys) # Reload does the trick!
sys.setdefaultencoding('UTF8')
import numpy as np
# from annoy import AnnoyIndex
from copy import deepcopy
from pymongo import MongoClient
from pattern.en import singularize
from pattern.en import lemma as lem
from unidecode import unidecode
from nltk import word_tokenize, sent_tokenize
from gensim import corpora, models, similarities
from gensim.models import Word2Vec
from gensim.models.keyedvectors import KeyedVectors
from gensim.similarities import WmdSimilarity
from collections import Counter
from pattern.en import singularize
from pattern.en import lemma as lem
from sklearn.neighbors import NearestNeighbors
from nltk.stem import PorterStemmer, WordNetLemmatizer
from nltk.corpus import stopwords
from scipy.spatial.distance import cosine
from commonregex import CommonRegex
from many_stop_words import get_stop_words
from glob2 import glob
import os,re,nltk,json,subprocess,math,time,pickle,gearman,traceback,math,pdb,snowballstemmer,many_stop_words

class Model(object):
    def __init__(self):
        self.wnl = WordNetLemmatizer()
        self.min_sent_size = 2
        self.max_num_docs_lsi = 30
        self.max_num_docs_wmd = 30
        self.max_ans_list = 5
        self.num_topics_lsi = 500
        self.small_factor_mul = 30
        super(Model, self).__init__()
        print("Model init")

class Helper(object):
    def __init__(self):
        self.stop_words = []
        # self.nlstopword = stopwords.words('english')
        self.stopwords = get_stop_words("en")
        self.stop_words.extend(self.stopwords)
        self.shows = ['GOT', 'Got']
        self.stop_words = list(set(self.stop_words))
        self.snow_stemmer = snowballstemmer.stemmer('english')
        super(Helper, self).__init__()
        print("Helper init")

    def word_token(self, tokens, lemma=False):
       wordnet = False
       lemma_singularize = True
       tokens = tokens.encode('ascii', 'ignore')
       tokens = re.sub(r"([\w].)([\~\!\@\#\$\%\^\&\*\(\)\-\+\[\]\{\}\/\"\'\:\;])([\s\w].)", "\\1 \\2 \\3", tokens)
       tokens = re.sub(r"\s+", " ", tokens)
       if lemma:
           if wordnet:
               return [self.wnl.lemmatize(token) for token, tag in nltk.pos_tag(word_tokenize(tokens)) if token.lower() not in self.stop_words and token.isalpha() and tag.startswith("NN")]
           if lemma_singularize:
               # return [lem(token) for token in word_tokenize(tokens.lower()) if token not in self.stop_words and token.isalpha()]
               return [lem(token) for token, tag in nltk.pos_tag(word_tokenize(tokens)) if token.lower() not in self.stop_words and token.isalpha() and tag.startswith("NN")]
           else:
               return [self.snow_stemmer.stemWord(token) for token in tokens.lower().split() if token not in self.stop_words and token.isalpha()]
       else:
           # return [lem(token) for token in word_tokenize(tokens.lower()) if token not in self.stop_words and token.isalpha()]
           return [lem(token) for token, tag in nltk.pos_tag(word_tokenize(tokens)) if token.lower() not in self.stop_words and token.isalpha() and tag.startswith("NN")]

    def filter_unknown_words(self, sent):
        filter_sent = []
        non_wmd_words = []
        for wrd in sent:
            if wrd in self.word2vec_data and len(wrd) > 1:
                # raw_input(wrd)
                filter_sent.append(wrd)
            else:
                non_wmd_words.append(wrd)
        return filter_sent, non_wmd_words

    # def get_sent_vector(self, data):
    #     f = 300
    #     self.t = AnnoyIndex(f)
    #     try:
    #         for i in range(len(data)):
    #             sum_sent = [0]*300
    #             sent = data[i][0]
    #             for word in sent:
    #                 sum_sent += self.word2vec_data[word]
    #             if len(sent):
    #                 sum_sent = np.array(sum_sent)/len(sent)
    #             self.t.add_item(i,sum_sent)
    #     except:
    #         print "\n ERROR IN ANNOYINDEX:: \n",traceback.format_exc()
    #         # print 'ERRRRRRRORRRRRRRRRRRRR'
    #         # print corpus_wmd[i], i
    #     self.t.build(10)


class LsiWmd(Helper, Model):
    def __init__(self):
        start_time = time.time()
        super(LsiWmd, self).__init__()
        self.num_lines_thres = 200
        self.gm_worker = gearman.GearmanWorker(["localhost:4730"])
        self.gm_worker.register_task('centroid_cos', self.get_result)
        self.model_data = self.load_w2v()
        self.all_trained_data = {}
        self.load_data_set()
        self.emb = self.make_emb_file()
        print len(self.emb)
        self.centroid_list_full = self.get_centroid_list(self.all_trained_data['full_data'])
        # self.get_sent_vector(self.all_trained_data["full_data"])
        self.debug = 0
        self.word_counter = dict(Counter(self.all_trained_data["word_corpus"]))
        print "\n\n self.word_counter :",len(self.word_counter)
        print("Centroid init")
        print("Total Time taken to load--- %s seconds ---" % (time.time() - start_time))

    def load_data_set(self):
        word_corpus = self.createWordCorpus()
        print("word_corpus", len(word_corpus))

        self.all_trained_data = {}
        self.all_trained_data['full_data'] = pickle.load(open("hobbies.pkl"))
        self.all_trained_data["word_corpus"] = word_corpus

    def createWordCorpus(self):
        all_files_name = glob("data/freebase_output/*.txt")
        req_words = []
        for filename in all_files_name:
            data = open(filename,"r").readlines()[:self.num_lines_thres]
            data = " ".join(data)
            data = re.sub(r"[^a-zA-Z ]"," ", data)
            data_list = word_tokenize(data)
            for each_word in data_list:
                if each_word in self.word2vec_data:
                    req_words.append(each_word.lower())
        req_words = list(set(req_words))
        return req_words

    def get_centroid(self, sent):
        centroid = np.zeros((1, 300))
        div = 0
        for word in sent:
            if word in self.emb:
                centroid = np.add(centroid, self.emb[word][:])
                div += 1
        if div != 0:
            centroid = np.divide(centroid, div)
        return centroid

    def get_centroid_list(self , data_sent, identifier = ""):
        centroid_list = []
        if identifier == 'query':
            for j in range(len(data_sent)):
                centroid_list.append(self.get_centroid(data_sent[j]))
        else:
            for j in range(len(data_sent)):
                centroid_list.append(self.get_centroid(data_sent[j][0]))
        centroid_array = np.array(centroid_list, dtype = np.float32).reshape((j+1,300))
        return centroid_array

    def find_centroid(self, syns_list):
        centroid = np.zeros((1, 300))
        div = 0
        for syns in syns_list:
            if syns in self.model_data:
                centroid = np.add(centroid, np.array(map(float, self.model_data[syns]), dtype = np.float32))
                div += 1
        if div != 0:
            centroid = np.divide(centroid, div)
        return centroid

    def load_w2v(self):
        if not os.path.exists('GoogleNews-vectors-negative300.bin.gz'):
            raise ValueError("SKIP: You need to download the google news model")
        model = KeyedVectors.load_word2vec_format('GoogleNews-vectors-negative300.bin.gz', limit=500000, binary=True)
        self.word2vec_data = model
        return model

    def cleanQuery(self, each_sentence):
        data = " ".join([ each_word for each_word, tag in nltk.pos_tag(word_tokenize(each_sentence)) if each_word.lower() not in self.stop_words and each_word.isalpha() and tag.startswith("NN")])
        return data

    def get_result(self, gearman, gm_data):
        start_time = time.time()
        json_data = json.loads(gm_data.data)
        if "syns_list" in json_data:
            syns_list = json_data["syns_list"]
            centroid = self.find_centroid(syns_list).tolist()
            return json.dumps({'centroid': centroid})
        else:
            query = json_data["query"]
            query_tokens = []
            query = self.cleanQuery(query)
            query_tokens = nltk.pos_tag(word_tokenize(query))
            print "query_tokens", query_tokens
            query_tokens = [word for word, tag in query_tokens if len(word) > 1 and word.lower() not in self.stop_words and word.isalpha() and tag.startswith("NN")]
            query_tokens, non_wmd_word = self.filter_unknown_words(query_tokens)
            query_tokens = query_tokens
            print "query_tokens", query_tokens
            print "============NON WMD WORDS========================", non_wmd_word

            query_cent_list = self.get_centroid_list([query_tokens], identifier = 'query')#### for query
            result_list = []

            print "shape", self.centroid_list_full.shape
            for i, each_cent_idf in enumerate(self.centroid_list_full):
                # print i
                score = 1 - cosine(query_cent_list, each_cent_idf)
                sentence = self.all_trained_data["full_data"][i]
                tup = (sentence, score)
                result_list.append(tup)
                # print "-------------"
            result_list = sorted(result_list, key = lambda x: -x[1])
            # print result_list[:10]
            # pdb.set_trace()
            good_wmd_res_var1 = filter(lambda (x, non_wmd_word): len(set(x[0][1]) & set(non_wmd_word)) >= 1 , [(w, non_wmd_word) for w in result_list])
            if good_wmd_res_var1:
                result_list = [(sent[0][0][2], sent[0][1]) for sent in good_wmd_res_var1]
            else:
                result_list = [(sent[0][2], sent[1]) for sent in result_list]

            print json.dumps(result_list[0:10],indent=4)
            return json.dumps(result_list[0:10])

    def make_emb_file(self):
        emb = {}
        for word in self.all_trained_data['word_corpus']:
            if word in self.model_data:
                emb[word] = np.array(map(float, self.model_data[word]), dtype = np.float32)
        return emb

if __name__ == '__main__':
    lsi_wmd_obj = LsiWmd()
    lsi_wmd_obj.gm_worker.work()
    # res = lsi_wmd_obj.createWordCorpus()
