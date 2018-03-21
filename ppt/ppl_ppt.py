# -*- coding: utf-8 -*-
import os
import json
import traceback
import requests 
from pptx import Presentation
from pptx.util import Inches, Pt, Mm, Cm
from pptx.enum.shapes import MSO_SHAPE, MSO_AUTO_SHAPE_TYPE, MSO_CONNECTOR
from pptx.dml.color import ColorFormat, RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.dml import MSO_THEME_COLOR
from ppt.common import Common
import collections

class KeyPeople(object):
    def __init__(self):       
        self.default_image = './web/images/icon-person1.png'        
        self.image_directory = './ppt/key_ppl_images'
        self.dept_map = collections.OrderedDict()
        with open("ppt/department.json") as f :
            self.dept_map = json.load(f,object_pairs_hook = collections.OrderedDict)
        self.common = Common()
        
    def downloadImage(self, url):
        image_path = self.default_image
        try:
            if url:
                download_path = url.split(".")[-1]
                download_path = self.image_directory + '/' + download_path                
                with open(download_path, 'wb') as imageFile:
                    imageFile.write(requests.get(url).content)
                image_path = download_path
        except Exception:
            pass
        return image_path
    
    def createFolders(self):
        cwd = os.getcwd()
        if not os.path.exists(self.image_directory):
            os.makedirs(self.image_directory)
         
    def addImage(self, slide, dimensions, img_path):
        if img_path:
            self.createFolders();
            img_path = self.downloadImage(img_path)
        else :
            img_path = self.default_image
        left = dimensions[0]
        top = dimensions[1]
        width = dimensions[2]
        height = dimensions[3]
        pic = slide.shapes.add_picture(img_path, left, top, height=height, width=width)
            
    def addHeading(self, slide, text, dimension_list, **kwargs):
        tf = self.addTextBox(slide, dimension_list)
        p = tf.add_paragraph()
        p.text = text
        p.font.size = Pt(24)
        p.font.bold = True
        p.font.color.rgb = RGBColor(114, 159, 207)
        
        txBox = slide.shapes.add_textbox(Inches(1), Inches(7), Inches(10.5), Inches(2))
        tf = txBox.text_frame
        tf.auto_size=True
        tf.fit_text=True
        tf.word_wrap=True
        p = tf.paragraphs[0]
        run = p.add_run()
        run.text = "Analyst POV : " 
        font = run.font
        font.size = Pt(10)
        font.bold = False
        if kwargs is not None:
            if kwargs.get('source_link'): 
                txBox = slide.shapes.add_textbox(Inches(1), Inches(6.85), Inches(11.5), Inches(2))
                tf = txBox.text_frame
                tf.auto_size=True
                tf.fit_text=True
                tf.word_wrap=True
                p = tf.paragraphs[0]
                p.alignment = PP_ALIGN.RIGHT
                run = p.add_run()
                run.font.color.rgb = RGBColor(0, 0, 0)
                run.text = 'Source Link'
                hlink = run.hyperlink
                hlink.address = kwargs.get('source_link')
                font = run.font
                font.size = Pt(10)
                font.bold = False 
            
    def addName(self, slide, dimensions, text):
        tf = self.addTextBox(slide, dimensions)
        tf.word_wrap = True
        p = tf.add_paragraph()
        p.text = text
        p.alignment = PP_ALIGN.LEFT
        p.font.bold = True
        p.font.color.rgb = RGBColor(0, 0, 255)
        p.font.size = Pt(14)
        return tf
        
    def addPosition(self, slide, dimensions, text, tf = None):
        if text:
            if not tf:
                tf = self.addTextBox(slide, dimensions)
                tf.word_wrap = True
            p = tf.add_paragraph()
            p.text = text
            p.alignment = PP_ALIGN.LEFT
            p.font.bold = False
            p.font.color.rgb = RGBColor(87, 84, 84)
            p.font.size = Pt(10)
                
    def addTextBox(self, slide, dimensions):
        left = dimensions[0]
        top = dimensions[1]
        width = dimensions[2]
        height = dimensions[3]
        txBox = slide.shapes.add_textbox(left, top, width, height)
        tf = txBox.text_frame
        tf.word_wrap = True
        return tf
           
    def addPerson(self, data, slide, dimensions, flag = False):
        left = dimensions[0] 
        top = dimensions[1] 
        width = dimensions[2] 
        height = dimensions[3]
        name_position = [left +Mm(55), top + Mm(20), width+Mm(20),height]
        designation_position = [left + Mm(50), top + Mm(32), width + Mm(20), height]
        image_position = [left + Mm(21), top + Mm(30) , width - Mm(9), height + Mm(7)]
        
        textbox = self.addName(slide, name_position, data["fullName"])
        self.addPosition(slide, designation_position, data.get("title",""), textbox)
        top = dimensions[1] + Mm(30)
        height = dimensions[3] + Mm(15)
        if not flag:
            self.addImage(slide, image_position, data["image_url"])
            
    def getLevelData(self, data):
        lev_data = []
        for row in data:
            lev_data.append(row)
        return lev_data

    def add_title_slide(self,title,ppt_name):        
        slides, shapes = self.slide_shapes(4)
        shapes.title.text = title
        self.prs.save(ppt_name)    
    
    def slide_shapes(self,layout,**kwargs):
        slide_layout = self.prs.slide_layouts[layout]
        slide = self.prs.slides.add_slide(slide_layout)
        shapes = slide.shapes
        # slide.shapes.add_picture(self.logo_path, Inches(11), Inches(0.3), Inches(2))
        if layout not in [0,4]:
            txBox = slide.shapes.add_textbox(Inches(1), Inches(7), Inches(10.5), Inches(2))
            tf = txBox.text_frame
            #tf.text = "This is text inside a textbox"
            #print dir(tf)
            tf.auto_size=True
            tf.fit_text=True
            tf.word_wrap=True
            p = tf.paragraphs[0]
            run = p.add_run()
            run.text = "Analyst POV : " 
            font = run.font
            font.size = Pt(10)
            font.bold = False
        if kwargs is not None:
            if kwargs.get('source_link'): 
                txBox = slide.shapes.add_textbox(Inches(1), Inches(6.85), Inches(11.5), Inches(2))
                tf = txBox.text_frame
                tf.auto_size=True
                tf.fit_text=True
                tf.word_wrap=True
                p = tf.paragraphs[0]
                p.alignment = PP_ALIGN.RIGHT
                run = p.add_run()
                run.font.color.rgb = RGBColor(0, 0, 0)
                run.text = "Source Link"
                hlink = run.hyperlink
                hlink.address = kwargs.get('source_link')
                font = run.font
                font.size = Pt(10)
                font.bold = False
        #print dir(slide.notes_slide._placeholders)
        return slide , shapes
    
    def addDeptSlide(self, prs, department, employees, data_link):
        lavel = 1
        data = self.getLevelData(employees)
        blank_slide_layout = self.prs.slide_layouts[11]
        slide = self.prs.slides.add_slide(blank_slide_layout)
        self.addHeading(slide,"Key People",[Mm(18),Mm(10),Mm(245),Mm(10)], source_link = data_link)
        txBox = slide.shapes.add_textbox(Mm(19), Mm(30), Mm(305), Mm(10))
        tf = txBox.text_frame
        tf.auto_size=True
        tf.fit_text=True
        tf.word_wrap=True
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        run = p.add_run()
        run.text = department.replace('_',' ').upper()
        font = run.font
        font.color.rgb = RGBColor(255, 255, 255)
        fill = txBox.fill
        fill.solid()
        fill.fore_color.rgb = RGBColor(0x01, 0x23, 0x45)
        fill.fore_color.theme_color = MSO_THEME_COLOR.ACCENT_1
        fill.fore_color.brightness = 0.25
        fill.transparency = 0.25
        
        left = Mm(0)
        total_person = len(data)        
        column = 3; rows = 3
        width = Mm(40); height = Mm(20)
        i = 0; k = 0
        for person_dict in data:
            if i == 8  : break
            if "vacant-" in person_dict["fullName"].lower():continue
            if i in range(0,total_person,column) :
                j = 0;
                left1 = left  
            else :
                j += 1;
                left1 += width +  Mm(60)                
            if j == 0 : k += 1    
            if k == 1 and j == 0 : top = Mm(20)
            if k > 1 and j == 0  : top += height + Mm(15)
            person_align = [left1, top, width, height]
            self.addPerson(person_dict, slide, person_align)
            i += 1
  
    def DeptwiseCall(self,ppt_data,ppt_name,data_link,company_name,slide_append_flag):
        data = [dept for dept in self.dept_map if dept in ppt_data.keys()]
        if data:
            try:
                if not slide_append_flag : ppt_name = self.common.topic(self.common.theme_ppt,company_name,ppt_name)
                self.prs = Presentation(ppt_name)
                self.add_title_slide("Key People",ppt_name)
                for dept in data:
                    self.prs = Presentation(ppt_name)
                    root_emp = ppt_data[dept]
                    dept_employees = root_emp['children']
                    self.addDeptSlide(self.prs, dept, dept_employees, data_link)
                    self.prs.save(ppt_name)
            except Exception:
                print "ERROR in People : \n",traceback.format_exc()
        else : ppt_name = ''
        return ppt_name

    def run(self, json_data, func_to_call, ppt_name, prs, company_id, tcsppt_obj, slide_append_flag = False):
        ppt_data = json_data["data"]
        data_link = json_data["data_link"]
        company_name = json_data["company_name"]
        path = "./web/docs/All"
        path = tcsppt_obj.getPathWithID(path, company_id)
        link = self.DeptwiseCall(ppt_data, path + ppt_name+'.pptx', data_link,company_name,slide_append_flag)
        return link

if __name__ == '__main__':
    # with open('ppt.json') as f:
        # profile_data = json.load(f)
    obj = KeyPeople()
    # obj.run('sdsd')