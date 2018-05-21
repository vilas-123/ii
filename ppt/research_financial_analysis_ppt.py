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
import pandas as pd
    
class ResearchFinancialAnalysisPpt(object):
    def __init__(self):
        self.title = 'Research Financial Analysis'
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
   
    def research_financial_analysis(self,analysis_json, ppt_name, data_link,company_name,slide_append_flag,research_title_flag):
        if analysis_json:
            analysis_data = {}
            source_name = analysis_json.get("source_name",'')
            if source_name == 'kable' : analysis_data = analysis_json.get('formula_dct',{})
            if source_name == 'yahoo' : analysis_data = analysis_data.get('table_list',[])            
            if source_name and source_name in ['kable'] and analysis_data : #Skipped yahoo
                try:
                    if not slide_append_flag : ppt_name = self.common.topic(self.common.theme_ppt,company_name,ppt_name)
                    self.prs = Presentation(ppt_name)                
                    if research_title_flag : self.add_title_slide('Research',ppt_name)
                    slides, shapes = self.slide_shapes(11,source_link = data_link)
                    shapes.title.text = self.title     
                    width, height,left,top = Inches(12.3),Inches(5.0),Inches(0.6), Inches(1.5)
                    if source_name == 'kable':                       
                        row_name = ['Q1_2016', 'Q3_2016', 'Q2_2016', 'Q4_2016']
                        analysis = [['Quarter','ROA','Cash Ratio', 'Current Ratio', 'Net Margin']]                       
                        for row in ['Q1_2016', 'Q3_2016', 'Q2_2016', 'Q4_2016']:
                            analysis.append([row.replace('_',' ')])
                            for col in analysis[0][1:]:
                                analysis[-1].append(analysis_data.get(row,{}).get(col,''))
                        cols = 5
                        total_rows = len(analysis)
                        table = shapes.add_table(total_rows,cols,left,top,width,Inches(2.5)).table
                        table.columns[0].width = Inches(4.7)
                        table.columns[1].width = Inches(1.9)
                        table.columns[2].width = Inches(1.9)
                        table.columns[3].width = Inches(1.9)
                        table.columns[4].width = Inches(1.9) 
                    for i, each in enumerate(analysis):
                        for j in range(len(each)):
                            cell = table.rows[i].cells[j]              
                            paragraph = cell.text_frame.paragraphs[0]
                            cell.text = str(each[j])
                            paragraph.font.size = Pt(13)
                            if i== 0 or j== 0:
                                paragraph.font.bold = True
                                paragraph.font.size = Pt(13)
                            paragraph.alignment = PP_ALIGN.CENTER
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
        link = self.research_financial_analysis(ppt_data, path + ppt_name+'.pptx', data_link,company_name,slide_append_flag,research_title_flag)
        return link

if __name__ == '__main__':
    obj = ResearchFinancialAnalysisPpt()