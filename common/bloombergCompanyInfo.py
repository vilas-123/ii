import requests
from common.get_proxy import GetProxyClass
from people.bloomberg import Bloomberg
import json
from pymongo import MongoClient
import traceback
import time
import datetime
import pathos.pools as pp
from tatabot.telegram_alarm.telegram_alarm import TelegramAlarm

class BloombergCrawl(object):
    def __init__(self):
        self.proxy_dict = GetProxyClass().getProxy()
        self.bloomberg_people_info = Bloomberg()
        self.func_mapper = {
            "company_overview": self.companyOverview,
            "key_people_board": self.keyPeopleBoard,
            "company_news": self.companyNews,
            "press_releases": self.pressReleases
        }
        with open("./web/config.json") as filename:
            self.config = json.load(filename)

        self.telegram_alarm = TelegramAlarm()
        self.headers = {
            "Accept" :	"text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Encoding" : "gzip, deflate, br",
            "Accept-Language" : "en-GB,en;q=0.5",
            "Connection" : "keep-alive",
            "Host" : "www.bloomberg.com",
            "Upgrade-Insecure-Requests" : "1",
            "User-Agent" : "Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:61.0) Gecko/20100101 Firefox/61.0"
        }

    def telegramAlert(self,error):
        error_dict = {"worker_name" : "bloombergCompanyInfo.py", "error_desc" : str(error)}
        if self.config["production_server"] : self.telegram_alarm.telegramAlert(error_dict)

    def companyOverview(self,ticker,country_code):
        print "in company overview"
        company_overview = {}
        rsp_json = {}
        link = "https://www.bloomberg.com/markets/api/profile/" + ticker + "%3A" + country_code + "?locale=en"
        response = requests.get(link, proxies = self.proxy_dict,headers = self.headers)
        # import pdb; pdb.set_trace()

        try:
            rsp_json = response.json()
        except Exception as e:
            print "Exception in companyOverview: \n", traceback.format_exc()
            self.telegramAlert(e)
        if "description" in rsp_json and rsp_json['description']:
            company_overview = rsp_json
        return company_overview   #id(ticker),description,address(array-but one address separated by comma),phone,website

    def keyPeopleExecutives(self,ticker, country_code, company_name):

        print "in key people executives"
        # obj = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        if self.config["mongo_security_flag"]:
            obj = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        else:
            obj = MongoClient()
        rsp_json = {}
        collection_info_person = obj["tata_company_data"]["bloomberg_person_data"]
        key_people_executives = []
        link = "https://www.bloomberg.com/markets/api/management/executives/" + ticker + "%3A" + country_code + "?locale=en"
        response = requests.get(link, proxies = self.proxy_dict,headers = self.headers)
        # import pdb; pdb.set_trace()
        try:
            rsp_json = response.json()
        except Exception as e:
            print "Exception in keyPeopleExecutives: \n", traceback.format_exc()
            self.telegramAlert(e)
        if rsp_json and 'executives' in rsp_json and rsp_json['executives']:
            people = rsp_json['executives']
            person_link_list = []
            counter = 0
            for value in people:
                people_dict = {'name':'','title':'','link':''}
                if 'name' in value and value['name']:
                    people_dict['name'] = value['name'] + "@#@upvote:0@#@downvote:0@#@net_result:0@#@id:" + str(time.time()) + "_" + str(counter)
                if 'title' in value and value['title']:
                    people_dict['title'] = value['title']
                if 'slug' in value and value['slug']:
                    person_link = value['slug']
                    people_dict["link"] = person_link
                if person_link:
                    person_link_list.append(person_link)

                    # person_info = self.bloomberg_people_info.getInfoByID(person_link)
                    # if person_info:
                    #     collection_info_person.insert_one(dict(person_info = person_info, company_name = company_name, name = people_dict['name']))
                    key_people_executives.append(people_dict)
            print len(person_link_list)
            p = pp.ProcessPool(20)
            person_info_list = p.map(self.bloomberg_people_info.getInfoByID, person_link_list)
            print len(person_info_list)
            for index, person_info in enumerate(person_info_list):
                if person_info and len(key_people_executives) > index and 'name' in key_people_executives[index]: #ask kannan for using name from key_people_executives
                    name = key_people_executives[index]['name']
                    collection_info_person.insert_one(dict(person_info = person_info, company_name = company_name, name = name))

        obj.close()
        return key_people_executives  #name,title(designation),link

    def keyPeopleBoard(self,ticker,country_code):
        print "in key people board"
        key_people_board = []
        rsp_json = {}
        link = "https://www.bloomberg.com/markets/api/management/board/" + ticker + "%3A" + country_code + "?locale=en"
        response = requests.get(link, proxies = self.proxy_dict,headers = self.headers)
        # import pdb; pdb.set_trace()
        try:
            rsp_json = response.json()
        except Exception as e:
            print "Exception in keyPeopleBoard: \n", traceback.format_exc()
            self.telegramAlert(e)
        if rsp_json and 'boardMembers' in rsp_json and rsp_json['boardMembers']:
            people = rsp_json['boardMembers']
            for value in people:
                people_dict = {'name':'','company':'','link':''}
                if 'company' in value and value['company'] and 'name' in value['company'] and value['company']['name']:
                    people_dict['name'] = value['company']['name']
                if 'company' in value and value['company']:
                    people_dict['company'] = value['company']
                if 'slug' in value and value['slug']:
                    people_dict['link'] = value['slug']
                if people_dict['name']:
                    key_people_board.append(people_dict)
        return key_people_board #name,company(id,name,slug),link

    def companyNews(self,ticker,country_code):
        print "in company news"
        rsp_json = {}
        company_news = []
        company_news_final = []
        link = "https://www.bloomberg.com/markets/api/news/company-news/" + ticker + "%3A" + country_code + "?locale=en"
        response = requests.get(link, proxies = self.proxy_dict,headers = self.headers)
        try:
            if response.status_code == 200:
                rsp_json = response.json()
        except Exception as e:
            print "Exception in companyNews: \n", traceback.format_exc()
        if rsp_json and 'news' in rsp_json and rsp_json['news']:
            news = rsp_json['news']
            for value in news:
                news_dict = {'headline':'','link':'','date':'','tickers':''}
                if 'headline' in value and value['headline']:
                    news_dict['headline'] = value['headline']
                if 'url' in value and value['url']:
                    news_dict['link'] = value['url']
                if 'publishedAt' in value and value['publishedAt']:
                    news_dict['date'] = value['publishedAt']
                    nyear = news_dict['date']
                    if "ago" in nyear or "am" in nyear or "pm" in nyear:
                        now = datetime.datetime.now()
                if 'tickers' in value and value['tickers']:
                    news_dict['tickers'] = value['tickers']
                if news_dict['headline']:
                    company_news.append(news_dict)
        headlines = list(set([value['headline'].lower() for value in company_news]))
        for headline in headlines:
            for news in company_news:
                if news['headline'].lower() == headline:
                    company_news_final.append(news)
        # company_news_final = list(set(company_news_final))
        return company_news_final #headline,link,date,tickers

    def pressReleases(self,ticker,country_code):
        print "in press releases"
        rsp_json = {}
        press_releases = []
        press_releases_final = []
        link = "https://www.bloomberg.com/markets/api/news/press-releases/" + ticker + "%3A" + country_code + "?locale=en"
        response = requests.get(link, proxies = self.proxy_dict,headers = self.headers)
        # import pdb; pdb.set_trace()
        try:
            rsp_json = response.json()
        except Exception as e:
            print "Exception in pressReleases: \n", traceback.format_exc()
            self.telegramAlert(e)
        if rsp_json and 'pressReleases' in rsp_json and rsp_json['pressReleases']:
            releases = rsp_json['pressReleases']
            for value in releases:
                news_dict = {'headline':'','link':'','date':''}
                if 'headline' in value and value['headline']:
                    news_dict['headline'] = value['headline']
                if 'url' in value and value['url']:
                    news_dict['link'] = value['url']
                if 'publishedAt' in value and value['publishedAt']:
                    news_dict['date'] = value['publishedAt']

                if news_dict['headline']:
                    press_releases.append(news_dict)
        headlines = list(set([value['headline'].lower() for value in press_releases]))
        for headline in headlines:
            for news in press_releases:
                if news['headline'].lower() == headline:
                    press_releases_final.append(news)
        # press_releases_final = list(set(press_releases_final))
        return press_releases_final #headline, link, date

    def securityDetailed(self,ticker,country_code):
        print "in security detailed"
        security_detailed_overview = {}
        rsp_json = {}
        link = "https://www.bloomberg.com/markets/api/security/detailed/" + ticker + "%3A" + country_code + "?locale=en"
        response = requests.get(link, proxies = self.proxy_dict,headers = self.headers)
        # import pdb; pdb.set_trace()
        try:
            rsp_json = response.json()
        except Exception as e:
            print "Exception in securityDetailed: \n", traceback.format_exc()
            self.telegramAlert(e)
        if rsp_json:
            security_detailed_overview = rsp_json
        return security_detailed_overview
    '''
    {
    "id": "ORCL:US",
    "priceEarningsRatio": 20.5303041,
    "earningsPerShare": 2.193343,
    "priceMinDecimals": 2,
    "fundamentalDataCurrency": "USD",
    "marketCap": 185284220520,
    "issuedCurrency": "USD",
    "sharesOutstanding": 4114684000,
    "priceToSalesRatio": 4.95701518,
    "indicatedGrossDividendYield": 1.68813858,
    "bicsSector": "Technology",
    "bicsIndustry": "Software",
    "bicsSubIndustry": "Infrastructure Software",
    "openPrice": 45.4,
    "lowPrice": 44.68,
    "highPrice": 45.6699,
    "volume": 12188360,
    "previousClosingPriceOneTradingDayAgo": 45.42,
    "lowPrice52Week": 37.62,
    "highPrice52Week": 46.99,
    "totalReturn1Year": 18.07862,
    "totalReturnYtd": 17.11313394
    }
    '''

    def run(self, company_name, ticker='',country_code='US', type = "company_news"):

        ctype = type
        print "call for : ", ctype
        return_value = []

        if ctype in ["company_overview", "all"]:
            return_value = {}

        start_time = time.time()
        print "ticker : ",ticker
        print "attempting to get from bloomberg"
        company_info = {}
        try:
            ticker = ticker.upper()
            country_code = country_code.upper()
            # if self.config["mongo_security_flag"]:
            #     obj = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
            # else:
            #     obj = MongoClient()
            # obj = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
            # collection_info = obj["tata_company_data"]["bloomberg_company_data"]
            # company_info = collection_info.find_one(dict(ticker = ticker, country_code = country_code))
            blmbrg_link = ""

            if not company_info:
                company_info = {}

            if ctype not in company_info or not company_info[ctype]:
                temp_company_info = {}
                blmbrg_link = "https://www.bloomberg.com/quote/"+ticker+ ":"+country_code

                if ctype in self.func_mapper:
                    temp_company_info[ctype] = self.func_mapper[ctype](ticker, country_code)
                elif str(ctype) == "all":
                    for k, func_name in self.func_mapper.items():
                        temp_company_info[k] = self.func_mapper[k](ticker, country_code)
                # company_info['company_overview'] = self.companyOverview(ticker,country_code)
                # company_info['key_people_executives'] = self.keyPeopleExecutives(ticker,country_code, company_name)
                # company_info['key_people_board'] = self.keyPeopleBoard(ticker,country_code)
                # company_info['company_news'] = self.companyNews(ticker,country_code)
                # company_info['press_releases'] = self.pressReleases(ticker,country_code)

                if not company_info:
                    temp_company_info["ticker"] = ticker
                    temp_company_info["country_code"] = country_code
                    company_info = temp_company_info
                    # collection_info.insert_one(company_info)
                else:
                    company_info.update(temp_company_info)
                    # collection_info.update({"ticker": ticker, "country_code": country_code}, company_info)

            # obj.close()



            if ctype == "all":
                del company_info["_id"]
                return_value = company_info
            elif ctype in company_info:
                    return_value = company_info[ctype]
                    if blmbrg_link:
                        if isinstance(return_value, list):
                            return_value.append({"source_link" : blmbrg_link })
                        if isinstance(return_value, dict):
                            return_value["source_link"] = blmbrg_link

            print time.time() - start_time
        except Exception as e:
            print "Error in bloomberg main worker ", traceback.format_exc()
            self.telegramAlert(e)
        return return_value

if __name__ == '__main__':
    obj=BloombergCrawl()
    # for t in [u'nyse.orcl', u' nyse:orcl', u' orcl', u' orcl.nyse', u' orcl:nyse']:
    #     print obj.run('honeywell','ORCL', t) #ORCL:US
    # print obj.run('honeywell','ORCL','US', type = "all") #ORCL:US
