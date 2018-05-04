import redis
import gearman
import json
import re
import requests
import traceback
import sys
from copy import deepcopy
from common.get_proxy import GetProxyClass
from bs4 import BeautifulSoup
from overview.search_company_name import check_company_name
from helper.cleaner import Cleaner
from common.mongo_get_store import MongoGetStore
from preprocess.summarization_gensim import Summarize
from common.network_IO_requests import Helper
reload(sys)
sys.setdefaultencoding('utf-8')


class OverviewWikiCrawler(Helper):

    def __init__(self):
        super(OverviewWikiCrawler, self).__init__()
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        self.mongo_obj = MongoGetStore()
        self.proxy_dict = GetProxyClass().getProxy()
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=12)
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task("tata_overview_wikipedia", self.overviewWikiCrawler )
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

        comp_url = ""
        orginal_com_name = ""
        search_term = ""
        company_name = ""
        company_id = ""
        overview_json = {}

        data_dict = json.loads(gdata.data)
        company_dict = data_dict["company_data"]
        data_dict["data"] = {}
        data_dict["crawler_type"] = "overview"
        data_dict["crawler_name"] = "wikipedia"
        data_dict["fresh_data"] = False
        unique_id = data_dict["unique_id"]
        company_data_list = data_dict["company_data"]
        data_from_mongo = data_dict[unique_id].get("wikipedia", {})
        crawl_status = data_dict[unique_id].get("wikipedia_crawl_status", True)

        if company_data_list:
            company_dict = company_data_list[0]
        if company_dict:
            company_name = company_dict["company_name"]
            company_id = company_dict["id"]
            comp_url = company_dict["stripped_url"]
            search_term = company_dict["search_term"]

        if crawl_status:
            try:
                final_link = ""
                data = {}
                if search_term:
                    data_dict["fresh_data"] = True
                    final_link = self.getFinalLink(company_name, search_term, comp_url)
                    print "final_link:  ", final_link
                    data = self.get_info(final_link)

                with open("./overview/overview.json", "r") as overview_file:
                    overview_json = json.load(overview_file)
                overview_json = self.wikiMerger(data, overview_json, comp_url, company_name, final_link)

                if "description" in overview_json["overview"] and overview_json["overview"]["description"]:
                    overview_json["overview"]["description"] = overview_json["overview"]["description"].replace('"', '&quot;')
                    overview_json["overview"]["summarized_description"] = self.summarize_obj.run(overview_json["overview"]["description"])
                data_dict["data"] = overview_json

            except Exception as e:
                print e
        else:
            data_dict["data"] = data_from_mongo

        self.gm_client.submit_job("tata_overview_accumulator", json.dumps(data_dict), background= True)
        return json.dumps(overview_json)

    def parse_data(self, data, is_key):
        try:
            data = data.encode('ascii', 'replace')
            data = str(data).strip().lower().replace("?", " ")
            data = re.sub('\[\d+|\]', '', data)
            if is_key:
                data = re.sub("\s+", "_", data)
                if data in self.mapping_dict: data = self.mapping_dict[data]
        except Exception as e:
            print "Error:parse_data", e
        return data

    def get_info(self, site):

        result = {}
        _, status_code, page = self.requestHandler("wiki", site)
        soup = BeautifulSoup(page, 'lxml')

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
            resultant = check_company_name(query)
            if isinstance(resultant, list) and resultant:
                try:
                    if comp_url:
                        for res in resultant:
                            wiki_comp = re.sub("\s+", " ",  res["company_name"].lower())
                            if comp_url in res["companyurl"] or (original_comp_name in  wiki_comp or wiki_comp in original_comp_name):
                                wikiId = res["wikiId"]
                                break

                    if not wikiId:
                        wikiId = resultant[0]["wikiId"]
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

            if overview.has_key("overview") and overview["overview"].has_key("description") and (not overview["overview"]["description"]):
                overview["overview"]["description"] = data["overview"]
                if "founder" in overview["overview"] and isinstance(overview["overview"]["founder"], list):
                    overview["overview"]["founder"] = ", ".join(overview["overview"]["founder"])

            if overview.has_key("source_link") and wiki_link:
                overview["source_link"].append(wiki_link)

        string = ""
        if "area_served" in data: string = "Located " + str(data["area_served"])
        overview["overview"]["geographic_presence"] = string

        for overview_k, overview_val in overview["overview"].iteritems():
            if isinstance(overview_val, str) or isinstance(overview_val, unicode) and overview_k in ["headquarter", "address"]:
                overview["overview"][overview_k] = str(overview_val).strip().title()

        return overview

if __name__ == '__main__':
    OverviewWikiCrawler().gm_worker.work()
