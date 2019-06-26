# -*- coding: utf-8 -*-

import re
import os
import sys
import json
import signal
import string
import traceback
import subprocess
from time import sleep
from datetime import datetime
from urllib import urlretrieve
from subprocess import STDOUT, Popen

import psutil
import socket
from tika import parser
from bs4 import BeautifulSoup as bs
from bs4 import Comment, NavigableString, Tag
from gensim.summarization import summarize
from nltk import word_tokenize
from nltk.corpus import stopwords
from nltk.stem.porter import PorterStemmer
from nltk.tokenize import sent_tokenize
from unidecode import unidecode
from gearman import GearmanClient,GearmanWorker

from common.mongo_get_store import MongoGetStore
from common.network_IO_requests import Helper

class SliceFormatter(string.Formatter):

    def get_value(self, key, args, kwds):
        key = str(key)
        if '|' in key:
            try:
                key, indexes = key.split('|')
                indexes = map(int, indexes.split(','))
                if key.isdigit():
                    return args[int(key)][slice(*indexes)]
                return kwds[key][slice(*indexes)]
            except KeyError:
                return kwds.get(key, 'Missing')
        elif key.isdigit(): key = int(key)
        return super(SliceFormatter, self).get_value(key, args, kwds)

class SEC_Crawler(Helper):
    
    def __init__(self):
        super(SEC_Crawler, self).__init__()
        with open("./strategy/pid.json") as pidfile:
            self.json_dict = json.load(pidfile)
        with open("./training_data/helper_data/10k_mapper.json", "r") as fr:
            self.tenk_keys = json.load(fr)
        with open("./training_data/helper_data/20f_mapper.json", "r") as fr:
            self.twf_keys = json.load(fr)
        self.url_prefix = "https://www.sec.gov"
        self.mongo_obj = MongoGetStore()
        self.stemmer = PorterStemmer()
        self.headings_to_explore = {
            "business": ["description of business"],
            "properties": ["description of property"],
            "risk factors": ["risks related to our business"],
            "operating and financial review and prospects": [],
            "information on the company": ["information on our company"],
            "unresolved staff comments": ["unresolved sec staff comments"],
        }
        self.req_keys = ["strength", "weakness", "strategy", "threat", "opportunity"]
        self.business_headings = [
            'strategi', 'competit', 'research', 'develop', 'market', 'distribut',
            'futur', 'enhanc', 'polici', 'strateg'
        ]
        self.split_line_regex = re.compile(
            r"i?t?em(?:\s+)?[12745](?:\s+)?[ab]?(?:\s+)?\.?(?:\s+)?(?:\W+)?(?:([a-z][\w\s]+))?|3?d?.?(?:\s+)?(risk(?:\s+)?factors)\W+?$",
            re.I)
        print ("LOADED SEC_Crawler")
        
    def it_is_a_table(self, rows):
        output = False
        threshold_cols = 2
        for row in rows:
            td = row.find_all('td')
            td_with_content = [tag for tag in td if not self.empty_tag(tag)]
            if len(td_with_content) > 2:
                output = True
                break
        return output

    def empty_tag(self, tag, extract=False):
        reg_exp = re.compile(r"[^a-z0-9]", re.I)
        text_in_tag = [re.sub(reg_exp, "", x).strip() for x in tag.text.split()]
        text_in_tag = list(filter(lambda x: x, text_in_tag))
        if text_in_tag:
            return False
        if extract:
            tag.extract()
        return True

    def cleanTables(self, soup):
        """
        Takes a table, finds if that table is actually a table or list in table tag,
        if a table then delete from html else convert that table into paragraph
        """
        all_tables = soup.find_all("table")
        for table in all_tables:
            all_rows = table.find_all("tr")
            if self.it_is_a_table(all_rows):
                table.extract()
            else:
                tr_with_content = [tag for tag in all_rows if not self.empty_tag(tag, extract=True)]
                for row in tr_with_content:
                    cols = row.find_all("td")
                    cols = [data for data in cols if not self.empty_tag(data, extract=True)]
                    inside_cols = [data.unwrap() for data in cols]
                table.unwrap()
        return soup

    def checkValidItalics(self, tag):
        return_flag = False
        try:
            tag_text = tag.getText()
            if tag_text and len(tag_text.split('.')) == 1:
                font_check = tag.find_all(style=re.compile(r"italic", re.I))
                if font_check:
                    i_text = font_check[0].text
                else:
                    i_text = tag.find('i').text
                if i_text and tag_text and i_text.strip() == tag_text.strip():  # tag_text.strip().startswith(i_text.strip())
                    return_flag = True
        except Exception:
            print "Error in checkValidItalics"
            print traceback.format_exc()
        return return_flag

    def getItalics(self, soup):
        i_tags = []
        try:
            all_data = soup.find('text')
            all_data = all_data.contents
            if all_data:
                for each_tag in all_data:
                    try:
                        if isinstance(each_tag, Tag) and each_tag not in ['\n']:
                            all_tags = [each.name for each in each_tag.findAll()]
                            italic_font_check = each_tag.find_all(style=re.compile(r"italic", re.I))
                            if ('i' in all_tags and all_tags.count('i') == 1):
                                if self.checkValidItalics(each_tag):
                                    i_tags.append(each_tag.find('i'))
                            elif italic_font_check and len(italic_font_check) == 1:
                                if self.checkValidItalics(each_tag):
                                    i_tags.append(italic_font_check[0])
                    except Exception:
                        print "error", each_tag
                        print traceback.format_exc()
        except Exception:
            print "Error in getItalics"
            print traceback.format_exc()
        return i_tags

    def findHref(self, response_content):
        url = ""
        try:
            soup = bs(response_content, "lxml")
            rows = soup.find("table", {"class": "tableFile"}).find_all("tr")
            url = rows[1].find("a")["href"]
        except Exception as e:
            print e
        return url

    def extract_info(self, tag1, tag2):
        out_text = [" "]
        # out_text = ""
        output = {}
        try:
            tag = tag1.next_element.next_element
            while (True):
                if tag == tag2:
                    break
                elif isinstance(tag, NavigableString):
                    text = unidecode(tag)

                    regexp = re.compile(r'[*-]', re.I)
                    text = re.sub(regexp, "", text).strip()
                    text = text.replace("\n", " ")
                    text = re.sub(r"\s{2,}", " ", text).strip()
                    if text:
                        out_text.append(text)
                        # out_text = out_text + text
                    tag = tag.next_element
                else:
                    tag = tag.next_element
        except Exception as e:
            print e, "Error while fetching next element", tag1, tag2
        heading = unidecode(tag1.text).replace('\n', " ").lower()
        heading = re.sub(r"\s{2,}", " ", heading)
        heading = heading.rstrip(". 0")
        text = ""
        sent_tokens = sent_tokenize(" ".join(out_text))
        try:
            if out_text:
                if len(sent_tokens) > 3:
                    text = summarize(" ".join(out_text).replace('\n', " "), ratio=0.7, split=False)
                # text =  summarize(out_text.replace('\n', " "), ratio=0.5 , split = False)
                else:
                    text = " ".join(out_text)
        except Exception as e:
            print "error in extract_info", e
            # traceback.print_exc()
        text = self.check_text(text)

        if text:
            # text = text.lstrip(heading)
            regexp = re.compile(r'^(\s+)?'+heading, re.I)
            regexp2 = re.compile(r'^(\s+)?\d+(\s+)?\.?')
            text = re.sub(regexp, "", text)
            text = re.sub(regexp2, "", text)
            heading = re.sub(regexp2, "", heading).rstrip(string.punctuation)
            sent_tokens_text = sent_tokenize(text)
            sent_tokens_text = [x for x in sent_tokens if x[-1] != ":"]
            sent_tokens = sent_tokenize(heading)
            heading_token = heading.split()

            # if heading and text and not("history" in heading) and len(heading_token) < 7 and len(sent_tokens) < 2 and sent_tokens_text:
            if heading and text and not("history" in heading) and len(sent_tokens) < 2 and sent_tokens_text:
                output = {"heading": heading.title().strip(), "text": text}

        return output

    def word_check(self, text, word_dict):
        output = ""
        text = re.sub(r"\s{2,}", " ", text)
        text = text.replace("\n", " ")
        for key, value in word_dict.items():
            if text == key or any(map(lambda x: x == text, value)):
                output = key
        return output

    def merge_bold_tags(self, html, bold_list_1, bold_list_2):
        try:
            bold_list_1.extend(bold_list_2)
            bold_list_1 = [(data, html.index(str(data))) for data in bold_list_1]
            bold_list_1 = sorted(bold_list_1, key=lambda x: x[1])
            bold_list_1 = [
                    data[0] for data in bold_list_1
                    if unidecode(data[0].text).translate(None, string.punctuation).lower().strip() != ""
            ]
        except Exception:
            print traceback.format_exc()
            bold_list_1 = []
        return bold_list_1

    def check_text(self, text):
        try:
            final_text = ""
            regexp = re.compile(r"page|pageno|table of contents", re.I)
            text = re.sub(regexp,"",text)
            text = re.sub(r"\s{2,}"," ",text).strip()
            temp_text = ""
            if text:
                try:
                    temp_text = text.translate(None, string.punctuation).strip()
                except Exception:
                    temp_text = text.translate(string.maketrans("",""), string.punctuation).strip() 
            if temp_text:
                regexp = re.compile(r"item\s?(?:\d{1,2}?)[a-c]?\.?", re.I)
                text = re.sub(regexp, "",text).strip()
                if text:
                    sent_tokens = sent_tokenize(text)
                    tokens = word_tokenize(sent_tokens[0])
                    if len(tokens)>4:
                        final_text = text
        except Exception:
            print traceback.format_exc()
        return final_text

    def clearHeading(self, headings_subheadings_ending_data, selected_list):
        new_heading_list = []
        # print headings_subheadings_ending_data
        for index, tag in enumerate(headings_subheadings_ending_data):
            text = tag.text
            text = unidecode(text).translate(None, string.punctuation).lower().strip().split()
            text = list(map(lambda x: self.stemmer.stem(x), text))
            match = len(set(text) & set(selected_list))
            if match and index < len(headings_subheadings_ending_data)-1:
                new_heading_list.append([
                            headings_subheadings_ending_data[index],
                            headings_subheadings_ending_data[index+1]
                ])
        return new_heading_list

    def split_list(self, bold_tags):
        indexed = {}
        res = {}
        try:
            style = ''
            next_will_have = False
            for index, tag in enumerate(bold_tags):
                try:
                    tag_text = unidecode(tag.text).lower()
                    if not tag_text:
                        continue
                    tag_text = tag_text.strip()
                    search_obj = re.search(self.split_line_regex, tag_text)
                    if next_will_have:
                        word_check = self.word_check(tag_text, self.headings_to_explore)
                        if not word_check:
                            continue
                        if tag.has_attr("style"):
                            if style == "":
                                style = tag["style"]
                            if style == tag["style"]:
                                indexed[word_check] = bold_tags.index(tag)
                        else:
                            indexed[word_check] = bold_tags.index(tag)
                        next_will_have = False
                    elif search_obj and search_obj.group():
                        captured = [captured_thing for captured_thing in search_obj.groups() if captured_thing]
                        captured = captured[0].strip() if captured else captured
                        if not captured:
                            next_will_have = True
                            continue
                        if_valid_return_word = self.word_check(captured.strip().lower(), self.headings_to_explore)
                        if not if_valid_return_word:
                            continue
                        indexed[if_valid_return_word] = bold_tags.index(tag)
                except Exception:
                    print traceback.format_exc()

            indexed = sorted(indexed.items(), key=lambda x: x[1])
            items_present = [data[0] for data in indexed]
            if "unresolved staff comments" in items_present:
                if "operating and financial review and prospects" in items_present:
                    indexed.remove(indexed[items_present.index("operating and financial review and prospects")])
                elif "properties" in items_present:
                    indexed.remove(indexed[items_present.index("properties")])
            for indx in range(len(indexed) - 1):
                res[indexed[indx][0]] = bold_tags[indexed[indx][1] + 1:indexed[indx + 1][1]]
        except Exception:
            print traceback.format_exc()
        indexed = {}
        return res

    def remove_nested_bold(self, tag_list):
        output = []
        tag_list_parent = list(map(lambda x: x.parent, tag_list))
        for index, tag in enumerate(tag_list_parent):
            if tag not in tag_list:
                output.append(tag_list[index])
        return output

    def cursorHandling(self, cursor, diary, flow_key):
        link = ""
        try:
            if cursor and cursor.count() >= 1:
                record = cursor.next()
                if flow_key != "search_term":
                    link = record['link']
                elif diary["search_term"] == record['stripped_name']:
                    link = record["link"]
        except Exception:
            print traceback.format_exc()
        return link

    def sentenceMaker(self, data):
        try:
            for each in data:
                for val in data[each]:
                    if "text" in val:
                        val["sentences"] = sent_tokenize(val["text"])
        except Exception:
            print "\nError in sentenceMaker", traceback.format_exc()

    def dataFilter(self, data, req_key, source_key):
        output_dict = {}
        source = {
                    "10k": self.tenk_keys,
                    "20f": self.twf_keys
                }
        try:
            # if "data" in data:
            #     req_data = data["data"]
            #     data_keys = data["data"].keys()
            data_keys = data.keys()
            if req_key in self.req_keys and req_key in source[source_key] and source_key in source:
                matched_keys = filter(lambda x: x.lower() in data_keys, source[source_key][req_key])
                for each in matched_keys:
                    output_dict[each] = data[each]
        except Exception as e:
            print "\nError in dataFilter", traceback.format_exc(), e
        return output_dict

    def scraper(self, each_url, response_content, sec_crawl, source_link):
        headings_subheadings_ending = []
        try:
            soup = bs(response_content, "lxml")
            soup = self.cleanTables(soup)
            italic_tags = self.getItalics(soup) if soup else []
            comments = soup.find_all(string=lambda text: isinstance(text, Comment))
            for c in comments:
                c.extract()
            bold_tags_ = soup.find_all("b") if soup else []
            bold_tags_.extend(italic_tags)
            bold_tags = self.merge_bold_tags(
                    str(soup),
                    list(set(soup.find_all(style=re.compile(r"bold", re.I)))),
                    list(set(bold_tags_))
            )
            headings_subheadings_ending = self.split_list(bold_tags)
        except Exception as e:
            print e

        for heading in headings_subheadings_ending:
            try:
                headings_subheadings_ending[heading] = self.remove_nested_bold(headings_subheadings_ending[heading])
                # if heading == "risk factors":
                #     risk_factors = filter(None,
                #            map(lambda x:
                #                 self.check_text(unidecode(x.text).replace('\n', " "))
                #                     if unidecode(x.text).strip()[-1] == "." and not x.text.strip().split()[-1].istitle()
                #                     else "",
                #                 headings_subheadings_ending['risk factors'])
                #     )
                #     sec_crawl[heading].extend(risk_factors)
                #     sec_crawl[heading] = list(set(sec_crawl[heading]))
                #     if each_url not in source_link and risk_factors: source_link.append(each_url)
                # else:
                headings_subheadings_ending[heading] = self.clearHeading(headings_subheadings_ending[heading],self.business_headings)
                list_of_things = list(
                        filter(
                            None,
                            map(lambda x: self.extract_info(x[0], x[1]), headings_subheadings_ending[heading])
                        ))

                temp_keys = []
                temp = []
                for data in list_of_things:
                    if data["heading"] in temp_keys:
                        continue
                    else:
                        temp.append(data)
                        temp_keys.append(data["heading"])
                list_of_things = temp
                sec_crawl[heading] = list_of_things

                # s_heading = []
                # if sec_crawl[heading]: s_heading = map(lambda k : k["heading"],sec_crawl[heading])
                # map(lambda d:(
                #         sec_crawl[heading].append(d),
                #         s_heading.append(d["heading"])
                #     ) if d["heading"] and d["heading"] not in s_heading
                #     else ()
                #     ,list_of_things)
                if each_url not in source_link and list_of_things: source_link.append(each_url)
            except Exception:
                print traceback.format_exc()

    def scrapSecInterface(self, diary):
        source_link = []
        # sec_crawl = {
        #     "information on the company":[],
        #     "risk factors": [],
        #     "business":[]
        # }
        sec_crawl = {}
        output = {}
        for each_url in diary["source_link"]:
            try:
                _, _, response_content = self.requestHandler("sec", each_url, 15, {}, False, False) if each_url else ("", 500, "")
                url = self.findHref(response_content)
                if not url:
                    continue
                url = self.url_prefix + url
                _, _, response_content = self.requestHandler("sec", url, 15, {}, False, False) if url else ("", 500, "")
                self.scraper(url, response_content, sec_crawl, source_link)
                self.sentenceMaker(sec_crawl)
                if "10k" in url or "10-k" in url or url.endswith("k.htm"):
                    source = "10k"
                elif "20f" in url:
                    source = "20f"
                else:
                    continue
                for req_key in self.req_keys:
                    output[req_key] = self.dataFilter(sec_crawl, req_key, source)
                if sec_crawl.values():
                    break

            except Exception:
                print "Problem while fetching data from sec.gov using : ", each_url
        
        if output:
            map(
                lambda (k,d):
                    diary["extracted_text"].update({
                        k : map(lambda s: s["sentences"] if s and s["sentences"] else [],sum(d.values(),[]))
                    })
                ,output.items()
            )
        # diary["extracted_link"] = source_link

    def get10KLinks(self, diary):
        link = ""
        try:
            print "LOOKING AT SEC SOURCE"
            cursor = self.mongo_obj.getSecPdfLink({"company_name": diary["company_name"]})
            link = self.cursorHandling(cursor, diary, "company_name")
            if not link:
                print"not found with direct match!trying with stripped name.."
                cursor = self.mongo_obj.getSecPdfLink({"stripped_name": diary["stripped_name"]})
                link = self.cursorHandling(cursor, diary, "stripped_name")
            if not link:
                print"not found!!trying with search term"
                cursor = self.mongo_obj.getSecPdfLink({"stripped_name": diary["search_term"]})
                link = self.cursorHandling(cursor, diary, "search_term")
            if link:
                print "10K Link : ",link
        except Exception:
            print traceback.format_exc()
        return link

