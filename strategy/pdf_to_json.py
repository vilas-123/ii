from strategy.get_annual_report_link import GetLink
from common.get_proxy import GetProxyClass
from nltk.tokenize import sent_tokenize
from nltk.corpus import stopwords
from pprint import pprint
from copy import deepcopy
from tika import parser
from pymongo import MongoClient
import many_stop_words
import traceback
import requests
import json
import pdb
import os
import re

class PdfToJson(object):
    def __init__(self):
        self.proxy_dict = GetProxyClass().getProxy()
        self.stop_word = stopwords.words('english')
        self.current_heading = ""
        self.para_dicts = {}
        self.annual_report_link_obj = GetLink()
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        if self.config["mongo_security_flag"]:
            self.client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        else:
            self.client = MongoClient()
        # self.client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        self.source_db = self.client["tata_company_data"]
        # self.link_obj = GetLink()

    def cleaner(self, text_list = []):
        try:
            text_list = filter(lambda x : re.search(r'[A-Za-z]', x), text_list)
            print len(text_list)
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

    def correctPragraphs(self, text):
        try:
            print "\n correctPragraphs : ", text
            corrected_text = ""
            if not text[-1] in [".", ":"]:
                corrected_text = ". ".join(text.split(".")[:-1])
                # corrected_text  = sent_tokenize(text)
                # corrected_text = " ".join(corrected_text[:-1])
                print "corrected_text : ", corrected_text
                corrected_text += "."
            else:
                corrected_text = text
        except Exception as e:
            print "\n Error in correctPragraphs : ", traceback.format_exc()
        return corrected_text

    def getPragraphs(self, text):
        try:
            validated_paragraph_list = []
            raw_paragraph_list = text.split("\n")
            para = ""
            print "===>>"
            # self.bprint(raw_paragraph_list)
            raw_paragraph_list = [each for each in raw_paragraph_list if each.strip()]
            print raw_paragraph_list
            for index, text in enumerate(raw_paragraph_list):
                cleaned_words = self.sentenceCleaner(text.decode("utf-8").encode("ascii","ignore"))
                heading_words = list(set(cleaned_words.split()) - set(self.stop_word))
                if self.removeUnwanted(text):
                    continue
                if all(map(lambda x: x[0].isupper(), heading_words)) and heading_words and text[0].isupper():
                    if not self.current_heading or (self.current_heading and self.current_heading != text) :
                        check_flag = self.checkPreviousLine(raw_paragraph_list, index)
                        if check_flag:
                            print "---------------new heading--------------"
                            self.current_heading = text.strip()
                            self.para_dicts[self.current_heading] = []
                            continue
                        elif not check_flag:
                            if self.current_heading in self.para_dicts:
                                validated_paragraph_list = self.para_dicts[self.current_heading]
                elif self.current_heading:
                    validated_paragraph_list = self.para_dicts[self.current_heading]
                    # para = para + " " + text
                if index + 1 < len(raw_paragraph_list):
                    validated_paragraph_list.append(text)
                    # para = ""
                elif index + 1 == len(raw_paragraph_list):
                    validated_paragraph_list.append(text)
        except Exception as e:
            print "\n Error in getPragraphs : ", traceback.format_exc()
        return validated_paragraph_list

    def checkPreviousLine(self, data, index):
        return_flag = False
        try:
            text = data[index].decode("utf-8").encode("ascii","ignore")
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

    def nextLineChecker(self, data, index):
        try:
            to_send = ""
            if '.' in data[index]:
                to_send = data[index].split('.')[1]
                del(data[index])
            else:
                del(data[index])
                count = 0
                for val in data[index:]:
                    if '.' in data[index]:
                        count += 1
                        to_send = data[index].split('.')[1]
                        break
                    else:
                        count += 1
                del(data[index:index+count+1])
        except Exception as e:
            print "\n Error in nextLineChecker : ", traceback.format_exc()
        return data, to_send

    def bprint(self, data):
        print json.dumps(data, indent = 4)


    def cleanData(self):
        final_data = {}
        try:
            data = {key:val for key, val in self.para_dicts.iteritems() if val and len(val) > 10}
            print "data------------>>>   ", json.dumps(data, indent = 4)
            for each in data:
                print "data[each]====>>>", data[each]
                to_check = " ".join(data[each])
                to_check = to_check.decode("utf-8").encode("ascii","ignore")
                to_check = re.sub(r"\d+\.\d+|\d+?\.", " ", to_check)
                to_check = re.sub(r"\s+", " ", to_check)
                to_check = to_check.strip()
                temp_data = []
                if to_check[0].isupper():
                    to_check = sent_tokenize(to_check)
                    print json.dumps(to_check, indent = 4)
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

                    # to_check = filter(lambda x: re.search(r"(?:\.|\:|\-)", x), to_check)
                    # temp_data = []
                    # for each_val in to_check:
                    #     if each_val[0].islower():
                    #         break
                    #     temp_data.append(each_val)
                    print "\n\n\n", json.dumps(temp_data, indent = 4)
                    if temp_data:
                    # final_data[each] = " ".join(temp_data)
                        final_data[each] = temp_data
        except Exception as e:
            print traceback.format_exc(), e
        return final_data

    def convert2txt(self, company_name):
        try:
            print "-------"
            if os.path.exists("companyPdfs/"+ company_name + "_annualreport.pdf"):
                parsed = parser.from_file("companyPdfs/"+ company_name + "_annualreport.pdf")
                with open("companyPdfs/"+ company_name + "_annualreport.txt", 'wb') as file1:
                    file1.write(parsed['content'].encode('utf-8'))
        except Exception as e:
            print "Error in pdf to text converter\n", traceback.format_exc(), e

    # def main(self, path):
    def main(self, data_dict):
        cleaned_data = {}
        data_to_send = {"data":{}, "source_link":""}
        try:
            company_dict = []
            for each in data_dict:
                if each in ["strategy","swot"]:
                    company_dict = data_dict[each].get("company_data",[])
                    break
            if company_dict:
                company_dict = company_dict[0]
                company_name = company_dict["company_name"]
                stripped_comp_name = company_dict["stripped_name"]
                company_stripped_url = company_dict["stripped_url"]
                company_url = company_dict["company_url"]
                links = []
                convert_text_flag = False
                if not os.path.exists("companyPdfs/" +company_name + "_annualreport.pdf"):
                    links = self.annual_report_link_obj.main(company_name, stripped_comp_name, company_url, company_stripped_url)
                # links = {"http://www.oracle.com/us/industries/financial-services/annual-report-2015-16-3122384.pdf":"a"}
                elif os.path.exists("companyPdfs/" +company_name + "_annualreport.pdf") and not os.path.exists("companyPdfs/" + company_name + "_annualreport.txt"):
                    convert_text_flag = True

                if links or convert_text_flag:
                    # link = links.keys()[0]
                    filepath = "companyPdfs/" +company_name + "_annualreport.pdf"
                    download_flag, link = self.downloadPdf(links, company_name, convert_text_flag, filepath)
                    if download_flag and link:
                        self.convert2txt(company_name)
                        flattened_paragraph_list = []
                        paragraph_list = []
                        if os.path.exists("companyPdfs/" + company_name + "_annualreport.txt"):
                            f = open("companyPdfs/"+ company_name + "_annualreport.txt", "rb")
                            text = f.read()
                            f.close()
                            text_list = text.split("\n\n")
                            print "\n text list : ",len(text_list)

                            text_list = self.cleaner(text_list)
                            paragraph_list = map(lambda x: self.getPragraphs(x), text_list)

                            # with open("c.json", "w") as fw:
                            #     json.dump(self.para_dicts, fw, indent = 4)
                            # raw_input('-------------------------------------------????')

                            cleaned_data = self.cleanData()
                            # with open("c_output.json", "w") as fw:
                            #     json.dump(cleaned_data, fw, indent = 4)
                            # raw_input('finished -------------------????')
                            data_to_send = {
                                            "data"   : cleaned_data,
                                            "source_link" : [link]
                                            }
                # flattened_paragraph_list = [val for sublist in paragraph_list for val in sublist]
                # flattened_paragraph_list = self.cleaner(flattened_paragraph_list)
        except Exception as e:
            print "\n Error in textToJson : ", traceback.format_exc()
        return data_to_send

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
                    break
        except Exception:
            print "\t\t Exception in getPdfLinks: ", traceback.format_exc()
        return link

    def downloadPdf(self, links, company_name, convert_text_flag, filepath):
        try:
            link = ""
            download_flag = False
            if not os.path.exists("companyPdfs"):
                os.mkdir("companyPdfs")
            # link = links.keys()
            if convert_text_flag:
                download_flag = True
                link = self.getPdfLinks(filepath)
            if not link:
                download_flag = False
                for each in links.keys():
                    report = requests.get("http://" + str(each), stream=True, proxies = self.proxy_dict)
                    print "link---->   ", each, "\n status code: ", report.status_code
                    if report.status_code == 200:
                        with open("companyPdfs/"+company_name + "_annualreport.pdf", 'wb') as fr:
                            fr.write(report.content)
                        download_flag = True
                        link = each
                        self.storePdfLinks(filepath, link)
                        # save link in mongo
                        print "downloaded...!!!"
                        break
            print("Completed.......................!!")
        except Exception as e:
            print "\nError in downloading pdf\n", traceback.format_exc(), e
        return download_flag, link

    # def getLink(self, )

if __name__ == "__main__":
     obj = textToJson()
     obj.main("infosys")
