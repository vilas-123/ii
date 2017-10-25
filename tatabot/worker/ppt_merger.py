import ppt_to_pdf as Pdf
from subprocess import call
import os
from os.path import basename
import shutil
import gearman
import json
import re
import traceback
import random
from socketIO_client import SocketIO
from pyPdf import PdfFileWriter, PdfFileReader
socketIO = SocketIO('localhost', 8054, transports=['websocket'])

class PptMerger(object):
    def __init__(self):
        print "PptMerger worker Started.............!"
        self.web_path = '../../web'
        self.path = self.web_path+'/docs/bot/'
        self.gm_worker = gearman.GearmanWorker(['localhost:4730'])
        self.gm_client = gearman.GearmanClient(['localhost:4730'])
        self.gm_worker.register_task("ppt_merger",self.main)
    
    def main(self,gearman_worker, gearman_job):
        print "call received"
        data = json.loads(gearman_job.data)  
        print "Merging of ppt in progress"
        file_name = data.get('file_name','')
        file_name = "bot_merged_ppt_"+str(random.choice(range(10)))
        folder_name = data.get('user_id','')
        directory = self.path+str(folder_name)+'/'+file_name
        try:
            if os.path.exists(directory):shutil.rmtree(directory)
            os.makedirs(directory)
            pdf_dir = directory+"/pdf/"
            if not os.path.exists(pdf_dir): os.makedirs(pdf_dir)
            ppt_dir = directory+"/ppt/"
            if not os.path.exists(ppt_dir): os.makedirs(ppt_dir)
            directory += '/'
            
            # ---- generating pdf from selected pdf ----
            merged_pdf = PdfFileWriter()
            for each in data.get('data',[]):
                each_file_path = each.get('file_path','')
                if each_file_path: each_file_path = each_file_path.split("#page=")[0]
                inputpdf = PdfFileReader(open(self.web_path + "/" +each_file_path, "rb"))                
                output = PdfFileWriter()
                for index,i in enumerate(each.get('s_no',[])):
                    i -=1
                    output.addPage(inputpdf.getPage(i))
                    merged_pdf.addPage(inputpdf.getPage(i))
                    
                with open(pdf_dir+ basename(each_file_path), "wb") as outputStream:
                    output.write(outputStream)                    
                
            with open(directory+"/"+file_name+".pdf", "wb") as outputStream:
                merged_pdf.write(outputStream)
            
            # ---- converting pdf to ppt ----
            fileDir = os.listdir(directory)
            if fileDir and any(x == file_name+".pdf" for x in fileDir):
                pdf_files = os.listdir(pdf_dir)
                if pdf_files:
                    for pdf_file in pdf_files:
                        pdf_file_name = pdf_file.split('.')
                        if pdf_file_name : call(['cp',pdf_dir+pdf_file,ppt_dir+pdf_file_name[0]+'.pptx'])
                        
                src_file = directory+"/"+file_name+".pdf"
                dest_file = directory+"/"+file_name+".pptx"
                call(['cp',src_file,dest_file])
                
        except Exception, e:
            print "Error:\n",traceback.format_exc()
        result=''
        if fileDir and any(x == file_name+".pdf" for x in fileDir):
            shutil.make_archive(directory, 'zip', directory)
            result = directory.rstrip("/") + '.zip'
            result = result.lstrip("../../web/")
            socketIO.emit('download_merged_ppt',{"user_id":folder_name,"link":result})
            print "emitted.."
        return json.dumps({})
                            
if __name__ == '__main__':
    run_obj = PptMerger()            
    run_obj.gm_worker.work()