import re
import os
import sys
import glob
import json
import random
import gearman
import numpy as np
import many_stop_words
from nltk.corpus import stopwords
from sklearn.metrics import classification_report
from sklearn.decomposition import TruncatedSVD
from sklearn.multiclass import OneVsRestClassifier
# from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression, RidgeClassifier
from sklearn.svm import LinearSVC, SVC
from sklearn.naive_bayes import MultinomialNB
from sklearn.feature_extraction.text import TfidfVectorizer, CountVectorizer
from sklearn.naive_bayes import BernoulliNB

"""
Class to perform pickle operations
"""
class Classifier():
    def __init__(self):
        self.labels = ['news', 'non_news']
        self.vectorizer = TfidfVectorizer( max_features = None, strip_accents = 'unicode',
                            analyzer = "word", token_pattern = "[a-zA-Z]+", ngram_range=(1,3), use_idf = 1, smooth_idf = 1, stop_words = stopwords.words('english'))
        self.test_xdata = []
        self.test_ydata = []
        self.X_train, self.Y_train = self.getData()
        
    def clean_text(self, text):
        text = re.sub(r"\n", "", text)
        text = re.sub(r"\s+", " ", text)
        
        return text
        
    def getData(self,):
        xdata = []
        ydata = []
        # train_path = "./Train/"
        try:
            train_json = {}
            for label in self.labels:
                with open("./recent_development/"+label, "r") as label_file:
                    label_data = label_file.readlines()
                    label_data = list(map(lambda sent : self.clean_text(sent), label_data))
                    label_data = [data for data in label_data if data.strip() != ""]
                    tmp_xdata = random.sample(label_data, int(len(label_data) * 0.1))
                    tmp_ydata = [label] * len(tmp_xdata)
                    self.test_xdata.extend(tmp_xdata)
                    self.test_ydata.extend(tmp_ydata)
                # validate_data = random.sample(label_data, int(len(label_data)*0.1))
                for data in label_data:
                    xdata.append(data)
                    ydata.append(label)
            # with open("train_merged.json", "r") as f:
            #     train_json = json.load(f)
            # for k, v in sorted(train_json.iteritems()):
            #     tmpdata = [ i for i in v if i != "" ]
            #     for i in tmpdata:
            #         xdata.append(i)
            #         ydata.append(k)
            print "test----->", len(self.test_xdata), len(self.test_ydata)
        except:
            import traceback
            print traceback.format_exc()
        # print  ydata
        return xdata, ydata

    """
    Function to train classifier
    """
    def train(self):
        # print len(self.X_train), len(self.Y_train)
        vectors_train = self.vectorizer.fit_transform(self.X_train)
        # print self.vectorizer.get_feature_names()
        # raw_input("=====")
        # self.tsvd = TruncatedSVD(n_components = 30)
        # new_train_mat = self.tsvd.fit_transform(vectors_train)
        # print new_train_mat.shape
        # self.classifier = OneVsRestClassifier( LogisticRegression(C = 1, multi_class = "multinomial", solver = "lbfgs" ) )
        self.classifier = OneVsRestClassifier(MultinomialNB(alpha = 1.3, class_prior = [0.4, 0.6]))
        # self.classifier = RandomForestClassifier(criterion='entropy',max_depth=20,max_features=20)

        # self.classifier = OneVsRestClassifier(SVC(C = 1, kernel='linear', probability = True))
        # self.classifier = OneVsRestClassifier(RidgeClassifier())
        # self.classifier  = BernoulliNB(alpha=1.0, binarize=0.0, class_prior = [0.4 ,0.6], fit_prior=True)
        self.classifier.fit(vectors_train, self.Y_train)
        # print "logostic classifier accuracy=====>",self.classifier.score(vectors_train, Y_train)

    """
    Function to test classifier
    """
    def test(self, query):
        self.train()
        classifier_result = {"class":"", "prediction":{}}
        vectors_test = self.vectorizer.transform([query])
        # new_vectors_test = self.tsvd.transform(vectors_test)
        pred = self.classifier.predict(vectors_test)
        predp = self.classifier.predict_proba(vectors_test)
        predp = predp.tolist()[0]
        # if predp.index(max(predp)) == 0:
            # classifier_result["class"] = "strategy"
        
        # if max()
        # print "probabilities----->", predp
        # max_ind =  predp.index(max(predp))
        # classifier_result["class"] = self.labels[max_ind]
        # classifier_result["prediction"] = {self.labels[max_ind]: round(max(predp)*100.0, 2)*0.6}
        #print pred, predp
        return pred[0], predp

if __name__ == '__main__':
        # with open("testing.json", "r") as jf:
        #     testdata = json.load(jf)
        with open("non_test.txt") as news_test:
            news_test_data = news_test.readlines()
        obj = Classifier()
        true_labels = []
        pred_labels = []
        # for d in testdata:
            # qr = raw_input("=>")
        # alpha_list = list(np.arange(1,10,0.1))
        # while True:
            # input_value = raw_input("Enter News : ")            
            # for alpha_value in alpha_list:
        for input_value in news_test_data:
            print input_value
            predicted_label, score = obj.test(input_value)

        # input_values = obj.test_xdata
        # input_true_labels = obj.test_ydata
        # for input_value,label in zip(input_values, input_true_labels):
        #     print "input_value, label: ", input_value, label
        #     predicted_label, score = obj.test(input_value)
        #     print "predicted_label, score: ", predicted_label, score
        #     true_labels.append(label)
        #     pred_labels.append(predicted_label[0])
        #     print "true label: ", label
        #     raw_input("======================")
        # print classification_report(true_labels, pred_labels, target_names = ["news", "non_news"])
