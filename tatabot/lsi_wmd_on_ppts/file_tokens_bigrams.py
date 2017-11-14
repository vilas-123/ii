import re
import dill
import copy
import os
import glob
import json
import nltk
from bigram import Grams

class Bigrams():
    def __init__(self):
        self.file_data = json.load(open("companies_list_30_oct_2017.json", "r"))
        self.obj_gm = Grams()
    def run(self):
        cnt = 0
        new_file_data = copy.deepcopy(self.file_data)
        for oldfile, newfile in zip(self.file_data, new_file_data):
            if oldfile["txt"] == newfile["txt"]:
                print "file--",newfile["txt"]
                with open(newfile["txt"], "r") as tf:
                    txtdata = tf.readlines()
                txtdata = [d.replace("\n", "").replace("===============slide ends===============", "") for d in txtdata]
                newfile["tokenz"] = []
                all_bigrams = []
                for text in txtdata:
                    if text and "=======slide ends======" not in text:
                        text = re.sub(r"\\x[0-9a-zA-Z]{2}", "",text)
                        text = re.sub(r"[^0-9a-zA-Z\s]", "", text)
                        bigrams = self.obj_gm.create_bigrams(text)
                        if bigrams:
                            # bigrams = [subgrm for grm in bigrams for subgrm in grm]
                            bigrams = list(map(lambda x: " ".join(x).lower(), bigrams))
                            all_bigrams.extend(bigrams)
                            newfile["tokenz"] = all_bigrams
                cnt += 1
            else:
                print "Error two file names are different"
                print oldfile["txt"]
                print newfile["txt"]
        print "total files: ", cnt    
        json.dump(new_file_data, open("companies_list_bigrams_tokens.json", "w"))

if __name__ == '__main__':
    obj = Bigrams()
    obj.run()
