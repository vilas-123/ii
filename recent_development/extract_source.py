
import requests
import many_stop_words
import json

import re
from bs4 import BeautifulSoup
from common.get_proxy import GetProxyClass
import time
from recent_development.get_snippet import SnippetModification

class GetSource(object):
    def __init__(self):
        self.remove_words = many_stop_words.get_stop_words()
        self.proxy_dict = GetProxyClass().getProxy()
        self.snippet_obj = SnippetModification()

    def yahoo(self, query):
        print query,"yahoo called"
        url = "http://search.yahoo.com/search?p=%s"
        # query = "In April, the company introduced six new services to its Retail Cloud offering.', 'oracle corporation"
        resp = requests.get(url % query, proxies = self.proxy_dict)
        with open('b.html', 'w') as fr:
            fr.write(resp.content)
        soup = BeautifulSoup(resp.content, 'lxml')
        # import pdb; pdb.set_trace()
        t = soup.find_all('h3', {'class': 'title'})
        source_dict = {}
        for i in t:
            if i.text and i.find('a') and i.find('a')['href']:
                if i.find('a')['href'] not in source_dict:
                    source_dict[i.find('a')['href']] = i.text
        # print json.dumps(source_dict, indent = 4)
        return source_dict

    def getSource(self, kable_source, json_data, company_name,summary_link):
        new_dict = {}
        start_time = time.time()
        print "kable_source", kable_source
        # temp_dict = {}
        # import pdb; pdb.set_trace()
        try:
            for kyear, news_list in json_data.items():
                temp_list = []
                for news in news_list:
                    try:
                        if "@#@net_result" not in news:
                            print "crawling for news", news
                            temp_dict = {}
                            flag = False
                            # temp_list = []
                            original_news = news
                            news = re.sub(r'[^a-z0-9 ]', ' ', news.lower())
                            news = re.sub(r'%\d[A-Za-z]|%\d', ' ', news)
                            news = re.sub(r'\s+', ' ',news)
                            to_check = news + ' ' + company_name
                            search_results = self.yahoo(to_check)
                            for result in search_results:
                                if (bool(re.search(r'marketrealist', result))) or (bool(re.search(r'yahoo', result)) and bool(re.search(r'news', result))) or (bool(re.search(r'yahoo', result)) and bool(re.search(r'finance', result))) or (bool(re.search(r'yahoo', result)) and bool(re.search(r'tech', result))):
                                    temp_list.append(self.snippet_obj.changeKeys({"heading":original_news, "link": result}, "kable", time.time()))
                                    flag = True
                                    break
                                elif self.checkNews(news, search_results[result], result):
                                    temp_dict[result] = self.checkNews(news, search_results[result], result)
    
                            if temp_dict and not temp_list:
                                # print news
                                if len(temp_dict) == 1:
                                    temp_list.append(self.snippet_obj.changeKeys({"heading":original_news, "link": "".join(temp_dict.keys()[0])}, "kable", time.time()))
                                    flag = True
                                elif not temp_list and len(temp_dict) > 1:
                                    flag = False
                                    for key in temp_dict:
                                        if bool(re.search(r'yahoo', key)) and bool(re.search(r'news', key)) or bool(re.search(r'yahoo', key)) and bool(re.search(r'finance', key)) or bool(re.search(r'yahoo', key)) and bool(re.search(r'tech', key)):
                                            temp_list.append(self.snippet_obj.changeKeys({"heading":original_news, "link" :key}, "kable", time.time()))
                                            flag = True
                                            break
                                    if not temp_list:
                                        max_key = max(temp_dict.values())
                                        keys = [key for key in temp_dict if temp_dict[key] == max_key]
                                        temp_list.append(self.snippet_obj.changeKeys({"heading":original_news, "link":keys[0]}, "kable", time.time()))
                                        flag = True
                            elif not flag:
                                temp_list.append(self.snippet_obj.changeKeys({"heading":original_news, "link":kable_source}, "kable", time.time()))
                        else:
                            temp_list.append(news)
                    except Exception as e:
                        continue
                    # print temp_list
                    # print '__'*30
                new_dict[kyear] = temp_list
            # print new_dict
            # print "--- %s seconds ---" % (time.time() - start_time)
            # print json.dumps(json_data, indent = 4)
            # print "\n"
            # print json.dumps(new_dict, indent = 4)
        except Exception as e:
            print "Error in get source ", e
        return new_dict
    
    def yahooRDeve(self,query):
        source_dict = {}
        url = "http://search.yahoo.com/search?p=%s"
        resp = requests.get(url % query)
        soup = BeautifulSoup(resp.content, 'lxml')
        titles = soup.find_all('h3', {'class': 'title'})
        snippets = soup.find_all('div', {'class': re.compile('.*compText*')})
        
        for title,snippet in zip(titles,snippets):
            if title.text and title.find('a') and title.find('a')['href']:
                if title.find('a')['href'] not in source_dict:
                    source_dict[title.find('a')['href']] = {"heading":title.text, "snippet":snippet.text}
        # print json.dumps(source_dict, indent = 4)
        return source_dict

    def getSourceRDeve(self, kable_source, json_data, company_name,summary_link):
        start_time = time.time()
        print "kable_source", kable_source
        try:
            for new_dict in json_data:
                news = new_dict["Description"]
                try:
                    temp_dict = {}
                    flag = False
                    original_news = news
                    news = re.sub(r'[^a-z0-9 ]', ' ', news.lower())
                    news = re.sub(r'%\d[A-Za-z]|%\d', ' ', news)
                    news = re.sub(r'\s+', ' ',news)
                    to_check = news + ' ' + company_name
                    search_results = self.yahooRDeve(to_check)
                    for result,value in search_results.items():
                        snippet = value["snippet"]
                        if (bool(re.search(r'marketrealist', result))) or (bool(re.search(r'yahoo', result)) and bool(re.search(r'news', result))) or (bool(re.search(r'yahoo', result)) and bool(re.search(r'finance', result))) or (bool(re.search(r'yahoo', result)) and bool(re.search(r'tech', result))):
                            new_dict.update(self.snippet_obj.changeKeys({"heading":original_news, "link": result,"snippet":snippet}, "kable", start_time))
                            flag = True
                            break
                        elif self.checkNewsRDeve(news, value, result):
                            if bool(re.search(r'yahoo', result)) and bool(re.search(r'news', result)) or bool(re.search(r'yahoo', result)) and bool(re.search(r'finance', result)) or bool(re.search(r'yahoo', result)) and bool(re.search(r'tech', result)):
                                    new_dict.update(self.snippet_obj.changeKeys({"heading":original_news, "link" :result,"snippet":snippet}, "kable", start_time))
                                    flag = True
                                    break
                            else:
                                temp_dict[result] = self.checkNewsRDeve(news, value, result)  
                    
                    else:
                        if temp_dict:
                                max_key = max(temp_dict.values())
                                keys = [key for key in temp_dict if temp_dict[key] == max_key]
                                new_dict.update(self.snippet_obj.changeKeys({"heading":original_news, "link":keys[0],"snippet":temp_dict[keys[0]]["snippet"]}, "kable", start_time))
                        else:
                            new_dict.update(self.snippet_obj.changeKeys({"heading":original_news, "link":kable_source,"snippet":""}, "kable", start_time))


                except Exception as e:
                    print "Exception In Get Kable Source", e
                    continue
            print "\n"
            # print json.dumps(json_data, indent = 4)
        except Exception as e:
            print "Error in get source ", e
        return json_data


    def clean(self, val):
        val = re.sub(r'[^a-z0-9 ]', ' ', val.lower())
        val = re.sub(r'%\d[A-Za-z]|%\d', ' ', val)
        val = re.sub(r'\s+', ' ',val)
        val = [x for x in val.split() if x not in self.remove_words]
        return val

    def checkNews(self, news, data, link):
        to_send = ""
        # print link
        check_news = self.clean(news)
        check_data = self.clean(data)
        total_match = len(list(set(check_news) & set(check_data)))
        # print check_news
        # print check_data
        if total_match >= 3:
            link_details = re.search(r'.*\/(.*)$', link)
            link_details = self.clean(link_details.groups()[0])
            # print link_details
            total = len(list(set(check_news) & set(link_details)))
            if total >= 3:
                to_send = str(total)
        return to_send
    
    def checkNewsRDeve(self, news, data, link):
        to_send = {"snippet":data["snippet"],
                   "heading":""}
        # print link
        check_news = self.clean(news)
        check_data = self.clean(data["heading"])
        total_match = len(list(set(check_news) & set(check_data)))
        # print check_news
        # print check_data
        if total_match >= 3:
            link_details = re.search(r'.*\/(.*)$', link)
            link_details = self.clean(link_details.groups()[0])
            # print link_details
            total = len(list(set(check_news) & set(link_details)))
            if total >= 3:
                to_send["heading"] = str(total)
        return to_send

