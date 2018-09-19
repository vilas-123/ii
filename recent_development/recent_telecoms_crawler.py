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
from common.network_IO_requests import Helper


class Telecoms(Helper):
    def __init__(self):
        super(Telecoms ,self)
        print "\n Inside TelecomsCrawler"
        with open("./web/config.json") as filename:
            self.config = json.load(filename)

        self.mongo_obj = MongoGetStore()
        self.keymodification = KeyModification()
        self.gm_client = gearman.GearmanClient([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker = gearman.GearmanWorker([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker.register_task("tata_recent_development_telecoms", self.main)
        self.proxy_dict = GetProxyClass().getProxy()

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
        company = company.replace(" ", "-")
        content_dict = {}
        news_list = []
        today = datetime.date.today()

        try:
            if company:
                url = "http://telecoms.com/?s="+company+"&type-post=1&date-from=&date-to="
                hostname, status_code, html_data = self.requestHandler("telecoms", url, timeout=5)
                if status_code == 200:
                    soup = BeautifulSoup(html_data, "lxml")
                    data = soup.find('div', attrs={'class': "columns small-12 medium-7 large-8 search-list"})
                    row = data.findAll('article', attrs={'class': "search-post"})

                    for item in row:
                        element = item.find('div', attrs={"small-12 medium-8 large-9 xlarge-10 columns"})
                        heading_tag = element.find('h4')
                        heading = heading_tag.text.encode('utf-8').lower()
                        summary = element.find('p').text.encode('utf-8').lower()
                        link = heading_tag.find('a')
                        news_link = link['href']
                        format1 = item.find('span')
                        if format1:
                            date = format1.text
                            days_list = str(date).split(" ")
                            days = int(days_list[0])
                            date = today - datetime.timedelta(days)
                        else:
                            format2 = item.find('ul').text.encode('utf-8').lstrip()
                            date = format2.split('@')[0]
                            date = parse(date).date()

                        if date and last_crawl_date < date <= today:
                            date = date.strftime('%d/%m/%Y')
                            content_dict = {"date": date, "heading": heading, "link": news_link, "snippet": summary}
                            news_list.append(content_dict)
                    return news_list
                else:
                    print "Error in connection"

        except Exception:
            print "Error"
            print traceback.format_exc()
        return news_list

    def main(self, gjob, gdata):
        try:
            print "request received for :"
            data_dict = json.loads(gdata.data)
            data_dict["source_name"] = "telecoms"
            company_dict = data_dict["company_data"]
            news_list = []
            last_crawl_timestamp = int(data_dict["recent_development"]["crawled_timestamp_dict"].get("telecoms",0))
            try:
                last_crawl_date = datetime.date.fromtimestamp(last_crawl_timestamp)
            except ValueError:
                last_crawl_date = datetime.date.fromtimestamp(last_crawl_timestamp/1000)
            if company_dict:
                company_name = company_dict[0]["stripped_name"]
                stripped_comp_name = company_dict[0]['stripped_name']
            try:
                news_list = self.getData(company_name, last_crawl_date)
                try:
                    data_dict["data"] = news_list
                    print ">>before count :", len(news_list)
                    news_list = map(
                            lambda d: self.keymodification.changeKeys(d, "telecoms", time.time()),
                            NewsHeadingRelevancy().main(news_list, company_name, stripped_comp_name)
                    )
                    print ">>After count :", len(news_list)
                except Exception:
                    print "ERROR in News Selection algorithm", traceback.format_exc()
            except Exception:
                print "\n Error in telecoms crawler : ", traceback.format_exc()
        except Exception:
            print "\n Error in main : "
            print traceback.format_exc()
        data_dict["data"] = news_list
        data_dict["crawled_timestamp"] = int(time.time()) if data_dict["data"] else last_crawl_timestamp
        print ":::::-----CALL TO ACCUMULATOR-----:::::"
        self.gm_client.submit_job("tata_recent_development_accumulator", data=json.dumps(data_dict), background=True, wait_until_complete=False)
        return json.dumps({})

if __name__ == '__main__':
    Telecoms().gm_worker.work()
