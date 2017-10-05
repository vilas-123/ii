import re
import os
import glob
import json
from PyPDF2 import PdfFileMerger, PdfFileReader
from os.path import basename


def extract(filename, pptpath):
    extension = os.path.splitext(filename)[1]
    wo_extension = os.path.splitext(filename)[0]
    oldpdfpath = wo_extension + ".pdf"
    pdfpath = re.sub("ppt/", "pdf/", oldpdfpath)
    if extension.lower() != ".pdf":       
        command = 'unoconv "' + filename + '"'        
        os.system(command)
        # print "command", command
    command = 'mv "' + oldpdfpath + '" "' + pdfpath + '"'
    # print "command", command
    os.system(command)
    return pdfpath

def mergePDF(filenames,pdfpath):
    merger = PdfFileMerger()
    for filename in filenames:
        filename = re.sub("ppt/","pdf/", filename)
        filename = re.sub(".pptx",".pdf", filename)
        merger.append(PdfFileReader(file(filename, 'rb')))
    merger.write(pdfpath)
    return pdfpath+'.pdf'

def run(directory,files,file_name):
    pptpath = directory
    pdf_file_list=[]
    print "total-files", len(files)
    for ifile in files:
        try:
            extract(ifile, pptpath)
        except:
            import traceback
            print traceback.format_exc()
    return mergePDF(files,re.sub("pdf/","", pptpath)+file_name)
    
# if __name__ == '__main__':
    # run("ppt")  