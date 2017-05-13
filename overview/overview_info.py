import requests
import json
import pdb
import sys
from copy import deepcopy

class OverviewScrapper(object):
    
    def __init__(self ):
        pass

    def nestedSet(self, dic, keys, value):
        for key in keys[:-1]:
            dic = dic.setdefault(key, {})
        dic[keys[-1]] = value

    def scrapOverviewKable(self, summary_response):
        print "\n\tInside scrapOverviewKable"
        overview_json = json.load(open("./overview/overview.json", "r"))
        overview_mapper = {   "CompanyWebsiteUrl" : [ "overview", "website" ],
                                # "KeyEmployees" : ["key_people"], "Products" : ["products"],
                                "Overview" : ["overview", "description"],
                                "Revenue" : ["key_financials", "revenue"],
                                "FiscalYearEnd" : ["key_financials", "fiscal_year_end"],
                                "TotalEmployees" : ["overview", "employees"],
                                "BusinessSegment" : ["segments"],
                                "Locations" : ["overview", "geographic_presence"]
                            }
        for k, v in overview_mapper.items():
            if k in summary_response:
                self.nestedSet(overview_json, v, summary_response[k])

        overview_json["sources"].append("https://intelligence.kable.co.uk")
        print "\n\tInside scrapOverviewKable::: overview_json", overview_json
        return overview_json