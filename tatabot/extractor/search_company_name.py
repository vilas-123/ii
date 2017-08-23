import sys
import json
from SPARQLWrapper import SPARQLWrapper, JSON
from nltk.stem.porter import *
import re

# stemmer = PorterStemmer()

def check_company_name(cleaner_obj, user_query, name, debug=False, search_type = "Company"):
    resultant = []
    result = []
    # blacklist = ["strategi", "competit", "research", "develop", "market", "distribut", "futur",
    #     "enhanc", "highlight", "risk", "blueprint", "scheme", "plan" , "retail", "circul"]

    # if stemmer.stem(name) not in blacklist:
    try:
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
    except Exception as e:
        print "Exception in Sparql", e

    
    resultant = []
    filter_dbpedia = []
    if result:
        for rslt in result["results"]["bindings"]:
            companyurl, company_name = "", ""
    
            if rslt and "companyname" in rslt:
                company_name = rslt["companyname"]["value"]
                
            if company_name:
                # if rslt and "companyurl" in rslt:
                #     companyurl = rslt["companyurl"]["value"]
                # if rslt and "wikiId" in rslt:
                #     wikiId = rslt["wikiId"]["value"]
                # resultant.append({"company_name": company_name, "companyurl": companyurl, "wikiId":wikiId})

                dbpedia_name = re.sub(r" +", " ", company_name.lower())

                # dbpedia_clean_name = cleaner_obj.synonymsMatch(dbpedia_name, True).strip().lower()
                # clean_user_query = cleaner_obj.synonymsMatch(user_query, True).strip().lower()

                if bool(re.search(r"\b"+ dbpedia_name +r"\b", user_query)):
                    if dbpedia_name not in filter_dbpedia: filter_dbpedia.append(dbpedia_name)
                # elif clean_user_query and dbpedia_clean_name and bool(re.search(r"\b"+ dbpedia_clean_name +r"\b", clean_user_query)):
                #     if dbpedia_name not in filter_dbpedia: filter_dbpedia.append(dbpedia_name)

                if filter_dbpedia:
                    break
                    
    return filter_dbpedia

if __name__ == '__main__':
    if len(sys.argv) == 2:
        company_name = sys.argv[1]
        print json.dumps(check_company_name(company_name, search_type = "Person"), indent=4)
    else:
        print "Please provide company name"
