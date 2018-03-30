import json
import time
import datetime
import traceback

import gearman
import requests
from bs4 import BeautifulSoup
from dateutil.parser import parse

from common.get_proxy import GetProxyClass
from common.mongo_get_store import MongoGetStore
from recent_development.keymodification import KeyModification
from recent_development.news_heading_relevancy import NewsHeadingRelevancy


class Nojitter(object):
    def __init__(self):
        print "\n Inside NojitterCrawler"
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.mongo_obj = MongoGetStore()
        self.keymodification = KeyModification()
        self.gm_client = gearman.GearmanClient([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker = gearman.GearmanWorker([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker.register_task(str(self.worker_names["recent_development_nojitter"]), self.main)
        self.proxy_dict = GetProxyClass().getProxy()

    # def formatChanger(self, news_list):
    #     try:
    #         data_dict = {}
    #         if news_list:
    #             for dict_element in news_list:
    #                 if dict_element:
    #                     element = {}
    #                     try:
    #                         final_news_date = dict_element["date"]
    #                     except Exception:
    #                         print traceback.format_exc()
    #                         final_news_date = ""
    #                     if "heading" in dict_element and dict_element["heading"] and "link" in dict_element and dict_element["link"]:
    #                                 if final_news_date:
    #                                     if final_news_date.split("/")[-1].strip() not in data_dict:
    #                                         data_dict[str(final_news_date.split("/")[-1].strip())] = []
    #                                     if element:
    #                                         data_dict[str(final_news_date.split("/")[-1].strip())].append(element)
    #                                 else:
    #                                     now = datetime.datetime.now()
    #                                     year = now.year
    #                                     if element:
    #                                         data_dict[year].append(element)
    #     except Exception:
    #         print "\n error in format changer : ", traceback.format_exc()
    #     return data_dict

    def month_string_to_number(self, string):
        try:
            m = {
                'jan': 1,
                'feb': 2,
                'mar': 3,
                'apr': 4,
                'may': 5,
                'jun': 6,
                'jul': 7,
                'aug': 8,
                'sep': 9,
                'oct': 10,
                'nov': 11,
                'dec': 12
            }
            s = string.strip()[:3].lower()
        except Exception as e:
            print "Error", e
        return m[s]

    def getData(self, company, last_crawl_date):
        try:
            print company
            company = company.replace(" ", "-")
            content_dict = {}
            news_list = []
            url = ""
            print "\n get company related news based on company name : "
            if company:
                url = "http://www.nojitter.com/sitesearch/sort?queryText="+company+"&siteId=167601003&sort=score+desc"
                response_data = requests.get(url)
                today = datetime.date.today()
                if response_data.status_code == 200:
                    html_data = response_data.content
                    soup = BeautifulSoup(html_data, "lxml")
                    data = soup.findAll('div', attrs={"article"})
                    if data:
                        for element in data:
                            heading_data = element.find('h1')
                            heading = heading_data.text.encode('utf-8').lower()
                            link = heading_data.find('a')
                            raw_link = link['href']
                            news_link = "http://www.nojitter.com"+raw_link
                            date = element.find('div', attrs={"posting"})
                            date = date.find('em').text
                            date = parse(date).date()
                            snippet = element.find('div', attrs={"text"})
                            if snippet:
                                snippet = snippet.text.encode('utf-8').replace('\r', '').replace('\n', '').replace('\t', '')
                            else:
                                snippet = ""
                            if last_crawl_date < date <= today:
                                date = date.strftime('%d/%m/%Y')
                                content_dict = {
                                    "date": date,
                                    "heading": heading,
                                    "link": news_link,
                                    "snippet": snippet
                                }
                                news_list.append(content_dict)
                print json.dumps(news_list, indent=3)
                return news_list
        except Exception:
            print "Error"
            print traceback.format_exc()

    def main(self, gjob, gdata):
        try:
            print "request received for : "
            data_dict = json.loads(gdata.data)
            data_dict["data"] = {}
            data_dict["crawler_type"] = "recent_development"
            data_dict["crawler_name"] = "nojitter"
            data_dict["fresh_data"] = False
            unique_id = data_dict["unique_id"]
            company_dict = data_dict["company_data"]
            nojitterdata = {}
            if company_dict:
                company_name = company_dict[0]["stripped_name"]
                stripped_comp_name = company_dict[0]['stripped_name']
                print company_name

            last_crawl_timestamp = int(data_dict.get('nojitter_last_crawl', 0))
            try:
                last_crawl_date = datetime.date.fromtimestamp(last_crawl_timestamp)
            except ValueError:
                # converting from milliseconds to seconds
                last_crawl_date = datetime.date.fromtimestamp(last_crawl_timestamp/1000)

            data_dict["fresh_data"] = True
            try:
                nojitterdata = self.getData(company_name, last_crawl_date)
                # nojitterdata = self.formatChanger(news_list)
            except Exception as e:
                print "\n Error in telecompaper crawler : ", traceback.format_exc()

            try:
                # pass
                # data_dict["data"] = filterNews(data_dict["data"], company_name)
                print ">>before"
                print json.dumps(data_dict["data"], indent=4)
                nojitterdata = map(
                        lambda d: self.keymodification.changeKeys(d, "nojitter", time.time()),
                        NewsHeadingRelevancy().main(nojitterdata, company_name, stripped_comp_name)
                )
                data_dict['data'] = nojitterdata if nojitterdata else []
                print ">>After"
                print json.dumps(data_dict["data"], indent=4)
                # data_dict["data"] = NewsHeadingRelevancy.main(data_dict["data"],company_name, stripped_comp_name )
            except Exception:
                print "ERROR in News Selection algorithm", traceback.format_exc()

            data_dict[unique_id]["crawled_timestamp_dict"] = {"nojitter": time.time() if data_dict["data"] else last_crawl_timestamp}

        except Exception:
            print "\n Error in main : "
            print traceback.format_exc()
        self.gm_client.submit_job(str(self.worker_names["recent_development_accumulator"]), data=json.dumps(data_dict), background = True, wait_until_complete=False)
        return json.dumps({})


if __name__ == '__main__':
    # company_name = raw_input("Enter company Name")
    # Nojitter().getData(company_name)
    Nojitter().gm_worker.work()
