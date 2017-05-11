import requests
import json
import pdb
import sys
from copy import deepcopy
from overview.overview_info import OverviewScrapper
from swot.swot_analysis import SWOTScrapper
from overview.wiki_infobox import WikiSummary

class OverviewSWOTCaller():
    def __init__(self):
        self.overview_obj = OverviewScrapper()
        self.swot_obj = SWOTScrapper()
        self.wiki_object = WikiSummary()
    
    def loginKable(self):
        auth = {
            "pwd":"evs@1234",
            "rme":"true",
            "uid":"Smriti.singh@tatacommunications.com"
            }
        req_obj = requests.Session()
        req_obj.get("https://intelligence.kable.co.uk/Account/GetBillingWithLogin/", params = auth)
        return req_obj
    
    def main(self, query):
        req_obj = self.loginKable()
        company_search_link  = "http://intelligence.kable.co.uk/ict-client-prospector/ClientProspectorQuery"
        summary_link = "http://intelligence.kable.co.uk/ict-client-prospector/Summary"
        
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
        if node_name:
            summary_link += "?Id="+ node_name
            summary_response = req_obj.get(summary_link).json()
            
            overview_json = self.overview_obj.scrapOverviewKable(summary_response)
            print "From Kable: ---", json.dumps(overview_json)
            
            wiki_req_obj = self.wiki_object.wikiLogin()
            self.wiki_object.update_main_json(query, overview_json, wiki_req_obj)
            print "\n\n\nFrom Wiki: ---", json.dumps(overview_json)
            # swot_json = self.swot_obj.scrapSWOTKable(summary_response)
            
            # print "overview_json:::\n\n",overview_json
            # print "\n\n\n\n\nswot_json:::\n\n",swot_json
            

if __name__ == '__main__':
    query = sys.argv[1]
    OverviewSWOTCaller().main(query)
            
            
            
    