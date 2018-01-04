from BeautifulSoup import BeautifulSoup, Tag
import requests
import traceback
import json
import re
from fuzzywuzzy import fuzz
import gearman
import time
from dateutil.parser import parse
from common.mongo_get_store import MongoGetStore
from common.get_proxy import GetProxyClass
import time

import datetime

from recent_development.relevant_checker import *
from recent_development.news_heading_relevancy import NewsHeadingRelevancy

class PrnewsCrawler(object):
    def __init__(self):
        print "\n Inside PrnewsCrawler "
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.mongo_obj = MongoGetStore()
        self.proxy_dict = GetProxyClass().getProxy()
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.change = {"&nbsp;":" ",
                       "&amp;":"&",
                       '""':'"',
                       '&lt;'   : '<',
                       '&gt;'  : '>',
                       '&quot;' : '"'}
        with open('extract_company_name/tata_n_abbr_comp.json', 'r') as fr:
            self.abbrev_data = json.load(fr)
        self.gm_worker.register_task(str(self.worker_names["recent_development_prnews"]), self.main)

    def cleaner(self, line):
        line = re.sub(r'[^a-zA-Z0-9 ]', ' ', line.lower())
        line = re.sub(r'\s+', ' ', line)
        line = line.strip()
        return line

    def getMarkText(self, mark_list, raw_text ):
        try:
            # print "\n separate mark tags elements by space : "
            mtext_list = []
            tagdata = ""
            new_tagdata = ""
            cleaned_text = ""
            counter = 0
            if mark_list:
                for element in mark_list:
                    mtext_list.append(element.text)

            for tag in mtext_list:
                if tag in raw_text:
                    raw_text = re.sub(tag," "+ tag +" ", raw_text)
            cleaned_text = re.sub("\s+", " ", raw_text)

        except Exception as e:
            print "\n Error in mark", traceback.format_exc()
        return cleaned_text

    def removeUnwantedText(self, cleaned_summary_text):
        try:
            # print "\n clean the extracted news text : "
            for k,v in self.change.items():
                cleaned_summary_text = cleaned_summary_text.replace(k, v)
        except Exception as e:
            print "\n Error in remove Unwanted text : ", traceback.format_exc()
        return cleaned_summary_text

    def getNewsContent(self, news_item, company):
        try:
            print "\n get each news heading, summary and link : "
            today = datetime.datetime.now()
            company_name = ""
            content_dict = {}
            date  = ""
            mtext = []
            button = ""
            news_text = ""
            cleaned_summary_text  = ""
            button = news_item.find("div", attrs={'class':'dropdown lang-switch'})
            if button:
                button.extract()
            date = news_item.find("small")    #extracting date
            if date:
                date = date.text
            
            link = news_item.find('a')
            heading = link.text
            company_name = self.extractCompany(company)     #get company abrv list
            company_name = map(lambda x : x.strip().lower(), company_name)
            heading = heading.encode('ascii','ignore').lower()
            heading = self.removeUnwantedText(heading)
            heading = re.sub('\"', " ", heading).lower().strip() #-------clean data (\")in heading
            heading = re.sub("\s+", " ", heading).lower().strip()
            company = re.sub("\s+", " ", company).lower().strip()
            company_name = map(lambda x: re.sub("\s+", " ", x).lower().strip(), company_name)
            # import pdb; pdb.set_trace()
            cleaned_heading = self.cleaner(heading)
            summary = news_item.find("p", attrs={'class':'summary'} )
            summary_text = self.cleaner(summary.text.encode('ascii','ignore').lower().strip())

            new_date = parse(date)
            today_date = today.month
            news_date = new_date.month 
            diff = today - new_date
            if diff.days < 30:
                if (" " + company + " " in " " + cleaned_heading + " ") or (" " + company + " " in " " + summary_text + " "):
                    news_link = link['href']
                    if news_link and heading and date:
                        content_dict = { "date": date, "heading" : heading.capitalize(), "link" : news_link }
                else:
                    for word in company_name :            #validate news
                        if (" " + word.encode('ascii','ignore').lower() + " " in " " + cleaned_heading + " ") or (" " + word.encode('ascii','ignore').lower() + " " in " " + summary_text + " " ) :
                            news_link = link['href']
                            # news_text = self.extractData(news_link)     #extracting all news text from extracted link
                            # summary = news_item.find("p", attrs={'class':'summary'} )
                            if news_link and heading and date:
                               
                                # summary_text = summary.text.encode('ascii','ignore').lower().strip()
                                # cleaned_summary_text = self.removeUnwantedText(summary_text)
                                content_dict = { "date": date, "heading" : heading.capitalize(), "link" : news_link }
                                break

        except Exception as e:
            print "\n Error in get News Content : ", traceback.format_exc()
        return content_dict

    def getNewsList(self, class_name, soup, company_name):
        try:
            print "\n get list of news from the page : "
            data_list = []
            news_list = []
            content_dict = {}
            data_list = soup.findAll('div', attrs={'class' : class_name})
            for news_item in data_list:
                content_dict = self.getNewsContent(news_item, company_name)
                if content_dict:
                    news_list.append(content_dict)
        except Exception as e:
            print "\n Error in get News Item : ", traceback.format_exc()
        return news_list

    def extractNews(self, company):
        news_list = []
        try:
            start_time = time.time()
            
            prnews_data = {}
            # print "\n get company related news based on company name : "
            url = "http://www.prnewswire.com/search-results/news/" + company +"-dateScore-all-Show%20All-page-0-pagesize-100"
            response_data = requests.get(url, proxies = self.proxy_dict)
            if response_data.status_code == 200:
                html_data = response_data.text
                html_data= re.sub("<!--.*?-->", "", html_data)
                encoded_html_data = html_data.strip().encode('utf8')
                soup = BeautifulSoup(encoded_html_data)
                mod_soup = re.sub(r'<mark>', ' ', str(soup))
                mod_soup = re.sub(r'</mark>', ' ', str(mod_soup))
                soup = BeautifulSoup(mod_soup)
    
                class_list = ['col-sm-8 col-lg-9 pull-left card', 'col-sm-12 card']
                for class_name in class_list:
                    news_list.extend(self.getNewsList(class_name, soup, company))
                # with open("test.json", "w") as wj:
                #     json.dump(news_list, wj, indent = 4)
                print "\n time taken : ", time.time() - start_time
        except Exception as e:
            print "\n Error in extractTextData : ", traceback.format_exc()
        return news_list

    def getNewsText(self,div_name, class_name, soup):
        try:
            print "\n for each news link extract text and clean the text : "
            # print "div : ", div_name
            # print "class_name : ", class_name
            data = ""
            cleaned_text = ""
            data = soup.find(div_name, attrs={'class': class_name})
            if data:
                data_present_flag = True
                cleaned_text = data.text.encode('ascii','ignore').lower()
                cleaned_text = self.removeUnwantedText(cleaned_text)
        except Exception as e:
            print "\n Error in getNews Text", traceback.format_exc()
        return cleaned_text

    def extractData(self, news_link):
        try:
            print "\n from each news link extract text : "
            response_data = requests.get(news_link, proxies = self.proxy_dict, timeout = 5)
            print "news_link : ", news_link
            cleaned_text  = ""
            html_data = response_data.text
            html_data = re.sub("<!--.*?-->", "", html_data)
            encoded_html_data = html_data.strip().encode('utf8')
            soup = BeautifulSoup(encoded_html_data)
            mod_soup = re.sub(r'<mark>', ' ', str(soup))
            mod_soup = re.sub(r'</mark>', ' ', str(mod_soup))
            soup = BeautifulSoup(mod_soup)

            di = {
                        "section" : ["release-body container  no-margin-bottom ", "release-body container "],
                        "div" : ["col-sm-12 release-body legacy-list"]
                }
            for k, v in di.iteritems():
                for v1 in v:
                    cleaned_text = self.getNewsText(k, v1, soup)
                    if cleaned_text:
                        break
                if cleaned_text:
                    break
        except Exception as e:
           print "\n Error in extractTextData : ", traceback.format_exc()
        return cleaned_text

    def extractCompany(self,company):
        try:
            # print "\n extract company names from abrv json : "
            abbr_name = [each_key for each_key in self.abbrev_data if self.abbrev_data[each_key] == company]
            if not abbr_name:
                ratios = { each : fuzz.partial_ratio(self.abbrev_data[each], company) for each in self.abbrev_data.keys() }
                if max(ratios.values()) >= 90:
                    abbr_name = [max(ratios, key = ratios.get)]
        except Exception as e:
            print "\n Error in extractCompany : ", traceback.format_exc()
        return abbr_name

    def formatChanger(self, news_list):
        try:
            today = datetime.date.today()

            data_dict = {}
            for dict_element in news_list:
                list_element = ""
                try:
                    final_date = parse(dict_element["date"]).strftime('%d/%m/%Y')
                except Exception as e:
                    final_date = ""
                if "heading" in dict_element and dict_element["heading"] and "link" in dict_element and dict_element["link"]:
                    if final_date:
                        if final_date.split("/")[-1].strip() not in data_dict:
                            data_dict[str(final_date.split("/")[-1].strip())] = []
                        list_element = dict_element["heading"] + " (" + final_date + ") Source : " + dict_element["link"]
                        if list_element:
                            data_dict[str(final_date.split("/")[-1].strip())].append(list_element)
                    else:
                        list_element = dict_element["heading"] + " Source : " + dict_element["link"]
                        now = datetime.datetime.now()
                        year = now.year
                        if list_element:
                            data_dict[year].append(list_element)
        except Exception as e:
            print "heading : ", dict_element["heading"]
            print "date : ", final_date
            print "link : ", dict_element["link"]
            print "\n error in format changer : ", traceback.format_exc()
        return data_dict

    def main(self, gjob, gdata):
        try:
            data_dict = json.loads(gdata.data)
            data_dict["data"] = {}
            data_dict["crawler_type"] = "recent_development"
            data_dict["crawler_name"] = "prnews"
            data_dict["fresh_data"] = False
            company_dict = data_dict["company_data"]
            news_list = []
            prnews_data = {}
            unique_id = data_dict["unique_id"]
            data_from_mongo = data_dict[unique_id].get("prnews", {})
            crawl_status = data_dict[unique_id].get("prnews_crawl_status", True)

            if company_dict:
                company_name = company_dict[0]["stripped_name"]
                stripped_comp_name = company_dict[0]['stripped_name']
                company_id = company_dict[0]["id"]
            if crawl_status:
                data_dict["fresh_data"] = True
                try:
                    news_list = self.extractNews(company_name)
                    prnews_data = self.formatChanger(news_list)
                    try:
                        # prnews_data = filterNews(prnews_data, company_name)
                        print ">>b4"
                        print json.dumps(prnews_data, indent = 4)
                        if prnews_data:
                            for key, value  in prnews_data.iteritems():
                                prnews_data[key] = NewsHeadingRelevancy().main(value,company_name, stripped_comp_name )
                        # prnews_data = NewsHeadingRelevancy.main(prnews_data,company_name, stripped_comp_name )
                        print ">>After"
                        print json.dumps(prnews_data, indent = 4)
                    except Exception:
                        print "ERROR in News Selection algorithm", traceback.format_exc()
                except Exception as e:
                    print "\n Error in prnews crawler : ", traceback.format_exc()
                data_dict["data"] = prnews_data
            else:
                data_dict["data"] = data_from_mongo
        except Exception as e:
            print "\n Error in main : ", traceback.format_exc()
        self.gm_client.submit_job(str(self.worker_names["recent_development_accumulator"]), data=json.dumps(data_dict), background = True, wait_until_complete=False)
        return json.dumps({})

if __name__ == '__main__':
    company_name = "town sports international"
    # company_name = raw_input("Enter Company name : ")
    # PrnewsCrawler().extractNews(company_name)
    PrnewsCrawler().gm_worker.work()
    #
#get news of 2017
#sort news by date
#check for data presence
