from pptx import Presentation
from pptx.enum.text import PP_ALIGN,MSO_ANCHOR, MSO_AUTO_SIZE
from pptx.enum.shapes import MSO_SHAPE,PP_PLACEHOLDER
from pptx.util import Inches,Pt
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_THEME_COLOR
import json
import os
import traceback
from pprint import pprint
from ppt.geo import GeographicalMap
import pycountry

class GeographyDesign():
    
    def __init__(self):
        self.theme_ppt ='default.pptx'
        self.geo_obj = GeographicalMap()
        self.path = './web/docs/geographic/'

    def slideShapes(self,layout,**kwargs):
        slide_layout = self.prs.slide_layouts[layout]
        slide = self.prs.slides.add_slide(slide_layout)
        shapes = slide.shapes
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
        return slide , shapes 

    def deleteSlide(self, index):   
        rId = self.prs.slides._sldIdLst[index].rId
        self.prs.part.drop_rel(rId)
        del self.prs.slides._sldIdLst[index]
        
    def addTitleSlide(self,title,ppt_name):        
        slides, shapes = self.slideShapes(4)
        shapes.title.text = title
        self.prs.save(ppt_name+'.pptx')    

    
    def titleStyle(self, text_frame, title) :              
        p = text_frame.paragraphs[0]
        text_frame.margin_bottom = Inches(0.05)
        text_frame.margin_top = Inches(0.05)
        run = p.add_run()
        run.text = title.lstrip()
        font = run.font
        font.name = 'Calibri'
        font.size = Pt(22)
        font.bold = True 
        font.italic  = False
        font.underline = False
        p.alignment = PP_ALIGN.CENTER
        p.level = 1
        p.line_spacing = 1
        p.space_after = 0
        p.space_before = 0
    
    def designRectangle(self,slides, shapes, left_dim, top_dim, width_dim, height_dim, text, font_size):
        left = Inches(left_dim)
        top = Inches(top_dim)
        width = Inches(width_dim)
        height = Inches(height_dim)
        shape = shapes.add_shape(
        MSO_SHAPE.RECTANGLE, left, top, width, height
        )
        shape.fill.solid()
        shape.fill.fore_color.theme_color = MSO_THEME_COLOR.ACCENT_1
        shape.fill.fore_color.brightness = 0.60
        shape.line.color.rgb = RGBColor(1, 1, 1)
        txt_box = slides.shapes.add_textbox(left, top , width, height)
        text_frame = txt_box.text_frame
        text_frame.text = text
        paragraph = text_frame.paragraphs[0]
        # text_frame.auto_size = MSO_AUTO_SIZE.TEXT_TO_FIT_SHAPE
        paragraph.font.color.rgb = RGBColor(0, 0, 0)
        paragraph.font.size = Pt(font_size)
        paragraph.alignment = PP_ALIGN.LEFT
        paragraph.font.bold = True
        text_frame.word_wrap = False

    def addGeographyTable(self, shapes, dict_of_countries, left_dim, top_dim, width_dim, height_dim):
        # print dict_of_countries
        rows = len(dict_of_countries) + 1
        cols = 2
        left = Inches(left_dim)
        top = Inches(top_dim)
        width = Inches(width_dim)
        height = Inches(height_dim)
        table = shapes.add_table(rows, cols, left, top, width, height).table
        table.cell(0, 1).fill.solid()
        table.cell(0, 1).fill.fore_color.rgb = RGBColor(80, 80, 80)
        table.cell(0, 1).text = "\n" + "Presence" + "\n"
        table.cell(0, 0).fill.solid()
        table.cell(0, 0).fill.fore_color.rgb = RGBColor(80, 80, 80)
        table.cell(0, 0).text = "\n" + "Continent Name" + "\n"
        full_name_country_dict = self.getCountryNameList(dict_of_countries)
        cell = table.rows[0].cells[0]
        paragraph = cell.text_frame.paragraphs[0]
        paragraph.font.size = Pt(12)
        paragraph.alignment = PP_ALIGN.CENTER
        paragraph.font.bold = True
        cell.text_frame.word_wrap = True
        cell = table.rows[0].cells[1]
        paragraph = cell.text_frame.paragraphs[0]
        paragraph.font.size = Pt(12)
        paragraph.alignment = PP_ALIGN.CENTER
        paragraph.font.bold = True
        cell.text_frame.word_wrap = True        
        for index, continent_name in enumerate(full_name_country_dict):
        #continent name
            table.cell(index + 1, 0).text = continent_name.title()
            cell = table.rows[index + 1].cells[0]
            paragraph = cell.text_frame.paragraphs[0]
            paragraph.font.size = Pt(10)
            # paragraph.font.color.rgb = RGBColor(1, 1, 1)
            paragraph.alignment = PP_ALIGN.CENTER
        #country name
            table.cell(index + 1, 1).text = ", ".join(full_name_country_dict[continent_name]).title()
            cell = table.rows[index + 1].cells[1]
            paragraph = cell.text_frame.paragraphs[0]
            paragraph.font.size = Pt(10)
            # paragraph.font.color.rgb = RGBColor(1, 1, 1)
            paragraph.alignment = PP_ALIGN.CENTER

        
    def getCountryNameList(self, dict_of_countries):
        full_name_country_dict = {}
        for continent_name in dict_of_countries:
            countries_name_list = []
            for country in pycountry.countries:
                if str(country.alpha_2) in dict_of_countries[continent_name]:
                    countries_name_list.append(country.name)
            full_name_country_dict[continent_name] = countries_name_list
        # print full_name_country_dict
        return full_name_country_dict
    
    def addHeadQuarterTable(self, shapes, data,left_dim, top_dim, width_dim, height_dim):
        rows = 2
        cols = 1
        left = Inches(left_dim)
        top = Inches(top_dim)
        width = Inches(width_dim)
        height = Inches(height_dim)
        table = shapes.add_table(rows, cols, left, top, width, height).table
        table.cell(0, 0).fill.solid()
        table.cell(0, 0).fill.fore_color.rgb = RGBColor(80, 80, 80)
        table.cell(0, 0).text = "Headquarters"
        cell = table.rows[0].cells[0]
        paragraph = cell.text_frame.paragraphs[0]
        paragraph.font.size = Pt(15)
        paragraph.alignment = PP_ALIGN.CENTER
        paragraph.font.bold = True
        table.cell(1, 0).text = "Headquarter in " + data["headquarter"]
        cell = table.rows[1].cells[0]
        paragraph = cell.text_frame.paragraphs[0]
        paragraph.font.size = Pt(15)
        paragraph.alignment = PP_ALIGN.CENTER
        paragraph.font.bold = False

        # table.cell(0, 0).fill.solid()
        # table.cell(0, 0).fill.fore_color.rgb = RGBColor(80, 80, 80)
        # table.cell(0, 0).text = "\n" + "Continent Name" + "\n"
        # full_name_country_dict = self.getCountryNameList(dict_of_countries)
        # cell = table.rows[0].cells[0]
        # paragraph = cell.text_frame.paragraphs[0]
        # paragraph.font.size = Pt(15)
        # paragraph.alignment = PP_ALIGN.CENTER
        # paragraph.font.bold = True
        # cell.text_frame.word_wrap = True
        # cell = table.rows[0].cells[1]
        # paragraph = cell.text_frame.paragraphs[0]
        # paragraph.font.size = Pt(15)
        # paragraph.alignment = PP_ALIGN.CENTER
        # paragraph.font.bold = True
        # cell.text_frame.word_wrap = True  
    
    def grouped_dict(self,data):        
        big_dict={}
        for each in data:
            for k,v in each.items():
                if not big_dict.has_key(k):big_dict.update({k:[v]})
                else:
                    lists = []
                    lists = big_dict.get(k)
                    lists.append(v)
                    big_dict.update({k:lists})
        return big_dict
    
    def grouped_slide_data(self,data):
        matrix=[]
        grouped_slide_data = list()
        limit1 =30
        limit2 = 120
        for key in data:
            for value in data.get(key,list()) : matrix.append({str(key):str(value)})
        if len(matrix) > limit1:
            grouped_slide_data.append(self.grouped_dict([matrix[i]for i in range(0,limit1)]))
            lists = [matrix[i]for i in range(limit1,len(matrix))]
            chunked_list = list(self.chunks(lists,limit2))          
            for each in chunked_list:
                grouped_slide_data.append(self.grouped_dict(each))
        else : grouped_slide_data.append(data)
        return grouped_slide_data
        
    def chunks(self,l, n):
        for i in range(0, len(l), n):
            yield l[i:i + n]
            
    def geographyMap(self,dict_of_countries,ppt_name, data_link, path):
        if "source_link" in dict_of_countries:
            del dict_of_countries["source_link"]
        # print "In Geography"
                       
        self.addTitleSlide("Geographical Presence", path + ppt_name)
        slides_data = self.grouped_slide_data(dict_of_countries)
        i=0
        for each in slides_data :
            dict_of_countries = each
            slides, shapes = self.slideShapes(11, source = data_link)
        
            text_frame = shapes.title.text_frame
            self.titleStyle(text_frame, "Geographical Presence")
            shapes = slides.shapes
            if i > 0:
                # if i == (len(slides_data)-1):
                #     hie = 4.5
                #     count_h = len(each)/2
                #     if count_h < 30 : hie = 1.5
                #     elif count_h < 40 : hie = 2.5
                #     elif count_h < 50 : hie = 3.5
                #     self.addGeographyTable(shapes, dict_of_countries,left_dim = 0.5, top_dim = 1.4, width_dim = 12.4, height_dim = hie)
                # else:
                    self.addGeographyTable(shapes, dict_of_countries,left_dim = 0.5, top_dim = 1.4, width_dim = 12.4, height_dim = 1.5)
            # self.addHeadQuarterTable(shapes, {"headquarter" : "New Delhi, India"},left_dim = 3.2, top_dim = 2, width_dim = 7, height_dim = 0.25)
            
            if i==0:
                self.addGeographyTable(shapes, dict_of_countries,left_dim = 0.5, top_dim = 2.8, width_dim = 5, height_dim = 1.5)
                img_path = path + ppt_name + '.jpeg'
                self.geo_obj.generateMap(dict_of_countries, img_path)
                # slides, shapes = self.slideShapes(11)        
                # text_frame = shapes.title.text_frame
                # self.titleStyle(text_frame, "Geographical Presence")
                # left = Inches(1.5)
                # top = Inches(2)
                # height = Inches(4)
                left, top, height  = Inches(5.6),Inches(2.8),Inches(2.9)
                pic = slides.shapes.add_picture(img_path, left, top, height=height)
            i += 1
        self.prs.save(path + ppt_name+'.pptx')
        return path + ppt_name+'.pptx'
    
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
        
    def main(self,json_data, func_to_call,ppt_name, prs, company_id, tcsppt_obj, save_in_other = False):
        ppt_data = json_data["data"]
        company_name = json_data["company_name"]
        data_link = json_data["data_link"]
        self.save_in_other = save_in_other
        path = tcsppt_obj.getPathWithID(self.path, company_id)
        if save_in_other:
            path = './web/docs/All/'
            path = tcsppt_obj.getPathWithID(path, company_id)
        else:
            prs = self.topic("./ppt/default.pptx" ,company_name, path + ppt_name + ".pptx")
        self.prs = Presentation(prs)
        link = self.geographyMap(ppt_data, ppt_name, data_link, path)
        if not save_in_other:
            self.deleteSlide(link, 0)
            # self.topic(link, company_name)
        return link
        
if __name__ == '__main__':
    with open('geodata.json') as json_data:
        geo_data = json.load(json_data)
        print GeographyDesign().main(geo_data, "geography")