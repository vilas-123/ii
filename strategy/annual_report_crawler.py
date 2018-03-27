from bs4 import BeautifulSoup
from nltk import word_tokenize
import datetime , time
import urllib
import wget
import requests
import re
import json
import os

links_ar = []
links_arr = []
compDict={}

"""Given a company name finds the number of links available for annual report"""

def findLinks(company_name):
    links_ar = []
    links_arr = []
    crawled_time = int(time.time())
    print(crawled_time)
    cc_name = company_name.replace(" ","-")
    c_name = word_tokenize(company_name)[0]
    url = "http://www.annualreports.com/Companies?search=" + c_name
    response = requests.get(url)

    print(response.url)
    search_page = BeautifulSoup(response.content, "html.parser")
    for link in search_page.find_all('table'):
        for links in link.find_all('a'):
            links_ar.append((links.get('href')))
    print '\n\nlinks_ar\n ',links_ar

    final_link =''

    if links_ar:
        for i in range(0,len(links_ar)):
            ar_url = "http://www.annualreports.com" + "".join(links_ar[i])
            ar_url = ar_url.encode("utf-8")
            links_arr.append(ar_url)
        print '\n\nlinks_array\n ',links_arr
        for i in links_arr:
            if cc_name in i:
                final_link = i
                break
        print '\n\nfinal link: ',final_link
        return final_link
    else:
        print('No Downloadable Reports')
        return ''

"""Finds the link for annual report and form given the correct link for the company"""
def findRep(final_link):

    final_page_link = requests.get(final_link)
    pdf_form_link = BeautifulSoup(final_page_link.content, "html.parser")
    pdf_form_link = pdf_form_link.find('div',{'class':'text-holder'})
    #print soup
    pdfLinks=[]
    formLinks=[]
    pdf_url=''
    formk_url=''

    allLI=pdf_form_link.find_all('li')
    for litag in allLI:
        #print '\n\nLITAG: ',litag
        sp = str(litag.contents)
        sp = re.sub(r'<[^>]+>|[|]', '', sp)
        allA=litag.find_all('a')
        if sp.lower().strip()=='[pdf ]' :
            pdfLinks+=[(atag.get('href')) for atag in allA]
        elif sp.lower().strip().startswith('[form'):
            formLinks+=[(atag.get('href')) for atag in allA]

    #print '\n\n',pdfLinks
    #print '\n\n',formLinks

    if pdfLinks:
        pdfLinks[0] = "http://annualreports.com" + "".join(pdfLinks[0])
        print '\nPDF: ',pdfLinks
    else:
        print 'No PDFs found'
        pdfLinks=['']

    if formLinks:
        formLinks[0] = "http://annualreports.com" + "".join(formLinks[0])
        print '\nFORM: ',formLinks
    else:
        print 'No Forms found'
        formLinks=['']

    return (pdfLinks+formLinks)

"""Input(JSON file)"""
def getCompanyName(stripped_comp_name):
    # data = json.load(open(path))
    compDict = {}
    company_name = stripped_comp_name.lower()
    # ticker = rec_ticker
    print '\n\nNAME: ',company_name
    finLink=findLinks(company_name)
    if finLink:
        lnks=findRep(finLink)
        print 'links list: ',lnks
        if lnks:
            compDict={'pdf':lnks[0],'form':lnks[1]}
    return compDict

if __name__ == '__main__':
    getCompanyName('/home/user/input.json')
