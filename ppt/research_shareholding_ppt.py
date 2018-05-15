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
    
class ResearchShareholdingPpt(object):
    def __init__(self):
        self.title = 'Research Shareholding'
        self.common = Common()
    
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
        
    def text_block(self,txBox,title,bold,color = RGBColor(0, 0, 0)) :
        text_frame = txBox.text_frame
        text_frame.word_wrap = True
        p = text_frame.add_paragraph()
        p = text_frame.paragraphs[0]
        run = p.add_run()
        run.text = str(title.encode('utf-8')).lstrip()
        font = run.font
        run.font.color.rgb = color
        font.size = Pt(13)
        font.bold = bold 
        font.italic  = False
        font.underline = False
        p.alignment = PP_ALIGN.JUSTIFY
        # text_frame.margin_bottom = Inches(0.08)
        p.alignment = PP_ALIGN.LEFT
        
    def moneycontrol_block(self,data_link,inital_width, inital_height,inital_left,inital_top,shareholding_data):
        for table_name, table_data in shareholding_data.items():
            for sub_key,value_list in table_data.items():
                width, height,left,top = inital_width, inital_height,inital_left,inital_top
                slides, shapes = self.slide_shapes(11,source_link = data_link)
                shapes.title.text = self.title
                self.text_block(slides.shapes.add_textbox(left,top, width, Inches(0.25)),table_name,True)
                top = top + Inches(0.25)
                self.text_block(slides.shapes.add_textbox(left,top, width, Inches(0.25)),sub_key,False)
                top = top + Inches(0.25)
                value_list.insert(0,['CATEGORY OF SHAREHOLDER','NO. OF SHARE-HOLDERS','TOTAL NO. OF SHARES','TOTAL NO. OF SHARES HELD IN DEMATERIALIZED FORM','AS A % OF (A+B)','AS A % OF (A+B+C)','NUMBER OF SHARES','AS A % OF TOTAL NO. OF SHARES'])                    
                value_list.insert(0,['','','','','TOTAL SHAREHOLDING AS A % OF TOTAL NO. OF SHARES','','SHARES PLEDGED OR OTHERWISE ENCUMBERED',''])
                cols = 8
                total_rows = len(value_list)
                table = shapes.add_table(total_rows,cols,left,top,width,Inches(0.5)).table
                table.columns[0].width = Inches(2.6)
                table.columns[1].width = Inches(1.1)
                table.columns[2].width = Inches(1.1)
                table.columns[3].width = Inches(1.7)
                table.columns[4].width = Inches(1.8)
                table.columns[5].width = Inches(1.4)
                table.columns[6].width = Inches(1.4)
                table.columns[7].width = Inches(1.3)
                
                for i in range(len(value_list)):         
                    for j in range(8):                                        
                        cell = table.rows[i].cells[j]
                        paragraph = cell.text_frame.paragraphs[0]
                        cell.text = str(value_list[i][j])
                        paragraph.font.size = Pt(10)
                        if i>0 and j>0: paragraph.alignment = PP_ALIGN.CENTER
                        if i==1:
                            cell.fill.solid()
                            cell.fill.fore_color.rgb = RGBColor(240,248,255)
                        if i== 0 or j== 0 or i == 1: paragraph.font.bold = True

    def smc_block(self,data_link,inital_width, inital_height,inital_left,inital_top,shareholding_data):
        slides, shapes = self.slide_shapes(11,source_link = data_link)
        shapes.title.text = self.title     
        width, height,left,top = inital_width, inital_height,inital_left,inital_top
        if len(shareholding_data) > 15 : shareholding_data = shareholding_data[:15]
        cols = 3
        total_rows = len(shareholding_data)
        table = shapes.add_table(total_rows,cols,left,top,width,Inches(1.5)).table
        table.columns[0].width = Inches(4.3)
        table.columns[1].width = Inches(4.0)
        table.columns[2].width = Inches(4.0)  
        for i, each in enumerate(shareholding_data):
            for j in range(len(each)):
                cell = table.rows[i].cells[j]              
                paragraph = cell.text_frame.paragraphs[0]
                cell.text = str(each[j])
                paragraph.font.size = Pt(11)
                if i== 0 or j== 0: paragraph.font.bold = True
                if i == 0 or j>0 : paragraph.alignment = PP_ALIGN.CENTER
                
    def research_shareholding(self,shareholding_json, ppt_name, data_link,company_name,slide_append_flag,research_title_flag):
        if shareholding_json:           
            source_name = shareholding_json.get("source_name",'')
            shareholding_data={}
            if source_name == 'moneycontrol' : shareholding_data = shareholding_json.get('shareholding_pattern_table_heading',{})
            if source_name == 'smc': shareholding_data = shareholding_json.get('shareholding_pattern_table',[])
            shareholding_data = [["Category","No. of shares","Percentage"],["Total Foreign","871228614","36.04"],["Total Institutions","69853976","2.89"],["Total Govt Holding","12375000","0.51"],["Total Non Promoter Corporate Holding","193292726","8.00"],["Total Promoters","1007504780","41.68"],["Total Public & others","262965344","10.88"],["Total","2417220440","100"]]
            source_name = 'smc'
            if source_name and source_name in ['moneycontrol','smc'] and shareholding_data : #SKIPPED annualreport
                try:
                    if not slide_append_flag : ppt_name = self.common.topic(self.common.theme_ppt,company_name,ppt_name)
                    self.prs = Presentation(ppt_name)                
                    if research_title_flag : self.add_title_slide('Research',ppt_name)
                    width, height,left,top = Inches(12.3),Inches(5.0),Inches(0.6), Inches(1.5)
                    if source_name == 'moneycontrol':self.moneycontrol_block(data_link,width, height,left,top,shareholding_data)
                    if source_name == 'smc':self.smc_block(data_link,width, height,left,top,shareholding_data)    
                    self.prs.save(ppt_name)
                except Exception:
                    print "ERROR in Research Product: \n",traceback.format_exc()            
            else : ppt_name ='' 
        else : ppt_name = ''
        return ppt_name
        
    def main(self,json_data, func_to_call,ppt_name, prs,company_id, tcsppt_obj,slide_append_flag = True):
        ppt_data = json_data["data"]
        data_link = json_data["data_link"]
        company_name = json_data["company_name"]
        research_title_flag = json_data.get('research_title_flag',False)
        path = "./web/docs/All"
        path = tcsppt_obj.getPathWithID(path, company_id)
        link = self.research_shareholding(ppt_data, path + ppt_name+'.pptx', data_link,company_name,slide_append_flag,research_title_flag)
        return link

if __name__ == '__main__':
    obj = ResearchShareholdingPpt()