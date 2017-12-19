from bs4 import BeautifulSoup
from datetime import datetime
from fuzzywuzzy import fuzz
from common.get_proxy import GetProxyClass
from strategy.money_control import ScraperMoneyControl
import traceback
import requests
import json
import re
import gearman

class GetLink(object):
    def __init__(self):
        self.proxy_dict = GetProxyClass().getProxy()
        with open("./common/worker_name.config", "r") as cj:
            self.worker_names = json.load(cj)
        with open("./web/config.json") as filename:
            self.config = json.load(filename)

        with open("./extract_company_name/abbrev.json", "r") as comp_file:
            self.dict_comp = json.load(comp_file)
        self.key_list_all_check = ["annual report", " ar ", "annualreport", "annualreports", "annual reports", "annual accounts"]
        self.key_list_all_check.extend([])
        self.remove_words = ["contacts", "directors", "members", "policy", "careers", "faq", "phonenumbers", "feedback", "support", "online", "contact", "locations","facts", "offices", "location", "legal", "stock information"]
        self.remove_words.extend([])
        self.key_title_words = ["annual report", "annualreport", " ar ", "annualreports", "annual reports", "annual accounts"]
        self.key_title_words.extend([])
        self.money_control_obj = ScraperMoneyControl()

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

    def getData(self, company ,stripped_comp_name, company_url ,company_stripped_url):
        # key_word_to_hit = ["About Us","company information" , "company overview" , "Information" , "overview" , "Company profile"]
        tmp_company_dict={}
        current_year = datetime.now().year
        last_year = current_year - 1
        key_word_to_hit  = [ company + " Annual Report " + str(current_year), company_url + " Annual Report " + str(current_year), stripped_comp_name + " Annual Report pdf" + str(current_year), company + " Annual Report pdf", stripped_comp_name + " Annual Report pdf"]
        try:
            company_url = ""
            for word in key_word_to_hit:
                # if company_url:
                #     url = "http://www.ask.com/web?q=" + company_url +" "+ word
                # else:
                url = "http://www.ask.com/web?q=" +  word
                response_from_ask = requests.get(url, timeout = 5, proxies = self.proxy_dict)
                soup = BeautifulSoup(response_from_ask.content, 'lxml')
                main_div = soup.find('div', {'class' : 'PartialSearchResults-body'})
                req_div = main_div.find_all('div', {'class' : 'PartialSearchResults-item'})
                for each in req_div:
                    key =  each.find('p', {'class' : 'PartialSearchResults-item-url'})
                    val = each.find('p', {'class' : 'PartialSearchResults-item-abstract'})
                    title_link = each.find('a', {'class' : 'PartialSearchResults-item-title-link result-link'})
                    if key and val and title_link:
                        key_text = key.text
                        print key_text
                        title_text= title_link.text
                        val_text=  val.text.strip().lower()
                        tmp_company_dict[key_text] = {}
                        tmp_company_dict[key_text]["snippet"] = val_text.lower().encode('ascii','ignore')
                        tmp_company_dict[key_text]["key_title"] = title_text.lower().encode('ascii','ignore')
        except Exception as e:
                print "Error: ", e, traceback.format_exc()
        return tmp_company_dict

    def cleaner(self, line):
        # line = re.sub(r'[]', '', line.lower())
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
            stripped_dict = {}
            abbr_name = self.getFullName(company)
            output_dict = {}
            stripped_dict = {}
            if abbr_name:
                print "from abbr name\n\n"
                for each in link_dict:
                    check_each = each.split("/")[0]
                    check_each = self.cleaner(check_each)
                    if " " + abbr_name + " " in " " + check_each + " ":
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
                    if " " + stripped_name + " " in " " + check_each + " ":
                        stripped_dict[key] = link_dict[key]

                if stripped_dict: output_dict = self.keyWordChecker(stripped_dict)

            if not stripped_dict:
                print "from company split check\n\n"
                split_names = self.cleaner(company).split()
                for key, value_details in link_dict.items():
                    check_each = key.split("/")[0]
                    check_each = self.cleaner(check_each)
                    if filter(lambda x: " " + x + " " in " " + check_each + " ", split_names):
                        output_dict[key] = link_dict[key]

                if output_dict: output_dict = self.keyWordChecker(output_dict)

            print "\nafter intitialFilterLinks:------>>\n"
        except Exception as e:
                print "Error: ", e, traceback.format_exc()
        return output_dict

    def keyWordChecker(self, link_dict):
        new_dict = {}
        link_dict = {each: link_dict[each] for each in link_dict if each.endswith('pdf')}
        for key_link , value_details in link_dict.items():
            if any(map(lambda x: " " + x + " "  in " " + self.cleaner(key_link) + " ", self.key_list_all_check)) and any(map(lambda x: " " + x + " " in " " + self.cleaner(value_details["key_title"]) + " ", self.key_title_words)):
                if not any(map(lambda x: " " + x + " "  in " " + self.cleaner(key_link) + " ", self.remove_words)):
                    new_dict[key_link] = value_details

        if len(new_dict.keys()) <= 1:
            for key_link , value_details in link_dict.items():
                if any(map(lambda x: " " + x + " "  in " " + self.cleaner(key_link) + " ", self.key_list_all_check)) or (re.search(r"annual ?\d+ ?report", self.cleaner(key_link))):
                    if not any(map(lambda x: " " + x + " "  in " " + self.cleaner(key_link) + " ", self.remove_words)):
                        new_dict[key_link] = value_details

        if not new_dict:
            for key_link , value_details in link_dict.items():
                if any(map(lambda x: " " + x + " " in " " + self.cleaner(value_details["key_title"]) + " ", self.key_list_all_check)):
                    if not any(map(lambda x: " " + x + " "  in " " + self.cleaner(value_details["key_title"]) + " ", self.remove_words)):
                        new_dict[key_link] = value_details
        final_dict = {}
        print new_dict
        if new_dict:
            current_year = str(datetime.now().year)
            last_year = str(datetime.now().year - 1)
            pattern1 = [ last_year + " " + current_year, last_year + " " + current_year[2:], last_year[2:] + " " + current_year[2:]]
            for key in new_dict:
                cleaned_key = " " + self.cleaner(key) + " "
                if " " + current_year + " " in cleaned_key or current_year[2:] in " " + cleaned_key + " ":
                    final_dict[key] = new_dict[key]
            if not final_dict:
                for key in new_dict:
                    cleaned_key = " " + self.cleaner(key) + " "
                    if " " + last_year + " "in cleaned_key or last_year[2:] in " " + cleaned_key + " ":
                        final_dict[key] = new_dict[key]

        if new_dict:
            final_dict = {each: new_dict[each] for each in new_dict if each.endswith('pdf')}

        print json.dumps(final_dict, indent =4)
        return final_dict

    def cleanStrippedUrl(self, company_stripped_url):
        company_stripped_url = company_stripped_url.split("/")[0]
        count = company_stripped_url.count(".")
        company_stripped_url = company_stripped_url.split(".")
        if count == 1:
            company_stripped_url = company_stripped_url[0]
        else:
            company_stripped_url = company_stripped_url[1]
        return company_stripped_url

    def main(self , company, stripped_comp_name, company_url, company_stripped_url):
        print "Entered"
        link_data_dict = self.getData(company ,stripped_comp_name, company_url , company_stripped_url)
        tempr_dict = {}
        try:
            if company_url:
                stripped_url = self.cleanStrippedUrl(company_stripped_url)
                for url, details in link_data_dict.items():
                    print url
                    check_url = url.split("/")[0]
                    if company_stripped_url and " " + self.cleaner(stripped_url) + " " in " " + self.cleaner(check_url) + " ":
                        tempr_dict[url] = details
                    print url
                print "\n\n\nBefore Keyword Checker------>>  ", json.dumps(tempr_dict, indent = 4)
                tempr_dict = self.keyWordChecker(tempr_dict)
            elif not company_url:
                print "inside name checker"

                tempr_dict = self.intitialFilterLinks(link_data_dict, company)

            if len(tempr_dict) > 1:
                t_dict = {each: tempr_dict[each] for each in tempr_dict if " " + company + " " in " " + self.cleaner(each) + " "  or " " + stripped_comp_name + " " in " " + self.cleaner(each) + " " }
                if t_dict:
                    tempr_dict = t_dict    
            print "\n\n\nAfter Keyword Checker------>>  ", json.dumps(tempr_dict, indent = 4)
            if not tempr_dict:
                annual_report_url = self.money_control_obj.anualReportData(stripped_comp_name)
                print "company_url", annual_report_url
                if annual_report_url:
                    tempr_dict[annual_report_url] = {"snippet" : "", "key_title" : ""}
        except Exception as e:
            print "Error: ", e, traceback.format_exc()
        return tempr_dict

if __name__ == "__main__":
    gl_obj = GetLink()
    gl_obj.main("tata steel","tata steel" ,"www.tatasteel.com", "tatasteel.com")