if __name__ == '__main__':
    source_obj = GetSource()
    data = {"2017": ["In April, Oracle announced plans to acquire Moat, a digital measurement cloud company.", "In April, the company signed an agreement to acquire Wercker., a continuous integration and delivery platform.", "In February, Commercial Bank of Dubai entered into an agreement with Oracle for payments and cash management.", "In February, the company announced a global partnership with Mastercard, to offer seamless payments to retail and hospitality industries.", "In February, the company partnered with Ford Motor Company for the Oracle\u2019s HCM Cloud Suite to enhance employee and manager experience.", "In January, the company signed an agreement to acquire Apiary."]}
    # data = {        "2015": ["In February, Kansas City Power & Light (KCP&L) deployed Oracle Utilities Network Management System, Oracle Utilities Outage Analytics, Oracle Utilities Smart Grid Gateway, and Oracle Utilities Meter Data Management to support its advanced metering infrastructure (AMI) initiative.", "In February, the company launched Oracle Communications Network Service Orchestration Solution.","In April, the company introduced six new services to its Retail Cloud offering.", "The company acquired NetSuite Inc., a provider of cloud based financials/enterprise resource planning (ERP) and omni channel commerce software suites in the US and internationally, for US$9.3 billion.","In April, Grant County Public Utility District has deployed Oracle's Utilities Customer Care and Billing solutions.", "In April, Oracle's Utilities Customer Care and  Billing solutions was selected by Avista Utilities to replace its Legacy Customer System.", "In April, the company introduced six new services to its Retail Cloud offering.", "In April, the company launched Oracle Data Integrator for Big Data.", "In December, Oracle entered into an agreement to settle charges that it deceived consumers about the security provided by updates to its Java Standard Edition software, which is installed on 850 million computers around the world.", "In December, the company plans to build a next-generation technology campus in Austin, Texas.", "In February, Kansas City Power & Light (KCP&L) deployed Oracle Utilities Network Management System, Oracle Utilities Outage Analytics, Oracle Utilities Smart Grid Gateway, and Oracle Utilities Meter Data Management to support its advanced metering infrastructure (AMI) initiative.", "In February, the company launched Oracle Communications Network Service Orchestration Solution.", "In June, The Hackett Group plans to partner with Oracle to offer its new cloud-based Hackett Performance Exchange leveraging Oracle's Business Intelligence Cloud Service Platform.", "In June, the company announced the launch  of JavaOne.", "In March, Debub Global Bank selected Oracle solutions to deploy Oracle FLEXCUBE Universal Banking to underpin their expansion plans.", "In May, Oracle collaborated with Mirantis to enable Oracle Solaris and Mirantis OpenStack users to accelerate application and database provisioning in private cloud environments via Murano.", "In November,  Infosys Finacle, part of EdgeVerve Systems, a product subsidiary of Infosys, partnered with Oracle, to launch a new offering \u2018Finacle as a managed service on Oracle Cloud\u2019.", "In November, Oracle launched Oracle Knowledge Advanced, a new cloud solution within the Oracle Service Cloud.", "In October, Oracle introduced an all-new family of SPARC systems built on the revolutionary 32-core, 256-thread SPARC M7 microprocessor.", "In October, Oracle plans to build a public high school, Design Tech High School (d.tech), on its Redwood Shores campus.", "In October, Saxo Payments and Oracle partnered to use OracleFLEXCUBE in reducing cost of global payments through a secured operating platform.", "In October, the company announced BIAN & IFX Forum memberships to extend its commitment to open banking and payments standards.", "In October, the company announced new financial services for revenue management and billing. ", "In October, the company entered into a contract with The State University of New Jersey.", "In October, the company launched Oracle OpenStack for Oracle Linux Release 2. ", "In October, the company launched financial reporting compliance cloud service for effective risk management.", "In September, Oracle released the latest versions, Oracle Transportation Management 6.4 and Oracle Global Trade Management 6.4.", "In September, the company introduced Oracle Applications Cloud for midsize companies.", "The company announced the acquisition of AddThis., a Vienna-based web and social media sharing data analytics platform.", "The company entered into an agreement to acquire StackEngine.", "The company signed an agreement to acquire Maxymiser, a leading provider of cloud-based software.", "The company's FLEXCUBE on Managed Cloud Services were chosen by Hampden & Co., to provide better customer service.\r\n", "The company's Oracle FLEXCUBE Investor servicing solution was selected by Maitland, to improve Maitland's global transfer agency services.", "The company's Primavera P6 Enterprise Project Portfolio Management Cloud Service solution was selected by Swinerton Builders, to improve Swinerton's project controls and business operations."], "2017": ["In April, Oracle announced plans to acquire Moat, a digital measurement cloud company.", "In April, the company signed an agreement to acquire Wercker., a continuous integration and delivery platform.", "In February, Commercial Bank of Dubai entered into an agreement with Oracle for payments and cash management.", "In February, the company announced a global partnership with Mastercard, to offer seamless payments to retail and hospitality industries.", "In February, the company partnered with Ford Motor Company for the Oracle\u2019s HCM Cloud Suite to enhance employee and manager experience.", "In January, the company signed an agreement to acquire Apiary."], "2016": ["In April, Oracle entered into collaboration with GE Digital to develop and integrate the complementary solutions across their product portfolios.", "In April, the company entered into a partnership with GE to integrate Oracle\u2019s enterprise solutions with GE\u2019s operational technology to develop integrated solutions.", "In April, the company entered into a partnership with SynteractHCR to upgrade its safety database system to Oracle Argus 7.0.5 module to enhance its technology support for clients. ", "In April, the company launched  oracle field service cloud, formerly known as TOA Technologies to improve the customer services. ", "In April, the company's utilities mobile workforce management solution was seleted by Louisville Water to streamline the field work processes.", "In August, Oracle Data Cloud launched a new largest business-to-business (B2B) audience data marketplace for an easy programmatic and data-driven B2B marketing.", "In February, Oracle Corporation entered into collaboration with Samsung to offer the advanced tools to create and deliver mobile apps and enterprise solutions for developers and solution providers. ", "In February, Oracle launched a new Oracle Utilities Smart Water Network Management to minimize lag time between problem detection and response, isolate leaks and breaks, and reduce water loss.", "In February, the company introduced the new Oracle Utilities Work and Asset Management 2.1.1 that enables Utilities to automate situational maintenance schedules effectively.", "In February, the company introduced the new advanced analytics solution, Oracle DataRaker 3.8, that enables Utilities to integrate and analyze data by integrating disparate data sources quickly.", "In January, CLK Enerji selected Oracle Utilities solutions to transform and modernize its billing systems.", "In January, Oracle introduced a comprehensive suite of cloud and on-premise solutions embedded with the industry-leading analytics.", "In January, the company introduced a new retail cloud services to largest portfolio of enterprise SaaS applications.", "In June, Oracle improved the SPARC platform with advanced security, efficiency and simplicity of SPARC to the cloud.", "In June, Pfizer Inc. selected Oracle's Oracle Siebel Clinical Trial Management and Monitoring Cloud Service, Oracle Health Sciences InForm Cloud Service to monitor and manage operational and clinical study data.", "In March, , Oracle introduced a next-generation version of Oracle Enterprise Healthcare Analytics, Oracle Healthcare Foundation (OHF), to help healthcare organizations optimize performance and patient-centric view of their data across the enterprise.", "In May, Opower entered into a definitive agreement to be acquired by Oracle.", "In November, Oracle appointed Avnet Technology as the key distributor to provide complete range of Oracle hardware and software solutions in Malaysia.", "In November, Oracle plans to build a new digital hub in Sydney, Australia.", "In October, Oracle headquarters planned to open Design Tech High School.", "In October, Oracle partnered with UPMC as a key part of the foundation for its new five-year, $100 million enterprise healthcare analytics initiative. ", "In September,  Visa has declared partnership with  Oracle to introduce new tools to help improve digital performance .", "The company acquired Israeli cloud software company, Ravello Systems for US$500 million.", "The company acquired NetSuite Inc., a provider of cloud based financials/enterprise resource planning (ERP) and omni channel commerce software suites in the US and internationally, for US$9.3 billion.", "The company and Snapchat, announced a partnership to measure the impact of digital advertising in the physical world.", "The company announced the acquisition of Dyn, a Web traffic management firm.", "The company announced the acquisition of Logfire, Inc., a company headquartered in Atlanta, Georgia, the US.", "The company entered into an agreement to acquire Palerra, a vendor of software for securing cloud services.", "The company partnered with Arrow Electronics, Inc., to accelerate channel cloud growth globally, to help their end-user customers migrate to the cloud."]}
    source_obj.getSource( data, 'oracle corporation')
    # source_obj.yahoo()
