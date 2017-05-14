import requests
import json
import pdb
import sys
from copy import deepcopy
import traceback
reload(sys)
sys.setdefaultencoding('utf-8')

class SWOTScrapper(object):
    
    def __init__(self):
        pass

    def nestedSet(self, dic, keys, value):
        try:
            for key in keys[:-1]:
                dic = dic.setdefault(key, {})
            if value == None:
                dic[keys[-1]] = []
            else:
                dic[keys[-1]] = value
        except:
            print traceback.format_exc()

    def scrapSWOTKable(self, summary_response):
        try:
            swot_json = json.load(open("./swot/swot_analysis.json", "r"))
            swot_mapper = { "Strengths" : ["swot", "strengths"], "Weaknesses" : ["swot", "weaknesses"], "Opportunities" : ["swot", "opportunities"], "Threats" : ["swot", "threats"], "SwotOverview" : ["summary"]}
            
            for k, v in swot_mapper.items():
                if k in summary_response:
                    self.nestedSet(swot_json, v, summary_response[k])
        
            swot_json["sources"].append("https://intelligence.kable.co.uk")
        except:
            print traceback.format_exc()
        return swot_json

