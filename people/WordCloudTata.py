from wordcloud_tata import WordCloud, STOPWORDS
import os
import matplotlib
if os.environ.get('DISPLAY','') == '':
    print('no display found. Using non-interactive Agg backend')
    matplotlib.use('Agg')
import matplotlib.pyplot as plt
import traceback
import os
import re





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
        try:
            # word_string = self.processDict(word_cloud_dict)
            word_cloud_link = ""
            matplotlib.use("Agg")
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
            word_cloud_link = "people_word_cloud/" + company_id + "_" + person_name + ".png"
        except Exception as e:
            print "=-=-=-=-=-ERROR=-=-=-=-=-=-"
            print traceback.format_exc()
            return word_cloud_link

if __name__ == '__main__':
    obj = GenerateWordCloud()
    word_string = "I heard someone saying that they are using our corporate Kibana. Immediately, my mind says \"the hottest spot north of Havana.\" #stucksong Apparently the most effective legislator in modern history needs to tell people how to praise her. #laughatnancy\n https://t.co/zaomSPbzJ8 @NedOtter the view name to indicate what indexes to use against the base tables? (2/2, #sqlhelp) #sqlhelp Can index views be pushed to base tables when querying a non-indexed view? Whenever I see a door that says\"push,\" I always pull first to avoid conflicts. #git When history presents itself, you've got to play your part. #NuggsForCarter https://t.co/oEnPTK6dl7 This guy just won the Internet, in-flight division.  | NBC Chicago https://t.co/WYT1sSFPZB #SmartNews "
    obj.generateWordCloud(word_string, "test", "test")
