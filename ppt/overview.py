from __future__ import division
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

class ComapanyOverview():
    
    def __init__(self):
        self.theme_ppt ='default.pptx'
        self.path = './web/docs/overview/'

    def slide_shapes(self,layout,**kwargs):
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
                run.text = 'Source Link'
                hlink = run.hyperlink
                hlink.address = kwargs.get('source_link')
                font = run.font
                font.size = Pt(10)
                font.bold = False  
        return slide , shapes
    
    def slide_shapes_1(self,layout, prs):
        slide_layout = prs.slide_layouts[layout]
        slide = prs.slides.add_slide(slide_layout)
        shapes = slide.shapes        
        return slide , shapes

    def deleteSlide(self,prs_path, index):   
        # print "IN DELETE " , prs_path 
        prs = Presentation(prs_path)
        rId = prs.slides._sldIdLst[index].rId
        prs.part.drop_rel(rId)
        del prs.slides._sldIdLst[index]
        prs.save(prs_path)
        
    def add_title_slide(self,title,ppt_name):        
        slides, shapes = self.slide_shapes(4)
        shapes.title.text = title
        self.prs.save(ppt_name+'.pptx')    

    
    def title_style(self, text_frame, title) :              
        p = text_frame.paragraphs[0]
        text_frame.margin_bottom = Inches(0.05)
        text_frame.margin_top = Inches(0.05)
        run = p.add_run()
        run.text = str(title).lstrip()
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
    
    def headingDesign(self, slides, shapes, left_dim, top_dim , width_dim , height_dim , text):
        left = Inches(left_dim)
        top = Inches(top_dim)   
        width = Inches(width_dim)
        height = Inches(height_dim)
        shape = shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
        shape.fill.solid()
        shape.fill.fore_color.theme_color = MSO_THEME_COLOR.ACCENT_1
        text_frame = shape.text_frame
        text_frame.text = text + "\n"
        text_frame.margin_bottom = Inches(0.08)
        text_frame.margin_left = 0
        text_frame.vertical_anchor = MSO_ANCHOR.TOP
        text_frame.word_wrap = False
        text_frame.bold = True
    
    def putImage(self, slides, left_dim, top_dim , height_dim , img_path):
        left = Inches(left_dim)
        top = Inches(top_dim)
        height = Inches( height_dim)
        pic = slides.shapes.add_picture(img_path, left, top, height=height)
    
    # def companyOverview(self, overview_json, ppt_name, data_link, path):
    #     # print "in companyOverview"
    #     # self.deleteSlide(0)
    #     self.add_title_slide("Company Overview", path + ppt_name)
    #     # overview_data = json.loads(overview_json)
    #     overview_data = overview_json
    #     slides, shapes = self.slide_shapes(11, source = data_link)
    #     text_frame = shapes.title.text_frame
    #     # overview_data = json.loads(overview_json)       
    #     data = {k: v for k, v in overview_data['overview'].items() if v}
    #     first_topic=  ['summarized_description', 'description']
    #     second_topic = ['website', 'founded', 'employees', 'headquarter', 'address', 'geographic_presence', 'class']
    #     text_frame = shapes.title.text_frame
    #     self.title_style(text_frame, "Company Overview")
    #     shapes = slides.shapes
    #     #Overview Header
    #     self.headingDesign(slides, shapes, left_dim = 0.6, top_dim = 1.5, width_dim = 5.5, height_dim = 0.35, text = "Overview")
    #     #key Facts Header
    #     self.headingDesign(slides, shapes, left_dim = 6.2, top_dim = 1.5, width_dim = 6.9, height_dim = 0.35, text = "Key Facts")
    #     rows = len(set(first_topic) & set(data.keys()))
    #     total_number_of_words = 0
    #     if rows:
    #         prev_height = 0
    #         for topic in first_topic:
    #             if topic in data.keys() and data[topic]:
    #                 total_number_of_words += len(data[topic].split())
    #                 break
    #         for topic in first_topic:
    #             if topic in data.keys() and data[topic]:
    #                 left = Inches(0.6)
    #                 top = Inches(1.9 + prev_height)
    #                 width = Inches(5.5)
    #                 shape_height = (len(data[topic].split())/total_number_of_words) * 4.5
    #                 height = Inches(shape_height)
    #                 shape = shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, height)
    #                 shape.fill.solid()
    #                 shape.fill.fore_color.theme_color = MSO_THEME_COLOR.ACCENT_1
    #                 shape.fill.fore_color.brightness = 0.80
    #                 txt_box = slides.shapes.add_textbox(left, top , width, height)
    #                 shape.line.color.rgb = RGBColor(0, 0, 0)
    #                 prev_height += shape_height
    #                 text_frame = txt_box.text_frame
    #                 text_frame.text = "\n" + str(data[topic].encode("utf-8"))
    #                 paragraph = text_frame.paragraphs[0]
    #                 paragraph.font.size = Pt(12)
    #                 paragraph.font.color.rgb = RGBColor(0, 0, 0)
    #                 paragraph.alignment = PP_ALIGN.JUSTIFY
    #                 paragraph.font.bold = False
    #                 text_frame.word_wrap = True
    #                 break
    #     rows = len(set(data.keys()) & set(second_topic))
    #     if rows:
    #         prev_height = 0
    #         for topic in second_topic:
    #             if topic in data.keys():
    #                 left = Inches(6.2)
    #                 top = Inches(1.9 + prev_height)
    #                 if topic == "website":
    #                     height = Inches(0.5)
    #                 elif topic == "geographic_presence":
    #                     height = Inches(1.5)
    #                 else:
    #                     height = Inches(2.5/(rows-2))
    #                 width = Inches(1.5)
    #                 shape = shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, height)
    #                 shape.fill.solid()
    #                 shape.fill.fore_color.theme_color = MSO_THEME_COLOR.ACCENT_1
    #                 shape.fill.fore_color.brightness = 0.80
    #                 shape.line.color.rgb = RGBColor(1, 1, 1)                    
    #                 shape.line.color.rgb = RGBColor(0, 0, 0)
    #                 text_frame = shape.text_frame
    #                 text_frame.text = str(topic).replace("_"," ").title()
    #                 paragraph = text_frame.paragraphs[0]
    #                 paragraph.font.size = Pt(13.5)
    #                 paragraph.font.color.rgb = RGBColor(0, 0, 0)
    #                 paragraph.alignment = PP_ALIGN.CENTER
    #                 paragraph.font.bold = False
    #                 text_frame.word_wrap = True
    #                 left = Inches(7.8)
    #                 top = Inches(1.9 + prev_height)
    #                 width = Inches(5.4)
    #                 if topic == "website":
    #                     height = Inches(0.5)
    #                     prev_height += 0.5
    #                 elif topic == "geographic_presence":
    #                     height = Inches(1.5)
    #                     prev_height += 1.5
    #                 else:
    #                     height = Inches(2.5/(rows-2))
    #                     prev_height += (2.5/(rows-2))
    #                 shape = shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, height)
    #                 shape.fill.solid()
    #                 shape.fill.fore_color.theme_color = MSO_THEME_COLOR.ACCENT_1
    #                 shape.fill.fore_color.brightness = 0.80
    #                 shape.line.color.rgb = RGBColor(1, 1, 1)
    #                 shape.line.color.rgb = RGBColor(0, 0, 0)
    #                 text_frame = shape.text_frame
    #                 if isinstance(data[topic], list):
    #                     text_frame.text = " ".join(data[topic])
    #                 else:
    #                     text_frame.text = data[topic]
    #                 paragraph = text_frame.paragraphs[0]
    #                 paragraph.font.color.rgb = RGBColor(0, 0, 0)
    #                 paragraph.alignment = PP_ALIGN.CENTER
    #                 paragraph.font.bold = False
    #                 text_frame.word_wrap = True
    #                 paragraph.font.size = Pt(12.5)
    #     self.putImage(slides, left_dim = 0.9, top_dim = 1.60 , height_dim = 0.5 , img_path = "ppt/overview_style") 
    #     self.putImage(slides, left_dim = 12.5, top_dim = 1.60 , height_dim = 0.5 , img_path = "ppt/overview_style")         
    #     self.prs.save(path + ppt_name+'.pptx')
    #     return path + ppt_name+'.pptx'

    def chunks(self,l, n):
         # For item i in a range that is a length of l,
         for i in range(0, len(l), n):
             # Create an index range for l of n items:
             yield l[i:i+n]
 
    def chunks_by_rows(self, l,max_rows, min_rows):
         chunks=list(self.chunks(l,max_rows))
         if len(chunks)>1 and len(chunks[-1]) < min_rows:
             chunks[-2] = chunks[-2] + chunks[-1]
             chunks.pop()
         return  chunks
        
    def dynamic_data(self,para,limit):
        if len(para) > limit :
            para_list = para.split(".")
            text =""
            if len(para_list) > 1 :
                new_para =""
                para_list_len =[len(sent) for sent in para_list]
                c=0
                index = 0
                for i in para_list_len:
                    c += i
                    if c > limit: break
                    new_para += para_list[index]+" "
                    index +=1
                para = new_para
        return para        
    def companyOverview(self, overview_json, ppt_name, data_link, path):
        # print "in companyOverview"
        overview_data = overview_json      
        data = {k: v for k, v in overview_data['overview'].items() if v}
        first_topic=  ['summarized_description', 'description']
        second_topic = ['website', 'founded', 'employees', 'headquarter', 'address', 'geographic_presence', 'class']
        overview = overview_data.get("overview",{})
        
        first_topic_dictionary=list()
        for i in first_topic:
            if overview.get(i,''):first_topic_dictionary.append(overview.get(i,'')) 
        
        second_topic_dictionary=list()
        for i in second_topic:
            if overview.get(i,''):second_topic_dictionary.append({i:overview.get(i,'')})
        
        subsidiary = overview.get("subsidiary",{})
        subsidiary_row_list=[]
        if subsidiary:
            name,children = subsidiary.get("name",''),subsidiary.get('children',[])
            if children:
                for child in children:
                    name_0,children_0 = child.get("name",''),child.get('children',[])
                    if children_0:
                        for child in children_0:
                            name_1,children_1 = child.get("name",''),child.get('children',[])
                            if children_1:
                                for child in children_1:
                                    if subsidiary_row_list : last = subsidiary_row_list[-1]
                                    else :last =["","",""]
                                    new = [name_0,name_1,child.get("name",'')]
                                    if len([i for i, j in zip(last, new) if i == j]) < 3:subsidiary_row_list.append(new)
                            else : subsidiary_row_list.append([name_0,name_1,""])
                    else : subsidiary_row_list.append([name_0,"",""])
            # else : subsidiary_row_list.append(["","",""])
            
        if subsidiary_row_list or first_topic_dictionary or second_topic_dictionary:
            self.add_title_slide("Company Overview", path + ppt_name)
            
        if first_topic_dictionary or second_topic_dictionary:                
            slides, shapes = self.slide_shapes(11, source_link = data_link)
            text_frame = shapes.title.text_frame
            self.title_style(text_frame, "Company Overview")            
            width_dim1=5.5
            width_dim2=6.54
            left_dim = 0.6
            top_dim = 1.5
            height_dim = 0.35
            if not first_topic_dictionary: width_dim2 =12.3
            if not second_topic_dictionary : width_dim1=12.3
                
            if first_topic_dictionary :
                self.headingDesign(slides,shapes,left_dim,top_dim,width_dim1,height_dim, text = "Overview")
                for text in first_topic_dictionary:
                    left = Inches(left_dim)
                    top = Inches(1.6 + height_dim)
                    width = Inches(width_dim1)                    
                    height = Inches(4.5)
                    if text:
                        limit = 1200
                        new_text = self.dynamic_data(str(text.encode("utf-8")),limit)
                        shape = shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, height)
                        shape.fill.solid()
                        shape.fill.fore_color.theme_color = MSO_THEME_COLOR.ACCENT_1
                        shape.fill.fore_color.brightness = 0.80
                        txt_box = slides.shapes.add_textbox(left, top , width, height)
                        shape.line.color.rgb = RGBColor(0, 0, 0)
                        # prev_height += shape_height
                        text_frame = txt_box.text_frame
                        text_frame.text = "\n" + new_text
                        paragraph = text_frame.paragraphs[0]
                        paragraph.font.size = Pt(12)
                        paragraph.font.color.rgb = RGBColor(0, 0, 0)
                        paragraph.alignment = PP_ALIGN.JUSTIFY
                        paragraph.font.bold = False
                        text_frame.word_wrap = True
                        left = left_dim + width_dim1 + 0.2
                        break
            
            if  second_topic_dictionary :
                if not first_topic_dictionary:
                    left = left_dim
                    top = Inches(1.6 + height_dim)
                    height = Inches(4.5)
                shape = shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left-0.02), top, Inches(width_dim2), height)
                shape.fill.solid()
                shape.fill.fore_color.theme_color = MSO_THEME_COLOR.ACCENT_1
                shape.fill.fore_color.brightness = 0.80
                shape.line.color.rgb = RGBColor(0, 0, 0)
                height = Inches(0.5)
                cols = 2
                total_rows = len(second_topic_dictionary)+1
                table = shapes.add_table(total_rows, cols, Inches(left), Inches(top_dim), Inches(width_dim2-0.04), Inches(0.5)).table
                if not first_topic_dictionary:
                    table.columns[0].width = Inches(5)
                    table.columns[1].width = Inches(7.25)
                else:
                    table.columns[0].width = Inches(2)
                    table.columns[1].width = Inches(4.5)
                
                for j in range(2):
                    cell = table.rows[0].cells[j]
                    cell.fill.background()                    
                for i , d in  enumerate(second_topic_dictionary):
                    i +=1
                    for c in range (0,2):
                        cell = table.rows[i].cells[c]
                        paragraph = cell.text_frame.paragraphs[0]
                        if c == 0 :
                            values = str(d.keys()[0]).replace("_"," ").title()
                            paragraph.font.size = Pt(13.5)
                            paragraph.font.color.rgb = RGBColor(0, 0, 0)
                        else :
                            values = d.values()[0]
                            paragraph.font.color.rgb = RGBColor(0, 0, 0)
                            paragraph.font.size = Pt(12.5)
                            
                        paragraph.alignment = PP_ALIGN.CENTER
                        text_frame.word_wrap = True
                        if isinstance(values, list):table.cell(i, c).text = " ".join(values)
                        elif isinstance(values, str) or isinstance(values, unicode): table.cell(i, c).text = str(values.encode('utf-8'))
                        else: table.cell(i, c).text = str(values)
                                
                self.headingDesign(slides, shapes, left, top_dim, width_dim2, height_dim = 0.35, text = "Key Facts")
                
            self.putImage(slides, left_dim = 0.9, top_dim = 1.60 , height_dim = 0.5 , img_path = "ppt/overview_style") 
            self.putImage(slides, left_dim = 12.5, top_dim = 1.60 , height_dim = 0.5 , img_path = "ppt/overview_style")         
        
        if subsidiary_row_list:
            # print subsidiary_row_list            
            slide_list = self.chunks_by_rows(subsidiary_row_list,15,5)
            for subsidiary_row_list in slide_list:
                if slide_list.index(subsidiary_row_list) == 2 :break
                slides, shapes = self.slide_shapes(11, source_link = data_link)
                text_frame = shapes.title.text_frame
                self.title_style(text_frame, "Company Overview")
                cols = 3
                total_rows = len(subsidiary_row_list)+1
                left = Inches(0.5)
                top = Inches(1.4)
                width = Inches(12.5)
                height = Inches(0.2)  
                table = shapes.add_table(total_rows, cols, left, top, width, height).table    
                table.columns[0].width = Inches(4)
                table.columns[1].width = Inches(4)
                table.columns[2].width = Inches(4.5)
                
                cell = table.rows[0].cells[0]
                paragraph = cell.text_frame.paragraphs[0]
                paragraph.font.size = Pt(12)
                table.cell(0, 0).text = "SUBSIDIARY"
                for value in subsidiary_row_list:
                    for c in range (0,3):
                        index = subsidiary_row_list.index(value)
                        line = index +1
                        cell = table.rows[line].cells[c]
                        paragraph = cell.text_frame.paragraphs[0]
                        paragraph.font.size = Pt(10)
                        paragraph.alignment = PP_ALIGN.JUSTIFY
                        paragraph.level = 1
                        if value[c] != subsidiary_row_list[index-1][c]: table.cell(line, c).text = value[c].encode('utf-8')
        self.prs.save(path + ppt_name+'.pptx')
        return path + ppt_name+'.pptx'
    
    def topic(self,prs_path,company_name, save_ppt_path):
        prs = Presentation(prs_path)
        data = company_name
        slides, shapes= self.slide_shapes_1(0, prs)
        shapes.title.text = data.title()
        prs.save(save_ppt_path)
        return save_ppt_path

    def main(self,json_data, function_name,ppt_name, prs, company_id,tcsppt_obj, save_in_other = False):
        self.save_in_other = save_in_other
        company_name = json_data["company_name"]
        ppt_data = json_data["data"]
        data_link = json_data["data_link"]
        path = tcsppt_obj.getPathWithID(self.path, company_id)
        if save_in_other:
            path = './web/docs/All/'
            path = tcsppt_obj.getPathWithID(path, company_id)
        else:
            prs = self.topic("./ppt/default.pptx",company_name, path + ppt_name + ".pptx")      
        self.prs = Presentation(prs)
        link = self.companyOverview(ppt_data, ppt_name, data_link, path)
        if not save_in_other:
            self.deleteSlide(link, 0)
        return link
    

if __name__ == '__main__':
    with open('overview.json') as json_data:
        overview_data = json.load(json_data)
        overview_json = json.dumps(overview_data) 
        print ComapanyOverview().main(overview_json, "overview")
    
        
    
