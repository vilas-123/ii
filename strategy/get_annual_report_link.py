from bs4 import BeautifulSoup
from datetime import datetime
from fuzzywuzzy import fuzz
from common.get_proxy import GetProxyClass
from strategy.money_control import ScraperMoneyControl
from pymongo import MongoClient
import traceback
import requests
import json
import re
import os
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
        self.key_list_all_check = ["annual-report","a-r", "ar", "annualreport", "annualreports", "annual reports", "annual_report", "annual_reports", "annualaccounts",  "integrated-report", "integratedreport"]
        self.key_list_all_check.extend([])
        self.remove_words = ["contacts", "directors", "members", "policy", "careers", "faq", "phonenumbers", "feedback", "support", "online", "contact", "locations","facts", "offices", "location", "legal", "stock information", "finance"]
        self.remove_words.extend([])
        self.key_title_words = ["annual report", "annualreport", " ar ", "annualreports", "annual reports", "annual accounts", "integrated report"]
        self.key_title_words.extend([])
        self.money_control_obj = ScraperMoneyControl()
        self.client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        self.source_db = self.client["tata_company_data"]
        self.worker = gearman.GearmanWorker(['localhost:4730'])
        self.worker.register_task('get_annual_report_link', self.main)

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
        # import pdb; pdb.set_trace()
        # key_word_to_hit = ["About Us","company information" , "company overview" , "Information" , "overview" , "Company profile"]
        tmp_company_dict={}
        current_year = datetime.now().year
        if datetime.now().month < 4:
            current_year = current_year - 1
            last_year = current_year - 1
        else:
            last_year = current_year - 1

        if len(company.split()) >2:
            company = " ".join(company.split()[0:3])
        else:
            company = company

        key_word_to_hit  = [ company + " Annual Report " + str(current_year) + " pdf",  company + " Annual Report " + str(last_year) + " pdf", company_url + " Annual Report " + str(current_year)+" pdf"]
        try:
            company_url = ""
            for word in key_word_to_hit:
                # if company_url:
                #     url = "http://www.ask.com/web?q=" + company_url +" "+ word
                # else:
                url = "http://www.ask.com/web?q=" +  "+".join(word.split())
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
        print tmp_company_dict
        return tmp_company_dict

    def cleaner(self, line):
        # line = re.sub(r'[]', '', line.lower())
        line = re.sub(r'[^a-zA-Z0-9 ]', ' ', line.lower())
        line = re.sub(r'\s+', ' ', line)
        line = line.strip()
        return line

    def checkAbr(self, company):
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
            if output_dict: output_dict = self.keyWordChecker(output_dict,company)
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

            if output_dict: output_dict = self.keyWordChecker(output_dict, company)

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

                if stripped_dict: output_dict = self.keyWordChecker(stripped_dict, company)

            if not stripped_dict:
                print "from company split check\n\n"
                split_names = self.cleaner(company).split()
                for key, value_details in link_dict.items():
                    check_each = key.split("/")[0]
                    check_each = self.cleaner(check_each)
                    if filter(lambda x: " " + x + " " in " " + check_each + " ", split_names):
                        output_dict[key] = link_dict[key]

                if output_dict: output_dict = self.keyWordChecker(output_dict, company)

            print "\nafter intitialFilterLinks:------>>\n"
        except Exception as e:
                print "Error: ", e, traceback.format_exc()
        return output_dict

    def keyWordChecker(self, link_dict, company):
        print link_dict
        current_year = datetime.now().year
        # raw_input("\ninside key checker")
        if datetime.now().month < 4:
            current_year = current_year - 1
            last_year = current_year - 1
        else:
            last_year = current_year - 1

        new_dict = {}
        score_dict = {}
        search_keywords = company+" annual report "+ str(last_year)+ " "+str(current_year)
        search_keywords = search_keywords.split(' ')
        matched_percent = 100/len(search_keywords)

        link_dict_new = {each: link_dict[each] for each in link_dict if each.endswith('.pdf')}
        print link_dict_new,"\n","++++=====++++"*5
        for key_link , value_details in link_dict_new.items():
            if any(map(lambda x:x in str(key_link).lower(), self.key_list_all_check)):
                if not any(map(lambda x:x in self.cleaner(key_link), self.remove_words)):
                    new_dict[key_link] = value_details

            if any(map(lambda x: x in str(key_link).lower(), company.lower().split())):
                new_dict[key_link] = value_details

        print "\n\n", new_dict, "\n\n"
        for key_link, value_details in new_dict.items():
            score = 0
            for each_word in search_keywords:
                if each_word in value_details["key_title"]:
                    score = score + matched_percent
            score_dict[key_link] = score

        most_suitable_link = max(score_dict, key=score_dict.get)
        print "\n\n score dict :: ",score_dict
        print "\n\n", most_suitable_link, "\n\n"
            # if any(map(lambda x: x in self.cleaner(key_link), self.key_list_all_check)) or (re.search(r"annual ?\d+ ?report", self.cleaner(key_link))):
            #     new_dict[key_link] = value_details
            # if any(map(lambda x: x in company.split(), self.cleaner(key_link))):
            #     new_dict[key_link] = value_details

        # if len(new_dict.keys()) <= 1:
        #     for key_link , value_details in link_dict.items():
        #         if any(map(lambda x: x in self.cleaner(key_link), self.key_list_all_check)) or :
        #             if not any(map(lambda x:x in self.cleaner(key_link), self.remove_words)):
        #                 new_dict[key_link] = value_details

        # if not new_dict:
        #     for key_link, value_details in link_dict.items():
        #         if any(map(lambda x: " " + x + " " in " " + self.cleaner(value_details["key_title"]) + " ", self.key_list_all_check)):
        #             if not any(map(lambda x: " " + x + " "  in " " + self.cleaner(value_details["key_title"]) + " ", self.remove_words)):
        #                 new_dict[key_link] = value_details
        final_dict = {}
        # print "\n","*"*20,"\n",new_dict
        # if new_dict:
        #     current_year = str(datetime.now().year)
        #     last_year = str(datetime.now().year - 1)
        #     pattern1 = [ last_year + " " + current_year, last_year + " " + current_year[2:], last_year[2:] + " " + current_year[2:]]
        #     for key in new_dict:
        #         cleaned_key = " " + self.cleaner(key) + " "
        #         if " " + current_year + " " in cleaned_key or current_year[2:] in " " + cleaned_key + " ":
        #             final_dict[key] = new_dict[key]
        #     if not final_dict:
        #         for key in new_dict:
        #             cleaned_key = " " + self.cleaner(key) + " "
        #             if " " + last_year + " "in cleaned_key or last_year[2:] in " " + cleaned_key + " ":
        #                 final_dict[key] = new_dict[key]
        #
        # if new_dict:
        final_dict = {most_suitable_link: new_dict[most_suitable_link] }
        #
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


    def storePdfLinks(self, filepath, link):
        source_collection = self.source_db["annual_report_links"]
        data = { "filepath": filepath, "link": link}
        try:
            source_collection.insert_one(data)
            print ":==>> data inserted in mongo!"
        except:
            print "\t\t Exception in storePdfLinks: ", traceback.format_exc()

    def getPdfLinks(self, filepath):
        link = ""
        try:
            source_collection = self.source_db["annual_report_links"]
            records = source_collection.find({"filepath": filepath})
            for record  in records:
                if "link" in record and record["link"]:
                    link = record["link"]
                    pdf_path = record["filepath"]
                    break
        except Exception:
            print "\t\t Exception in getPdfLinks: ", traceback.format_exc()
        return link, pdf_path

    def downloadPdf(self, links, company_name, filepath, link):
        try:
            if not os.path.exists("companyPdfs"):
                os.mkdir("companyPdfs")
            # link = links.keys()
            download_flag = False
            download_failed_retry = False
            for each in links.keys():
                path = ""
                try:
                    report = requests.get("http://" + str(each), stream=True, proxies = self.proxy_dict)
                except Exception as e:
                    print e
                    download_failed_retry = True
                    continue

                print "link---->   ", each, "\n status code: ", report.status_code
                if report.status_code == 200:
                    path = "companyPdfs/" + company_name + "_annualreport.pdf"

                    try:
                        with open("companyPdfs/"+company_name + "_annualreport.pdf", 'wb') as fr:
                            fr.write(report.content)
                    except Exception as e:
                        print e
                        download_failed_retry = True
                        continue

                    download_flag = True
                    download_failed_retry = False
                    link = each
                    self.storePdfLinks(filepath, link)
                    # save link in mongo
                    print "downloaded...!!!"
                    break
            print("Completed.......................!!")
        except Exception as e:
            print "\nError in downloading pdf\n", traceback.format_exc(), e
        return download_flag, link, path

    def main(self , gearman_worker, gearmanjob):
        data = json.loads(gearmanjob.data)
        company = data["company_name"]
        stripped_comp_name = data["stripped_name"]
        company_url = data["company_url"]
        company_stripped_url = data["stripped_url"]
        link = ""
        download_flag = False
        filepath = "companyPdfs/" + company + "_annualreport.pdf"
        pdf_path = ""
        # import pdb; pdb.set_trace()
        if os.path.exists("companyPdfs/" +company + "_annualreport.pdf"):
            download_flag = True
            link, pdf_path = self.getPdfLinks(filepath)

        if not link:
            link_data_dict = self.getData(company ,stripped_comp_name, company_url , company_stripped_url)
            tempr_dict = {}
            try:
                if company_url:
                    stripped_url = self.cleanStrippedUrl(company_stripped_url)
                    for url, details in link_data_dict.items():
                        # import pdb; pdb.set_trace()
                        print url,"\n", details, "\n"
                        # check_url = url.split("/")[0]
                        # if company_stripped_url and " " + self.cleaner(stripped_url) + " " in " " + self.cleaner(check_url) + " ":
                        tempr_dict[url] = details
                        print "second time ::  ",url
                    print "\n\n\nBefore Keyword Checker------>>  ", json.dumps(tempr_dict, indent = 4)
                    tempr_dict = self.keyWordChecker(tempr_dict, company)
                elif not company_url:
                    print "inside name checker"
                    tempr_dict = link_data_dict

                    # tempr_dict = self.intitialFilterLinks(link_data_dict, company)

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

            if tempr_dict:
                download_flag, link, pdf_path = self.downloadPdf(tempr_dict, company, filepath, link)

        return json.dumps({"download_flag": download_flag, "link" : link, "pdf_path" : pdf_path})

if __name__ == "__main__":
    gl_obj = GetLink()
    print "===working===="
    gl_obj.worker.work()
    # gl_obj.main("tata steel","tata steel" ,"www.tatasteel.com", "tatasteel.com")
