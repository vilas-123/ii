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
        overview_json = json.load(open("overview.json", "r"))
        #incomplete code
