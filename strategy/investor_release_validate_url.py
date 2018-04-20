from bs4 import BeautifulSoup
from fuzzywuzzy import fuzz
import traceback
import requests
import json
from nltk.stem import PorterStemmer
import re
import gearman
from helper.cleaner import Cleaner
from common.shortform_url import ShortFormChecker
from common.get_proxy import GetProxyClass

class UrlValidator(object):
    def __init__(self):
        self.short_form_obj = ShortFormChecker()
        self.clean_obj = Cleaner()
        self.ps = PorterStemmer()
        with open("./common/worker_name.config", "r") as cj:
            self.worker_names = json.load(cj)
        with open("./web/config.json") as filename:
            self.config = json.load(filename)

        with open("./extract_company_name/abbrev.json", "r") as comp_file:
            self.dict_comp = json.load(comp_file)
        self.proxy_dict = GetProxyClass().getProxy()
        self.key_list_all_check = ["consulting", "it strategy","Target", "acquires",
                                  "announced", "growth","","trending","transformation","innovation","Focus",
                                  "predictions","investors","Vision","future","merger","goals",
                                  "strategic growth","strategies","future plans","corporate strategy",
                                  "technology trends","announces","focus areas"]
        self.key_list_all_check.extend([])
        
        self.remove_words = ["contacts","documents","topics", "files", "directors", "members", "reports",
                            "policy", "careers", "faq", "business", "phonenumbers", "feedback", "support",
                            "online", "contact", "locations","facts", "offices", "location","legal", "stock information","pdf",

                            "docs","docx","annual report","press releases", "news", "newsroom", "mediaroom", "press release", "pressrelease"]
        self.remove_words.extend([ "pressrelease", "pressreleases","annualreport"])
        self.key_title_words = ["investor release","strategies","plans","expand","acquisitions","future plans","growth","focus areas"]
        self.key_title_words.extend([])
        
    def stemmQuery(self,x,y):
        try:
            y = " ".join(map(lambda w: self.ps.stem(w),(self.cleaner(y).split())))
            x = " ".join(map(lambda w: self.ps.stem(w),(self.cleaner(x).split())))
            # print x,"------", y,".....",(" " + x + " "  in " " + y + " ")
            if " " + x + " "  in " " + y + " ": return True
        except Exception as e:
            print "EXCEPTION IN STEMM QUERY : ",e   
        return False
        
        
    
    def getFullName(self ,company):
        try:
            abbr_name = [each_key for each_key in self.dict_comp if self.dict_comp[each_key] == company]
            if not abbr_name:
                ratios = { each : fuzz.partial_ratio(self.dict_comp[each], " " + company + " " ) for each in self.dict_comp }
                if max(ratios.values()) >= 90:
                    abbr_name = [max(ratios, key = ratios.get)]
            if abbr_name:
                abbr_name = abbr_name[0]
        except Exception as e:
            print "Error: ", e, traceback.format_exc()
        return abbr_name

    def getData(self, company ,company_url ,company_stripped_url):
        # key_word_to_hit = ["About Us","company information" , "company overview" , "Information" , "overview" , "Company profile"]
        tmp_company_dict={}
        key_word_to_hit  = ["Investor Release","Strategy","Future Plans","Expand","Growth","Focus Areas","Acquisition"]
        try:
            for word in key_word_to_hit:
                if company_url:
                    url = "http://www.ask.com/web?q=" + company_url +" "+ word
                else:
                    url = "http://www.ask.com/web?q=" + company +" "+ word

                response_from_ask = requests.get(url, proxies = self.proxy_dict, timeout = 20)
                soup = BeautifulSoup(response_from_ask.content, 'lxml')
                main_div = soup.find('div', {'class' : 'PartialSearchResults-body'})
                req_div = main_div.find_all('div', {'class' : 'PartialSearchResults-item'})
                for each in req_div:
                    key =  each.find('p', {'class' : 'PartialSearchResults-item-url'})
                    val = each.find('p', {'class' : 'PartialSearchResults-item-abstract'})
                    title_link = each.find('a', {'class' : 'PartialSearchResults-item-title-link result-link'})
                    if key and val and title_link:
                        key_text = key.text.lower()
                        title_text= title_link.text
                        val_text=  val.text.strip().lower()
                        tmp_company_dict[key_text] = {}
                        tmp_company_dict[key_text]["summary"] = val_text.lower().encode('ascii','ignore')
                        tmp_company_dict[key_text]["snip"] = title_text.lower().encode('ascii','ignore')
        except Exception as e:
                print "Error: ", e, traceback.format_exc()
        return tmp_company_dict

    def cleaner(self, line):
        line = re.sub(r'[-]', ' ', line.lower())
        line = re.sub(r'[^a-zA-Z0-9 ]', ' ', line.lower())
        line = re.sub(r'\s+', ' ', line)
        line = line.strip()
        return line

    def checkAbr(self):
        try:
            forward_flag = True
            abbr_name = self.getFullName(company)
            output_dict = {}
            if abbr_name:
                print "from abbr name\n\n"
                for each in link_dict:
                    check_each = each.split("/")[0]
                    check_each = self.cleaner(check_each)
                    if " " + abbr_name + " " in " " + check_each + " ":
                        output_dict[each] = link_dict[each]
            if output_dict: output_dict = self.keyWordChecker(output_dict)
            if abbr_name: forward_flag = False
        except Exception as e:
            print traceback.format_exc()
        return output_dict

    def intitialFilterLinks(self, link_dict, company):
        try:
            abbr_name = self.getFullName(company)
            stripped_company = self.clean_obj.synonymsMatch(str(company), True)
            output_dict = {}
            if abbr_name:
                print "from abbr name\n\n"
                for each in link_dict:
                    check_each = each.split("/")[0]
                    check_each = self.cleaner(check_each)
                    short_name_flag = self.short_form_obj.shortFormChecker(stripped_company, each, val)
                    if " " + abbr_name + " " in " " + check_each + " " or short_name_flag:
                        output_dict[each] = link_dict[each]

            if output_dict: output_dict = self.keyWordChecker(output_dict)
            if not abbr_name and not output_dict:
                print "from stripped name\n\n"
                stripped_dict = {}
                mod_company = self.cleaner(company)
                stripped_name = re.sub(r'\s', '', mod_company)
                for key, value_details in link_dict.items():
                    check_each = key.split("/")[0]
                    check_each = self.cleaner(check_each)
                    short_name_flag = self.short_form_obj.shortFormChecker(stripped_company, key, value_details)
                    if " " + stripped_name + " " in " " + check_each + " " or short_name_flag:
                        stripped_dict[key] = link_dict[key]

                if stripped_dict: output_dict = self.keyWordChecker(stripped_dict)
            if not stripped_dict:
                print "from company split check\n\n"
                split_names = self.cleaner(company).split()
                for key, value_details in link_dict.items():
                    check_each = key.split("/")[0]
                    check_each = self.cleaner(check_each)
                    if filter(lambda x: " " + x + " " in " " + check_each + " ", split_names[:1]):
                        output_dict[key] = link_dict[key]
                if output_dict: output_dict = self.keyWordChecker(output_dict)

            print "\nafter intitialFilterLinks:------>>\n"
        except Exception as e:
                print "Error: ", e, traceback.format_exc()
        return output_dict
    
    # def similar(self,a, b):
    #     cnc_as = False
    #     if SequenceMatcher(None, a, b).ratio() > 0.90:
    #         cnc_as = True
    #     return  cnc_as
    # 
    # def matchRules(self,x,y):
    #     cnc_as = False
    #     if " " + x + " "  in " " + self.cleaner(y) + " ": cnc_as = True
    #     elif any(filter(lambda k: self.similar(x,k),y.split(): cnc_as = True
    #     return cnc_as

    def keyWordChecker(self, link_dict):
        new_dict = {}
        # import pdb; pdb.set_trace()
        for key_link , value_details in link_dict.items():
            # if key_link == "www.capgemini.com/insights-data/insights/insights-data-strategy": import pdb; pdb.set_trace()
            if any(map(lambda x: (" " + x + " "  in " " + self.cleaner(key_link) + " ") or (self.stemmQuery(x,key_link)), self.key_list_all_check)) and any(map(lambda x: " " + x + " " in " " + self.cleaner(value_details["summary"]) + " ", self.key_title_words)):
                if not any(map(lambda x: (" " + x + " "  in " " + self.cleaner(key_link) + " ") or (self.stemmQuery(x,key_link)) , self.remove_words)):
                    new_dict[key_link] = value_details
        if len(new_dict.keys()) <= 1:
            for key_link , value_details in link_dict.items():
                # if key_link == "www.capgemini.com/insights-data/insights/insights-data-strategy": import pdb; pdb.set_trace()
                if any(map(lambda x: (" " + x + " "  in " " + self.cleaner(key_link) + " ") or (self.stemmQuery(x,key_link)), self.key_list_all_check)):
                    if not any(map(lambda x: (" " + x + " "  in " " + self.cleaner(key_link) + " "), self.remove_words)):
                        print self.cleaner(key_link) , "-----------------------"
                        new_dict[key_link] = value_details

        if not new_dict:
            for key_link , value_details in link_dict.items():
                # if key_link == "www.capgemini.com/insights-data/insights/insights-data-strategy": import pdb; pdb.set_trace()
                if any(map(lambda x: (" " + x + " " in " " + self.cleaner(value_details["summary"]) + " ") or (self.stemmQuery(x,key_link)), self.key_list_all_check)) or "/" not in key_link:
                    if not any(map(lambda x: " " + x + " "  in " " + self.cleaner(value_details["summary"]) + " ", self.remove_words)) and not any(map(lambda x: " " + x + " "  in " " + self.cleaner(key_link) + " ", self.remove_words)):
                        new_dict[key_link] = value_details

        #if new_dict:
         #   new_dict = {each: new_dict[each] for each in new_dict if not each.endswith('pdf')}
        # print json.dumps(new_dict, indent =4)
        return new_dict

    def cleanStrippedUrl(self, company_stripped_url):
        company_stripped_url = company_stripped_url.split("/")[0]
        count = company_stripped_url.count(".")
        company_stripped_url = company_stripped_url.split(".")
        if count == 1:
            company_stripped_url = company_stripped_url[0]
        else:
            company_stripped_url = company_stripped_url[1]
        return company_stripped_url

    def validate(self , company, company_url, company_stripped_url):
        #-----------------------------------------------
        #Data Format of gearman_job.data
        #---------------------------------------------
        link_data_dict = self.getData(company ,company_url , company_stripped_url)
        print "\n link_data_dict--------------", json.dumps(link_data_dict , indent = 4)
        print "\n\n\n link_data_dict--------------\n"
        #raw_input('data crawled...........!!')
        tempr_dict = {}
        try:
            # company_url = ""
            if company_url:
                stripped_url = self.cleanStrippedUrl(company_stripped_url)
                for url, details in link_data_dict.items():
                    check_url = url.split("/")[0]
                    if company_stripped_url and " " + self.cleaner(stripped_url) + " " in " " + self.cleaner(check_url) + " ":
                        tempr_dict[url] = details
                print "\n\n\nBefore Keyword Checker------>>  ", json.dumps(tempr_dict, indent = 4)
                tempr_dict = self.keyWordChecker(tempr_dict)
            elif not company_url:
                print "inside name checker"
                tempr_dict = self.intitialFilterLinks(link_data_dict, company)
            print "\n\n\nAfter Keyword Checker------>>  ", json.dumps(tempr_dict, indent = 4)
        except Exception as e:
            print "Error: ", e, traceback.format_exc()
        # print  "\nlast validated links\n",   json.dumps(tempr_dict, indent = 4)
        return tempr_dict
#
if __name__ == "__main__":
    url_obj = UrlValidator()
    url_obj.validate("ubs ag","","")
#     eobject=extractor()
#     company_news_links=ask_obj.validate("oracle", "www.oracle.com", "oracle.com")
#     for i in company_news_links.keys():

#         eobject.run(i.encode("utf-8"))
