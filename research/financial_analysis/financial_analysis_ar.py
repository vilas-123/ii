from bs4 import BeautifulSoup
import re
import pdb
import json
import tabula
import pandas as pd
import numpy as np
import pyPdf
import uuid
import os,sys
import traceback
import subprocess
import shutil
from pyPdf import PdfFileWriter, PdfFileReader
import gearman
import redis
from common.mongo_get_store import MongoGetStore

class FinInfoFromAnnualReport(object):

    def __init__(self):
        self.file_dump_path = "./file_dump/"
        self.rqx_pattern = {
            "format": [r"\b(million(s)?)|(billion(s)?)|(thousand(s)?)|(lac(s)?)\b"],
            "quarter_regex": [r"\b(quarter(ly)?)|(q\d{1}|(\d{1}q))|(3)\s(month(s)?)\b", r"\b([1-4])(q)(((2)\d{3})|(\d{2}))\b"],
            "date_regex": [ r"\b(\d{1,2}\/\d{1,2}\/(\d{4}|\d{2}))\b", #"((([0-2][1-9]?)|(3[0-1]?))(?:st|nd|rd|th)?)(\s+)?(\/|:|\-|\s+)(\s+)?(((jan(uary)?)|(feb(ruary)?)|(mar(ch)?)|(a((pril)|(pr))?)|(m(ay)?)|(jun(e)?)|(jul(y)?)|(aug(ust)?)|(sep(tember)?)|(oct(ober)?)|(nov(ember)?)|(dec(ember)?))|([0-1][0-2]?))(\s+)?(\/|:|\-)?(\s+)?(\d{4})?",
                            r"((jan(uary)?)|(feb(ruary)?)|(mar(ch)?)|(a((pril)|(pr))?)|(m(ay)?)|(jun(e)?)|(jul(y)?)|(aug(ust)?)|(sep(tember)?)|(oct(ober)?)|(nov(ember)?)|(dec(ember)?))(\s+)?((([0-2][1-9]?)|(3[0-1]?))(?:st|nd|rd|th|,)?)(\s+)?(\d{4})?"],
            "year_regex": [r"\b(2)\d{3}\b"]
        }
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.mongo_obj = MongoGetStore()
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["research_financial_analysis_ar_crawler"]), self.annual_crawler)

    def quarter_formatter(self, string):

        print "inside quarter_formatter"
        converted_period = ""

        try:
            spllited_string = string.lower().split("q")
            if len(spllited_string) == 2:
                quarter_number = re.sub("[^0-9\.]", "", spllited_string[0])
                year_val = spllited_string[1]
                if len(year_val)==2:
                    year_val = "20"+year_val
                converted_period = "Q"+str(quarter_number)+"'"+year_val
        except Exception as e:
            print "Exception in quarter_formatter", e, traceback.format_exc()

        return converted_period

    def annual_crawler(self, gjob, gdata):
        try:

            print "inside annual_crawler"
            data_dict = json.loads(gdata.data)
            data_dict["crawler_type"] = "research"
            data_dict["crawler_name"] = "finance_ar_finance_data"
            data_dict["fresh_data"] = False
            unique_id = data_dict["unique_id"]
            data_from_mongo = data_dict[unique_id].get("finance_ar", {})
            crawl_status = data_dict[unique_id].get("finance_ar_crawl_status", True)

            if crawl_status:
                company_dict = data_dict["company_data"][0]
                input_path, link = self.annual_report_path(company_dict)
                # input_path, link = "companyPdfs/out2.pdf", ""
                all_data = self.main(input_path)
                data_dict["fresh_data"] = True
                data_dict["data"] = all_data
            else:
                data_dict["data"] = data_from_mongo

            self.gm_client.submit_job(str(self.worker_names["research_financial_analysis_accumulator"]), data=json.dumps(data_dict), background = True)

        except Exception as e:
            print "\nError in main", traceback.format_exc(), e
        return json.dumps({})

    def annual_report_path(self, company_dict):

        print "inside annual_report_path"
        input_path = ""
        link = ""
        try:
            result = self.gm_client.submit_job("get_annual_report_link", json.dumps(company_dict))
            if result.complete:
                data = json.loads(result.result)
                input_path = data.get("pdf_path","")
                link = data.get("link","")
        except Exception as e:
            print "Error in getAnnualReportPath", traceback.format_exc()

        return input_path, link

    def number_of_pages(self, file_path):

        print "inside number_of_pages"
        page_nums = 0
        try:
            reader = pyPdf.PdfFileReader(open(file_path))
            page_nums = reader.getNumPages()
        except Exception as e:
            print "Exception in number of pages extraction", e

        return page_nums

    def get_relevant_tables(self, page_nums, file_path):

        print "inside get_relevant_tables"
        all_required_pages = []
        for page_num in range(1, page_nums+1):
            print "\rpage_num", page_num
            try:
                try:
                    df = tabula.read_pdf(file_path, pages=str(page_num), output_format="csv")
                except Exception as read_err:
                    continue
                if isinstance(df ,pd.DataFrame) and not df.empty:
                    if len(df.columns):
                        parameter_column = df.columns[0]
                        df_json = json.loads(df.to_json())
                        all_parameters_texts = filter(None, df_json.get(parameter_column, {}).values())
                        all_parameters_texts = " ".join([each for each in all_parameters_texts if (isinstance(each, str) or isinstance(each, unicode))])
                        #write logic to map data
                        all_required_pages.append((False, page_num, df))
            except Exception as e:

                print "Exception in filtering in relavant pages",e, traceback.format_exc()
        return all_required_pages

    def convert_pdf2html(self, all_required_pages, file_path):

        print "inside convert_pdf2html"
        try:
            unique_id = ""
            all_required_pages_pdf = []
            try:
                inputpdf = PdfFileReader(open(file_path, "rb"))
            except Exception as e1:
                print "Exception in pdf read", e1

            try:
                unique_id = uuid.uuid1()
                op_path = self.file_dump_path+str(unique_id)+"/"
                if not os.path.exists(op_path):
                    os.makedirs(op_path)
            except Exception as e2:
                print "Exception in folder creation", e2

            for conversion_flag, page_num, table_data in all_required_pages:
                try:
                    output = PdfFileWriter()
                    output.addPage(inputpdf.getPage(page_num-1))

                    fpath = op_path+"document_page%s.pdf" % page_num
                    html_name = op_path+"document_page%s.html" % page_num

                    with open(fpath, "wb") as outputStream:
                        output.write(outputStream)

                    pdf_to_html_command_split = ["pdftohtml", "-c", "-nodrm", fpath, html_name]
                    process = subprocess.Popen(pdf_to_html_command_split, stdout=subprocess.PIPE)
                    output, error = process.communicate()
                    all_required_pages_pdf.append((conversion_flag, page_num, fpath, html_name, table_data))
                except Exception as e3:
                    print "Exception in pdf to html process", e3

        except Exception as e:
            print "Exception in pdf conversion", e
        return all_required_pages_pdf, unique_id

    def top_val_json(self, d_json):

        print "inside top_val_json"
        top_value = 0
        try:
            if d_json and "data" in d_json[0]:
                align_lst = filter(None, [txt_dct.get("top", 0) for txt_lst in d_json[0]["data"] for txt_dct in txt_lst ])
                top_value = align_lst[0]
        except Exception as e:
            print "Exception in top_value of heading extraction from json"

        return top_value

    def all_header_data(self, soup, json_top_val):

        print "inside all_header_data"
        all_p = []
        all_text = []

        try:
            for tag in soup.find_all():
                try:
                    if tag.name == "p" and tag.attrs and "style" in tag.attrs:

                        top_regx = re.search( r"top:(\d*)px", str(tag.attrs["style"]))
                        if top_regx:
                            tag_tvalue = top_regx.group().replace("top:", "").replace("px", "")
                            # print top_value, tag_tvalue, int(tag_tvalue)*0.583, tag.text
                            if int(tag_tvalue) < int(json_top_val):
                                all_p.append({tag_tvalue: tag})
                                all_text.append(tag.text)
                except Exception as e1:
                    print "Error header data filtering", e1
        except Exception as e:
            print "Exception in header data extraction of table"

        # print all_p
        return all_p

    def get_features(self, all_p):

        print "inside get_features"
        tmp = {  }

        try:
            for each_tag in all_p:
                for top_val, tag_html in each_tag.items():
                    tag_text = tag_html.text

                    for pattern_name, pattern in self.rqx_pattern.items():
                        if pattern_name not in tmp:
                            tmp[pattern_name] = {}

                        for each_pattern in pattern:
                            search_res = re.search(each_pattern, tag_text, re.IGNORECASE)
                            if search_res:
                                if top_val not in tmp[pattern_name]:
                                    tmp[pattern_name][top_val] = []
                                tmp[pattern_name][top_val].append(search_res.group())

        except Exception as e:
            print "Exception in feature extraction", e
        return tmp


    def feature_mapper(self, df, feature_dct):

        print "inside feature_mapper"
        final_dct = {}
        all_cols_del = []
        time_periods = []
        try:
            mis_val = df.isnull().sum()
            try:
                mis_val_percent = 100 * df.isnull().sum() / len(df)
            except ZeroDivisionError as e1:
                print "Zero division error in feature mapper", e1

            for ind, mis_val in enumerate(mis_val_percent):
                if float(mis_val) > 80.00:
                    all_cols_del.append(ind)

            try:
                df.drop(df.columns[all_cols_del], axis=1, inplace=True)
            except Exception as e2:
                print "Exception in column drop operation in df", e2

            col_nums = len(df.columns)
            all_extracted = {}
            for reg_val in feature_dct.values():
                all_extracted.update(reg_val)

            if all_extracted:
                max_depth = max(all_extracted.keys())
                time_periods = all_extracted[max_depth]
                new_times = []

                for time_p in time_periods:
                    conv_time = self.quarter_formatter(time_p)
                    if not conv_time:
                        conv_time = time_p
                    new_times.append(conv_time)

                if len(new_times) == col_nums - 1:
                    json_df = json.loads(df.to_json())

                    for item_no in range(len(df)-1):
                        item_no = str(item_no)
                        #
                        if df.columns.size:
                            parameter = json_df[df.columns[0]][item_no]
                            final_dct[parameter] = {}
                            for col_name, time_period in zip(df.columns[1:], all_extracted[max_depth]):
                                final_dct[parameter][time_period] = str(json_df[col_name][item_no]).replace(",", "")

                # print json.dumps(final_dct, indent=4)
        except Exception as final_err:
            print "Exception in feature mapping process ", final_err

        return final_dct, time_periods

    def normal_mapper(self, df):

        print "inside normal_mapper"
        final_dct = {}
        time_periods = []

        try:
            json_df = json.loads(df.to_json())
            time_periods = df.columns[1:]

            new_times = []

            for time_p in time_periods:
                conv_time = self.quarter_formatter(time_p)
                if not conv_time:
                    conv_time = time_p
                new_times.append(conv_time)
            print "new_times", new_times
            for item_no in range(len(df)):
                item_no = str(item_no)
                param = json_df[df.columns[0]][item_no]
                final_dct[param] = {}
                for cols, new_cols in zip(df.columns[1:], new_times):
                    if json_df[cols][item_no]:
                        final_dct[param][new_cols] = re.sub(r",|\*|\(|\)", "", json_df[cols][item_no]).strip()
        except Exception as e:

            print "Exception in normal mapper", e
        return final_dct, time_periods

    def get_format(self, feature_dct):

        print "inside get_format"
        currency_format = ""
        try:
            if "format" in feature_dct and feature_dct["format"]:
                currency_format = feature_dct["format"].values()[0]
                del feature_dct["format"]
        except Exception as e:
            print "Exception in crrency format extraction", e

        return currency_format, feature_dct

    def get_period_type(self, time_periods):

        print "inside get_period_type"
        period_type = "yearly"
        try:
            for qrtr in self.rqx_pattern["quarter_regex"]:
                res = re.search(qrtr.lower(), " ".join(time_periods), re.IGNORECASE)
                if res:
                    period_type = "quarterly"
                    break
        except Exception as e:
            print "Exception in period type analyser", e
        return period_type

    def main(self, file_path):

        print "inside main"
        all_json = {"yearly": {}, "quarterly": {}, "format": []}
        all_formats = []
        # file_path = "./out2.pdf"
        page_nums = self.number_of_pages(file_path)
        all_required_pages = self.get_relevant_tables(page_nums, file_path)
        all_required_pages_pdf, tmp_folder = self.convert_pdf2html(all_required_pages, file_path)

        for conversion_flag, page_num, pdf_path, html_path, df in all_required_pages_pdf:
            try:
                time_periods = []
                splitted_html = html_path.split(".html")
                splitted_html.insert(1, "-1.html")
                html_path = "".join(splitted_html).strip()
                html_data = open(html_path, "r").read()
                soup = BeautifulSoup(html_data, "lxml")

                d_json = tabula.read_pdf(pdf_path, output_format="json")

                json_top_val = self.top_val_json(d_json)
                header_data = self.all_header_data(soup, json_top_val)
                feature_dct = self.get_features(header_data)
                currency_format, feature_dct = self.get_format(feature_dct)

                if conversion_flag:
                    final_dct, time_periods = self.feature_mapper(df, feature_dct)
                else:
                    final_dct, time_periods = self.normal_mapper(df)


                if final_dct:
                    period_type = self.get_period_type(time_periods)
                    all_json[period_type].update(final_dct)
                    all_formats.extend(currency_format)

            except Exception as e:
                print "Exception in main", e

        try:
            tmp_folder = str(tmp_folder)
            if os.path.exists(self.file_dump_path+tmp_folder):
                shutil.rmtree(self.file_dump_path+tmp_folder)
        except Exception as e2:
            print "Exception in directory deletion process"

        all_json["format"] = list(set(all_formats))
        return all_json

