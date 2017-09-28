import requests
import simplejson as json
import re
import os
from geotext import GeoText
import json
import requests
import simplejson as json
import re
import os
from geotext import GeoText
import traceback
from bs4 import BeautifulSoup
from collections import Counter
from common.get_proxy import GetProxyClass


class SearchBing(object):
    def __init__(self):
        self.proxy_dict = GetProxyClass().getProxy()
    
    def get_locations(self, companies):
        print "Entered in get locations from bing"
        final_country_code = []
        list_of_url = []
        html_string_list = []
        list_keyword = ["Contact" ]#, "North" , "south" , "east" , "west" , "location" , "Official Site" , "Locations"]
        list_ignoreWord = ["CFO Barometer" , "companies.naukri.com "]
        
        list_json = self.main(companies)
        print "List of countries from bing : ", list_json
        for word in list_keyword:
            for path in list_json:
                with open(path) as f:
                    d = json.load(f)
                    
                    if "webPages" in d and  "value" in d["webPages"]:
                          list_of_url.append(d["webPages"]["webSearchUrl"])
                          for dct in d["webPages"]["value"]:
                            if any(map(lambda x:x in dct["name"], list_ignoreWord)):
                                    continue
                            if word in  dct["name"]:
                                list_of_url.append(dct["url"])
                            if "deepLinks" in   dct:
                                for links in dct["deepLinks"] :
                                    if any(map(lambda x:x in dct["name"], list_ignoreWord)):
                                        continue
                                    if word in links["name"] :
                                        list_of_url.append(links["url"])
                                        
        print "list_of_url", list_of_url, "\n\n"
        for original_url in list_of_url:
            try:
                r = requests.get(original_url, stream=True, proxies = self.proxy_dict)
                data = r.text
                my_main_soup = BeautifulSoup(data, 'lxml')
            
                if my_main_soup:
                    print "my_main_soup"
                    main_div = my_main_soup.find('link', rel="canonical")
                    if main_div:
                        print "main_div",main_div
                        htmlString=  str(main_div.attrs["href"])
                        html_string_list.append(htmlString)
            except Exception as e:
                 print "Error::main_Method:" , e.message ,traceback.format_exc()
                 
                           
        my_dict = {i:html_string_list.count(i) for i in html_string_list}
        
        final_score_dct = dict(Counter(my_dict).most_common(5))
        print final_score_dct
        
        for link in final_score_dct.keys():
            html = requests.get(link, proxies = self.proxy_dict)
            html_data =  html.text            
            get_code = GeoText(html_data).country_mentions

            final_country_code.extend((list(set(get_code))))
            
        print "final_country_code", link, "\n", final_country_code
            
        return final_country_code, final_score_dct
    
    def main(self, companies):
        list_json = []
        location_synm = ["contact Us" , "location" , "locations" ,"global offices", "Corporate Offices & Headquarters", "offices", "offices around world", "office locations", "work locations", "locations", "Offices Around The World", "global presense"]
        
        for each_company in companies:
            folder_name = re.sub(" +|\.", "", each_company.strip())
            print os.getcwd(), folder_name, each_company
            
            path = os.getcwd() + '/geographic/' + folder_name
            
            if not os.path.exists(path):
                os.mkdir(path)
                
            for each_loc in location_synm:
                query = each_company + ' ' + each_loc
                # query = self.urlify(query, len(query))
                data = self.bingSearch(query)
                if data:
                    file_name = path +"/"+each_loc.replace(' ', '_') + ".json"
                    with open(file_name , 'w') as f:
                        list_json.append(file_name)
                        json.dump(data, f, indent=4)
                
        return  list_json
    
   
    def bingSearch(self, query):
        url = 'https://api.cognitive.microsoft.com/bing/v5.0/search'
        # query string parameters
        payload = {'q': query, 'count': 10, 'offset': 0}
        # custom hea
       
        headers = {'Ocp-Apim-Subscription-Key': 'eac9c65d81e14e6cbc6c97a006075d46'}
        # make GET request
        r = requests.get(url, params=payload, headers=headers, proxies = self.proxy_dict)
        # get JSON response
        return r.json()

    def urlify(in_string, in_string_length):
        return ''.join('%20' if c == ' ' else c for c in in_string[:in_string_length])

if __name__ == '__main__':
    SearchBing().get_locations(["wipro"])
    
    # https://www.bing.com/cr?IG=06062AA8A1A94935AB6160E512B613E8&CID=364113099E266F4931BF19C59FC36E98&rd=1&h=Z_UW1snfzRfzUz4nWD56zbOpc_F2cxYxeLZ0VjnR-rM&v=1&r=https%3a%2f%2fwww.bing.com%2fsearch%3fq%3dwipro%2bwork%2blocations&p=DevEx,5291.1', 'http://www.bing.com/cr?IG=06062AA8A1A94935AB6160E512B613E8&CID=364113099E266F4931BF19C59FC36E98&rd=1&h=h_B5DgnJAoXCS1nra3yFxOOp-8GCrGcbidE72xT4jGc&v=1&r=http%3a%2f%2fwww.wipro.com%2fcontact%2flocations%2findia%2f&p=DevEx,5105.1