class AnnualReport_Crawler(Helper):
    def __init__(self):
        super(AnnualReport_Crawler, self).__init__()
        self.mongo_obj = MongoGetStore()
        self.sliceformatter = SliceFormatter()
        self.stop_word = stopwords.words('english')
        self.current_heading = ""
        self.threshold =31536000000
        self.threshold_page_limit = 19
        self.para_dicts = {}
        self._cmd = None
        signal.signal(signal.SIGTERM, self.tika_clean_exit)
        self.remove_words = ["contacts", "directors", "members", "policy", "careers", "faq", "phonenumbers", "feedback", "support", "online", "contact", "locations","facts", "offices", "location", "legal", "stock information", "finance"]
        self.key_list_all_check = ["annual-report","a-r", "ar", "annualreport", "annualreports", "annual reports", "annual_report", "annual_reports", "annualaccounts",  "integrated-report", "integratedreport"]
        self.patterns = [
                "{0}-{1}",
                "{0}:{1}",
                "{0} - {1}",
                "{0} : {1}",

                "{0}-{1|2,4}",
                "{0} - {1|2,4}",
                "{0}:{1|2,4}",
                "{0} : {1|2,4}",

                "{0|2,4}-{1|2,4}",
                "{0|2,4} - {1|2,4}",
                "{0|2,4}:{1|2,4}",
                "{0|2,4} : {1|2,4}",


                "{1}-{2}",
                "{1} - {2}",
                "{1} : {2}",

                "{1}-{2|2,4}",
                "{1} - {2|2,4}",
                "{1}:{2|2,4}",
                "{1} : {2|2,4}",

                "{1|2,4}-{2|2,4}",
                "{1|2,4} - {2|2,4}",
                "{1|2,4}:{2|2,4}",
                "{1|2,4} : {2|2,4}",
            ]
        print ("LOADED AnnualReport_Crawler")
    
    def existence(self,diary):
        source_link = ""
        try:
            valid = False
            diary["operation"] = "read"
            print "READING MONGO TO GET ANNUAL REPORT"
            record = self.mongo_obj.getSetAnnualReport(diary)
            if ("company_id" in record and "crawled_timestamp" in record and bool(self.current_milli_time() - int(record["crawled_timestamp"]) <= self.threshold) and "link" in record and record["link"]):
                if diary["filepath"] == record["filepath"]:
                    source_link = record["link"]
                    valid = self.validateAnnualReport(diary)
            if valid:
                diary["download"] = False
                print "PICKED UP SAVED ONE"
            elif record.get("filepath") :
                source_link = ""
                subprocess.call(["rm","-rf",record["filepath"]])
                print "REMOVED SAVED ONE"
        except Exception:
            print traceback.format_exc()
        return source_link
        
    def pdf_existence(self,diary):
        source_link = ""
        diary["filepath"] = "companyPdfs/" + diary["company_id"] + "_" + "_".join(diary["company_name"].split()) +"/"+ "_".join(diary["company_name"].split())+ "_annualreport.pdf"
        diary["txt_path"] = "companyPdfs/" + diary["company_id"] + "_" + "_".join(diary["company_name"].split()) +"/"+ "_".join(diary["company_name"].split())+ "_annualreport.txt"
        if not os.path.exists("companyPdfs/" + diary["company_id"] + "_" + "_".join(diary["company_name"].split()) +"/"):
            os.mkdir("companyPdfs/" + diary["company_id"] + "_" + "_".join(diary["company_name"].split()) +"/")
        elif os.path.exists(diary["filepath"]):
            source_link = self.existence(diary)
        return source_link

    def analyst_source(self,diary):
        source_link = ""
        try:
            diary["operation"] = "analyst_read"
            print "READING ANALYST SOURCE MONGO TO GET ANNUAL REPORT"
            record = self.mongo_obj.getSetAnnualReport(diary)
            if ("company_id" in record and "link" in record and record["link"]):
                source_link = record["link"]
                _, _status,report = self.requestHandler("annualreports", source_link, 60, {}, False, False) if source_link else ("", 500, "")
                if report and _status == 200:
                    with open(diary["filepath"], 'wb') as fr: fr.write(report)
		valid = self.validateAnnualReport(diary)
		print "CONSIDERING IT VALID"
                diary["operation"] = "analyst_delete"
                self.mongo_obj.getSetAnnualReport(diary)
                print "DELETED RECORD IN ANALYST SOURCE"
                diary["download"] = False
                print "PICKED UP SAVED ONE",source_link
        except Exception:
            source_link = ""
            print traceback.format_exc()
        return source_link
   ################################ ANNUAL REPORT #################################         
            
    def findLinks(self,company_name):
        try:
            final_link =''
            links_ar = []
            links_arr = []
            cc_name = company_name.replace(" ","-")
            c_name = word_tokenize(company_name)[0]
            url = "http://www.annualreports.com/Companies?search=" + c_name
            _, _,response = self.requestHandler("annualreports", url, 30, {}, False, False) if url else ("", 500, "")
            search_page = bs(response, 'lxml')
            for link in search_page.find_all('table'):
                for links in link.find_all('a'):
                    links_ar.append((links.get('href')))
            # print 'AR links_ar : ',links_ar
            if links_ar:
                for i in range(0,len(links_ar)):
                    ar_url = "http://www.annualreports.com" + "".join(links_ar[i])
                    ar_url = ar_url.encode("utf-8")
                    links_arr.append(ar_url)
                # print '\n\nlinks_array\n ',links_arr
                for i in links_arr:
                    if cc_name in i:
                        final_link = i
                        break
                print 'LINK : ',final_link
        except Exception:
            print traceback.format_exc()
        return final_link
    
    """Finds the link for annual report and form given the correct link for the company"""
    def findRep(self,final_link):
        # final_page_link = requests.get(final_link)
        _, _,final_page_link  = self.requestHandler("ask", final_link, 120, {}, False, False) if final_link else ("", 500, "")
        pdf_form_link = bs(final_page_link, 'lxml')
        pdf_form_link = pdf_form_link.find('div',{'class':'text-holder'})
        pdfLinks=[]
        formLinks=[]
        pdf_url=''
        formk_url=''
        allLI=pdf_form_link.find_all('li')
        for litag in allLI:
            sp = str(litag.contents)
            sp = re.sub(r'<[^>]+>|[|]', '', sp)
            allA=litag.find_all('a')
            if sp.lower().strip()=='[pdf ]' :
                pdfLinks+=[(atag.get('href')) for atag in allA]
            elif sp.lower().strip().startswith('[form'):
                formLinks+=[(atag.get('href')) for atag in allA]
        if pdfLinks:
            pdfLinks[0] = "http://annualreports.com" + "".join(pdfLinks[0])
            # print '\nPDF: ',pdfLinks
        else:
            print 'No PDFs found'
            pdfLinks=['']
    
        if formLinks:
            formLinks[0] = "http://annualreports.com" + "".join(formLinks[0])
            # print '\nFORM: ',formLinks
        else:
            print 'No Forms found'
            formLinks=['']
    
        return (pdfLinks+formLinks)
    
    """Input(JSON file)"""
    def getCompanyName(self,stripped_comp_name):
        compDict = {}
        try:
            company_name = stripped_comp_name.lower()
            finLink=self.findLinks(company_name)
            if finLink:
                lnks=self.findRep(finLink)
                # print 'links list: ',lnks
                if lnks:
                    compDict={'pdf':lnks[0],'form':lnks[1]}
            # print "AR :" ,json.dumps(compDict,indent =4)
        except Exception :
            print traceback.format_exc()
        return compDict
    
    def annual_report_source(self,diary):
        source_link = ""
        try:
            ar_dict = self.getCompanyName(diary["stripped_name"])
            if ar_dict:
                # report = requests.get(ar_dict["pdf"], stream=True, proxies = self.proxy_dict, timeout = 60)
                _, _status,report = self.requestHandler("annualreports", ar_dict["pdf"], 60, {}, False, False) if ar_dict["pdf"] else ("", 500, "")
                if report and _status == 200:
                    with open(diary["filepath"], 'wb') as fr: fr.write(report)
                valid = self.validateAnnualReport(diary)
                if valid:
                    diary["download"] = False
                    source_link = ar_dict["pdf"]
                    # diary["pdf_path"] = diary["filepath"]
                else:
                    subprocess.call(["rm","-rf",diary["filepath"]])
                    print "REMOVED AR SOURCE PDF LINK"
        except Exception as e:
            print "annual_report_source : ", e
        return source_link
    #***************************************************************************************#                
    
    ############################### ASK SOURCE #############################################
    def cleaner(self, line):
        # line = re.sub(r'[]', '', line.lower())
        line = re.sub(r'[^a-zA-Z0-9 ]', ' ', line.lower())
        line = re.sub(r'\s+', ' ', line)
        line = line.strip()
        return line
    
    def ask_scraper(self,diary):
        tmp_company_dict={}
        response = []
        current_year,last_year = self.yearSlot()
        key_word_to_hit  = [
            diary["company_name"] + " Annual Report " + str(current_year) + " pdf",
            diary["company_name"] + " Annual Report " + str(last_year) + " pdf",
            diary["company_name"] + diary["company_url"] + " Annual Report " + str(current_year)+" pdf"
        ]
        try:
            for word in key_word_to_hit:
                url = "http://www.ask.com/web?o=0&l=dir&qo=serpSearchTopBox&q=" + "+" + "+".join(word.split())
                # response_from_ask = requests.get(url, timeout = 10, proxies = self.proxy_dict)
                _, _,response_from_ask  = self.requestHandler("ask", url, 30, {}, False, False) if url else ("", 500, "")
                soup = bs(response_from_ask, 'lxml')
                main_div = soup.find('div', {'class' : 'PartialSearchResults-body'})
                req_div = main_div.find_all('div', {'class' : 'PartialSearchResults-item'})
                for each in req_div:
                    try:
                        key =  each.find('p', {'class' : 'PartialSearchResults-item-url'})
                        val = each.find('p', {'class' : 'PartialSearchResults-item-abstract'})
                        title_link = each.find('a', {'class' : 'PartialSearchResults-item-title-link result-link'})
                        if key and val and title_link:
                            key_text = key.text
                            if not key_text.endswith('.pdf'): continue
                            title_text= title_link.text
                            val_text=  val.text.strip().lower()
                            tmp_company_dict[key_text] = {}
                            tmp_company_dict[key_text]["snippet"] = val_text.lower().encode('ascii','ignore')
                            tmp_company_dict[key_text]["key_title"] = title_text.lower().encode('ascii','ignore')
                    except Exception:
                        print traceback.format_exc()
        except Exception :
                print traceback.format_exc()
                
        if tmp_company_dict:
            new_dict = {}
            score_dict = {}
            try:
                search_keywords = [diary["stripped_name"],"annual","report",str(last_year),str(current_year)]
                matched_percent = 100/len(search_keywords)
                for key_link , value_details in tmp_company_dict.items():
                    if any(map(lambda x:x in str(key_link).lower(), self.key_list_all_check)):
                        if not any(map(lambda x:x in self.cleaner(key_link), self.remove_words)):
                            new_dict[key_link] = value_details
                    if any(map(lambda x: x in str(key_link).lower(), diary["stripped_name"].lower().split())):
                        new_dict[key_link] = value_details
                for key_link, value_details in new_dict.items():
                    score = 0
                    for each_word in search_keywords[1:4]:
                        if each_word in key_link:
                            score = score + (matched_percent/4)
                        if each_word in value_details["key_title"]:
                            score = score + (matched_percent/8)
                        if each_word in value_details["snippet"]:
                            score = score + (matched_percent/16)
                    if str(current_year) in key_link or str("-" + str(current_year)[-2:]) in key_link or str("_" + str(current_year)[-2:]) in key_link:
                        score = score + (matched_percent)
                    if diary["stripped_name"] in key_link:
                        score = score + (matched_percent/2)
                    score_dict[key_link] = score
                if score_dict:
                    max_score = score_dict[max(score_dict, key=score_dict.get)]
                    response = score_dict.keys()
            except Exception:
                print traceback.format_exc()
        
        return response 
    
    def yearSlot(self):
        current_year = datetime.now().year
        last_year = current_year -1 
        if datetime.now().month < 7:
            current_year = current_year - 1
            last_year = current_year - 1
        else:
            last_year = current_year - 1
        return current_year,last_year
                
    def ask_source(self,diary):
        links = self.ask_scraper(diary)
        source_link = ""
        for link in links:
            _, _status,report = self.requestHandler("ask", link, 120, {}, False, False) if link else ("", 500, "")
            if report and _status == 200:
                with open(diary["filepath"], 'wb') as fr: fr.write(report)
            valid = self.validateAnnualReport(diary)
            if valid:
                diary["download"] = False
                source_link = link
                break
            else:
                subprocess.call(["rm","-rf",diary["filepath"]])
        return source_link
    #***************************************************************************************#    
    
    ############################# VALIDATION ##############################################
    def validateAnnualReport(self, diary):
        try:
            valid_flag = False
            current_year , last_year = self.yearSlot()
            prev_year = last_year - 1
            KTC = {
                "comp_name": [ diary["company_name"],diary["stripped_name"] ],
                "company_url": [diary["company_url"]],
                "annual_report":["annual report", "annual financial report", "yearly report", "yearly summary", "yearly financial report", "financial report", "annual summary", "summary report", "financial summary", "white paper"],
                "year": map(lambda p: self.sliceformatter.format(p,str(current_year),str(last_year),str(prev_year)),self.patterns),
                "not_half_yearly":["semi annual report", "half year financial report", "half year financial statement"]
            }
            
            if os.path.exists(diary["filepath"]):
                subprocess.call(['pdftotext', '-f', '1', '-l', '50', diary["filepath"], diary["txt_path"]])
            if os.path.isfile(diary["txt_path"]):
                score = 0
                j_limited_pages = ""
                with open(diary["txt_path"], "r") as txt_file:
                    file_content = [line.decode('utf-8').strip() for line in txt_file.readlines()]
                    if file_content:
                        limited_pages = file_content[:self.threshold_page_limit]
                        j_limited_pages = " ".join(limited_pages).lower()
                if j_limited_pages:
                    for i,e in enumerate(KTC["comp_name"]):
                        if e in j_limited_pages:
                            score += len(KTC["comp_name"]) + 0.1 - i
                            print "NAME MATCHED : ",e
                            break
                            
                    for i,e in enumerate(KTC["company_url"]):
                        if e in j_limited_pages:
                            score += 2
                            print "URL MATCHED : ",e
                            break
                    
                    for i,e in enumerate(KTC["year"]):
                        if e in j_limited_pages:
                            score += len(KTC["year"]) + 0.01 - i
                            print "YEAR MATCHED : ",e
                            break
                    
                    for i,e in enumerate(KTC["annual_report"]):
                        if e in j_limited_pages:
                            score += len(KTC["annual_report"]) + 0.01 - i
                            print "KEYWORK MATCHED : ",e
                            break
                    
                    for i,e in enumerate(KTC["not_half_yearly"]):
                        if e in j_limited_pages:
                            score -= 1
                            print "BLACKLIST KEY MATCHED : ",e
                    
                    if score >= 4:
                        valid_flag = True
                        print "VALIDATED WITH SCORE :",score
                    else:
                        print "VALIDATION FAILED"
                    
                    # company_name_found = any(map (lambda x:x in joined_file_content, keywords_to_check["comp_name"]))
                    # company_url_found = any(map (lambda x:x in joined_file_content, keywords_to_check["company_url"]))
                    # year_found = any(map (lambda x:x in joined_file_content, keywords_to_check["year"]))
                    # report_found = any(map (lambda x:x in joined_file_content, keywords_to_check["annual_report"]))
                    # if (company_name_found or company_url_found) and year_found and report_found:
                    #     valid_flag = True
                    # print "*"*50,"\n"
                    # print "company_name matched",company_name_found,"\n\n\n"
                    # print "year", year_found
                    # print "report", report_found
                    # print "valid report ", valid_flag
                    # print "*"*50,"\n"
        except Exception as e:
            print e
        return valid_flag
    #***************************************************************************************#    
    
    ############################## DATA EXTRACTION #############################################
    
    def tika_is_port_open(self, host, port):
        ip = socket.gethostbyname(host)
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            result = sock.connect_ex((ip, port))
            sock.close()
        except Exception:
            print(traceback.format_exc())
        return result

    def tika_parse(self, filepath):
        parsed = None
        try:
            tika_exists = os.path.exists('/tmp/tika-server.jar')
            if not tika_exists:
                # get tika
                tika_source = "http://search.maven.org/remotecontent?filepath=org/apache/tika/tika-server/1.15/tika-server-1.15.jar"
                dest_path = '/tmp/tika-server.jar'
                print('Retrieving from {} to {}'.format(tika_source, dest_path))
                urlretrieve(tika_source, dest_path)

            port_open = self.tika_is_port_open('localhost', 9998)
            if port_open:
                # start tika
                print('Starting tika server')
                tika_logfile = open('/tmp/tika-server.log', 'w')
                cmd = 'java -cp /tmp/tika-server.jar org.apache.tika.server.TikaServerCli --port 9998 --host localhost'
                self._cmd = Popen(cmd, stdout=tika_logfile, stderr=STDOUT, shell=True)
                sleep(2)

            print('Parsing pdf')
            parsed = parser.from_file(filepath)

            if port_open and self._cmd:
                # Stop tika
                parent = psutil.Process(self._cmd.pid)
                child_pid = parent.children()[0].pid
                os.kill(child_pid, 9)  # SIGKILL signal to the child_id

                self._cmd.kill()
                self._cmd.communicate()
        except Exception:
            print(traceback.format_exc())

        return parsed

    def tika_clean_exit(self, *args):
        # poll() return None if process still active
        try:
            if isinstance(self._cmd, Popen) and not self._cmd.poll():
                parent = psutil.Process(self._cmd.pid)
                child_pid = parent.children()[0].pid
                os.kill(child_pid, 9)  # SIGKILL signal to the child_id
    
                self._cmd.kill()
                self._cmd.communicate()
    
            print('bubyeee')
            sys.exit()
        except Exception:
            print traceback.format_exc()

    def cleaner_list(self, text_list=[]):
        try:
            text_list = filter(lambda x: re.search(r'[A-Za-z]', x), text_list)
        except Exception as e:
            print "\n Error in cleaner : ", traceback.format_exc()
        return text_list

    def sentenceCleaner(self, sentence):
        try:
            sentence = re.sub(r'[^a-zA-Z ]', ' ', sentence)
            sentence = re.sub(r'\s+', ' ', sentence)
            sentence = sentence.strip()
        except Exception as e:
            print "\n Error in sentenceCleaner", traceback.format_exc()
        return sentence

    def getPragraphs(self, text):
        try:
            validated_paragraph_list = []
            raw_paragraph_list = text.split("\n")
            para = ""
            raw_paragraph_list = [each for each in raw_paragraph_list if each.strip()]

            for index, text in enumerate(raw_paragraph_list):
                try:
                    if not text:
                        continue
                    else:
                        # cleaned_words = self.sentenceCleaner(text.decode("utf-8").encode("ascii", "ignore"))
                        cleaned_words = self.sentenceCleaner(text.encode("utf-8"))
                    heading_words = list(set(cleaned_words.split()) - set(self.stop_word))
                    if self.removeUnwanted(text):
                        continue
                    # Checking if heading
                    #
                    # NOTE: <Word> -- word removed bcoz stop word
                    # EXAMPLES:
                    # <The> Wolf <of> Wall Street -- True
                    # The big bang Theory -- False
                    if all(map(lambda x: x[0].isupper(), heading_words)) and heading_words and text[0].isupper():
                        # if no current_heading or (current_heading not same as the text)
                        if not self.current_heading or (self.current_heading and self.current_heading != text) :
                            check_flag = self.checkPreviousLine(raw_paragraph_list, index)
                            if check_flag:
                                # print "---------------new heading--------------"
                                self.current_heading = text.strip()
                                self.para_dicts[self.current_heading] = []
                                continue
                            elif not check_flag:
                                if self.current_heading in self.para_dicts:
                                    validated_paragraph_list = self.para_dicts[self.current_heading]
                    elif self.current_heading:
                        validated_paragraph_list = self.para_dicts[self.current_heading]
                    if index + 1 < len(raw_paragraph_list):
                        validated_paragraph_list.append(text)
                    elif index + 1 == len(raw_paragraph_list):
                        validated_paragraph_list.append(text)
                except Exception:
                    print "\n Loop Error in getPragraphs : ", traceback.format_exc()
        except Exception:
            print "\n Error in getPragraphs : ", traceback.format_exc()

    def checkPreviousLine(self, data, index):
        return_flag = False
        try:
            # text = data[index].decode("utf-8").encode("ascii","ignore")
            text = data[index]
            match = re.search(r"[^A-Z0-9-: ]", text.strip())
            if index != 0:
                if re.search(r'\.|\:|\/', data[index-1].strip()[-1]) and data[index] not in self.para_dicts:
                    if not self.removeUnwanted(data[index]):
                        return_flag = True
                elif not match:
                    return_flag = True
            elif index == 0 and data[index] not in self.para_dicts and not re.search(r'\.|\,|\-', data[index].strip()[-1]):
                if self.current_heading and self.current_heading in self.para_dicts and self.para_dicts[self.current_heading] and re.search(r'\.|\:', self.para_dicts[self.current_heading][-1]):
                    return_flag = True
                elif not match:
                    return_flag = True
        except Exception as e:
            print "Error in checkPreviousLine", traceback.format_exc(), e
        return return_flag

    def removeUnwanted(self, sentence):
        unwanted_flag = False
        if re.search(r"annual report \d{2,4} ?-? ?\d{2,4}", sentence.lower()):
            unwanted_flag = True
        return unwanted_flag

    def cleanData(self):
        final_data = {}
        try:
            data = {key: val for key, val in self.para_dicts.iteritems() if val and len(val) > 10}
            for each in data:
                to_check = " ".join(data[each])
                # to_check = to_check.decode("utf-8").encode("ascii", "ignore")
                to_check = re.sub(r"\d+\.\d+|\d+?\.", " ", to_check)
                to_check = re.sub(r"\s+", " ", to_check)
                to_check = to_check.strip()
                temp_data = []
                if to_check[0].isupper():
                    to_check = sent_tokenize(to_check)
                    for index, value in enumerate(to_check):
                        if index != len(to_check) - 1:
                            if re.search(r"(?:\.|\:)$", value.strip()) and to_check[index+1].strip()[0].isupper():
                                temp_data.append(value)
                            elif re.search(r"(?:\.|\:)$", value.strip()) and not to_check[index+1].strip()[0].isupper():
                                temp_data.append(value)
                                break
                        else:
                            if re.search(r"(?:\.)$", value):
                                temp_data.append(value)
                    if temp_data:
                        final_data[each] = temp_data
        except Exception as e:
            print traceback.format_exc(), e
        return final_data

    def convert2txt(self, download_path):
        """
        download_path format -

        '/some_path/<company_id>_<company_name>/<company_name>_annualreport.pdf'

        """
        download_path_txt = ""
        parsed = {}
        try:
            if os.path.exists(download_path):
                parsed = self.tika_parse(download_path)
                if parsed:
                    download_path_txt = "_".join(download_path.split("_")[:-1]) if download_path else ""
                    try:
                        download_path_txt = download_path_txt + "_annualreport.txt"
                        with open(download_path_txt, 'wb') as file1:
                            file1.write(parsed['content'].encode('utf-8'))
                    except Exception:
                        print traceback.format_exc()
        except Exception:
            print "Error in pdf to text converter\n", traceback.format_exc()
        return parsed.get('content', '')

    def scrapARInterface(self, diary):
        response = []
        try:
            content = self.convert2txt(diary["filepath"])
            if content:
                text_list = content.split("\n\n")
                text_list = self.cleaner_list(text_list)
                map(lambda x: self.getPragraphs(x), text_list)
                temp_response = self.cleanData()
           
            response = map(lambda s: s if s else [],temp_response.values())
            # print json.dumps(response,indent =4)
        except Exception:
            print traceback.format_exc()
        self.para_dicts = {}
        self.current_heading = ''
        diary["extracted_text"]["strategy"] = response
    #******************************************************************************************#
 
    def arInterface(self,diary):
        response = {"link":""}
        save = True
        try:
            response["link"] = self.pdf_existence(diary)
            if response["link"] : save = False
            if diary["download"]:
                print "LOOKING IF ADDED MANUALLY"
                response["link"] = self.analyst_source(diary)
            if diary["download"]:
                print "LOOKING AT ANNUAL REPORT SOURCE"
                response["link"] = self.annual_report_source(diary)
            if diary["download"]:
                print "LOOKING AT ASK SOURCE"
                response["link"] = self.ask_source(diary)
            # if diary["download"]:
                # response["link"] = self.money_control_source(diary)
            if save and not diary["download"] and response["link"]:
                self.mongo_obj.getSetAnnualReport({
                            "filepath": diary["filepath"],
                            "link": response["link"],
                            "company_id":diary["company_id"],
                            "crawled_timestamp" : self.current_milli_time(),
                            "operation" : "write"
                 })
                print "SAVED IN MONGO"
        except Exception:
            print traceback.format_exc()
        return response 
    
    def askInterface(self,diary):
        link = ""
        try:
            response_json =  self.arInterface(diary)
            link = response_json["link"]
        except Exception:
            print traceback.format_exc()
        return link
    