if __name__ == '__main__':
    obj = FinInfoFromAnnualReport()
    obj.gm_worker.work()
    # , "./out6.pdf", "./out7.pdf","./out8.pdf","./out9.pdf"
    # for i, f in enumerate(["./out2.pdf"]):
    #     out = obj.main(f)
    #     with open("file"+str(i)+".json", "w") as fp:
    #         json.dump(out, fp, indent =4)


# if all_searched_elems and "class" in all_p[all_searched_elems[0]-1].attrs and all_p[all_searched_elems[0]-1].attrs["class"]:
#     current_class = all_p[all_searched_elems[0]].attrs["class"][0]
#     i = 1
#     for ran in range(len(all_p[all_searched_elems[0]])):
#         class_name = all_p[all_searched_elems[0]-i].attrs["class"][0]
#         i+=1
#
#         if class_name != current_class:
#             break
# # print class_name
# if class_name:
#     hierarchy_dct = {}
#     for each_p in soup.findAll("p", {"class": class_name}):
#         top_regx = re.search( r"top:(\d*)px", str(each_p.attrs["style"]))
#         if top_regx:
#             top_value = top_regx.group().replace("top:", "").replace("px", "")
#             if top_value not in hierarchy_dct:
#                 hierarchy_dct[top_value] = {}
#             left_regx = re.search( r"left:(\d*)px", str(each_p.attrs["style"]))
#             if left_regx:
#                 hierarchy_dct[top_value][left_regx.group().replace("left:", "").replace("px", "")] = each_p.text
#     # print hierarchy_dct
#
#     next_elem = hierarchy_dct.keys()
#     next_elem.sort(reverse=True)
#
#     if next_elem:
#         all_values = hierarchy_dct[next_elem[0]].keys()
#         all_values.sort()
#         all_period = [hierarchy_dct[next_elem[0]][ech_val] for ech_val in all_values]
#
# print "all_period", all_period
