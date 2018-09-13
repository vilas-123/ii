import json
import time
import traceback
import datetime

import gearman
from bs4 import BeautifulSoup
from dateutil.parser import parse
from unidecode import unidecode

from common.get_proxy import GetProxyClass
from common.mongo_get_store import MongoGetStore
from common.network_IO_requests import Helper
from recent_development.keymodification import KeyModification
from recent_development.news_heading_relevancy import NewsHeadingRelevancy


class Telecompaper(Helper):
    def __init__(self):
        super(Telecompaper, self)
        print "\n Inside TelecompaperCrawler"
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        self.mongo_obj = MongoGetStore()
        self.proxy_dict = GetProxyClass().getProxy()
        self.keymodification = KeyModification()
        self.gm_client = gearman.GearmanClient([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker = gearman.GearmanWorker([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker.register_task("tata_recent_development_telecompaper", self.main)

    def month_string_to_number(self, string):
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
        return m[s]

    def getData(self, company, last_crawl_date):
        try:
            company = company.replace(" ", "-")
            content_dict = {}
            news_list = []
            today = datetime.date.today()
            if company:
                url = "https://www.telecompaper.com/search/index.aspx?search="+company
                # response_data = requests.get(url,proxies = self.proxy_dict,timeout = 5)
                hostname, status_code, html_data = self.requestHandler("telecompaper", url, timeout=5)
                # html_data = response_data.content
                soup = BeautifulSoup(html_data, "lxml")
                data = soup.find('div', attrs={"class": "index_group"})
                tables = data.findAll("table", attrs={"class": "details_rows"})
                for element in tables:
                    td = element.find('td')
                    heading_data = td.find('h3')
                    para = td.find('p')
                    para = unidecode(para.text.lower().strip())
                    heading = heading_data.text.lower().lstrip().rstrip()
                    heading = unidecode(heading)
                    link_data = heading_data.find('a')
                    link = link_data['href']
                    date_data = td.find('span')
                    date_elements = date_data.text.lstrip()
                    raw_date = date_elements.split('|')[0]
                    date = parse(raw_date).date()

                    if date and last_crawl_date < date <= today:
                        date = date.strftime('%d/%m/%Y')
                        content_dict = {"date": date, "heading": heading, "link": link, "snippet": para}
                        news_list.append(content_dict)
            return news_list
        except Exception as e:
            print "Error", e

    def main(self, gjob, gdata):
        try:
            data_dict = json.loads(gdata.data)
            data_dict["data"] = {}
            data_dict["source_name"] = "telecompaper"
            company_dict = data_dict["company_data"]
            telecompaperdata = {}

            last_crawl_timestamp = int(data_dict["recent_development"]["crawled_timestamp_dict"].get("telecompaper",0))
            try:
                last_crawl_date = datetime.date.fromtimestamp(last_crawl_timestamp)
            except ValueError:
                # converting from milliseconds to seconds
                last_crawl_date = datetime.date.fromtimestamp(last_crawl_timestamp/1000)

            if company_dict:
                company_name = company_dict[0]["stripped_name"]
                stripped_comp_name = company_dict[0]['stripped_name']

            try:
                news_list = self.getData(company_name, last_crawl_date)

                try:
                    print ">>before count :", len(news_list)

                    news_list = map(
                            lambda d: self.keymodification.changeKeys(d, "telecompaper", time.time()),
                            NewsHeadingRelevancy().main(news_list, company_name, stripped_comp_name)
                    )

                    print ">>After count :", len(news_list)

                except Exception:
                    print "ERROR in News Selection algorithm", traceback.format_exc()

            except Exception:
                print "\n Error in telecompaper crawler : ", traceback.format_exc()

        except Exception:
            print "\n Error in main : ", traceback.format_exc()

        data_dict["data"] = news_list
        data_dict["crawled_timestamp"] = int(time.time()) if data_dict["data"] else last_crawl_timestamp
        print ":::::-----CALL TO ACCUMULATOR-----:::::"
        self.gm_client.submit_job("tata_recent_development_accumulator", data=json.dumps(data_dict), background=True, wait_until_complete=False)
        return ""


if __name__ == '__main__':
    Telecompaper().gm_worker.work()
