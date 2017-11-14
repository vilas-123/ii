from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
from pattern.en import singularize 

class Grams():
    def __init__(self):
        self.stop_word_list = set(stopwords.words('english'))
        self.wn = WordNetLemmatizer()

    def lemmatizewn(self, gramslist):
        return [singularize(self.wn.lemmatize(g, "v")) for g in gramslist]

    def create_bigrams(self, text):
        # print "-=-=- " * 10
        # print "Text -{}".format(text)
        bigrams = [bg for bg in zip(text.split(" ")[:-1], text.split(" ")[1:]) if bg[0].lower() not in self.stop_word_list and bg[-1].lower() not in self.stop_word_list and bg[0].isalpha() and bg[-1].isalpha()]
        bigrams = list(map(self.lemmatizewn, bigrams))
        # print "Bigrams - {}".format(bigrams)
        return bigrams
    def create_list_str(self,query):
        query_bigram = self.create_bigrams(query)
        query_tokens = map(lambda x : " ".join(x),query_bigram)
        return query_tokens
if __name__ == '__main__':
    gm = Grams()
    while True:
        text = raw_input("Enter Text to create bigrams: ")
        gm.create_bigrams(text)

