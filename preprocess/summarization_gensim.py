from gensim.summarization import summarize
import traceback

class Summarize(object):
    
    def __init__(self):
        pass
    
    def summary(self, text):
        try:
            summary_list = summarize(text, split=True, ratio=0.5)
        except Exception as e:
            # print "Exception in Summarize: ", e.message
            summary_list = []
            
        return summary_list
    
    def run(self, paragraph):
        paragraph = paragraph.replace("\n", " ")
        summary_points = self.summary(paragraph)
        return " ".join(summary_points)

if __name__ == '__main__':
    
    print Summarize().run('Apple ')