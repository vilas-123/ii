import json, traceback
import pickle, os
from newsletter.read_newsletter_emails import AutoRespondToEmail
# from newsletter.create_data import *

class CronForNews(object):
    """docstrironForNews"""

    def prepareData(self, all_labels, tuple_data, files, category_indexer, directory_name):
        for fi in files:
            print ">>>>>",fi
            with open(directory_name + fi) as f:
                data = json.load(f)
            for category, newslist in data.iteritems():
                category = category.strip().lower()
                if category == "awards and recognition":
                    category = "awards & recognition"
                if category not in all_labels:
                    all_labels.append(category)
                for newsdict in newslist:

                    tup1 = ("newsletter", newsdict["heading"])
                    if "text" in newsdict:
                        tup2 = ("newsletter", newsdict["text"])
                    elif "content" in newsdict:
                        tup2 = ("newsletter", newsdict["content"])
                    category_indexer.extend([category,category])
                    tuple_data.append(tup1)
                    tuple_data.append(tup2)
        return all_labels, tuple_data, category_indexer


    def read_pickle(self):
        json_file = []
        if os.path.exists('./para2vec/newsletters_dump.pkl'):
            with open('./para2vec/newsletters_dump.pkl', 'r') as pickle_file:
                json_file = pickle.load(pickle_file)
        return json_file

    def read_category(self):
        category_indexer = []
        if os.path.exists('./para2vec/category_indexer.json'):
            with open('./para2vec/category_indexer.json', 'r') as json_file:
                category_indexer = json.load(json_file)
        return category_indexer

    def read_emails(self):
        all_labels = []
        tuple_data = []
        category_indexer = []
        AutoRespondToEmail().extractFromEmail()
        # mail_list = []
        # if os.path.exists("./newsletter_mails"):
        #     mail_list = os.listdir("./newsletter_mails")

        files = os.listdir("./newsletter_mails/")
        files = [i for i in files if i.endswith(".json")]
        directory_name = "./newsletter_mails/"

        json_file = self.read_pickle()
        category_indexer = self.read_category()
        all_labels, tuple_data, category_indexer = self.prepareData(all_labels, tuple_data, files, category_indexer, directory_name)

        print json.dumps(all_labels,indent=4)
        json_file.extend(tuple_data)

        with open("./para2vec/category_indexer.json",'w') as f:
            json.dump(category_indexer,f,indent=2)

        with open("./para2vec/newsletters_dump.pkl",'wb') as f:
            pickle.dump(json_file,f)
        print "newsletter_dump : ", len(json_file) , " category_index : ", len(category_indexer)
        # if mail_list:
        #     for each_file in mail_list:
        #         with open('C:/path/numbers.txt') as f:
        #             lines = f.read().splitlines()

if __name__ == '__main__':
    CronForNews().read_emails()
