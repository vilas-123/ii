from wordcloud_tata import WordCloud, STOPWORDS
import matplotlib.pyplot as plt
import os
import re


word_cloud_dict = { "#teachers": 12, 
                "#givingtuesday": 10, 
                "#endpolio": 33, 
                "#mdgs": 13, 
                "#tbt": 15, 
                "#polio": 32, 
                "#ted": 16, 
                "#askbillg": 27, 
                "#billsletter": 11, 
                "#foreignaid": 11
}


class GenerateWordCloud(object):
    
    def __init__(self):
        self.stopwords = STOPWORDS
    
    def processDict(self, word_cloud_dict):
        word_cloud_string = ""
        for key in word_cloud_dict:
            count = word_cloud_dict[key]
            key = key + " "
            word_cloud_string += key * count
        print word_cloud_string
        return word_cloud_string
        
    def generateWordCloud(self, word_string, person_name, company_id):
        # word_string = self.processDict(word_cloud_dict)
        print "in gen word cloud"
        img_path = "./web/people_word_cloud/"
        word_string = re.sub(r'https?:\/\/(www\.)?[-a-zA-Z0-9@:%._\+~#=]{1,256}\.[a-z]{2,6}\b([-a-zA-Z0-9@:%_\+.~#?&//=]*)',"", word_string)
        self.stopwords = list(self.stopwords)
        self.stopwords.append("https")
        stop_words = set(self.stopwords)
        wordcloud = WordCloud(stopwords = stop_words,
                                  background_color = 'white',
                                  width = 1200,
                                  height = 1000
                                 ).generate(word_string)
        plt.imshow(wordcloud)
        plt.axis('off')
        # plt.show()
        if not os.path.exists(img_path):
            os.makedirs(img_path)
        plt.savefig(str(img_path + company_id + "_" + person_name + ".png"), bbox_inches='tight',pad_inches = 0,dpi = 300, transparent = True)
        return "people_word_cloud/" + company_id + "_" + person_name + ".png"

if __name__ == '__main__':
    obj = GenerateWordCloud()
    obj.generateWordCloud(word_cloud_dict)