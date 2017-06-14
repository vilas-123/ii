import requests
from common.get_proxy import GetProxyClass
from people.bloomberg import Bloomberg
import json
from pymongo import MongoClient
import traceback

class BloombergCrawl(object):
    def __init__(self):
        self.proxy_dict = GetProxyClass().getProxy()
        self.bloomberg_people_info = Bloomberg()
    
    def companyOverview(self,ticker,country_code):
        company_overview = {}
        link = "https://www.bloomberg.com/markets/api/profile/" + ticker + "%3A" + country_code + "?locale=en"
        response = requests.get(link, proxies = self.proxy_dict)
        rsp_json = response.json()
        if rsp_json:
            company_overview = rsp_json
        return company_overview   #id(ticker),description,address(array-but one address separated by comma),phone,website

    def keyPeopleExecutives(self,ticker,country_code):
        key_people_executives = []
        link = "https://www.bloomberg.com/markets/api/management/executives/" + ticker + "%3A" + country_code + "?locale=en"
        response = requests.get(link, proxies = self.proxy_dict)
        rsp_json = response.json()
        if rsp_json and 'executives' in rsp_json and rsp_json['executives']:
            people = rsp_json['executives']
            for value in people:
                people_dict = {}
                people_dict['name'] = value['name']
                people_dict['title'] = value['title']
                # people_dict["info"] = {}
                person_link = value['slug']
                people_dict["link"] = person_link
                # if person_link:
                #     people_dict["info"] = self.bloomberg_people_info.getInfoByID(person_link)
                key_people_executives.append(people_dict)
        return key_people_executives  #name,title(designation),link

    def keyPeopleBoard(self,ticker,country_code):
        key_people_board = []
        link = "https://www.bloomberg.com/markets/api/management/board/" + ticker + "%3A" + country_code + "?locale=en"
        response = requests.get(link, proxies = self.proxy_dict)
        rsp_json = response.json()
        if rsp_json and 'boardMembers' in rsp_json and rsp_json['boardMembers']:
            people = rsp_json['boardMembers']
            for value in people:
                people_dict = {}
                people_dict['name'] = value['company']['name']
                people_dict['company'] = value['company']
                people_dict['link'] = value['slug']
                key_people_board.append(people_dict)
            return key_people_board #name,company(id,name,slug),link

    def companyNews(self,ticker,country_code):
        company_news = []
        link = "https://www.bloomberg.com/markets/api/news/company-news/" + ticker + "%3A" + country_code + "?locale=en"
        response = requests.get(link, proxies = self.proxy_dict)
        try:
            rsp_json = response.json()
            if rsp_json and 'news' in rsp_json and rsp_json['news']:
                news = rsp_json['news']
                for value in news:
                    news_dict = {}
                    news_dict['headline'] = value['headline']
                    news_dict['link'] = value['url']
                    news_dict['date'] = value['publishedAt']
                    news_dict['tickers'] = value['tickers']
                    company_news.append(news_dict)
        except Exception, e:
            print "Exception in blmbrg companyNews: \n", e#, traceback.format_exc()
        return company_news #headline,link,date,tickers

    def pressReleases(self,ticker,country_code):
        press_releases = []
        link = "https://www.bloomberg.com/markets/api/news/press-releases/" + ticker + "%3A" + country_code + "?locale=en"
        response = requests.get(link, proxies = self.proxy_dict)
        try:
            rsp_json = response.json()
            if rsp_json and 'pressReleases' in rsp_json and rsp_json['pressReleases']:
                releases = rsp_json['pressReleases']
                for value in releases:
                    news_dict = {}
                    news_dict['headline'] = value['headline']
                    news_dict['link'] = value['url']
                    news_dict['date'] = value['publishedAt']
                    press_releases.append(news_dict)
        except Exception, e:
            print "Exception in pressReleases: \n", traceback.format_exc()        
        return press_releases #headline, link, date
    
    def securityDetailed(self,ticker,country_code):
        security_detailed_overview = {}
        link = "https://www.bloomberg.com/markets/api/security/detailed/" + ticker + "%3A" + country_code + "?locale=en"
        response = requests.get(link, proxies = self.proxy_dict)
        rsp_json = response.json()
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
        
    def run(self,ticker='G',country_code='US', type = "company_overview"):
        obj = MongoClient()
        collection_info = obj["tata_company_data"]["bloomberg_company_data"]
        company_info = collection_info.find_one(dict(ticker = ticker, country_code = country_code))
        if not company_info:
            company_info = {}
            company_info['company_overview'] = self.companyOverview(ticker,country_code)
            company_info['key_people_executives'] = self.keyPeopleExecutives(ticker,country_code)  
            company_info['key_people_board'] = self.keyPeopleBoard(ticker,country_code)
            company_info['company_news'] = self.companyNews(ticker,country_code)
            company_info['press_releases'] = self.pressReleases(ticker,country_code)
            company_info["ticker"] = ticker
            company_info["country_code"] = country_code
            collection_info.insert_one(company_info)
        obj.close()
        # company_info['security_detailed_overview'] = self.securityDetailed(ticker,country_code)
        # print json.dumps(company_info,indent = 4)
        # with open("./company_info.json","w") as f:
        #     json.dump(company_info, f, indent = 4)
        if type == "all":
            return_value = company_info
        else:
            return_value = company_info[type]
        return return_value
    
    
        
if __name__ == '__main__':
    obj=BloombergCrawl()
    print obj.run('nyse.orcl','US', type = "company_overview") #ORCL:US