class Sec_Ar_Interface(object):
    def __init__(self):
        self.sec_crawler = SEC_Crawler()
        self.ar_crawler = AnnualReport_Crawler()
        self.gm_client = GearmanClient(["localhost:4730"])
        self.gm_worker = GearmanWorker(["localhost:4730"])
        self.gm_worker.register_task("ss_annual_report_crawler", self.strategySecCrawlers)
        print ("IN ACTIVE STATE")
        
    def receptionist(self, instant, diary):
        instant["module_name"] = "swot_strategy"
        instant["crawler_name"] = "annual_report"
        diary.update({
            "source_link": [],
            "download": True,
            "extracted_text": {},
            "company_id": instant["company_data"][0]["id"],
            "company_url": instant["company_data"][0]["company_url"],
            "search_term": instant["company_data"][0]["search_term"],
            "stripped_url": instant["company_data"][0]["stripped_url"],
            "company_name": instant["company_data"][0]["company_name"],
            "stripped_name": instant["company_data"][0]["stripped_name"],
            "extracted_text" : {}
        })
        
    
    def decideOperation(self, diary):
        # import pdb; pdb.set_trace()
        source_link = self.sec_crawler.get10KLinks(diary)
        if source_link:
            return "sec", source_link
        source_link = self.ar_crawler.askInterface(diary)
        if source_link:
            return "annual_report", source_link
        return "", ""
    
    def strategySecCrawlers(self, g_job, g_data):
        instant = json.loads(g_data.data)
        diary = {}
        # import pdb; pdb.set_trace()
        self.receptionist(instant, diary)
        operation, source_link = self.decideOperation(diary)
        if operation and source_link:
            diary["source_link"].append(source_link)
        if operation in ["sec"]:
            self.sec_crawler.scrapSecInterface(diary)
        if operation in ["annual_report"]:
            self.ar_crawler.scrapARInterface(diary)
        instant["extracted_text"] = diary["extracted_text"]
        print (json.dumps({
            "Operation" : operation,
            "Name" : diary["company_name"],
            "Company_domain":diary["company_url"],
            "Source_link" : source_link,
            "Data_found" : bool(diary["extracted_text"])
        },indent =2))
        instant["source_link"] = diary["source_link"]
        self.gm_client.submit_job("swot_strat_ar_extractor", json.dumps(instant), background = True)
        print "call sent to p2v ..... "
        return ""
    
