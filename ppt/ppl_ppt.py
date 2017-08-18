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
import collections

class KeyPeople(object):
    def __init__(self):       
        self.font = 'Calibri'
        self.level = 1
        self.default_image = './web/images/icon-person1.png'
        self.path = './web/docs/key_people/'
        self.pptx_layout = ""
        self.dept_map = collections.OrderedDict()
        with open("ppt/department.json") as f:
            self.dept_map = json.load(f,object_pairs_hook = collections.OrderedDict)
        # self.dept_map = json.load(open('ppt/department.json'), object_pairs_hook = collections.OrderedDict)

        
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
            # print "ERROR in Image Download : \n",traceback.format_exc()
        return image_path
    
    def createFolders(self):
        cwd = os.getcwd()
        self.image_directory = './ppt/key_ppl_images'
        if not os.path.exists(self.image_directory):
            os.makedirs(self.image_directory)
     
        
    def saveFile(self,prs, ppt_name):        
        # file_path = self.directory + '/' + self.profile_data["info"]["profile"]["name"] + '.pptx'
        link = self.path + ppt_name+'.pptx'
        prs.save(link)
        return link
    
    def addImage(self, slide, dimensions, img_path):
        if img_path:
            self.createFolders();
            img_path = self.downloadImage(img_path)
            url = ""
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
                run.text = kwargs.get('source_link')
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
        
   
    def addLine(self, slide, dimensions):
        left = dimensions[0]
        top = dimensions[1]
        width = dimensions[2]
        height = dimensions[3]
        shape = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, left, top, width, height)
        # line = shape.line
        # line.color.rgb = RGBColor(255, 255, 255)
        # line.width = Pt(2.0)
                
    def drawRect(self, slide, dimensions):
        shapes = slide.shapes
        
        left = dimensions[0]
        top = dimensions[1]
        width = dimensions[2]
        height = dimensions[3]
        shape = shapes.add_shape(
            MSO_SHAPE.RECTANGLE,left, top, width, height
        )
        return shape
    
    def mainRect(self, slide):
        rect_width = 300
        shape = self.drawRect(slide, [Mm(18), Mm(30), Mm(rect_width), Mm(130)])
        shape.line.color.rgb = RGBColor(235, 231, 228)
        shape.line.width = 0
        shape.fill.solid()
        shape.fill.fore_color.rgb = RGBColor(235, 231, 228)
        
    def secRect(self, slide):
        rect_width = 300
        shape = self.drawRect(slide, [Mm(18), Mm(90), Mm(rect_width), Mm(80)])
        shape.line.color.rgb = RGBColor(235, 231, 228)
        shape.line.width = Pt(1)
        shape.fill.solid()
        shape.fill.fore_color.rgb = RGBColor(255, 255, 255)
    
    def personConector(self, slide, dimensions):
        line = slide.shapes.add_shape(
                MSO_SHAPE.RIGHT_ARROW, dimensions[0], dimensions[1], dimensions[2], dimensions[3] )
        # line.begin_connect(shape, 1)
        # line.end_connect(shape, 0)
        
    def addPerson(self, data, slide, dimensions, flag = False):
        
        # print "in",dimensions
        left = dimensions[0] 
        top = dimensions[1] 
        width = dimensions[2] 
        height = dimensions[3]
        # print "left1",left
        name_position = [left +Mm(55), top + Mm(20), width+Mm(20),height]
        # print "left2",left
        designation_position = [left + Mm(50), top + Mm(32), width + Mm(20), height]
        image_position = [left + Mm(21), top + Mm(30) , width - Mm(9), height + Mm(7)]
        
        textbox = self.addName(slide, name_position, data["fullName"])
        self.addPosition(slide, designation_position, data["title"], textbox)
        top = dimensions[1] + Mm(30)
        height = dimensions[3] + Mm(15)
        if not flag:
            self.addImage(slide, image_position, data["image_url"])
            
        # print tf
        # self.addLine(slide,[Mm(65),Mm(35),Mm(80+30),Mm(35)])
    def createPerNode(self, top, slide, sub_lev_data, flag = True):
        left = Mm(20)
        if len(sub_lev_data) == 4:
            left = Mm(30)
        if len(sub_lev_data) == 3:
            left = Mm(50)
        if len(sub_lev_data) == 2:
            left = Mm(90)
        if len(sub_lev_data) == 1:
            left = Mm(120)
        for person in sub_lev_data:    
            person_align = [left,top,Mm(70),Mm(10)]    
            self.addPerson(person, slide, person_align, False)
            left = left + Mm(55)
        
    def createLevel(self, slide, sub_lev_data, level, top = 0 ):
        if sub_lev_data:
            if level == 1:
                self.mainRect(slide)
                self.secRect(slide)
                self.createPerNode(Mm(25), slide, sub_lev_data)
            elif level == 2:
                sub_lev = sub_lev_data[:5]
                self.createPerNode(Mm(85), slide, sub_lev)
                # sub_lev = sub_lev_data[5:]
                # if sub_lev:
                #     self.createPerNode(Mm(140), slide, sub_lev)
            else:
                self.createPerNode(top, slide, sub_lev_data)
                            
    def chunks(self, l, n):
        for i in range(0, len(l), n):
            yield l[i:i+n]            
    
    def getAllChilds(self, data, all_data, cnt = 1):
        # all_data = []
        cnt = 1
        for row in data:
            d  = row["children"]
            if d:
                all_data.extend(row["children"])
                self.getAllChilds(d, all_data, cnt)
            else:
                all_data.append(row)
        return all_data
    
    def createPpt(self, prs, data, data_link):
        # Only for level one         
        lavel = 1
        data = self.getLevelData(data)
        # print "all data",data
        
        all_childs = self.getAllChilds(data, [])
        all_childs = {v['fullName']:v for v in all_childs}.values()
        self.flatten_data = []
        self.getJson(data)
        all_data = [d for d in self.flatten_data if d['children']]
        
        lev_data_arr = list(self.chunks(data, 5))
        lev_data_sub_arr = list(self.chunks(all_childs, 5))
       
        if lev_data_arr and lev_data_sub_arr:
           
            if len(all_data) > 0:
                lev_len = len(lev_data_arr)
                lev_sub_len = len(lev_data_sub_arr)
                # print "len",lev_len,"fdf",lev_sub_len
                if lev_len == lev_sub_len:
                    cnt = 0
                    for lev_data in lev_data_arr:
                        blank_slide_layout = prs.slide_layouts[11]
                        slide = prs.slides.add_slide(blank_slide_layout)
                        self.addHeading(slide,"Key People",[Mm(18),Mm(10),Mm(245),Mm(10)], source = data_link)
                        self.createLevel(slide, lev_data, 1)
                        if lev_data_sub_arr[cnt]:
                            self.createLevel(slide, lev_data_sub_arr[cnt], 2)
                        cnt = cnt + 1
                elif lev_len > lev_sub_len:
                    for lev_data in lev_data_arr:
                        blank_slide_layout = prs.slide_layouts[11]
                        slide = prs.slides.add_slide(blank_slide_layout)
                        self.addHeading(slide,"Key People",[Mm(18),Mm(10),Mm(245),Mm(10)], source = data_link)
                        self.createLevel(slide, lev_data, 1)
                        self.createLevel(slide, lev_data_sub_arr[0], 2)   
                elif lev_len < lev_sub_len: 
                     for lev_data in lev_data_sub_arr:
                        blank_slide_layout = prs.slide_layouts[11]
                        slide = prs.slides.add_slide(blank_slide_layout)
                        self.addHeading(slide,"Key People",[Mm(18),Mm(10),Mm(245),Mm(10)], source = data_link)
                        self.createLevel(slide, lev_data_arr[0], 1)
                        self.createLevel(slide, lev_data, 2)
            else:
                
                cnt = 0
                top = [Mm(25),Mm(85),Mm(140)]
                for lev_data in lev_data_arr:
                    if cnt == 0:
                        blank_slide_layout = prs.slide_layouts[11]
                        slide = prs.slides.add_slide(blank_slide_layout)
                        self.addHeading(slide,"Key People",[Mm(18),Mm(10),Mm(245),Mm(10)], source = data_link)
                        self.mainRect(slide)
                    self.createLevel(slide, lev_data, 3, top[cnt])
                    if cnt == 2:
                        cnt=0
                    cnt = cnt +1   
    
    def createStagePpt(self, prs, data, data_link):
        try:
            self.flatten_data = []
            self.getJson(data)
            all_data = [d for d in self.flatten_data if d['children']]
            all_level = list(self.chunks(all_data, 4))
            
            
            for all_level_data in all_level:
                left = Mm(20)
                blank_slide_layout = prs.slide_layouts[11]
                slide = prs.slides.add_slide(blank_slide_layout)
                self.addHeading(slide,"Key People",[Mm(20),Mm(10),Mm(245),Mm(10)], source = data_link)
                self.mainRect(slide)
                rect_width = Mm(100)
                rect_width = 3
                if len(all_level_data) == 4:
                    left = Mm(30)
                if len(all_level_data) == 3:
                    left = Mm(50)
                if len(all_level_data) == 2:
                    left = Mm(90)
                if len(all_level_data) == 1:
                    left = Mm(120)
                cnt = 0    
                for lev_data in all_level_data:
                    top = Mm(30)
                    len_child = len(lev_data["children"])
                    shape = self.drawRect(slide, [(left), Mm(40), Mm(rect_width), Mm(len_child * 30 + 10)])    
                    person_align = [left,top,Mm(70),Mm(10)]
                    self.addPersonForStage(lev_data, slide, person_align, True)
                    self.personConector(slide, [(left+Mm(3)), (top + Mm(10)), Mm(5), Mm(10)])
                    top = top + Mm(30)
                    
                    
                    self.createPerNodeForStage(top,left, slide, lev_data["children"])
                    left = left + Mm(67)
                    if cnt == 0:
                        # print "in cnt"
                        cnt = cnt + 1
        except Exception:
            print "ERROR in createStagePpt", traceback.format_exc()
    
    def getJson(self, org_chart_data):
        for each in org_chart_data:
            if "reportsToId" not in each:
                each["reportsToId"] = None
            self.flatten_data.append(each)
            if each["children"]:
                self.getJson( each["children"])
    
    
   
        
    def addPersonForStage(self, data, slide, dimensions, flag = True):
        
        # print "in",dimensions
        left = dimensions[0] + Mm(5)
        top = dimensions[1] + Mm(7)
        width = dimensions[2] 
        height = dimensions[3]
       
        self.addName(slide, dimensions, data["fullName"])
        self.addPosition(slide, [(left - Mm(1)),top,(width - Mm(10)),height], data["title"])
        top = dimensions[1] + Mm(30)
        height = dimensions[3] + Mm(15)
        if not flag:
            self.addImage(slide, [(left +Mm(20) ),top,(width-Mm(50)),height], data["image_url"])
            
        # print tf
        # self.addLine(slide,[Mm(65),Mm(35),Mm(80+30),Mm(35)])    
    
    def createPerNodeForStage(self, top, left, slide, sub_lev_data, flag = True):
        connector_left = Mm(8)
        for person in sub_lev_data:
            person_align = [left,top,Mm(70),Mm(10)]
            self.personConector(slide, [(left+Mm(3)), (top + Mm(10)), Mm(5), Mm(10)])
            self.addPersonForStage(person, slide, person_align, True)
            connector_left = left - Mm(65)
            top = top + Mm(30)
               
    def getLevelData(self, data):
        lev_data = []
        for row in data:
            lev_data.append(row)
        return lev_data
    
    def deleteSlide(self,prs_path, index):   
        prs = Presentation(prs_path)
        rId = prs.slides._sldIdLst[index].rId
        prs.part.drop_rel(rId)
        del prs.slides._sldIdLst[index]
        prs.save(prs_path)
    
    def slide_shapes_1(self,layout, prs):
        slide_layout = prs.slide_layouts[layout]
        slide = prs.slides.add_slide(slide_layout)
        shapes = slide.shapes
        return slide , shapes
    
    def topic(self,prs_path,company_name, save_ppt_path):
        
        prs = Presentation(prs_path)
        data = company_name
        # print "Topic called :: ", data
        slides, shapes= self.slide_shapes_1(0, prs)
        shapes.title.text = data.title()
        # print prs_path, data
        prs.save(save_ppt_path)
        return save_ppt_path

    def add_title_slide(self,title,ppt_name):        
        slides, shapes = self.slide_shapes(4)
        shapes.title.text = title
        self.prs.save(self.path+ppt_name+'.pptx')    
    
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
                run.text = kwargs.get('source_link')
                hlink = run.hyperlink
                hlink.address = kwargs.get('source_link')
                font = run.font
                font.size = Pt(10)
                font.bold = False
        #print dir(slide.notes_slide._placeholders)
        return slide , shapes
    
    def addDeptSlide(self, prs, department, employees, data_link):
        # Only for level one
        print department 
        lavel = 1
        data = self.getLevelData(employees)
        blank_slide_layout = self.prs.slide_layouts[11]
        slide = self.prs.slides.add_slide(blank_slide_layout)
        self.addHeading(slide,"Key People",[Mm(18),Mm(10),Mm(245),Mm(10)], source = data_link)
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
            # print raw_input(json.dumps(person_dict))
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
            # print "person_align = ",person_align                                              
            i += 1
                   
        
    def DeptwiseCall(self, ):
        pass

    def run(self, data, func_to_call, ppt_name, prs, save_in_other = False):
        print func_to_call, ppt_name, 
        print "\n\ncall to people ppt function ...\n\n"
        if "data" in data:
            self.prs = Presentation(prs)            
            self.add_title_slide("Key People",ppt_name)
            # for dept in data['data'].keys():
            for dept in [dept for dept in self.dept_map if dept in data['data'].keys()]:   
                # if dept != "information_technology":
                #     continue
                root_emp = data["data"][dept]
                dept_employees = root_emp['children']
                data_link = data["data_link"]
                # print root_emp            
                self.save_in_other = save_in_other
                company_name = data["company_name"]
                
                if save_in_other:
                    # print "save_in_other", save_in_other, prs, company_name
                    self.path = './web/docs/All/'
                else:
                    
                    prs = self.topic("./ppt/default.pptx",company_name, self.path + ppt_name + ".pptx")      
    
                # root_emp = json.loads(root_emp)
                # self.createPpt(self.prs, root_emp['children'], data_link)
                # self.createStagePpt(self.prs, root_emp['children'], data_link);
                self.addDeptSlide(self.prs, dept, dept_employees, data_link)
                # if dept == "information_technology":
                #     break
    
            link = self.saveFile(self.prs, ppt_name)
            if not save_in_other:
                self.deleteSlide(link, 0)
            # print "\n\npowerpoint created ... \n\n"
            # except Exception, e:
            #     print "Exception in ppt : ", e
            return link

