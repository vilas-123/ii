import re
import dill
import copy
import os
import glob
import json
import nltk
# from pptx import Presentation
from nltk.corpus import stopwords
from sklearn.feature_extraction.text import CountVectorizer
from nltk.tokenize.punkt import PunktSentenceTokenizer, PunktParameters

from SPARQLWrapper import SPARQLWrapper, JSON

def check_company_name(name, debug=False):   
    print "incheck_company_name"                 
    sparql = SPARQLWrapper("http://dbpedia.org/sparql")
    sparql.setReturnFormat(JSON)
    name_or = "|".join(['^'+w+'\\\\b' for w in nltk.word_tokenize(name)])
    query = """prefix dbpedia-owl: <http://dbpedia.org/ontology/>
                                          
    select distinct ?y as ?companyname
    where {                                
      ?company a dbpedia-owl:Company.
      ?company rdfs:label ?y.
      FILTER (langMatches(lang(?y),"en")).
      FILTER regex(?y, \"\\\\b""" + name_or + """\\\\w?(?<=\\\\w)\\\\b\", "i")
    }
    """
    if debug:
        print "query", query
    sparql.setQuery(query)
    result = sparql.query().convert()

    resultant = []                                   
    for rslt in result["results"]["bindings"]:             
        company_name = ""
        if rslt and "companyname" in rslt:                           
            company_name = rslt["companyname"]["value"]
        resultant.append(company_name)
     
    print "outcheck_company_name"
    return resultant

with open("/usr/share/dict/words", "r") as tf:
    english_words = tf.readlines()

def extract(filename, pptpath):
    extension = os.path.splitext(filename)[1]
    wo_extension = os.path.splitext(filename)[0]
    oldpdfpath = wo_extension + ".pdf"
    pdfpath = re.sub("sharepoint/test_propensity/", "sharepoint/test_pdf_files/", oldpdfpath)
    if extension.lower() != ".pdf":
        command = 'unoconv "' + filename + '"'
        print "command", command
        os.system(command)
    command = 'mv "' + oldpdfpath + '" "' + pdfpath + '"'
    print "command", command
    os.system(command)
        
def get_org_name(string, tmpstring):
    company_list = check_company_name(" ".join(tmpstring))
    bigram_vectorizer = CountVectorizer(ngram_range=(1, len(tmpstring)),token_pattern=r'\b\w+\#?\b', min_df=1,strip_accents=False)
    ngrams = bigram_vectorizer.fit_transform([" ".join(tmpstring)]).toarray()
    ngrams = bigram_vectorizer.get_feature_names()
    ngrams =  sorted(ngrams, key=lambda x: len(x.split()),reverse=True)
    ngrams = [str(ng) for ng in ngrams]
    company_list = [conm.lower() for conm in company_list]
    inter_company_list = list(set(company_list) & set(ngrams))
    return inter_company_list

stop_words = stopwords.words("english")
def word_token(tokens, lemma=False):
    tokens = tokens.decode("utf-8")
    tokens = tokens.lower()
    # tokens = re.sub(r"\u[0-9]{4}", " ", tokens)
    # tokens = re.sub(r"([\w].)([\~\!\@\#\$\%\^\&\*\(\)\-\+\[\]\{\}\/\"\'\:\;])([\s\w].)", "\\1 \\2 \\3", tokens)
    # tokens = re.sub(r"\s+", " ", tokens)
    # tokens = nltk.pos_tag(nltk.word_tokenize(tokens))
    # tokens = [t[0] for t in tokens if re.search(r"NN", t[1])]
    return [token for token in tokens.split(" ") if len(token) > 1 and token not in stop_words and token.isalpha()]

def get_keyz(txtpath):
    linez = []
    with open(txtpath) as rw:
        linez = rw.readlines()
        # linez = [l.replace("\n", "") for l in linez]
    tokenz = list(map(lambda l:word_token(l), linez))
    tokenz = [subitem for item in tokenz for subitem in item]
    tokenz = list(set(tokenz))
    return tokenz

def split_sent(text):
    text = text.decode('utf-8')
    punkt_param = PunktParameters()
    lis_num = [str(i) for i in range(10001)]
    lis_num.extend(['dr', 'vs', 'mr', 'mrs', 'prof', 'inc', 'rs', 'e.g', 'i.e', 'w.e.f'])
    punkt_param.abbrev_types = set(lis_num)
    sentence_splitter = PunktSentenceTokenizer(punkt_param)
    
    regex = r"<b>[\w\s\-\&\*\(\)\^\%\$\#\@\!\~\{\}\[\]\:\;\"\'\=\,\.\/\?\<\>]+<\/b>"
    regex_n = r"\.?\s?\n"
    regex_mn = r"\n+"
    regex_ms = r"\s+"
    regex_mdot = r"\.+"
    regex_dot_space = r"([\w\-\&\*\(\)\^\%\$\#\@\!\~\{\}\[\]\:\;\"\'\=\,\.\/\?\<\>]{4,})\."
    item_text = sentence_splitter.tokenize(text)
    list_docs = []
    if item_text:
        for item in item_text:
            cleanr = re.compile('<.*?>')
            tmpitem = re.sub(cleanr, '', item)
            tmpitem = re.sub(r"\\x[a-zA-Z0-9]{2}", "", tmpitem)
            tmpitem = re.sub(u"(\u2012|\u2013|\u2014|\u2015|\u2016|\u2017|\u2018|\u2019|\u201d|\u201c)", "", unicode(tmpitem))
            list_docs.append(tmpitem)
        # list_docs = [l for l in list_docs if len(l.split()) >= 5]
        list_docs = [" ".join(nltk.word_tokenize(l)) for l in list_docs]
    return list_docs

