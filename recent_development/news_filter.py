import json
from nltk.corpus import wordnet
from copy import deepcopy
import re

class NewsFilter(object):
    """docstring fo NewsFilter."""
    def __init__(self):
        self.inappropriate_words = self.readJson()
        
    def readJson(self):
        with open("./recent_development/explicit_content.json","r") as json_file:
            inappropriate_words = json.load(json_file)
        inappropriate_words = sum(inappropriate_words.values(),[])
        return inappropriate_words
    

    def filter_news(self, heading_list):
        filtered_list = []
        try:
            for each_news in heading_list:
                if not bool(set(each_news["heading"].split()) & set(self.inappropriate_words)) :
                    filtered_list.append(each_news)
        except Exception as e:
            print "Exception : ",e
        return filtered_list


if __name__ == '__main__':
    NewsFilter().filter_news([])
