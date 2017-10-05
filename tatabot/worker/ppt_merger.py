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
socketIO = SocketIO('localhost', 8054, transports=['websocket'])

class PptMerger(object):
    def __init__(self):
        print "PptMerger worker Started.............!"
        print os.getcwd()
        self.theme_ppt ='../../ppt/default.pptx'
        self.web_path = '../../web'
        self.path = self.web_path+'/docs/bot/'
        self.gm_worker = gearman.GearmanWorker(['localhost:4730'])
        self.gm_client = gearman.GearmanClient(['localhost:4730'])
        self.gm_worker.register_task("ppt_merger",self.main)
        
    def save_selected_slide(self,prs,slide_index_list,directory):
        slides = prs.slides
        slide_id_index_mapping = dict()
        for slide_id in [slide.slide_id for slide in slides]:
            slide = slides.get(slide_id)
            index = slides.index(slide)
            slide_id_index_mapping.update({index:slide_id})
        if slide_id_index_mapping:
            for index in [index for index in slide_id_index_mapping if index not in slide_index_list]:               
                slide_id=""
                slide_id = slide_id_index_mapping.get(index)
                if slide_id :
                    slide = slides.get(slide_id)
                    index = slides.index(slide)
                    rId=''
                    rId = prs.slides._sldIdLst[index].rId
                    if rId :                   
                        prs.part.drop_rel(rId)
                        del prs.slides._sldIdLst[index]
            prs.save(directory)

    def selecte_slide_ppt(self,ppt_dict,directory):
        link=""
        seleted_slide = ppt_dict.get('s_no',[])
        # seleted_slide = [each-1 for each in seleted_slide]
        file_path = ppt_dict.get('file_path','')
        file_name = basename(file_path)
        if file_name and seleted_slide:            
            print file_name,seleted_slide
            try:
                dest_path = directory+file_name
                if not os.path.exists(directory): os.makedirs(directory)
                shutil.copy(file_path,dest_path)
                prs = Presentation(dest_path)                
                self.save_selected_slide(prs,seleted_slide,dest_path)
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
        pres = Presentation(final_link)
        i=0
        for source in source_list:
            blank_slide_layout = pres.slide_layouts[11]
            dest = pres.slides.add_slide(blank_slide_layout)       
            for shp in source.shapes:
                # print shp.name
                el = shp.element                    
                # print raw_input(dir(shp.name))
                newel = copy.deepcopy(el)
                dest.shapes._spTree.insert_element_before(newel, 'p:extLst')
                for key, value in six.iteritems(source.part.rels):
                    if not "notesSlide" in value.reltype:
                        dest.part.rels.add_relationship(value.reltype, value._target, value.rId)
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
            directory += '/'
            ppt_dict_list=[]
            for each in data.get('data',[]):
                ppt_path = re.sub('^(test_pdf_files\/)','docs/propensity/',each.get('file_path',''))
                ppt_path = re.sub("\.pdf(.+)?",".pptx", ppt_path)
                file_path = self.web_path + "/" + ppt_path
                ppt_dict_list.append({"file_path":file_path,"s_no":each.get('s_no',[])})
                print file_path
            merge_ppt = [self.selecte_slide_ppt(ppt_dict,directory+"ppt/") for ppt_dict in ppt_dict_list]
            if merge_ppt:
                pdf_dir =directory+"pdf/"
                if not os.path.exists(pdf_dir): os.makedirs(pdf_dir)
                pdf = Pdf.run(pdf_dir,merge_ppt,file_name)
                slides_list=[]
                for path in merge_ppt:                
                    print path
                    prs = Presentation(path)  
                    xml_slides = prs.slides._sldIdLst
                    for each in prs.slides:
                        slides_list.append(each)
                if slides_list and file_name: ppt = self.merge_slide(slides_list,directory+file_name)            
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