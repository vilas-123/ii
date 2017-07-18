from bs4 import BeautifulSoup
import json
import sys
import re
import requests
from search_company_name import check_company_name
from common.get_proxy import GetProxyClass
from helper.cleaner import Cleaner
import traceback
from copy import deepcopy
# import pdb
reload(sys)
sys.setdefaultencoding('utf-8')
class WikiSummary(object):

    def __init__(self):
        self.req_obj = ""
        self.cln_obj = Cleaner()
        self.mapping_dict = {
                            # "area_served" : "geographic_presence",
                            "headquarters" : "headquarter",
                            "type" : "class",
                            "number_of_employees" : "employees"
                        }
        self.proxy_dict = GetProxyClass().getProxy()
        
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

        result = {}
        try:
            
            req_obj = self.wikiLogin()
            page = req_obj.get(site , proxies = self.proxy_dict)
            soup = BeautifulSoup(page.content, 'lxml')

            try:
                caption_div = soup.find('caption', class_='fn org')
                if caption_div:                    
                    result["wiki_company_name"] = re.sub("\s+", " ",  str(caption_div.text.lower()))
                    print 'result["wiki_company_name"]: ', result["wiki_company_name"]
                div = soup.find('div', class_='mw-parser-output')
                
                if div:
                    para = div.find_all('p')
                    if para:
                        mystr = re.sub(r'\[\d+\]', '', para[0].text)
                        if len(mystr.split(' ')) <=16 and para[1]: # If number of words got from paragraph are very less
                            mystr = mystr + " " + re.sub(r'\[\d+\]', '', para[1].text)

                        result["overview"] = mystr

            except Exception as e:
                pass
            
            table = soup.find('table', class_='infobox vcard')
            if table:
                for tr in table.find_all('tr'):
                    if tr.find('th'):
                        if str(tr.find('th').text).lower().strip() not in ['key people']:
                            try:
                                result[self.parse_data(tr.find('th').text, True)] = self.parse_data(tr.find('td').text, False)
                            except:
                                print traceback.form()
            else:
                print "No result found"
        except Exception as e:
            print "Error:get_info", e
            return result
        # print json.dumps(result, indent =4)
        if result:
            result["sources"] = [ site ]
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
    
    def getFinalLink(self, original_comp_name, query, comp_url):
        wikiId = ""
        link = ""
        try:
            # print "comp_url: ", comp_url
            resultant = check_company_name(query)
            
            if isinstance(resultant, list):
                if len(resultant) > 0:
                    try:
                        if comp_url:
                            for res in resultant:
                                wiki_comp = re.sub("\s+", " ",  res["company_name"].lower())
                                if comp_url in res["companyurl"] or (original_comp_name in  wiki_comp or wiki_comp in original_comp_name):
                                    wikiId =   res["wikiId"]
                        if not wikiId:
                            wikiId = resultant[0]["wikiId"]
                        # print "wikiId :: ", wikiId 
                    except Exception as e:
                        print "Error in link : ", e
            if wikiId:
                link = "http://en.wikipedia.org/?curid="+str(wikiId)
        except:
            print traceback.format_exc()
        return link
    
    def wikiMerger(self, data, overview, comp_url, orginal_com_name, wiki_link):
        website_flag = False
        if "website" in data:
            data["website"] = data["website"].replace("www.", "").replace("http://", "").strip()
            website_flag = comp_url and data["website"] and comp_url == data["website"]

        name_flag = "wiki_company_name" in data and data["wiki_company_name"] and orginal_com_name and orginal_com_name == data["wiki_company_name"] 
        
        # if "website" in data and overview["overview"]["website"] and data["website"] and (k_comp_url in data["website"] or data["website"].strip() in overview["overview"]["website"]):
        if website_flag or name_flag:
            print "company in wiki found! "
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
            # print "--===========------", data["overview"]
            if overview.has_key("overview") and overview["overview"].has_key("description") and (not overview["overview"]["description"]):
                overview["overview"]["description"] = data["overview"]
                
            if overview.has_key("sources"):
                if wiki_link:
                    overview["sources"].append(wiki_link)
        
        country_list = sorted(list(set([location["Country"] for location in overview["overview"]["geographic_presence"]])))
        
        address_keys = ["City", "Country"]
        address_list = []
        string = ""

        for loc in overview["overview"]["geographic_presence"]:
            if "IsHeadOffice" in loc and loc["IsHeadOffice"]:
                for a_key in address_keys:
                    if a_key in loc and loc[a_key]: address_list.append(loc[a_key])
                break
       
        if address_list: overview["overview"]["headquarter"] = ", ".join(address_list)
        if country_list : string = "Located in " + ", ".join(country_list) 
        elif "area_served" in data: string = "Located " + str(data["area_served"])

        overview["overview"]["geographic_presence"] = string

        for overview_k, overview_val in overview["overview"].iteritems():
            if isinstance(overview_val, str) or isinstance(overview_val, unicode) and overview_k in ["headquarter", "address"]:
                overview["overview"][overview_k] = str(overview_val).strip().title()

        return overview

    def update_main_json(self, original_comp_name, company, comp_url, overview, req_obj):

        try:
            final_link = ""
            data = {}
            if company:
                final_link = self.getFinalLink(original_comp_name, company, comp_url)
                print "final_link:  ", final_link
                data = self.get_info(final_link)
                
        except Exception as e:
            print e.message

        # if overview.has_key("key_people"):
        #     del overview["key_people"]
        #
        # if overview.has_key("overview"):
        #     if overview["overview"].has_key("geographic_presence"):
        #         del overview["overview"]["geographic_presence"]

        return data, overview, final_link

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
    obj.get_info("https://en.wikipedia.org/?curid=7529378")
    # overview = json.load(open('overview.json', 'r'))
    # req_obj = obj.wikiLogin()
    # final_overview = obj.update_main_json(sys.argv[1], overview, req_obj)
    # print final_overview