import os
import pickle
import json
import gearman
import traceback

class Word2Vec(object):
    def __init__(self):
        self.gm_worker = gearman.GearmanWorker(['localhost:4730'])
        self.load_word2Vec_glove()
        self.outputs_dir = "./outputs_vec"
        self.gm_worker.register_task("get_word2vec", self.get_word2vec)

    def load_word2Vec_glove(self):
        picklepath = "./word2vecDict.pickle"
        if not os.path.isfile(picklepath):
            print "word2vecDict.pickle not present"
        else:
            with open(picklepath, "r") as f:
                self.refrence_dir = pickle.load(f)
        print("Pickle Loaded")

    def get_word2vec(self, gearman_worker, gearman_job):
        try:
            gearman_data = json.loads(gearman_job.data)
            # print "gearman_data", gearman_data
            word_counter = gearman_data["word_counter"]
            word2vec_dict = {}
            for word in word_counter:
                if word in self.refrence_dir:
                    word2vec_dict[word] = self.refrence_dir[word]
                elif word.capitalize() in self.refrence_dir:
                    word2vec_dict[word] = self.refrence_dir[word.capitalize()]
                elif word.lower() in self.refrence_dir:
                    word2vec_dict[word] = self.refrence_dir[word.lower()]
                elif word.upper() in self.refrence_dir:
                    word2vec_dict[word] = self.refrence_dir[word.upper()]
        
            print("{}/{} of word vocab have corresponding vectors".format(len(word2vec_dict), len(word_counter)))
            return json.dumps(word2vec_dict)
        except Exception:
            print traceback.format_exc()
            return "ERROR"

if __name__ == '__main__':
    Word2Vec().gm_worker.work()
