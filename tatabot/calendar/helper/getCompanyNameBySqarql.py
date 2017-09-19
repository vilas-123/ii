import sys
import json
from geopy.geocoders import Nominatim
from SPARQLWrapper import SPARQLWrapper, JSON
geolocator = Nominatim()

def getCityAndCountry(lat, longt):
    city, country_code = "", ""
    try:
        location = geolocator.reverse(str(longt) +"," + str(lat), language='en')
        if location:
            # print location.address
            if "city" in location.raw["address"]:
                city = location.raw["address"]["city"]
            if "country_code" in location.raw["address"]:
                country_code = location.raw["address"]["country_code"]
    except:
        print "Error in geopy!!!!!"
    return city, country_code

def check_company_name(url_http, debug=False):
    try:
        sparql = SPARQLWrapper("http://dbpedia.org/sparql")
        sparql.setReturnFormat(JSON)
        query = """prefix dbpedia-owl: <http://dbpedia.org/ontology/>
                                              
        select distinct ?name, ?lat, ?longt
        where { 
          ?company dbp:name ?name.
          ?company a dbpedia-owl:Company. 
          {
             ?company dbo:wikiPageExternalLink	?link
             FILTER regex(?link, \"^"""+ url_http + """$\") 
          }UNION
          {
             ?company dbo:wikiPageExternalLink	?link
             FILTER regex(?link, \"^"""+ url_http.replace("http","https") + """$\") 
          }
          FILTER (langMatches(lang(?name),"en")).
          ?company geo:lat ?longt .
          ?company geo:long ?lat  .
    
        }
        """
        sparql.setQuery(query)
        result = sparql.query().convert()
    
        resultant = []                                   
        for rslt in result["results"]["bindings"]:             
            company_name, city , country= "", "", ""
            if rslt and "name" in rslt:                           
                company_name = rslt["name"]["value"]
            if rslt and "lat" in rslt:                           
                lat = rslt["lat"]["value"]
            if rslt and "longt" in rslt:                           
                longt = rslt["longt"]["value"]
            if lat and longt:
                city, country = getCityAndCountry(lat, longt)
            resultant.append({"company_name": company_name, "city":city,"country":country})
    except:
        print "Error in dbpedia!!!!!"
    
    return resultant

if __name__ == '__main__':
    if len(sys.argv) == 2:
        company_name = sys.argv[1]
        print json.dumps(check_company_name(company_name), indent=4)
    else:
        print "Please provide company name"