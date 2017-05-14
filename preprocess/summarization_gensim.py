from gensim.summarization import summarize
import traceback

class Summarize(object):
    
    def __init__(self):
        pass
    
    def summary(self, text):
        try:
            summary_list = summarize(text, split=True, ratio=0.5)
        except:
            print "Exception in Summarize: ",traceback.format_exc()
            summary_list = []
            
        return summary_list
    
    def run(self, paragraph):
        paragraph = paragraph.replace("\n", " ")
        summary_points = self.summary(paragraph)
        return " ".join(summary_points)

if __name__ == '__main__':
    
    print Summarize().run('Apple or the company designs, manufactures, and markets mobile communication and media devices, personal computers (PCs), and. portable digital music players, and sells. a variety of related software, services, accessories, networking solutions, and third-party digital content and applications.,Its portfolio of consumer and professional software applications include iOS, macOS, watchOS and tvOS operating systems, iCloud, Apple Pay and a variety of accessory, service and support offerings.Apple sells and delivers digital content and applications through the iTunes Store, App Store, Mac App Store, TV App Store, iBooks Store and Apple Music.')