import sys
import json
from SPARQLWrapper import SPARQLWrapper, JSON

def check_company_name(name, debug=False):                    
    sparql = SPARQLWrapper("http://dbpedia.org/sparql")
    sparql.setReturnFormat(JSON)     
    query = """prefix dbpedia-owl: <http://dbpedia.org/ontology/>
                                          
    select distinct ?y as ?companyname, ?url as ?companyurl, ?wikiId
    where {                                
      ?company a dbpedia-owl:Company.                                             
      OPTIONAL { ?company dbp:homepage ?url. }
      OPTIONAL { ?company dbo:wikiPageID ?wikiId. }
      ?company rdfs:label ?y.
      FILTER (langMatches(lang(?y),"en")).
      FILTER regex(?y, \"\\\\b""" + name + """\\\\w?(?<=\\\\w)\\\\b\", "i")
    }
    """
    if debug:
        print "query", query
    sparql.setQuery(query)
    result = sparql.query().convert()

    resultant = []                                   
    for rslt in result["results"]["bindings"]:             
        companyurl, company_name = "", ""
        if rslt and "companyname" in rslt:                           
            company_name = rslt["companyname"]["value"]
        if rslt and "companyurl" in rslt:                  
            companyurl = rslt["companyurl"]["value"]
        if rslt and "wikiId" in rslt:                  
            wikiId = rslt["wikiId"]["value"]
        resultant.append({"company_name": company_name, "companyurl": companyurl, "wikiId":wikiId})
    
    return resultant

if __name__ == '__main__':
    if len(sys.argv) == 2:
        company_name = sys.argv[1]
        print json.dumps(check_company_name(company_name), indent=4)
    else:
        print "Please provide company name"