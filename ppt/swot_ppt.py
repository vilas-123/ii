from pptx import Presentation
from pptx.chart.data import ChartData
from pptx.enum.chart import XL_CHART_TYPE,XL_LABEL_POSITION,XL_LEGEND_POSITION,XL_TICK_MARK
from pptx.enum.text import PP_ALIGN,MSO_ANCHOR, MSO_AUTO_SIZE
from pptx.enum.shapes import MSO_SHAPE,PP_PLACEHOLDER
from pptx.util import Inches,Pt
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_THEME_COLOR
import math
import json
import os
from ppt.common import Common

class Swot_Ppt(object):   
    def __init__(self):
        self.title = 'SWOT Analysis'
        self.common = Common()
        
    def swot_bullet_style1(self,text_frame,title,font_size,k) :
        p = text_frame.add_paragraph()
        p = text_frame.paragraphs[k]
        run = p.add_run()
        run.text = str(title.encode('utf-8')).lstrip()
        font = run.font
        run.font.color.rgb = RGBColor(255, 255, 255)
        font.size = Pt(font_size)
        font.bold = False 
        font.italic  = False
        font.underline = False
        p.alignment = PP_ALIGN.JUSTIFY
        text_frame.margin_bottom = Inches(0.08)
        
    def swot_bullet_style2(self,text_frame,title,font_size,k) :
        p = text_frame.add_paragraph()
        p = text_frame.paragraphs[k]
        run = p.add_run()
        run.text = title.lstrip()
        font = run.font
        run.font.color.rgb = RGBColor(255, 255, 255)
        #font.name = self.font_name
        font.size = Pt(font_size)
        font.bold = False 
        font.italic  = False
        font.underline = False
        p.alignment = PP_ALIGN.JUSTIFY
        p.level = 1

    def swot_circle_style(self,text_frame,title) :              
        p = text_frame.paragraphs[0]
        run = p.add_run()
        run.text = title
        font = run.font
        run.font.color.rgb = RGBColor(255, 255, 255) 
        font.size = Pt(35)
        font.bold = True 
        font.italic  = False
        font.underline = False
        p.alignment = PP_ALIGN.CENTER
        #p.level = 1
        p.line_spacing = 2
        p.space_after = 2
        p.space_before = 2
        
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
        
    def add_title_slide(self,title,ppt_name):        
        slides, shapes = self.slide_shapes(4)
        shapes.title.text = title
        self.prs.save(ppt_name)   
 
    def swot_analysis(self,swot_json, ppt_name, data_link,company_name,slide_append_flag):
        if swot_json:            
            swot_data = swot_json       
            data = {k: v for k, v in swot_data['swot'].items() if v}       
            dt =["strengths_summarized", "weaknesses_summarized","opportunities_summarized","threats_summarized"]
            # dt = [x for x in dt if x in data.keys()]            
            if dt:
                try :
                    if not slide_append_flag : ppt_name = self.common.topic(self.common.theme_ppt,company_name,ppt_name)
                    self.prs = Presentation(ppt_name)                
                    self.add_title_slide(self.title,ppt_name)
                    i=0
                    size=[]
                    for n in range(4):
                        s  = [[d.get('Title',''),d.get('Description','')]for d in data.get(dt[i],{})]
                        count=0
                        for element in s:
                            count += len(element[0]) + len(element[1])
                        size.append(count)           
                        i += 1
            
                    font_size1, font_size2 = 9,7
                    if  max(size) < 1000 : font_size1, font_size2 = 10,8
                    if  max(size) in range(601,800) : font_size1, font_size2 = 11,9
                    if  max(size) in range(401,601) : font_size1, font_size2 = 12,10
                    if  max(size) < 401 : font_size1, font_size2 = 14,12   
                    
                    slides, shapes = self.slide_shapes(11,source_link = data_link)    
                    shapes.title.text = self.title     
                    i=0
                    for n in range(4):
                        s  = [[d.get('Title',''),d.get('Description','')]for d in data.get(dt[i],{})]
                        width, height = Inches(6.1),Inches(2.7)
                        left,top = Inches(0.5), Inches(1.4)
                        if n==1 : left += width +  Inches(0.06)
                        if n==2 : top += height +  Inches(0.05)
                        if n==3 :
                            top += height +  Inches(0.05);
                            left += width +  Inches(0.06)
                        box = shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, height) 
                        shift = Inches(1.2)
                        left1 = left
                        if n==1 or n==3 : left1 = left + shift
                        txBox = slides.shapes.add_textbox(left1, top, width - shift, height)
                        tf = txBox.text_frame
                        tf.word_wrap = True
                        if font_size1==9 and font_size2==7: content_flag =True
                        else: content_flag = False                
                        content_length = 0
        
                        k = 0
                        l = 0
                        top1 = top
                        for element in s:
                            if content_flag:
                                content_length += len(element[0])+ len(element[1])
                                if content_length > 1800 :break
                            self.swot_bullet_style1(tf,element[0],font_size1,l)
                            self.swot_bullet_style2(tf,element[1].rstrip('\n'),font_size2,l+1)
                            k += 1
                            l += 2                               
                           
                        fill = box.fill
                        fill.solid()
                        if i == 0 : fill.fore_color.rgb = RGBColor(128,128,128)
                        if i == 1 : fill.fore_color.rgb = RGBColor(65,105,225)
                        if i == 2 : fill.fore_color.rgb = RGBColor(210,105,30)
                        if i == 3 : fill.fore_color.rgb = RGBColor(154,205,50)
                        fill.fore_color.brightness = 0.1
                        fill.transparency = 0.25
                        i += 1
                    
                    left = Inches(5.4)
                    top = Inches(2.85)
                    width = Inches(2.5)
                    height = Inches(2.5)
                    center_circle = shapes.add_shape(MSO_SHAPE.OVAL, left, top, width, height)
                    center_circle.fill.background()
                    line = center_circle.line
                    line.color.rgb = RGBColor(255,255,255)
                    line.color.brightness = 0.5  # 50% lighter
                    line.width = Pt(1.5)
                    txt_box = slides.shapes.add_textbox(left, top + Inches(0.4), width, height)            
                    tf= txt_box.text_frame
                    self.swot_circle_style(tf,"S    W\nO    T")
                    self.prs.save(ppt_name)
                except Exception:
                    print "ERROR in SWOT : \n",traceback.format_exc()
            else : ppt_name = ''
        return ppt_name
        
    def main(self,json_data, func_to_call,ppt_name, prs,company_id, tcsppt_obj,slide_append_flag = True):
        ppt_data = json_data["data"]
        data_link = json_data["data_link"]
        company_name = json_data["company_name"]
        path = "./web/docs/All"
        path = tcsppt_obj.getPathWithID(path, company_id)
        link = self.swot_analysis(ppt_data, path + ppt_name+'.pptx', data_link,company_name,slide_append_flag)
        return link

if __name__ == '__main__':
    ppt_name='swot'   
    # with open('swot.json') as json_data:
    #    swot_data = json.load(json_data)
    #    swot_json = json.dumps(swot_data)   
    #    print Swot_Ppt().main(swot_json, ppt_name)
