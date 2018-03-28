import time
import json
import datetime
import traceback

import gearman
import requests
from bs4 import BeautifulSoup
from unidecode import unidecode
from dateutil.parser import parse

from common.get_proxy import GetProxyClass
from common.mongo_get_store import MongoGetStore
from recent_development.keymodification import KeyModification
from recent_development.news_heading_relevancy import NewsHeadingRelevancy


class HinduNews(object):
    def __init__(self):
        print "\n Inside HinduNewsCrawler"
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.mongo_obj = MongoGetStore()
        self.keymodification = KeyModification()
        self.gm_client = gearman.GearmanClient([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker = gearman.GearmanWorker([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker.register_task(str(self.worker_names["recent_development_hindu_news"]), self.main)
        self.proxy_dict = GetProxyClass().getProxy()

    def month_string_to_number(self, string):
        try:
            if string and (len(string) >= 3):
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
            month_num = m[s] if s in m else ""
        except Exception:
            print traceback.format_exc()
        return month_num

    def getData(self, company, last_crawl_date):
        company = company.replace(" ", "-")
        content_dict = {}
        news_list = []

        try:
            today = datetime.date.today()
            url = "http://www.firstpost.com/tag/"+company
            response_data = requests.get(url)
            html_data = response_data.content
            soup = BeautifulSoup(html_data, "lxml")
            data = soup.find('ul', attrs={'class': "articles-list"})
            for item in data.findAll('li'):
                anchor = item.find('a', attrs={'class': "list-item-link"})
                link = anchor["href"]
                headingClass = anchor.find('p', attrs={'class': "list-title"})
                heading = headingClass.text
                heading = heading.lower()
                heading = unidecode(heading)
                snippetClass = anchor.find('div', attrs={'class': "list-desc"})
                snippet = snippetClass.text
                snippet = unidecode(snippet)
                date = anchor.find('p', attrs={'class': "text-muted"})
                date = date.text
                date = parse(date).date()
                if last_crawl_date < date <= today:
                    date = date.strftime('%d/%m/%Y')
                    content_dict = {"date": date, "heading": heading.capitalize(), "link": link, "snippet": snippet}
                    news_list.append(content_dict)
            print json.dumps(news_list, indent=3)
        except Exception:
            print traceback.format_exc()
        return news_list

    def main(self, gjob, gdata):
        try:
            data_dict = json.loads(gdata.data)
            data_dict["data"] = {}
            data_dict["crawler_type"] = "recent_development"
            data_dict["crawler_name"] = "hindu_news"
            data_dict["fresh_data"] = False
            unique_id = data_dict["unique_id"]

            last_crawl_timestamp = int(data_dict.get('hindu_news_last_crawl', 0))
            try:
                last_crawl_date = datetime.date.fromtimestamp(last_crawl_timestamp)
            except ValueError:
                # converting from milliseconds to seconds
                last_crawl_date = datetime.date.fromtimestamp(last_crawl_timestamp/1000)

            company_dict = data_dict["company_data"]
            hindunews_data = {}

            if company_dict:
                company_name = company_dict[0]["stripped_name"]
                stripped_comp_name = company_dict[0]['stripped_name']

            try:
                news_list = self.getData(company_name, last_crawl_date)

                data_dict["data"] = news_list
                print ">>before count :", len(news_list)

                news_list = map(
                        lambda d: self.keymodification.changeKeys(d, "hindu_news", time.time()),
                        NewsHeadingRelevancy().main(news_list, company_name, stripped_comp_name)
                )

                hindunews_data = news_list
                print ">>After count :", len(news_list)
                print news_list

            except Exception:
                print "\n Error in hindu news crawler : "
                print traceback.format_exc()

        except Exception:
            print "\n Error in main : "
            print traceback.format_exc()

        data_dict["data"] = hindunews_data
        data_dict[unique_id]["crawled_timestamp_dict"] = {"hindu_news": time.time() if data_dict["data"] else last_crawl_timestamp}
        data_dict["fresh_data"] = True if news_list else False
        print len(data_dict['data'])
        print data_dict['data']
        self.gm_client.submit_job(str(self.worker_names["recent_development_accumulator"]), data=json.dumps(data_dict), background=True, wait_until_complete=False)
        return json.dumps({})


if __name__ == '__main__':
    HinduNews().gm_worker.work()
