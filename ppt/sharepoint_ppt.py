from pptx import Presentation
from pptx.enum.text import PP_ALIGN,MSO_ANCHOR, MSO_AUTO_SIZE
from pptx.enum.shapes import MSO_SHAPE,PP_PLACEHOLDER
from pptx.util import Inches,Pt
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_THEME_COLOR
from pptx.enum.action import PP_ACTION
import json
import os
import traceback
from pprint import pprint    
from ppt.common import Common    
    
class SharepointPpt(object):
    def __init__(self):
        self.title = 'Sharepoint'
        self.common = Common()
        
    def sharepoint_block (self,txBox,title) :
        text_frame = txBox.text_frame
        text_frame.word_wrap = True
        p = text_frame.add_paragraph()
        p = text_frame.paragraphs[1]
        run = p.add_run()
        run.text = str(title.encode('utf-8')).lstrip()
        font = run.font
        run.font.color.rgb = RGBColor(0, 0, 0)
        font.size = Pt(13)
        font.bold = False 
        font.italic  = False
        font.underline = False
        p.alignment = PP_ALIGN.JUSTIFY
        text_frame.margin_bottom = Inches(0.08)        
        
    def download_block(self,dwld_Box,link) :
        text_frame = dwld_Box.text_frame
        text_frame.word_wrap = True
        p = text_frame.add_paragraph()
        p.alignment = PP_ALIGN.RIGHT
        run = p.add_run()
        run.font.color.rgb = RGBColor(0, 0, 0)
        run.text = 'Download'
        hlink = run.hyperlink
        hlink.address = link
        font = run.font
        font.size = Pt(10)
        font.bold = False   
        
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
        
    def sharpoint(self,sharpoint_json, ppt_name, data_link,company_name,slide_append_flag):
        if sharpoint_json:
            try :    
                if len(sharpoint_json)> 6 :sharpoint_json = sharpoint_json[:6]
                if sharpoint_json:
                    if not slide_append_flag : ppt_name = self.common.topic(self.common.theme_ppt,company_name,ppt_name)
                    self.prs = Presentation(ppt_name)                
                    self.add_title_slide(self.title,ppt_name)
                    slides, shapes = self.slide_shapes(11,source_link = data_link)    
                    shapes.title.text = self.title     
                    width, height = Inches(6.0),Inches(1.4)
                    left,top = Inches(0.7), Inches(1.8)
                    for n,data in enumerate(sharpoint_json):
                        txt , lnk = data[1][1],str(data[3])
                        if (n % 2) == 0:
                            left = Inches(0.7)
                            if n > 1 : top += height +  Inches(0.09)
                        else :
                            left += width +  Inches(0.09)
                        box = shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, height) 
                        shift = Inches(0.2)
                        left1 = left
                        left1 = left + shift
                        txBox = slides.shapes.add_textbox(left1, top, width - shift, height)                  
                        self.sharepoint_block(txBox,txt)
                        dwld_Box = slides.shapes.add_textbox( left+Inches(1.4)+width/2, top+Inches(0.15)+height/3, width/5, Inches(0.3)) 
                        self.download_block(dwld_Box,lnk)
                        pic = slides.shapes.add_picture("ppt/download.png", left+Inches(1.5)+width/2, top+(height/3)*2, height=Inches(0.3))
                        fill = box.fill
                        fill.solid()
                        fill.fore_color.rgb = RGBColor(176,196,222)
                        fill.fore_color.brightness = 0.1
                        fill.transparency = 0.25
                        line = box.line
                        line.color.rgb = RGBColor(176,196,222)
                        line.color.brightness = 0.5  # 50% lighter
                            
                    self.prs.save(ppt_name)
            except Exception:
                    print "ERROR in Sharepoint : \n",traceback.format_exc()
        else : ppt_name = ''
        return ppt_name
        
    def main(self,json_data, func_to_call,ppt_name, prs,company_id, tcsppt_obj,slide_append_flag = True):
        ppt_data = json_data["data"]
        data_link = json_data["data_link"]
        company_name = json_data["company_name"]
        path = "./web/docs/All"
        path = tcsppt_obj.getPathWithID(path, company_id)
        link = self.sharpoint(ppt_data, path + ppt_name+'.pptx', data_link,company_name,slide_append_flag)
        return link

if __name__ == '__main__':
    obj = SharepointPpt()