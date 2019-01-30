from bs4 import BeautifulSoup as bs4_soup
import traceback
import json
import re
import gearman
import time
from dateutil import parser
import datetime
from recent_development.news_heading_relevancy import NewsHeadingRelevancy
from recent_development.keymodification import KeyModification
from common.network_IO_requests import Helper


class PrnewsCrawler(Helper):
    def __init__(self):
        super(PrnewsCrawler ,self).__init__()
        with open("./web/config.json") as filename: self.config = json.load(filename)
        self.keymodification = KeyModification()
        self.gm_client = gearman.GearmanClient([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker = gearman.GearmanWorker([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.change = {
            "&nbsp;": " ",
            "&amp;": "&",
            '""': '"',
            '&lt;': '<',
            '&gt;': '>',
            '&quot;': '"'
        }
        with open('extract_company_name/tata_n_abbr_comp.json', 'r') as fr:
            self.abbrev_data = json.load(fr)
        self.gm_worker.register_task("tata_recent_development_prnews", self.main)
        print "ready to receive  ...."

    def make_news_dict(self, soup):
        try:
            data = {
                    'date': soup.small.text,
                    'heading': re.sub(r'\s+', ' ', soup.a.text).strip().capitalize(),
                    'link': ("https://www.prnewswire.com/" + soup.a['href']) if soup.a['href'] else "",
                    'snippet': re.sub(r'\s+', ' ', soup.p.text).strip()
                    }
        except Exception:
            data = {}
            print(traceback.format_exc())

        return data

    def extractNews(self, company):
        data_list = []
        try:
            url = "https://www.prnewswire.com/search/?keyword={}&pagesize=100&page=1".format(company)
            # print('Request sent...')
            hostname, status_code, html_data= self.requestHandler("prnews", url, timeout=10)
            # print('Response received...')
            if status_code == 200:
                soup = bs4_soup(html_data, 'html.parser')
                res = soup.find('section', {'class': 'search-results-text'})
                if res:
                    res_list = res.find_all('div', {'class': 'card'})
                    data_list = [self.make_news_dict(i) for i in res_list]
        except Exception:
            print(traceback.format_exc())

        return data_list

    def getNewsText(self, div_name, class_name, soup):
        cleaned_text = ""
        try:
            print "\n for each news link extract text and clean the text : "
            data = soup.find(div_name, attrs={'class': class_name})
            if data:
                cleaned_text = data.text.encode('ascii', 'ignore').lower()
                cleaned_text = self.removeUnwantedText(cleaned_text)
        except Exception:
            print "\n Error in getNews Text"
            print traceback.format_exc()
        return cleaned_text

    def selectedNews(self, news_list, prnews_last_crawl):
        selected_news = []
        today = datetime.date.today()
        if prnews_last_crawl:
            last_crawl_date = datetime.date.fromtimestamp(prnews_last_crawl)
        else:
            last_crawl_date = (datetime.date.today() - datetime.timedelta(days=365))

        for n_dict in news_list:
            n_date = ""
            try:
                if "date" in n_dict and n_dict["date"]:
                    n_date = parser.parse(n_dict["date"]).date()
            except Exception:
                continue
            if n_date and n_date > last_crawl_date and n_dict.get('heading')\
                    and n_dict.get('link') and n_dict.get('snippet'):
                n_dict["date"] = n_date.strftime('%d/%m/%Y')
                selected_news.append(n_dict)

        return selected_news

    def main(self, gjob, gdata):
        try:
            data_dict = json.loads(gdata.data)
            data_dict["source_name"] = "prnews"
            company_dict = data_dict["company_data"]
            news_list = []
            prnews_last_crawl = int(data_dict["recent_development"]["crawled_timestamp_dict"].get("prnews",0))
            if company_dict:
                company_name = company_dict[0]["stripped_name"]
                stripped_comp_name = company_dict[0]['stripped_name']

            try:
                news_list = self.extractNews(company_name)
                news_list = self.selectedNews(news_list, prnews_last_crawl)
                try:
                    print ">>before count :", len(news_list)

                    news_list = map(
                            lambda d: self.keymodification.changeKeys(d, "prnews", time.time()),
                            NewsHeadingRelevancy().main(news_list, company_name, stripped_comp_name)
                    )

                    print ">>After count :", len(news_list)
                except Exception:
                    print "ERROR in News Selection algorithm", traceback.format_exc()
            except Exception:
                print "\n Error in prnews crawler : ", traceback.format_exc()

        except Exception:
            print "\n Error in main : "
            print traceback.format_exc()
        data_dict["data"] = news_list
        data_dict["crawled_timestamp"] = int(time.time()) if data_dict["data"] else prnews_last_crawl
        print ":::::-----CALL TO ACCUMULATOR-----:::::"
        self.gm_client.submit_job("tata_recent_development_accumulator", data=json.dumps(data_dict), background=True, wait_until_complete=False)
        return json.dumps({})


if __name__ == '__main__':
    company_name = "town sports international"
    PrnewsCrawler().gm_worker.work()
