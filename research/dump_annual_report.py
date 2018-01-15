import os
import shutil
import subprocess
from os import listdir
from os.path import isfile, join
from pathlib import Path

class DumpAnnualReport(object):
    def __init__(self):
        self.op_dir = "annual_report_html"
        self.all_pdfs_dir = "annual_report"
        self.this_dir = os.path.dirname(os.path.realpath(__file__))

    def extract_pdf(self, input_file_path, op_dir_path):
        #pdf_file = input_file_path.rsplit("/", 1)[1]
        pdf_file = input_file_path
        if not os.path.isdir(op_dir_path):
            os.mkdir(op_dir_path)
        already_present = False
        if ".pdf" in pdf_file.lower():
            create_dir = pdf_file.rsplit("/",1)[1].rsplit(".", 1)[0]
            if os.path.isdir(op_dir_path + "/" + create_dir):
                print "already present================"
                already_present = True
                #shutil.rmtree(op_dir_path + "/" + create_dir)
                #os.mkdir(op_dir_path + "/" + create_dir)
            else:
                os.mkdir(op_dir_path + "/" + create_dir)
            op_dir_path = op_dir_path + "/" + create_dir + "/"
            #print "op_dir_path ======"
            #print op_dir_path
            #raw_input()
            #import pdb
            #pdb.set_trace()
            #shutil.copyfile(input_file_path, op_dir_path + "/")
            #os.chdir(op_dir_path)
            if not already_present:
                pdf_to_html_command_split = ["pdftohtml", "-c", "-nodrm", input_file_path, op_dir_path +create_dir]
                print "pdf_to_html_command_split", pdf_to_html_command_split
                process = subprocess.Popen(pdf_to_html_command_split, stdout=subprocess.PIPE)
                output, error = process.communicate()
            #os.chdir(self.this_dir)
            #return Path(op_dir_path).relative_to(self.this_dir)
            return op_dir_path

    def read_all_pdfs(self):
        onlyfiles = [f for f in listdir(self.all_pdfs_dir) if isfile(join(self.all_pdfs_dir, f)) and f.lower().endswith("pdf")]
        print "onlyfiles", onlyfiles
        for pdf_file in onlyfiles:
            input_file_path = self.this_dir + "/" + self.all_pdfs_dir + "/" + pdf_file
            op_dir_path = self.this_dir + "/" + self.op_dir
            self.extract_pdf(input_file_path, op_dir_path)


if __name__ == "__main__":
    darobj = DumpAnnualReport()
    darobj.extract_pdf("/home/sekhar/office/tabula/annual_report/Annual_Report_2016-17_1.pdf", "/home/sekhar/office/tabula/pdf")