if __name__ == '__main__':
    # instant = {u'user_id': 1, u'ppt_found': False, u'timestamp': u'1530796821789', u'socket_id': u'lb3alvlb0YxULQvIAAAA', 'sources': {'strategy': ['sec', 'investor_release', 'annual_report'], 'swot': ['kable', 'annual_report', 'mbaskool']}, u'feedback_flag': False, u'channel': u'ui', u'query': u'', u'company_data': [{u'city': u'redwood city', u'stripped_country': u'US', u'social_media_links': {u'twitter': u'http://twitter.com/oracle', u'facebook': u'https://www.facebook.com/oracle', u'linkedin': u'http://www.linkedin.com/company/oracle'}, u'country': u'united states of america', u'pid': u'782', u'site_link': {u'mbaskool': u'/brandguide/it-technology/364-oracle.html', u'sfdc': {u'quest_sfdc_names': u'Oracle', u'sfdc_name': u'Oracle', u'customer_names': u'Oracle Corporation', u'account_name': u'Oracle Corporation', u'sales_group_name': u'Oracle Corporation'}, u'discover': u'https://go.discoverydb.com/eui/api/rest/companies/5424', u'craft': {u'slug': u'oracle', u'craft_id': u'16739'}, u'pivotal': u'pivotal', u'kable': u'oracle_corporation'}, u'company_url': u'www.oracle.com', u'stripped_url': u'oracle.com', u'PageNumber': u'', u'company_name': u'oracle corporation', u'address': u'500 oracle parkway,redwood city,california,united states of america', u'result_page': 1, u'search_term': u'oracle', u'stripped_name': u'oracle', u'ticker': u'nyse:orcl, orcl.d, orcl.k, orcl.h, orcl.n, oclcf, orcl.p, 4716.mu, orcl.z, orcl.f, orcl:nyse, orcl.mx, orclc.ba, 4716.t, nyse.orcl, orcl.mu, orcl.mw, 4716.f, ocj.f, 4716.be, orcl.ph, orcl.df, orcl.de, oclcf.pk, orcld.ba, orcl.be, orcl, orcl.ba, orcl.sw, ora-u.ti, ocj.be, orcl.nyse', u'id': u'b3JhY2xlIGNvcnBvcmF0aW9uX3JlZHdvb2QgY2l0eV91bml0ZWQgc3RhdGVzIG9mIGFtZXJpY2E=', u'duns': 5536698}]}
    # Sec_Ar_Interface().ssCrawler(instant)
    Sec_Ar_Interface().gm_worker.work()
    
    
