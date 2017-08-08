import sys
import json
from SPARQLWrapper import SPARQLWrapper, JSON
from nltk.stem.porter import *
import re
# stemmer = PorterStemmer()

def check_company_name(name, debug=False, search_type = "Company"):
    resultant = []
    # blacklist = ["strategi", "competit", "research", "develop", "market", "distribut", "futur",
    #     "enhanc", "highlight", "risk", "blueprint", "scheme", "plan" , "retail", "circul"]

    # if stemmer.stem(name) not in blacklist:
    sparql = SPARQLWrapper("http://dbpedia.org/sparql")
    sparql.setReturnFormat(JSON)
    query = """prefix dbpedia-owl: <http://dbpedia.org/ontology/>

    select distinct ?y as ?companyname, ?url as ?companyurl, ?wikiId
    where {
      ?company a dbpedia-owl:"""+search_type+""".
      OPTIONAL { ?company dbp:homepage ?url. }
      OPTIONAL { ?company dbo:wikiPageID ?wikiId. }
      ?company rdfs:label ?y.
      FILTER (langMatches(lang(?y),"en")).
      FILTER regex(?y, \"\\\\b""" + name + """\\\\w?(?<=\\\\w)\\\\b\", "i")
    }
    """
    sparql.setQuery(query)
    result = sparql.query().convert()

    resultant = []

    for rslt in result["results"]["bindings"]:
        companyurl, company_name = "", ""

        if rslt and "companyname" in rslt:
            company_name = rslt["companyname"]["value"]
            # print '\(\s*' + name.lower().strip() + '\s*\)'
            # print company_name.lower().strip()
        if company_name:
            m = re.search('\(\s*' + name.lower().strip() + '\s*\)', company_name.lower().strip())
            if m:
                company_name = ""
        if company_name:
            if rslt and "companyurl" in rslt:
                companyurl = rslt["companyurl"]["value"]
            if rslt and "wikiId" in rslt:
                wikiId = rslt["wikiId"]["value"]
            resultant.append({"company_name": company_name, "companyurl": companyurl, "wikiId":wikiId})
    print "resultant", resultant
    return resultant

if __name__ == '__main__':
    if len(sys.argv) == 2:
        company_name = sys.argv[1]
        print json.dumps(check_company_name(company_name, search_type = "Company"), indent=4)
    else:
        print "Please provide company name"
