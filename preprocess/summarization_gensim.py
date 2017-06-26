from gensim.summarization import summarize
import traceback

class Summarize(object):
    
    def __init__(self):
        pass
    
    def summary(self, text, ratio_val):
        try:
            summary_list = summarize(text, split=True, ratio= ratio_val)
        except Exception as e:
            # print "Exception in Summarize: ", e.message
            summary_list = []
            
        return summary_list
    
    def run(self, paragraph, ratio = 0.5):
        
        paragraph = paragraph.replace("\n", " ")
        summary_points = self.summary(paragraph, ratio)
        if not summary_points:
            summary_points = [paragraph]
        return " ".join(summary_points)

if __name__ == '__main__':
    
    print Summarize().run('A wide range of products and services helps the company to serve various end markets strengthens the companys presence and enables it to generate higher revenues. The company through its products and services serves various end markets. Its product offerings include Oracle cloud, Oracle mobile, databases, developer tools, operating systems, servers, engineering systems, networking and data center fabric products, and content storage management, among others. The company offers its solutions to leading players in aerospace and defense, automotive, banks, consumer goods companies, engineering and construction companies, high tech companies, insurance, manufacturers, oil and gas companies, pharmaceutical companies, retailers, telecommunication companies, universities and utilizes companies. The company has 310,000 data base customers; 120,000 Oracle Fusion Middleware customers; 110,000 Oracle Applications customers; 6,000 engineered systems customers. The company also has more than 25,000 partners worldwide. According to the company it maintains leadership position across application server, business analytics, data base, data base on Linux and UNIX, data warehouse, embedded database, engineering systems, enterprise performance management, lead management, market automation, middleware, supply chain planning and execution and talent management and talent recruitment markets', 0.2)