def run():
    skipped_files = []
    skip_cnt = 0
    companies_list = []
    pptpath = "sharepoint/test_propensity/"
    files = []
    files = glob.glob(pptpath + "*.pptx")
    files += glob.glob(pptpath + "*.PPTX")
    files += glob.glob(pptpath + "*.ppt")
    files += glob.glob(pptpath + "*.doc")
    files += glob.glob(pptpath + "*.docx")
    files += glob.glob(pptpath + "*.pdf")
    print "total-files", len(files)
    sharepoint_excel = json.load(open("sharepoint_excel.json"))
    companies_list_copy = json.load(open("companies_list_copy.json"))
    ppt_company_map = {}
    for data in sharepoint_excel.values():
        for values in data.values():
            content_tags = []
            for key in values:
                if key.startswith("Content") and values[key] and values[key].strip() not in content_tags:
                    content_tags.append(values[key].lower().strip())
            ppt_company_map[values["Name"].lower()] = {"account": values["Account"], "link": values["link"], "content_tags": content_tags}
    print "ppt_company_map", len(ppt_company_map)
    for ifile in files:
        print ifile
        try:
            txtpath_raw = "sharepoint/test_pdf_text/" + re.sub(pptpath, "", ifile)
            txtpath = re.sub("\.pptx?|\.docx?|\.pdf|\.PPTX?", ".txt", txtpath_raw)
            ppt_file_name = ifile.replace(pptpath, "").lower()
            comp = ppt_company_map[ppt_file_name]["account"]
            
            string = re.sub(pptpath, "", ifile)
            string = re.sub("\.pptx?|\.docx?|\.pdf|\.PPTX?", "", string)
            string = re.split("[-_\s]", string)
            # string = string.split()
            # string = [x.split("-") for x in string]
            string = [subitem for subitem in string if subitem != ""]
            tokens = []
            company_name = []
            filter_words = ["structure", "org", "ict", "propensity", "insights", "deck", "service", "january", "february", "march", "april", "may", "june", "july", "august", "september", "october", "november", "december", "jan", "feb", "mar", "apr", "may", "jun", "jul" ,"aug", "sep", "sept", "oct", "nov", "dec"]
            tmpstring = filter(lambda x: not any(word.isdigit() for word in x), string)
            tmpstring = [" ".join([ww for ww in nltk.word_tokenize(t.lower()) if ww not in filter_words]) for t in tmpstring]
            tmpstring = " ".join([subitem for subitem in tmpstring if subitem != ""])
            tmpstring = nltk.word_tokenize(tmpstring)
            tmpstring = [token for token in tmpstring if token not in stop_words and token.isalpha()]
            file_tokens = tmpstring
            
            inter_company_list = []
            if comp.strip() == "":
                for data in companies_list_copy:
                    if ppt_file_name == data["pptx"]:
                        inter_company_list = data["companies"]
                if not inter_company_list:
                    inter_company_list = get_org_name(ifile, tmpstring)
            else:
                inter_company_list = [comp.lower().strip()]
            tokenz = get_keyz(txtpath)
            link = ppt_company_map[ppt_file_name]["link"]
            content_tag = ppt_company_map[ppt_file_name]["content_tags"]
            txtpath_corpus = txtpath.replace("sharepoint/test_pdf_text/","sharepoint/test_pdf_text_corpus/")
            txtpath_corpus = txtpath_corpus.replace(".txt","_corpus.pkl")
            print "txtpath_corpus: ", txtpath_corpus
            companies_list.append({"pptx": ifile, "txt": txtpath, "corpus":txtpath_corpus, "tokenz": tokenz, "file_tokenz": file_tokens, "companies": inter_company_list, "link": link, "content_tag": content_tag})
        except:
            skipped_files.append(ifile)
            skip_cnt += 1
            import traceback
            print traceback.format_exc()
    with open("companies_list.json", "w") as jf:
        json.dump(companies_list, jf, indent=4)
            
    with open("skipped_files.json", "w") as jf:
        json.dump({"files":skipped_files, "count":skip_cnt}, jf, indent=4)
if __name__ == '__main__':
    run()  