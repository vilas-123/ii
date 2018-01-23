import json,os,pdb
import pickle
#
# directory_name = "output2/"
# files = os.listdir(directory_name)
# files = [i for i in files if i.endswith(".json")]
#
# with open("faulty_mails.json") as f:
#     faulty_files = json.load(f)
#
#
# files = list(set(files) - set(faulty_files))
#

# all_labels = []
# tuple_data = []
# category_indexer = []
def prepareData(all_labels, tuple_data, files, category_indexer, directory_name):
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

# all_labels, tuple_data, category_indexer = prepareData(all_labels, tuple_data, files, category_indexer, directory_name)

#
# files = os.listdir("./newsletter_mails/")
# files = [i for i in files if i.endswith(".json")]
# directory_name = "./newsletter_mails/"
# all_labels, tuple_data, category_indexer = prepareData(all_labels, tuple_data, files, category_indexer, directory_name)

# print json.dumps(all_labels,indent=4)
# with open("financial highlights.json",'w') as f:
#     json.dump(tuple_data,f,indent=2)
#
# with open("category_indexer.json",'w') as f:
#     json.dump(category_indexer,f,indent=2)
#
# with open("train.pkl",'wb') as f:
#     pickle.dump(tuple_data,f)
