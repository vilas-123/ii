import re
import json
import requests
import traceback
from bs4 import BeautifulSoup
import urllib2
import urllib
from ast import literal_eval
from fuzzywuzzy import fuzz
from fuzzywuzzy import process

class ScraperMoneyControl(object):

    def __init__(self):
        pass

    def anualReportData(self , query):
        try:
            print "in annualReportData"
            annual_report = ""
            comp_details = requests.get("http://www.moneycontrol.com/mccode/common/autosuggesion.php?query="+query+"&type=1&format=json&callback=suggest1")
            match = re.search( r"^suggest1\((.*)\)", comp_details.text)
            if match:
                list_links =  json.loads(match.group(1).decode('utf8'))
                validatd_link = self.validataComp(list_links ,query)
                if validatd_link:
                    annual_report = self.crawlReport(validatd_link ,query )
        except Exception as e:
            print "Error in annualReportData",e
        return annual_report


    def validataComp(self, comp_lists, query):
        try:
            page_source = ""
            list_name = []
            for cpmp_data in comp_lists:list_name.append(cpmp_data["stock_name"])
            matches_name = process.extract(query, list_name)
            for i in comp_lists:
                if matches_name and matches_name[0][0] == i["stock_name"] and matches_name[0][1] == 100:
                    page_source = i["link_src"]
                    break
        except Exception as e:
            print "Error in validataComp",e
            print traceback.format_exc()
        return  page_source


    def crawlReport(self, link_comp, query ):
        try:
            pdf_link = ""
            lists_links = []
            link = requests.get(link_comp)
            soup = BeautifulSoup(link.text, "html.parser")
            main_div = soup.find('div', {'class' : 'FL leftNav'})
            for a in main_div.find_all("a", text=re.compile('ANNUAL REPORT')):
                yearwise_link = requests.get("http://www.moneycontrol.com"+a['href'])
                soup_first =  BeautifulSoup(yearwise_link.text, "html.parser")
                main_divs = soup_first.find('span', {'class' : 'gd_11nb'})
                for i in main_divs.find_all("a", text=re.compile(r'([1-3][0-9]{3})')):
                    lists_links.append("http://www.moneycontrol.com"+i["href"])
                    data = requests.get(lists_links[0])
                    match = re.search(b'\"(.*?\.pdf)\"', data.text)
                    pdf_link =  match.group(1).decode('utf8')
                    # pdf_download_status = urllib.urlretrieve (pdf_link, query+"_anual_report.pdf")
                    if pdf_link:
                        pdf_link = pdf_link.lstrip("http://")
                        break
                if pdf_link:
                    break
        except Exception as e:
            print "Error in crawlReport",e
        return pdf_link


if __name__ == '__main__':
    obj = ScraperMoneyControl()
    pdf_link = obj.anualReportData("Chaman Lal Setia Exports")
    print pdf_link