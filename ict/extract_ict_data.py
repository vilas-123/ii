import requests
import json
import sys
import pprint

class ICTScrapper(object):
    
    def __init__(self):
        pass
    
    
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
    company_search_link  = "https://technology.globaldata.com/ict-client-prospector/ClientProspectorQuery"
    summary_link = "https://technology.globaldata.com/ict-client-prospector/Summary"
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
    companyData = (intermediate_res['ClientProspectors'][0]['ClientProspectorProperties'])
    
    with open('finalICTformat.json','r') as json_data:
        jsonFormat = json.load(json_data)
    keysInFormat = jsonFormat.keys()
    
    for key in keysInFormat:
        jsonFormat[key]['budget_numerical'] = companyData[key]

    with open('extractedData.json', 'w') as outfile:
        json.dump(jsonFormat, outfile , indent = 2)
    req_obj.close()
       
       
