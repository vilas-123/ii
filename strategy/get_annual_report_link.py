from bs4 import BeautifulSoup
from datetime import datetime
from fuzzywuzzy import fuzz
from common.get_proxy import GetProxyClass
from strategy.money_control import ScraperMoneyControl
from strategy import annual_report_crawler
from pymongo import MongoClient
import traceback
import requests
import json
import re
import os
import gearman
import subprocess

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
        ###########################

        ###########################
        key_word_to_hit  = [ company + " Annual Report " + str(current_year) + " pdf",  company + " Annual Report " + str(last_year) + " pdf", company_url + " Annual Report " + str(current_year)+" pdf"]
        try:
            company_url = ""
            for word in key_word_to_hit:
                # if company_url:
                #     url = "http://www.ask.com/web?q=" + company_url +" "+ word
                # else:
                url = "http://www.ask.com/web?q=" +  "+".join(word.split())
                response_from_ask = requests.get(url, timeout = 15, proxies = self.proxy_dict)
                soup = BeautifulSoup(response_from_ask.content, 'lxml')
                main_div = soup.find('div', {'class' : 'PartialSearchResults-body'})
                req_div = main_div.find_all('div', {'class' : 'PartialSearchResults-item'})
                for each in req_div:
                    key =  each.find('p', {'class' : 'PartialSearchResults-item-url'})
                    val = each.find('p', {'class' : 'PartialSearchResults-item-abstract'})
                    title_link = each.find('a', {'class' : 'PartialSearchResults-item-title-link result-link'})
                    if key and val and title_link:
                        key_text = key.text
                        # print key_text
                        title_text= title_link.text
                        val_text=  val.text.strip().lower()
                        tmp_company_dict[key_text] = {}
                        tmp_company_dict[key_text]["snippet"] = val_text.lower().encode('ascii','ignore')
                        tmp_company_dict[key_text]["key_title"] = title_text.lower().encode('ascii','ignore')
        except Exception as e:
                print "Error: ", e, traceback.format_exc()
        # print tmp_company_dict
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
        # print link_dict
        current_year = datetime.now().year
        # raw_input("\ninside key checker")
        if datetime.now().month < 4:
            current_year = current_year - 1
            last_year = current_year - 1
        else:
            last_year = current_year - 1

        new_dict = {}
        score_dict = {}
        print "inside keyWordChecker"
        search_keywords = company+" annual report "+ str(last_year)+ " "+str(current_year)
        search_keywords = search_keywords.split(' ')
        matched_percent = 100/len(search_keywords)

        link_dict_new = {each: link_dict[each] for each in link_dict if each.endswith('.pdf')}
        # print link_dict_new,"\n","++++=====++++"*5
        for key_link , value_details in link_dict_new.items():
            if any(map(lambda x:x in str(key_link).lower(), self.key_list_all_check)):
                if not any(map(lambda x:x in self.cleaner(key_link), self.remove_words)):
                    new_dict[key_link] = value_details

            if any(map(lambda x: x in str(key_link).lower(), company.lower().split())):
                new_dict[key_link] = value_details

        # print "\n\n", new_dict, "\n\n"
        for key_link, value_details in new_dict.items():
            score = 0
            for each_word in search_keywords:
                if each_word in key_link:
                    score = score + matched_percent
                elif each_word in value_details["key_title"]:
                    score = score + (matched_percent/2)
                elif each_word in value_details["snippet"]:
                    score = score + (matched_percent/4)
            score_dict[key_link] = score

        # most_suitable_links = max(score_dict, key=score_dict.get)
        max_score = score_dict[max(score_dict, key=score_dict.get)]
        most_suitable_links = [k for k, v in score_dict.items() if v == max_score]

        # print "\n\n score dict :: ",score_dict
        # print "\n\n", most_suitable_links, "\n\n"

        final_dict = {}

        for each in most_suitable_links:
            final_dict[each] = new_dict[each]
        #
        # print json.dumps(final_dict, indent =4)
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


    def storePdfLinks(self, filepath, link, company_id, valid_flag):
        source_collection = self.source_db["annual_report_links"]
        data = { "filepath": filepath, "link": link, "company_id":company_id, "validity" : valid_flag}
        try:
            source_collection.insert_one(data)
            print ":==>> data inserted in mongo!"
        except:
            print "\t\t Exception in storePdfLinks: ", traceback.format_exc()

    def getPdfLinks(self, filepath):
        link = ""
        pdf_path = ""
        update_flag = False
        try:
            source_collection = self.source_db["annual_report_links"]
            records = source_collection.find({"filepath": filepath})
            for record  in records:
                if not "company_id" in record:
                    update_flag = True
                    # source_collection.update({"link":record["link"]},{$set: {"company_id": company_id, "validity": valid_flag}})
                if "link" in record and record["link"]:
                    link = record["link"]
                    pdf_path = record["filepath"]
                    break
        except Exception:
            print "\t\t Exception in getPdfLinks: ", traceback.format_exc()
        return link, pdf_path, update_flag

    def validateAnnualReport(self, company_name, company_url, company_id):
        try:
            valid_flag = False
            year_found = False
            report_found = False
            current_year = datetime.now().year
            last_year = current_year - 1
            prev_year = last_year - 1
            keywords_to_check = {"comp_name":company_name,"company_url": company_url,"annual_report":["annual report", "annual financial report", "yearly report", "yearly summary", "yearly financial report", "financial report", "annual summary", "summary report", "financial summary", "summary", "white paper"],
            "year":[str(current_year), str(last_year), str(prev_year)], "not_half_yearly":["semi annual report", "half year financial report", "half year financial statement"]}
            pdf_path = "companyPdfs/" + company_id + "_" + "_".join(company_name.split()) +"/"+ "_".join(company_name.split())+ "_annualreport.pdf"
            if not os.path.exists("companyPdfs/" + company_id + "_" + "_".join(company_name.split()) +"/"):
                os.mkdir("companyPdfs/" + company_id + "_" + "_".join(company_name.split()) +"/")
            txt_path = "companyPdfs/" + company_id + "_" + "_".join(company_name.split()) +"/" + "_".join(company_name.split()) + "_annualreport.txt"

            if os.path.exists(pdf_path):
                subprocess.call(['pdftotext', '-f', '1', '-l', '50', pdf_path, txt_path])

            ##### first pass
            if os.path.isfile(txt_path):
                with open(txt_path, "r") as txt_file:
                    file_content = [line.decode('utf-8').strip() for line in txt_file.readlines()]

                    print company_name, ">>>>>>>>>>>>>>>>>>>>>>>>>>>>>>"
                    company_name_found = any(map (lambda x:x in " ".join(file_content).lower(), keywords_to_check["comp_name"]))
                    company_url_found = any(map (lambda x:x in " ".join(file_content).lower(), keywords_to_check["company_url"]))
                    year_found = any(map (lambda x:x in " ".join(file_content).lower(), keywords_to_check["year"]))
                    report_found = any(map (lambda x:x in " ".join(file_content).lower(), keywords_to_check["annual_report"]))
                    if (company_name_found or company_url_found) and year_found and report_found:
                        valid_flag = True
                    print "company_name matched",company_name_found,"\n\n\n"
                    print "year", year_found
                    print "report", report_found
                    print "valid report ", valid_flag
                    print "*"*50,"\n"
            else:
                print "file not found :: ", txt_path

            return valid_flag, year_found, report_found
        except Exception as e:
            print e

    def validationSecondCheck(self, company_name, company_id, year_found, report_found):
        try:
            valid_flag = False
            report_words = ["annual report", "annual financial report", "yearly report", "yearly summary", "yearly financial report", "financial report", "annual summary", "summary report", "financial summary", "summary", "white paper"]
            txt_path = "companyPdfs/" + company_id + "_" + "_".join(company_name.split()) +"/" + "_".join(company_name.split()) + "_annualreport.txt"
            generic_words = ["global", "international", "worldwide"]
            company_name = company_name.split()
            company_name = [each for each in company_name if each not in generic_words]
            if os.path.isfile(txt_path):
                with open(txt_path, "r") as txt_file:
                    file_content = [line.decode('utf-8').strip() for line in txt_file.readlines()]
                    company_name_found = all(map(lambda x:x in " ".join(file_content).lower(), company_name))
                    for each in report_words:
                        report_found = all(map(lambda x:x in " ".join(file_content).lower(), each.split()))
                        if report_found:break
                    if company_name_found and year_found and report_found:
                        valid_flag = True
            return valid_flag
        except Exception as e:
            print "Exception occured",e

    def downloadAnnualPdf(self, received_dict, company_url, company_name, filepath, company_id):
        valid_flag = False
        year_found = False
        report_found = False
        download_flag = False
        link = ""
        path = ""
        report = ""
        try:
            if not os.path.exists("companyPdfs"):
                os.mkdir("companyPdfs")
            if not os.path.exists("companyPdfs/" + company_id + "_" + "_".join(company_name.split()) +"/"):
                os.mkdir("companyPdfs/" + company_id + "_" + "_".join(company_name.split()) +"/")
            # link = links.keys()
            download_flag = False
            download_failed_retry = False

            try:
                report = requests.get(str(received_dict["pdf"]), stream=True, proxies = self.proxy_dict)
            except Exception as e:
                print e
                download_failed_retry = True
            if report and report.status_code == 200:
                path = "companyPdfs/" + company_id + "_" + "_".join(company_name.split()) +"/"+ "_".join(company_name.split())+ "_annualreport.pdf"
                try:
                    with open("companyPdfs/" + company_id + "_" + "_".join(company_name.split()) +"/"+ "_".join(company_name.split())+ "_annualreport.pdf", 'wb') as fr:
                        fr.write(report.content)
                except Exception as e:
                    print e
                    download_failed_retry = True
                download_flag = True
                download_failed_retry = False
                link = received_dict["pdf"]
                # save link in mongo
                print "downloaded...!!!"
                valid_flag, year_found, report_found  = self.validateAnnualReport(company_name, company_url, company_id)
                if valid_flag:
                    self.storePdfLinks(filepath, link, company_id, valid_flag)
                else:
                    print "Entering second validation check"
                    valid_flag = self.validationSecondCheck(company_name, company_id, year_found, report_found)
                    if valid_flag:
                        pass
                    else:
                        subprocess.call(['rm', '-r' , path])
                    print "annual report deleted for ",company_name,"due to false validity"

            print("Completed.......................!!")
        except Exception as e:
            print "\nError in downloading pdf\n", traceback.format_exc(), e
        return download_flag, link, path

    def downloadPdf(self, links, company_name, filepath, link, company_url, company_id):
        valid_flag = False
        year_found = False
        report_found = False
        try:
            if not os.path.exists("companyPdfs"):
                os.mkdir("companyPdfs")
            if not os.path.exists("companyPdfs/" + company_id + "_" + "_".join(company_name.split()) +"/"):
                os.mkdir("companyPdfs/" + company_id + "_" + "_".join(company_name.split()) +"/")
            # link = links.keys()
            download_flag = False
            download_failed_retry = False
            path = ""
            links = ""
            for each in sorted(links, key = len):
                try:
                    path = ""
                    report = ""
                    try:
                        report = requests.get("http://" + str(each), stream=True, proxies = self.proxy_dict)
                    except Exception as e:
                        print e
                        download_failed_retry = True
                        continue
                    if report and report.status_code == 200:
                        path = "companyPdfs/" + company_id + "_" + "_".join(company_name.split()) +"/"+ "_".join(company_name.split())+ "_annualreport.pdf"
                        try:
                            with open("companyPdfs/" + company_id + "_" + "_".join(company_name.split()) +"/"+ "_".join(company_name.split())+ "_annualreport.pdf", 'wb') as fr:
                                fr.write(report.content)
                        except Exception as e:
                            print e
                            download_failed_retry = True
                            continue
                        download_flag = True
                        download_failed_retry = False
                        link = each
                        # save link in mongo
                        print "downloaded...!!!"
                        valid_flag, year_found, report_found  = self.validateAnnualReport(company_name, company_url, company_id)
                        if valid_flag:
                            self.storePdfLinks(filepath, link, company_id, valid_flag)
                            break
                        else:
                            print "Entering second validation check"
                            valid_flag = self.validationSecondCheck(company_name, company_id, year_found, report_found)
                            if valid_flag:
                                break
                            else:
                                subprocess.call(['rm', '-r' , path])
                            print "annual report deleted for ",company_name,"due to false validity"
                except Exception:
                    print traceback.format_exc()

            print("Completed.......................!!")
        except Exception as e:
            print "\nError in downloading pdf\n", traceback.format_exc(), e
        return download_flag, link, path

    def main(self , gearman_worker, gearmanjob):
        data = json.loads(gearmanjob.data)
        company = data.get("company_name","")
        stripped_comp_name = data.get("stripped_name","")
        company_url = data.get("company_url","")
        company_id = data.get("id","")
        company_stripped_url = data.get("stripped_url","")
        link = ""
        update_flag = False
        download_flag = False
        recrawl_flag = False
        filepath = "companyPdfs/" + company_id + "_" + "_".join(company.split()) +"/"+ "_".join(company.split())+ "_annualreport.pdf"
        pdf_path = ""
        if os.path.exists(filepath):
            download_flag = True
            link, pdf_path, update_flag = self.getPdfLinks(filepath)
        if not os.path.exists("companyPdfs/" + company_id + "_" + "_".join(company.split()) +"/"):
            os.mkdir("companyPdfs/" + company_id + "_" + "_".join(company.split()) +"/")

        if update_flag and link:
            valid_flag, year_found, report_found = self.validateAnnualReport(company_name, company_url,company_id)
            if not valid_flag:
                recrawl_flag = True
                self.source_db["annual_report_links"].remove({"link":link})
                subprocess.call(["rm","-rf",pdf_path])
            else:
                self.source_db["annual_report_links"].update({"link":link},{"$set":{"company_id":company_id, "validity":valid_flag}})

        if not link or recrawl_flag:
            tempr_dict = {}
            received_dict = {}
            received_dict = annual_report_crawler.getCompanyName(stripped_comp_name)
            if received_dict:
                download_flag, link, pdf_path = self.downloadAnnualPdf(received_dict, company_url,company, filepath, company_id)

            if not download_flag:
                link_data_dict = self.getData(company ,stripped_comp_name, company_url , company_stripped_url)

                try:
                    tempr_dict = self.keyWordChecker(link_data_dict, company)
                    if len(tempr_dict) > 1:
                        t_dict = {each: tempr_dict[each] for each in tempr_dict if " " + company + " " in " " + self.cleaner(each) + " "  or " " + stripped_comp_name + " " in " " + self.cleaner(each) + " " }
                        if t_dict:
                            tempr_dict = t_dict
                    # print "\n\n\nAfter Keyword Checker------>>  ", json.dumps(tempr_dict, indent = 4)
                    if not tempr_dict:
                        annual_report_url = self.money_control_obj.anualReportData(stripped_comp_name)
                        print "company_url", annual_report_url
                        if annual_report_url:
                            tempr_dict[annual_report_url] = {"snippet" : "", "key_title" : ""}
                except Exception as e:
                    print "Error: ", e, traceback.format_exc()

                if tempr_dict:
                    download_flag, link, pdf_path = self.downloadPdf(tempr_dict, company, filepath, link, company_url, company_id)

        return json.dumps({"download_flag": download_flag, "link" : link, "pdf_path" : pdf_path})

if __name__ == "__main__":
    gl_obj = GetLink()
    print "===working===="
    gl_obj.worker.work()
    # gl_obj.main("tata steel","tata steel" ,"www.tatasteel.com", "tatasteel.com")
