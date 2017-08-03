import requests
import json
import re
import sys
import redis
import gearman
from copy import deepcopy
import pickle
from socketIO_client import SocketIO
import time
from time import sleep
from common.get_proxy import GetProxyClass
import traceback
from bs4 import BeautifulSoup
import json
import sys
import re
import requests
from overview.search_company_name import check_company_name
from common.get_proxy import GetProxyClass
from helper.cleaner import Cleaner
import traceback
from copy import deepcopy
from common.mongo_get_store import MongoGetStore
from preprocess.summarization_gensim import Summarize
import sys
reload(sys)
sys.setdefaultencoding('utf-8')


class OverviewWikiCrawler(object):

    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        # with open("./web/ui_config.json") as ui_file:
        #     self.ui_config = json.load(ui_file)
        self.mongo_obj = MongoGetStore()
        self.proxy_dict = GetProxyClass().getProxy()
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=12)
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["overview_wikipedia"]), self.overviewWikiCrawler )
        self.req_obj = ""
        self.cln_obj = Cleaner()
        self.summarize_obj = Summarize()
        self.mapping_dict = {
                            # "area_served" : "geographic_presence",
                            "headquarters" : "headquarter",
                            "type" : "class",
                            "number_of_employees" : "employees"
                        }
        self.proxy_dict = GetProxyClass().getProxy()
        
    def overviewWikiCrawler(self, gjob, gdata):
        
        # def overviewWikiCrawler(self, original_comp_name, company, comp_url, overview, req_obj):
        data_dict = json.loads(gdata.data)
        company_dict = data_dict["company_data"]
        comp_url = ""
        orginal_com_name = ""
        search_term = ""
        data_dict["data"] = {}
        data_dict["crawler_type"] = "overview"
        data_dict["crawler_name"] = "wikipedia"
        data_dict["fresh_data"] = False
        company_name = ""
        company_id = ""
        company_dict = data_dict["company_data"]
        data_from_mongo = {}
        
        if company_dict:
            company_name = company_dict[0]["company_name"]
            company_id = company_dict[0]["id"]
            comp_url = company_dict[0]["stripped_url"]
            search_term = company_dict[0]["search_term"]
            
        req_obj = { "collection_name": self.config["overview_collection"],  "company_id": company_id }
        
        for record in self.mongo_obj.getCompanyData(req_obj):
            
            if "wikipedia" in record.get("source_name", ""):
                data_from_mongo = record["company_data"]
                data_dict["data"] = data_from_mongo
                break
            
        if not data_from_mongo:
            try:
                try:
                    final_link = ""
                    data = {}
                    if search_term:
                        data_dict["fresh_data"] = True
                        final_link = self.getFinalLink(company_name, search_term, comp_url)
                        print "final_link:  ", final_link
                        data = self.get_info(final_link)
                        
                except Exception as e:
                    print e.message
                
                overview_json = json.load(open("./overview/overview.json", "r"))
                overview_json = self.wikiMerger(data, overview_json, comp_url, company_name, final_link)
                
                if "description" in overview_json["overview"] and overview_json["overview"]["description"]:
                    overview_json["overview"]["description"] = overview_json["overview"]["description"].replace('"', '&quot;')
                    overview_json["overview"]["summarized_description"] = self.summarize_obj.run(overview_json["overview"]["description"])
                data_dict["data"] = overview_json
            except Exception as e:
                print e
            
        self.gm_client.submit_job(str(self.worker_names["overview_accumulator"]), json.dumps(data_dict), background= True)

        return json.dumps(overview_json)
        # return data, overview, final_link

            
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
        # if result:
            # result["sources"] = [ site ]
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
                        print "Error in link : ", e, traceback.format_exc()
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
                if "founder" in overview["overview"] and isinstance(overview["overview"]["founder"], list):
                    overview["overview"]["founder"] = ", ".join(overview["overview"]["founder"])
                
            if overview.has_key("source_link"):
                if wiki_link:
                    overview["source_link"].append(wiki_link)
        
        
        string = ""
        if "area_served" in data: string = "Located " + str(data["area_served"])

        overview["overview"]["geographic_presence"] = string

        for overview_k, overview_val in overview["overview"].iteritems():
            if isinstance(overview_val, str) or isinstance(overview_val, unicode) and overview_k in ["headquarter", "address"]:
                overview["overview"][overview_k] = str(overview_val).strip().title()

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
    OverviewWikiCrawler().gm_worker.work()

# if __name__ == '__main__':
#     
    # obj = OverviewWikiCrawler()
    # print obj.get_info("https://en.wikipedia.org/?curid=7529378")
    # overview = json.load(open('overview.json', 'r'))
    # req_obj = obj.wikiLogin()
    # final_overview = obj.update_main_json(sys.argv[1], overview, req_obj)
    # print final_overview
    
    
    
    