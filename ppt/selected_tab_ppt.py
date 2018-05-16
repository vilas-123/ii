import os,traceback
import re
import shutil
from pptx import Presentation
import json
import datetime

class Selected_Tab_Ppt(object):
    def __init__(self):        
        # dont change self.key_in_order and self.dirlist
        self.dirlist={'overview':'company_overview',
                      'finance':'financial_overview',
                      'swot':'swot_analysis',
                      'strategy':'strategy',
                      'ict':'ict',
                      'people':'key_people',
                      'development':'recent_developments',
                      'vendor':'vendor_landscape',
                      'client_relations':'client_relations',
                      'geographical_presence':'geographical_presence',
                      'sharepoint':'sharepoint',
                      'crisil':'research',
                      'heatMap' : 'heatmap'
                      }
        # ordered according to the slide in orignal ppt
        self.key_in_order = ['company_overview','financial_overview','swot_analysis','strategy','ict','key_people','recent_developments','vendor_landscape','client_relations','research','heatmap','sharepoint','geographical_presence']
        self.saving_path=""
        self.dir ="web/docs/"
        self.all_dir = self.dir+"All/"
        self.directory=self.dir+"selected_tab_ppt/"         
        
    def get_slides_title(self,prs):
        dictionary = dict()
        slides = prs.slides
        for slide in slides:
            index = slides.index(slide)
            slide_id = slide.slide_id
            for shape in slide.shapes:
                if shape.is_placeholder and "Title" in shape.name:
                    if not shape.has_text_frame:
                        continue
                    for paragraph in shape.text_frame.paragraphs:
                        for run in paragraph.runs:
                            dictionary[slide_id] = {'title':run.text,'index':index}                        
        return dictionary
            
    def save_selected_slide(self,prs,slide_id_list,directory):
        slides = prs.slides
        for slide_id in [slide.slide_id for slide in slides if slide.slide_id not in slide_id_list]:
            slide = slides.get(slide_id)
            index = slides.index(slide)
            rId = prs.slides._sldIdLst[index].rId
            prs.part.drop_rel(rId)
            del prs.slides._sldIdLst[index]
        prs.save(directory)
            
    def ppt_with_selected_slds(self,file_path,selected_sld_ids,selected_tab_ppt):
        link = ""
        try:
            shutil.copy(file_path,selected_tab_ppt)
            prs = Presentation(selected_tab_ppt)            
            self.save_selected_slide(prs,selected_sld_ids,selected_tab_ppt)
            link = selected_tab_ppt
        except OSError, e :
            print e       
        return link

    def find_word(self,text, search):    
       result = re.findall('\\b'+search+'\\b', text, flags=re.IGNORECASE)
       if len(result)>0: return True
       else: return False
        
    def ppt_selected_slide_index(self,file_path,selected_tab_list):
        print "Genrating Selected Tab PPt.....",
        prs = Presentation(file_path)        
        selected_sld = dict()  
        sld_title_list = self.get_slides_title(prs)    
        last_slide_index = max(sld_title_list.keys())
        first_slide_index = min(sld_title_list.keys())
        # print raw_input(json.dumps(sld_title_list))
        for index, value in sorted(sld_title_list.items()):
            word_found = [word for word in self.dirlist.values() if self.find_word(word, ('_').join(value['title'].split(' ')).lower())]
            # word_found = [word for word in self.dirlist.values() if value['title'].lower().find(word) != -1]
            if word_found:
                for word in word_found:
                    if not selected_sld.has_key(word) : selected_sld[word] = [index]
                    else : selected_sld.get(word).append(index)
       
        f_dirlist = [i for i in self.key_in_order if i in selected_sld.keys()]
        for tab in f_dirlist:  
            next_topic_sld_ids = []        
            t_index = f_dirlist.index(tab)
            topic_sld_ids = selected_sld.get(tab,[])
            if topic_sld_ids:
                if t_index < len(f_dirlist)-1:
                    next_topic_sld_ids = selected_sld.get(f_dirlist[t_index+1],[])
                    if next_topic_sld_ids :
                        if next_topic_sld_ids[0] != topic_sld_ids[-1]+1:
                            value = [i for i in range(topic_sld_ids[0],next_topic_sld_ids[0])]
                            selected_sld.update({ tab : value})
                elif t_index == len(f_dirlist) and next_topic_sld_ids[-1] != last_slide_index :
                    selected_sld.update({ tab : [i for i in range(topic_sld_ids[0],last_slide_index+1)]})                       
        
        selected_sld_ids = []
        if selected_sld and selected_tab_list:
            selected_tab_list_key = [self.dirlist.get(i)for i in  selected_tab_list]
            for key, value in selected_sld.items():
                if key in selected_tab_list_key : selected_sld_ids += value
            selected_sld_ids.append(first_slide_index)
        # print raw_input(json.dumps({"0":selected_tab_list,"1":sorted(selected_sld_ids),"2":selected_sld}))    
        return selected_sld_ids
    
    def main(self,data):
        link=""
        if data.get("selected_tab_flag",False):      
            try :       
                selected_tab_list = data.get("selected_tab_list",list())           
                file_path = str(data.get("file_path",""))
                # file_path = 'dGF0YSBtb3RvcnMgbHRkX211bWJhaV9pbmRpYQ==/tata_motors_ltd_BGR.pptx'
                if file_path and len(selected_tab_list) in range(1,14):
                    
                    f = ('').join(sorted([str(self.key_in_order.index(i)) for i in [self.dirlist.get(i,"") for i in selected_tab_list if self.dirlist.get(i,"")]]))
                    splited_file_path = file_path.split('/')
                    file_name = splited_file_path[-1].split('.')
                    if len(file_name)>1:
                        new_file_name = "/"+file_name[0]+'_'+f+'.'+file_name[1] 
                    
                    file_path = self.all_dir + ('/').join(splited_file_path[-2:])
                    self.saving_path =  self.directory + splited_file_path[-2]
                    if not os.path.exists(self.saving_path):
                        os.makedirs(self.saving_path)
                    selected_tab_ppt = self.saving_path + new_file_name

                    if file_path and selected_tab_list and selected_tab_ppt:
                        selected_sld_ids = self.ppt_selected_slide_index(file_path,selected_tab_list)
                        if selected_sld_ids :
                            link = self.ppt_with_selected_slds(file_path,selected_sld_ids,selected_tab_ppt).replace(self.dir, "/docs/")
                            print "done"
                else : link = file_path
            except:
                print "ERROR in main",traceback.format_exc()
               
        return json.dumps({"link":link})
    
if __name__ == '__main__':
    data={
    "selected_tab_flag":True,
    "file_path" : "/docs/All/b3JhY2xlIGNvcnBvcmF0aW9uX3JlZHdvb2QgY2l0eV91bml0ZWQgc3RhdGVzIG9mIGFtZXJpY2E=/oracle_corporation_BGR.pptx",
    "selected_tab_list":['people','geographical_presence','overview'],
    }
    Selected_Tab_Ppt().main()