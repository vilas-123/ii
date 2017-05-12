import requests
import json
import pdb
import sys
from copy import deepcopy
from overview.overview_info import OverviewScrapper
from swot.swot_analysis import SWOTScrapper
from overview.wiki_infobox import WikiSummary
from common.iv import addData, getOverview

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
    
    def login_iv(self):
        login_data = dict(userId = "Pritesh.saparia@tatacommunications.com",password ="$Insightsdb17")
        req_obj = requests.Session()
        req_obj.post("https://my.insideview.com/iv/login.do", login_data)
        return req_obj
    
    def main(self, query):
        req_obj = self.loginKable()
        company_search_link  = "http://intelligence.kable.co.uk/ict-client-prospector/ClientProspectorQuery"
        summary_link = "http://intelligence.kable.co.uk/ict-client-prospector/Summary"
        
        node_name = ""
        summary_response = {}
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
        
   
        if intermediate_res and "ClientProspectors" in intermediate_res and intermediate_res["ClientProspectors"] and len(intermediate_res["ClientProspectors"]) > 0:
            node_name = str(intermediate_res["ClientProspectors"][0]["ClientProspectorProperties"]["P_CompanyUrlNode"])
            pid = str(intermediate_res["ClientProspectors"][0]["ClientProspectorProperties"]["P_Id"])
        if node_name:
            summary_link += "?Id="+ node_name
            summary_response = req_obj.get(summary_link).json()

        kable_json = self.overview_obj.scrapOverviewKable(summary_response)
        print "From Kable: ---", json.dumps(kable_json)
        
        iv_json = getOverview(self.login_iv(), {"company_id" : "597302", "site_link": "https://my.insideview.com/iv/companyinfo.do?methodToCall=overview&id=597302&searchString=genpact&searchIndex=0&pageIndex=0"})
        iv_json = addData(kable_json, iv_json)
        print "\n\n\nFrom IV: ---", json.dumps(iv_json)
        
        # wiki_json = self.wiki_object.update_main_json(query, iv_json, self.wiki_object.wikiLogin())
        wiki_json = self.wiki_object.update_main_json(query, kable_json, self.wiki_object.wikiLogin())

        print "\n\n\nFrom Wiki: ---", json.dumps(wiki_json)
        
        # swot_json = self.swot_obj.scrapSWOTKable(summary_response)
        
        # print "overview_json:::\n\n",overview_json
        # print "\n\n\n\n\nswot_json:::\n\n",json.dumps(swot_json)
            

if __name__ == '__main__':
    query = sys.argv[1]
    OverviewSWOTCaller().main(query)
            
            
            
    