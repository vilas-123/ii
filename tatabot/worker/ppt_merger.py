from pptx import Presentation
import ppt_to_pdf as Pdf
import os
from os.path import basename
import copy
import shutil
import six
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
        self.theme_ppt ='../../ppt/default.pptx'
        self.web_path = '../../web'
        self.path = self.web_path+'/docs/bot/'
        self.gm_worker = gearman.GearmanWorker(['localhost:4730'])
        self.gm_client = gearman.GearmanClient(['localhost:4730'])
        self.gm_worker.register_task("ppt_merger",self.main)
        
    def save_selected_slide(self,slide_index_list,dest_path):
        prs = Presentation(dest_path) 
        slides = prs.slides
        slide_id_index_mapping = dict()
        remove_slide_id_list=[]
        for slide_id in [slide.slide_id for slide in slides]:
            slide = slides.get(slide_id)
            index = slides.index(slide)            
            if index==0 :slide_index_list = [each-2 for each in slide_index_list]
            slide_id_index_mapping.update({index:slide_id})
            if index not in slide_index_list:remove_slide_id_list.append(slide_id)
        if remove_slide_id_list:
            for slide_id in remove_slide_id_list:
                slide = slides.get(slide_id)
                index = slides.index(slide)
                print index," ----------- ",slide_id
                self.delete_slide(prs,index)
            prs.save(dest_path)
        # if slide_id_index_mapping:
        #     for index in [index for index in slide_id_index_mapping if index not in slide_index_list]:               
        #         slide_id=""
        #         slide_id = slide_id_index_mapping.get(index)
        #         if slide_id :
        #             slide = slides.get(slide_id)
        #             index = slides.index(slide)
        #             rId=''
        #             rId = prs.slides._sldIdLst[index].rId
        #             if rId :                   
        #                 prs.part.drop_rel(rId)
        #                 del prs.slides._sldIdLst[index]
        #     prs.save(directory)

    def selecte_slide_ppt(self,ppt_dict,directory):
        link=""
        seleted_slide = ppt_dict.get('s_no',[])
        file_path = ppt_dict.get('file_path','')
        file_name = basename(file_path)
        if file_name and seleted_slide:            
            print file_name,seleted_slide
            try:
                dest_path = directory+file_name
                if not os.path.exists(directory): os.makedirs(directory)
                shutil.copy(file_path,dest_path)               
                self.save_selected_slide(seleted_slide,dest_path)
                link = dest_path
            except OSError, e :
                print e       
            return link
        
    def delete_slide(self,prs,i):   
        rId = prs.slides._sldIdLst[i].rId
        prs.part.drop_rel(rId)
        del prs.slides._sldIdLst[i]
        
    def merge_slide(self,source_list,file_name):     
        final_link = file_name+'.pptx'
        shutil.copy(self.theme_ppt,final_link)
        for source in source_list:               
            pres = Presentation(final_link)
            blank_slide_layout = pres.slide_layouts[11]
            dest = pres.slides.add_slide(blank_slide_layout)     
            for shp in source.shapes:
                el = shp.element    
                newel = copy.deepcopy(el)
                dest.shapes._spTree.insert_element_before(newel, 'p:extLst')
               
                # for key, value in six.iteritems(source.part.rels):
                #     if not "notesSlide" in value.reltype:
                #         # print value.rId
                #         # print value._target
                #         # print raw_input(value.reltype)
                #         dest.part.rels.add_relationship(value.reltype, value._target, value.rId)            
            try: 
                pres.save(final_link)                
            except:
                pass   
        self.delete_slide(pres,0)
        pres.save(final_link)
        return final_link
    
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
            
            # print  data.get('data',[])
            ppt_dict_list=[]
            merged_pdf = PdfFileWriter()
            for each in data.get('data',[]):                
                # ---- generating selected ppt ----
                each_file_path = each.get('file_path','')
                if each_file_path: each_file_path = each_file_path.split("#page=")[0]
                inputpdf = PdfFileReader(open(self.web_path + "/" +each_file_path, "rb"))                
                output = PdfFileWriter()
                for i in each.get('s_no',[]):
                    output.addPage(inputpdf.getPage(i-1))
                    merged_pdf.addPage(inputpdf.getPage(i-1))
                    
                with open(pdf_dir+ basename(each_file_path), "wb") as outputStream:
                    output.write(outputStream)
                    
                ppt_path = re.sub('^(test_pdf_files\/)','docs/propensity/',each.get('file_path',''))
                ppt_path = re.sub("\.pdf(.+)?",".pptx", ppt_path)
                file_path = self.web_path + "/" + ppt_path
                ppt_dict_list.append({"file_path" : file_path,"s_no" : each.get('s_no',[])})
                
            with open(directory+"/"+file_name+".pdf", "wb") as outputStream:
                merged_pdf.write(outputStream)
            
            # ---- generating selected ppt ----
            
            if ppt_dict_list:    
                merge_ppt = [self.selecte_slide_ppt(ppt_dict,directory+"ppt/") for ppt_dict in ppt_dict_list]
                if merge_ppt and len(ppt_dict_list) ==len(merge_ppt):                    
                    slides_list=[]
                    for path in merge_ppt:                
                        print path
                        prs = Presentation(path)  
                        xml_slides = prs.slides._sldIdLst
                        for each in prs.slides:
                            slides_list.append(each)
                            
                    if slides_list and file_name:
                        if len(data.get('data',[])) > 1:
                            ppt = self.merge_slide(slides_list,directory+file_name)
                        else :
                            mv_file =self.web_path+"/docs/bot/"+str(folder_name)+"/"+str(file_name)+"/ppt/"+basename(file_path)
                            dst_link =self.web_path+"/docs/bot/"+str(folder_name)+"/"+str(file_name)+"/"+file_name+".pptx"
                            shutil.copy(mv_file,dst_link)
        except Exception, e:
            print "Error:\n",traceback.format_exc()
        result=''
        if os.listdir(directory):
            shutil.make_archive(directory, 'zip', directory)
            # result = directory+file_name+'.zip'
            result = directory.rstrip("/") + '.zip'
            result = result.lstrip("../../web/")
            socketIO.emit('download_merged_ppt',{"user_id":folder_name,"link":result})
            print "emitted.."
        return json.dumps({})
                            
if __name__ == '__main__':
    run_obj = PptMerger()            
    run_obj.gm_worker.work()