if __name__ == '__main__':
    prs_default = "./ppt/default.pptx"
    with open('ppt/new_ppl_data.json') as f:
        data = json.load(f)
    ppt_name = data['company_name'].split()
    ppt_name = "_".join(ppt_name)
    obj = KeyPeople()
    obj.run(data, "key_people", ppt_name, prs_default)
    
    
    
    
    
    
    
    
    
    
    
#----------------------------
           
            # person_align = [
            #     
            #     [Mm(30),Mm(25),Mm(70),Mm(10)],
            #     [Mm(100),Mm(25),Mm(70),Mm(10)],
            #     [Mm(170),Mm(25),Mm(70),Mm(10)],
            #     [Mm(0),Mm(85),Mm(70),Mm(10)],
            #     [Mm(75),Mm(85),Mm(70),Mm(10)],
            #     [Mm(140),Mm(85),Mm(70),Mm(10)],
            #     [Mm(210),Mm(85),Mm(70),Mm(10)],
            #     [Mm(0),Mm(140),Mm(70),Mm(10)],
            #     [Mm(70),Mm(140),Mm(70),Mm(10)],
            #     [Mm(140),Mm(140),Mm(70),Mm(10)],
            #     [Mm(210),Mm(140),Mm(70),Mm(10)],
            # ]
        
            # root_emp = [{"reportsToId": "null", "title": "", "id": 1, "email": "", "contact": "", "image_url": "images/company1.jpg", "address": "", "department": "", "table": 'false', "fullName": "Honeywell", "children": [{"reportsToId": 1, "title": "Senior VP, Engineering, Operations & IT", "id": 585672, "children": [{"reportsToId": 585672, "title": "Chief Information Officer (Corporate)", "id": 585664, "children": [{"reportsToId": 585664, "title": "Vice President, Global Architecture (IT Services)", "id": 224826, "children": [{"reportsToId": 224826, "title": "Director, Global IT Services", "id": 266679, "children": [], "contact": "", "image_url": "https://cdn1.aws.discoverydb.com/P/png/a/3/9/1/d/6a4c85.png", "address": "1034 E Ash Street, Springfield, Illinois, United States", "department": "Information Technology", "fullName": "Chris Oehlerking", "email": "chris.oehlerking@honeywell.com"}, {"reportsToId": 224826, "title": "Director, Architecture Strategy & Planning", "id": 224827, "children": [], "contact": "(973) 455-3256", "image_url": "https://cdn1.aws.discoverydb.com/P/png/d/0/5/d/3/95cade.png", "address": "101 Columbia Road, Morristown, New Jersey, United States", "department": "Information Technology", "fullName": "Peter Drivas", "email": "peter.drivas@honeywell.com"}], "contact": "(973) 455-3168", "image_url": "https://cdn1.aws.discoverydb.com/P/png/7/7/a/2/c/f2dcbc.png", "address": "101 Columbia Road, Morristown, New Jersey, United States", "department": "Information Technology", "fullName": "Jeffrey French", "email": "jeffrey.french@honeywell.com"}, {"reportsToId": 585664, "title": "Vice President, Information Technology", "id": 171434, "children": [], "contact": "(973) 455-3187", "image_url": "https://cdn1.aws.discoverydb.com/P/png/c/5/9/d/c/58f115.png", "address": "101 Columbia Road, Morristown, New Jersey, United States", "department": "Information Technology", "fullName": "Brian Schultz", "email": "brian.schultz@honeywell.com"}, {"reportsToId": 585664, "title": "Vice President, Enterprise Architecture & IoT Platform", "id": 748518, "children": [], "contact": "(973) 455-6917", "image_url": "https://cdn1.aws.discoverydb.com/P/png/f/a/7/2/f/6f91c2.png", "address": "101 Columbia Road, Morristown, New Jersey, United States", "department": "Information Technology", "fullName": "Nilesh (Neil) Desai", "email": "neil.desai@honeywell.com"}], "contact": "(480) 420-5246", "image_url": "https://cdn1.aws.discoverydb.com/P/png/b/1/4/6/0/4745dd.png", "address": "111 S 34th Street, Phoenix, Arizona, United States", "department": "Information Technology", "fullName": "Peter Rossiter", "email": "peter.rossiter@honeywell.com"}, {"reportsToId": 585672, "title": "Vice President, Procurement Transformation", "id": 229352, "children": [{"reportsToId": 229352, "title": "Senior Director, IT Procurement", "id": 806254, "children": [], "contact": "(480) 592-7980", "image_url": "https://cdn1.aws.discoverydb.com/P/png/b/9/5/e/8/357bc2.png", "address": "111 S 34th Street, Phoenix, Arizona, United States", "department": "Information Technology", "fullName": "Brian Chernauskas", "email": "brian.chernauskas@honeywell.com"}], "contact": "(480) 592-1705", "image_url": "https://cdn1.aws.discoverydb.com/P/png/5/3/a/d/2/6c59a9.png", "address": "111 S 34th Street, Phoenix, Arizona, United States", "department": "Information Technology", "fullName": "Leslie Ivanchan", "email": "leslie.ivanchan@honeywell.com"}, {"reportsToId": 585672, "title": "Vice President & Chief Security Officer", "id": 760846, "children": [{"reportsToId": 760846, "title": "Director, Global Security", "id": 768951, "children": [], "contact": "", "image_url": "https://cdn1.aws.discoverydb.com/P/png/2/1/2/9/d/d39c21.png", "address": "Domaniewska 39B, Warszawa, mazowieckie, Poland", "department": "Information Technology", "fullName": "Magdalena Skorupa", "email": "magdalena.skorupa@honeywell.com"}], "contact": "", "image_url": "https://cdn1.aws.discoverydb.com/P/png/e/0/4/7/4/24b185.png", "address": "111 S 34th Street, Phoenix, Arizona, United States", "department": "Information Technology", "fullName": "Shaun Marion", "email": "shaun.marion@honeywell.com"}], "contact": "(973) 455-6672", "image_url": "https://cdn1.aws.discoverydb.com/P/png/7/6/1/1/3/51af3d.png", "address": "101 Columbia Road, Morristown, New Jersey, United States", "department": "Information Technology", "fullName": "Krishna Mikkilineni", "email": "krishna.mikkilineni@honeywell.com"}, {"reportsToId": 1, "title": "Director, Information Technology", "id": 838249, "children": [{"reportsToId": 838249, "title": "Supervisor, Telecom", "id": 838192, "children": [], "contact": "(631) 692-1742", "image_url": "https://cdn1.aws.discoverydb.com/P/png/6/d/3/f/5/3182b2.png", "address": "2 Corporate Center Drive, Melville, New York, United States", "department": "Information Technology", "fullName": "Lisa Lynch", "email": "lisa.lynch@honeywell.com"}, {"reportsToId": 838249, "title": "Senior Telecom Analyst", "id": 838190, "children": [], "contact": "(516) 577-4107", "image_url": "https://cdn1.aws.discoverydb.com/P/png/d/a/3/1/d/7e467c.png", "address": "2 Corporate Center Drive, Melville, New York, United States", "department": "Information Technology", "fullName": "John Davis", "email": "john.davis@honeywell.com"}], "contact": "(763) 954-5494", "image_url": "https://cdn1.aws.discoverydb.com/P/png/e/f/4/5/f/2ecacf.png", "address": "7550 Meridian Circle N, Maple Grove, Minnesota, United States", "department": "Information Technology", "fullName": "Rick DeSchepper", "email": "rick.deschepper@honeywell.com"}, {"reportsToId": 1, "title": "Manager, Systems Support", "id": 296033, "children": [{"reportsToId": 296033, "title": "Technical Support Analyst", "id": 610630, "children": [], "contact": "(919) 250-5777", "image_url": "https://cdn1.aws.discoverydb.com/P/png/9/c/b/7/3/1e9715.png", "address": "208 S Rogers Lane, Raleigh, North Carolina, United States", "department": "Information Technology", "fullName": "Brian McCuiston", "email": "brian.mccuiston@honeywell.com"}, {"reportsToId": 296033, "title": "System Support Analyst", "id": 610629, "children": [], "contact": "(919) 745-3528", "image_url": "https://cdn1.aws.discoverydb.com/P/png/a/3/c/b/2/56c865.png", "address": "208 S Rogers Lane, Raleigh, North Carolina, United States", "department": "Information Technology", "fullName": "Christopher Wentzell", "email": "christopher.wentzell@honeywell.com"}], "contact": "(919) 250-5790", "image_url": "https://cdn1.aws.discoverydb.com/P/png/6/5/5/6/4/6f5ed9.png", "address": "208 S Rogers Lane, Raleigh, North Carolina, United States", "department": "Information Technology", "fullName": "Roberto Kraemer", "email": "roberto.kraemer@honeywell.com"}]}]