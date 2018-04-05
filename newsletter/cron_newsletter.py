import json, traceback
import pickle, os
import subprocess
from unidecode import unidecode
from newsletter.read_newsletter_emails import AutoRespondToEmail

# from newsletter.create_data import *

class CronForNews(object):
    """docstrironForNews"""
    
    
    def clfCtgyMerged(self,category,categories,category_indexer,tuple_data,new_category_news):
        try:
            for cat in categories:
                if cat in new_category_news:
                    tx = len(new_category_news[cat])
                    category_indexer.extend([category]*tx)
                    tuple_data.extend(new_category_news[cat])
                    del new_category_news[cat]
        except Exception:
            print traceback.format_exc()
            
            
    def preClfCtgyMerged(self,category_mapped_json,category_indexer,tuple_data,new_category_news):
        try:
            categories = new_category_news.keys()
            if categories:
                for k,v in category_mapped_json.iteritems():
                    if k in categories :
                        self.clfCtgyMerged(k,[k],category_indexer,tuple_data,new_category_news)        
                    else:
                        matched =  filter(lambda kc: kc in categories,v)
                        if matched:
                            self.clfCtgyMerged(k,matched,category_indexer,tuple_data,new_category_news)
        except Exception:
           print traceback.format_exc()                   
            
        
    def category_mapper(self,category,category_mapped_json,category_indexer,tuple_data,new_category_news):
        category_recognized = False
        try:
            for k,v in category_mapped_json.iteritems():
                if category == k or category in v:
                    category_recognized = True
                    categories = [category,k]
                    category = k
                    categories.extend(filter(None,v))
                    self.clfCtgyMerged(category,categories,category_indexer,tuple_data,new_category_news)
                    break
        except Exception:
             print traceback.format_exc()
        if isinstance(category,unicode):
            category = str(unidecode(category))
        return category,category_recognized
    
    def changeOriginalCategory(self,category_mapped_json,category_indexer,newsletters_dump_json,new_category_news):
        category_missed = []
        category_mapped = {}
        try:
            categories = list(set(category_indexer))
            for category in categories:
                for k,v in category_mapped_json.iteritems():
                    if category.lower() == k.lower() or category.lower() in v:
                        category_mapped[category] = k
                        break
                else:
                    category_missed.append(category)
                    
            print "category_missed : ", json.dumps(category_missed,indent =4)
            # print "category_mapped :", json.dumps(category_mapped,indent =4)

            for index, category in reversed(list(enumerate(category_indexer))):
                if category in category_mapped:
                    category_indexer[index] = category_mapped[category]
                else:
                    new_category_news.setdefault(category,[]).append(newsletters_dump_json[index])
                    del category_indexer[index]
                    del newsletters_dump_json[index]
        except Exception:
            print traceback.format_exc()

    def prepareData(self,tuple_data, files, category_indexer, directory_name,category_mapped_json,new_category_news):
        self.preClfCtgyMerged(category_mapped_json,category_indexer,tuple_data,new_category_news)
        for fi in files:
            print ">>>>>",fi
            with open(directory_name + fi) as f:
                data = json.load(f)
            for category, newslist in data.iteritems():
                category = category.strip().lower()
                category,category_recognized = self.category_mapper(category,category_mapped_json,category_indexer,tuple_data,new_category_news)
                for newsdict in newslist:
                    tup1 = ("newsletter", newsdict["heading"])
                    if "text" in newsdict:
                        tup2 = ("newsletter", newsdict["text"])
                    elif "content" in newsdict:
                        tup2 = ("newsletter", newsdict["content"])
                    if category_recognized:
                        category_indexer.extend([category,category])
                        tuple_data.append(tup1)
                        tuple_data.append(tup2)
                    else:
                        new_category_news.setdefault(category,[]).extend([tup1,tup2])
        return tuple_data, category_indexer,new_category_news


    def read_pickle(self):
        json_file,new_category_news = [],{}
        if os.path.exists('./para2vec/original_set/newsletters_dump_original.pkl'):
            with open('./para2vec/original_set/newsletters_dump_original.pkl', 'r') as pickle_file:
                json_file = pickle.load(pickle_file)
        print "original dump pkl", len(json_file)
        
        if os.path.exists('./newsletter/new_category_news.json'):
            with open('./newsletter/new_category_news.json', 'r') as json_file_category:
                new_category_news = json.load(json_file_category)
        print "original new_category_news", len(new_category_news)
        
        return json_file,new_category_news

    def read_category(self):
        category_indexer = []
        if os.path.exists('./para2vec/original_set/category_indexer.json'):
            with open('./para2vec/original_set/category_indexer.json', 'r') as json_file:
                category_indexer = json.load(json_file)
        print "original category", len(category_indexer)
        
        
        if os.path.exists('./newsletter/category_mapped.json'):
            with open('./newsletter/category_mapped.json', 'r') as json_file:
                category_mapped_json = json.load(json_file)
        print "original category mapped ", len(category_mapped_json)
        
        return category_indexer,category_mapped_json

    def read_emails(self):
        tuple_data = []
        category_indexer = []
        
        AutoRespondToEmail().extractFromEmail()
        
        files = os.listdir("./newsletter_mails/")
        files = [i for i in files if i.endswith(".json")]
        directory_name = "./newsletter_mails/"
        newsletters_dump_json,new_category_news = self.read_pickle()
        category_indexer,category_mapped_json = self.read_category()
        tuple_data, category_indexer,new_category_news = self.prepareData(tuple_data, files, category_indexer, directory_name,category_mapped_json,new_category_news)

        newsletters_dump_json.extend(tuple_data)
        self.changeOriginalCategory(category_mapped_json,category_indexer,newsletters_dump_json,new_category_news)
        
        with open("./para2vec/category_indexer.json",'w') as f:
            json.dump(category_indexer,f,indent=2)
        
        with open("./newsletter/new_category_news.json",'wb') as f:
           json.dump(new_category_news,f,indent=2)
        
        with open("./para2vec/newsletters_dump.pkl",'wb') as f:
            pickle.dump(newsletters_dump_json,f)
        print "newsletter_dump : ", len(newsletters_dump_json) , " category_index : ", len(category_indexer)

        if os.path.exists("./para2vec/pvs_e_newsletters.pkl"):
            os.remove("./para2vec/pvs_e_newsletters.pkl")
            print "removed pvs_e_newsletters.pkl"
        self.restartWorker()

    def restartWorker(self):
        print "\nRestarting para2vec worker.."
        subprocess.call(['chmod', 'u+x', "newsletter/kill_para2vec.sh"])
        subprocess.call("newsletter/kill_para2vec.sh", shell=True)
        print "Done"

if __name__ == '__main__':
    CronForNews().read_emails()
