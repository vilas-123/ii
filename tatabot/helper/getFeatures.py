from nltk.util import ngrams
from nltk.tokenize import word_tokenize
import json

query = "what is total overview_expenditure and  what is the total  expenditure for current year"
  
def get_ngrams(query, n_grams ):
    n_grams_tuples = ngrams(word_tokenize(query), n_grams)
    return [ ' '.join(grams) for grams in n_grams_tuples]




   

def getFeatures(query):
    all_keys =  ["swot","company data", "sources",  "swot", "weaknesses summarized", "opportunities summarized", "strengths summarized", "weaknesses", "threats summarized", "opportunities", "threats", "strengths", "summary","company name",
    "overview","company data", "partners", "overview", "website", "founded", "description", "founder", "employees", "headquarter", "summarized description", "address", "geographic presence", "industry type", "class", "segments", "clients", "sources",   "products", "owner", "key financials", "total assets", "revenue", "operating income", "gross profit", "fiscal year end", "net income", "key insights", "company name",
    "strategy","company data", "source", "data", "company name",
    "geography","company data", "company name",
    "people","source link", "flag", "company data", "company name","address","table","fullname","children","reportstoidtitle","contact","departmentemail",
    "recent","company data", "company name",
    "finance","company data", "yearly", "income after tax", "total revenue", "income before tax", "cost of revenue", "gross profit", "net income", "operating income", "source",  "format", "currency", "company name", "quarterly","source link","source name","upvote",
    "ict","company data", "byfunction", "source","company name","bysegment","consulting","hardware","it services","communications services","software","bychannel"]
    query = re.sub('\s+', ' ', query)
    query = re.sub('[^A-Za-z0-9]+', ' ', query)
    query = query.lower()
    bi_grams = get_ngrams(query,2)
    ui_grams = get_ngrams(query,1)
    flag = False
    # with open('all_keys','r') as file:
    #     all_keys = json.load(file)
    # print all_keys
    # all_keys should be in lower case always.
    if list(set(all_keys).intersection(bi_grams)) or list(set(all_keys).intersection(ui_grams)):
        flag = True
    return flag
print getFeatures(query)


