import requests
import json
import pdb
import sys

class SWOTScrapper(object):
    
    def __init__(self):
        pass

    def scrapSWOT(self, final_link, req_obj):
        
        summary_response = req_obj.get(final_link)

        print json.dumps(summary_response.json(), indent = 3)
        
    
if __name__ == '__main__':
    headers = {"Accept":"text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                "Connection":"keep-alive",
                "Content-Type":	"application/x-www-form-urlencoded",
                "User-Agent":"Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:53.0) Gecko/20100101 Firefox/53.0"
            }
    auth = {
        "pwd":"evs@1234",
        "rme":"true",
        "uid":"Smriti.singh@tatacommunications.com"
        }

    req_obj = requests.Session()
    req_obj.get("https://intelligence.kable.co.uk/Account/GetBillingWithLogin/", params = auth, headers = headers)
    
    company_search_link  = "http://intelligence.kable.co.uk/ict-client-prospector/ClientProspectorQuery"
    summary_link = "http://intelligence.kable.co.uk/ict-client-prospector/Summary"
    query = sys.argv[1]
    
    node_name = ""
    company_search_param = {
        "DimensionIdNumber" : "", 
        "AppliedDimensions" : "", 
        "SearchTerms" : query,
        "SearchByExactWord ": False,
        "ExpandMore" : "",
        "ReturnContracts" : False,
        "PageNumber" : "",
        "RecordsPerPage": "",
        "SortKeyName": "",
        "SortDirection": "",
        "Filters ": "",
        "CompareFilters ": "",
        "EqlExpression": "",
        "ItEventsRequired" : False,
        "MyprospectorId" : "",
        "GraphList" : False
    }

    search_response = req_obj.get(company_search_link, params = company_search_param)
    intermediate_res = search_response.json()
    
    if "ClientProspectors" in intermediate_res and len(intermediate_res["ClientProspectors"]) > 0:
        node_name = str(intermediate_res["ClientProspectors"][0]["ClientProspectorProperties"]["P_CompanyUrlNode"])
        

    summary_link += "?Id="+ node_name
    swot_obj = SWOTScrapper()
    swot_obj.scrapSWOT(summary_link, req_obj)
       
       
