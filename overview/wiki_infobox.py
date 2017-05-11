from bs4 import BeautifulSoup
import urllib2
import json
import sys
import re

class wikiSummary(object):
    def __init__(self):
        self.mapping_dict = {
                            "area_served" : "geographic_presence",
                            "headquarters" : "headquarter",
                            "type" : "class",
                            "number_of_employees" : "employees"
                        }

    def parse_data(self, data, is_key):
        data = str(data).strip().lower().replace("?", " ")
        data = data.encode('ascii', 'replace')
        # data = data.replace('?', ' ')
        data = re.sub('\[\d+|\]', '', data)
        if is_key:
            data = re.sub("\s+", "_", data)
            if data in self.mapping_dict: data = self.mapping_dict[data]
        return data

    def get_info(self, company):
        # company = "oracle corporation"
        company = re.sub("\s+", "_", company)
        print company
        # site= "http://en.wikipedia.org/wiki/Aldi"
        site = "http://en.wikipedia.org/wiki/" + company
        hdr = {'User-Agent': 'Mozilla/5.0'}
        req = urllib2.Request(site, headers=hdr)
        page = urllib2.urlopen(req)
        soup = BeautifulSoup(page.read(), 'lxml')
        table = soup.find('table', class_='infobox vcard')
        result = {}
        exceptional_row_count = 0
        if table:
            for tr in table.find_all('tr'):
                if tr.find('th'):
                    result[self.parse_data(tr.find('th').text, True)] = self.parse_data(tr.find('td').text, False)
                    # result[tr.find('th').text] = tr.find('td').text
                else:
                    # the first row Logos fall here
                    exceptional_row_count += 1
            if exceptional_row_count > 1:
                # print 'WARNING ExceptionalRow>1: ', table
                None
        else:
            print "No result found"

        # self.create_json('data.json', result)
        return result

    def addData(self, overview_dict, data, key):
        if isinstance(overview_dict[key], list) and not overview_dict[key]:
            overview_dict[key].append(data[key])
        elif (isinstance(overview_dict[key], str) or isinstance(overview_dict[key], unicode)) and not overview_dict[key]:
            overview_dict[key] = data[key]
        return overview_dict
    
    def update_main_json(self, company):
        data = self.get_info(company)
        try:
            overview = json.load(open('overview.json', 'r'))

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
                    elif key in overview["total_ict_spend"]:
                        overview["total_ict_spend"] = self.addData(overview["total_ict_spend"], data, key)


        except Exception as e:
            print e.message
        return overview

    # def create_json(self, file_name, json_data):
    #     try:
    #         with open(file_name, 'w') as f:
    #             json.dump(json_data, f)
    #     except Exception as e:
    #         print e

if __name__ == '__main__':
    reload(sys)
    sys.setdefaultencoding('utf-8')

    obj = wikiSummary()
    final_overview = obj.update_main_json(sys.argv[1])
    print final_overview