from BeautifulSoup import BeautifulSoup, Tag
import requests
import traceback
import json
import re
import gearman
import time
import dateutil
from common.get_proxy import GetProxyClass
import datetime
from recent_development.news_heading_relevancy import NewsHeadingRelevancy
from recent_development.keymodification import KeyModification


class PrnewsCrawler(object):
    def __init__(self):
        print "\n Inside PrnewsCrawler "
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.proxy_dict = GetProxyClass().getProxy()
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
        self.gm_worker.register_task(str(self.worker_names["recent_development_prnews"]), self.main)

    def cleaner(self, line):
        line = re.sub(r'[^a-zA-Z0-9 ]', ' ', line.lower())
        line = re.sub(r'\s+', ' ', line)
        line = line.strip()
        return line

    def removeUnwantedText(self, cleaned_summary_text):
        try:
            # print "\n clean the extracted news text : "
            for k, v in self.change.items():
                cleaned_summary_text = cleaned_summary_text.replace(k, v)
        except Exception:
            print "\n Error in remove Unwanted text : "
            print traceback.format_exc()
        return cleaned_summary_text

    def getNewsContent(self, news_item, company):
        content_dict = {}
        try:
            date = ""
            date = news_item.find("small")    # extracting date
            if date:
                date = date.text
            link = news_item.find('a')
            heading = link.text
            heading = heading.encode('ascii', 'ignore').lower()
            heading = self.removeUnwantedText(heading)
            heading = re.sub('\"', " ", heading).lower().strip()  # ------clean data (\")in heading
            heading = re.sub("\s+", " ", heading).lower().strip()
            company = re.sub("\s+", " ", company).lower().strip()
            summary = news_item.find("p", attrs={'class': 'summary'})
            summary_text = ""
            news_link = link['href']
            if summary:
                summary_text = self.cleaner(
                    summary.text.encode('ascii', 'ignore').lower().strip() if isinstance(summary.text, unicode) else summary.text.lower().strip()
                )
            content_dict = {"date": date, "heading": heading.capitalize(), "link": news_link, "snippet": summary_text}

        except Exception:
            print "\n Error in get News Content : "
            print traceback.format_exc()
        return content_dict

    def getNewsList(self, class_name, soup, company_name):
        try:
            data_list = []
            try:
                data_list = soup.findAll('div', attrs={'class': class_name})
            except Exception as e:
                print e
            news_list = filter(None, map(lambda n: self.getNewsContent(n, company_name), data_list))
        except Exception as e:
            print "\n Error in get News Item : ", traceback.format_exc()
        return news_list

    def extractNews(self, company):
        news_list = []
        try:
            prnews_data = {}
            url = "http://www.prnewswire.com/search-results/news/" + company + "-dateScore-all-Show%20All-page-0-pagesize-100"
            response_data = requests.get(url, proxies=self.proxy_dict)
            if response_data.status_code == 200:
                html_data = response_data.text
                html_data = re.sub("<!--.*?-->", "", html_data)
                encoded_html_data = html_data.strip().encode('utf8')
                soup = BeautifulSoup(encoded_html_data)
                mod_soup = re.sub(r'<mark>', ' ', str(soup))
                mod_soup = re.sub(r'</mark>', ' ', str(mod_soup))
                soup = BeautifulSoup(mod_soup)
                class_list = ['col-sm-8 col-lg-9 pull-left card', 'col-sm-12 card']
                # for class_name in class_list:
                #     news_list.extend(self.getNewsList(class_name, soup, company))
                news_list = sum(map(lambda x: self.getNewsList(x, soup, company), class_list), [])
        except Exception:
            print "\n Error in extractTextData : "
            print traceback.format_exc()
        return news_list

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
            try:
                n_date = dateutil.parser.parse(n_dict["date"]).date() if "date" in n_dict and n_dict["date"] else today
            except Exception:
                n_date = today

            if n_date > last_crawl_date and "heading" in n_dict and n_dict["heading"] and "link" in n_dict and n_dict["link"] and "snippet" in n_dict and n_dict["snippet"]:
                n_dict["date"] = n_date.strftime('%d/%m/%Y')
                selected_news.append(n_dict)

        return selected_news

    def main(self, gjob, gdata):
        try:
            data_dict = json.loads(gdata.data)
            data_dict["data"] = {}
            data_dict["crawler_type"] = "recent_development"
            data_dict["crawler_name"] = "prnews"
            data_dict["fresh_data"] = False
            company_dict = data_dict["company_data"]
            news_list = []
            unique_id = data_dict["unique_id"]
            prnews_last_crawl = data_dict[unique_id].get("prnews_last_crawl", 0)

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
        data_dict["fresh_data"] = True if news_list else False
        data_dict[unique_id]["crawled_timestamp_dict"] = {"prnews": time.time() if data_dict["data"] else prnews_last_crawl}
        print len(data_dict['data'])
        self.gm_client.submit_job(str(self.worker_names["recent_development_accumulator"]), data=json.dumps(data_dict), background=True, wait_until_complete=False)
        return json.dumps({})


if __name__ == '__main__':
    company_name = "town sports international"
    PrnewsCrawler().gm_worker.work()
