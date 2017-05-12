from bs4 import BeautifulSoup
import urllib2
import json
import sys
import re
import requests
# import pdb
reload(sys)
sys.setdefaultencoding('utf-8')
class WikiSummary(object):

    def __init__(self):
        self.req_obj = ""
        self.mapping_dict = {
                            # "area_served" : "geographic_presence",
                            "headquarters" : "headquarter",
                            "type" : "class",
                            "number_of_employees" : "employees"
                        }

    def parse_data(self, data, is_key):
        try:
            data = data.encode('ascii', 'replace')
            data = str(data).strip().lower().replace("?", " ")
            # data = data.replace('?', ' ')
            data = re.sub('\[\d+|\]', '', data)
            if is_key:
                data = re.sub("\s+", "_", data)
                if data in self.mapping_dict: data = self.mapping_dict[data]
        except Exception as e:
            print "Error:parse_data", e

        return data

    def get_info(self, site):
        # company = "oracle corporation"
        # company = re.sub("\s+", "_", company)
        # print company
        # site= "http://en.wikipedia.org/wiki/Aldi"
        # site = "http://en.wikipedia.org/wiki/" + company
        result = {}
        try:
            hdr = {'User-Agent': 'Mozilla/5.0'}
            req = urllib2.Request(site, headers=hdr)
            page = urllib2.urlopen(req)
            soup = BeautifulSoup(page.read(), 'lxml')
            table = soup.find('table', class_='infobox vcard')
            if table:
                for tr in table.find_all('tr'):
                    if tr.find('th'):
                        if str(tr.find('th').text).lower().strip() in ['key people']:
                            continue
                        else:
                            result[self.parse_data(tr.find('th').text, True)] = self.parse_data(tr.find('td').text, False)
            else:
                print "No result found"
        except Exception as e:
            print "Error:get_info", e

        return result

    def addData(self, overview_dict, data, key):
        try:
            if isinstance(overview_dict[key], list) and not overview_dict[key]:
                overview_dict[key].append(data[key])
            elif (isinstance(overview_dict[key], str) or isinstance(overview_dict[key], unicode)) and not overview_dict[key]:
                overview_dict[key] = data[key]
        except Exception as e:
            print "Error:addData", e

        return overview_dict
    
    def update_main_json(self, company, overview, req_obj):

        try:
            auth = {
                    "action": "opensearch",
                    "format": "json",
                    "formatversion": 2,
                    "search": company,
                    "namespace": 0,
                    "limit": 10,
                    "suggest": True
                }
        
            res = req_obj.get("https://en.wikipedia.org/w/api.php", params = auth)
            if res:
                res = res.json()
                if len(res) > 3 and len(res[3])> 0:
                    final_link = res[3][0]
                    data = self.get_info(final_link)
                    # print final_link
                    print "data: ", data
                    
                    for key in data.keys():
                        key = str(key)
                        if key == 'total_assets':
                            overview["key_financials"][key] = data[key]
                        elif key in overview:
                            overview = self.addData(overview, data, key)
                        else:
                            if key in overview["overview"]:
                                overview["overview"] = self.addData(overview["overview"], data, key)
                            elif key in overview["key_financials"]:
                                overview["key_financials"] = self.addData(overview["key_financials"], data, key)


                if overview.has_key("sources"):
                    overview["sources"].append("https://en.wikipedia.org/")
            
                country_list = list(set([location["Country"] for location in overview["overview"]["geographic_presence"]]))
                
                # print "countrylist ", country_list
                string = ""
                if country_list :
                    string = "Presence in " + ", ".join(country_list) 
                elif "area_served" in data:
                    string = data["area_served"]

                overview["overview"]["geographic_presence"] = string

        except Exception as e:
            print e.message


        # if overview.has_key("key_people"):
        #     del overview["key_people"]
        #
        # if overview.has_key("overview"):
        #     if overview["overview"].has_key("geographic_presence"):
        #         del overview["overview"]["geographic_presence"]

        
        
        return overview

    # def create_json(self, file_name, json_data):
    #     try:
    #         with open(file_name, 'w') as f:
    #             json.dump(json_data, f)
    #     except Exception as e:
    #         print e
    
    def wikiLogin(self):
        req_obj = requests.Session()

        return req_obj

if __name__ == '__main__':
    
    obj = WikiSummary()
    overview = json.load(open('overview.json', 'r'))
    req_obj = obj.wikiLogin()
    final_overview = obj.update_main_json(sys.argv[1], overview, req_obj)
    print final_overview