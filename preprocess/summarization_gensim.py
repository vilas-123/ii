from gensim.summarization import summarize

class Summarize(object):
    
    def __init__(self):
        pass
    
    def summary(self, text):
        summary_list = summarize(text, split=True, ratio=0.5)
        return summary_list
    
    def run(self, paragraph):
        paragraph = paragraph.replace("\n", " ")
        summary_points = self.summary(paragraph)
        return summary_points

if __name__ == '__main__':
    print Summarize().run("wide service offerings enable it to enhance its scalability to cater to the distinctive requirements of its clientele. The company offers a range of enterprise general and administrative, industry-specific and technology services that concentrate on the transactional, managerial, reporting and planning needs of its clients. The company provides business process management services to a variety of industries including automotive, banking and financial services, chemicals and specialty products, CPG and retail, healthcare-payer, healthcare-provider, hi-tech and electronics, insurance, manufacturing, oil and gas and energy, pharmaceuticals, and transportation and logistics industry. With broad industry domain expertise, the company provides most suitable solutions for the specific process requirements of its clients. The service portfolio of the company includes finance and accounting, procurement and supply chain, collections and customer service, human resource services, content services, IT infrastructure services, enterprise application services, analytics and research, risk management services, reengineering, insurance operational solutions, banking operational solutions, investment management, healthcare operational solutions, pharmaceutical operational solutions, retail and CPG operational solutions and automotive operational solutions. Such a broad service offerings drives ")