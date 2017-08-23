import requests
import json
import pdb
import traceback
from common.get_proxy import GetProxyClass

def extractPersonOrgFromPAI(query):
    proxy_dict = GetProxyClass().getProxy()
    person_name = []
    org_name = []
    print "query to extractPersonOrgFromPAI --> ", query
    try:
        res = requests.get('http://35.162.246.88:5100/ex_ner?q='+str(query), proxies = proxy_dict, timeout = 3)
        print res
        if res.status_code == 200:
            result_json = res.json()
        
            for ner_dct in result_json:

                entity = ner_dct.get("entity", "")
                if entity in ["PERSON"]:
                    person_name.append(str(ner_dct.get("surface", "")))
                elif entity in ["COMPANY"]:
                    org_name.append(str(ner_dct.get("surface", "")))
                    
    except Exception, e:
        print "Exception in extractPersonFromPAI", e, traceback.format_exc()
        
    return person_name, org_name 

    
# print extractPersonOrgFromPAI("do you have Information of Genpact Global")    
# q_list = ["who is Ratan Tata?",
#           "tell Me Info about Tata Motors",
#           "who is mark sunday",
#           "Give me info about Sheryl Sandberg and Mark Zuckerberg of facebook?",
#           "where does Alan Dye live",
#           "Richard Howarth",
#           "why Tim Cook is a rice person",
#           "who is Anand Mahindra of Mahindra",
#           "who is Anand Mahindra",
#           "What is the position of Keshub Mahindra in the company"]
# for q in q_list:
#     print extractPersonOrgFromPAI(q)


