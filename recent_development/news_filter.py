import json
from nltk.corpus import wordnet
from copy import deepcopy

class NewsFilter(object):
    """docstring fo NewsFilter."""
    def __init__(self):
        with open("./recent_development/explicit_content.json","r") as json_file:
            self.inappropriate_words = json.load(json_file)

    def filter_news(self, heading_list):
        # import pdb; pdb.set_trace()
        removed_news = []
        filtered_list = []
        for each_heading in heading_list:
            for each_key in self.inappropriate_words.keys():
                if bool(set(each_heading.split()) & set(self.inappropriate_words[each_key])) :
                    removed_news.append(each_heading)
                    break

        filtered_list = filter(lambda x:x not in removed_news, heading_list)
        # print self.inappropriate_words
        return filtered_list

    # def find_similar(self):
    #     explicit_dict = {}
    #     for each in self.inappropriate_words:
    #         synonyms = []
    #         if wordnet.synsets(each):
    #             for syn in wordnet.synsets(each):
    #                 for l in syn.lemmas():
    #                     l_name = l.name()
    #                     if "_" in l.name():
    #                         l_name = " ".join(l.name().split("_"))
    #                     synonyms.append(l_name)
    #         else:
    #             synonyms.append(each)
    #         explicit_dict[each] = synonyms
    #     # print json.dumps(explicit_dict, indent=4)
    #
    #     with open("./explicit_content.json","w") as json_file:
    #         json_file.write(json.dumps(explicit_dict, indent= 4))


if __name__ == '__main__':
    NewsFilter().filter_news([])
