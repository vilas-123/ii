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
    
class ResearchLocationPpt(object):
    def __init__(self):
        self.title = 'Research Location'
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
   
    def research_location(self,location_json, ppt_name, data_link,company_name,slide_append_flag,research_title_flag):
        if location_json:           
            source_name = location_json.get("source_name",'')
            location_data = location_json.get('plant_locations_list',[])
            location_data = [["Location Type","Address"],["Registered Office","Bombay House, \\n24, Homi Mody Street,  Mumbai - 400001Maharashtra - IndiaPhone : 66658282Fax : 66657799Email : inv_rel@tatamotors.comInternet : N.A."],["Factory/plant","Intermediate Commercial Vehicles (ICVs) and M&HCVs   Jamshedpur - 831010Bihar - IndiaPhone : Fax : Email : N.A.Internet : N.A."],["Factory/plant","ICVs, M&HCVs and LCVs : Chinhat Industrial Area, Dewa Road, Chinhat,Lucknow - 226019Uttar Pradesh - IndiaPhone : Fax : Email : N.A.Internet : N.A."],["Factory/plant","Medium and Heavy Commercial Vehicles (M&HCVs), Light Commercial Vehicles (LCVs), Utility Vehicles (UVs) and Cars : Pimpri,Pune - 411018Maharashtra - IndiaPhone : Fax : Email : N.A.Internet : N.A."],["Factory/plant","Small Commercial Vehicles (SCVs) and LCVs : KIADB Block II, Belur Industrial Area, Mummigatti Post,Dharwad - 580007Karnataka - IndiaPhone : Fax : Email : N.A.Internet : N.A."],["Factory/plant","Medium and Heavy Commercial Vehicles (M&HCVs), Light Commercial Vehicles (LCVs), Utility Vehicles (UVs) and Cars : Chinchwad,Pune - 411033Maharashtra - IndiaPhone : Fax : Email : N.A.Internet : N.A."],["Factory/plant","LCVs, M&HCVs and UVs : Plot No. 1, Sector 11 and Plot No. 14, Sector 12, I.I.E., Pantnagar,Udham Singh Nagar Di - 263145Uttarakhand - IndiaPhone : Fax : Email : N.A.Internet : N.A."],["Factory/plant","Cars Unit : Revenue Survey No. 1, Village Northkotpura, Tal, Sanand,Ahmedabad District - 380015Gujarat - IndiaPhone : Fax : Email : N.A.Internet : N.A."],["Factory/plant","Medium and Heavy Commercial Vehicles (M&HCVs), Light Commercial Vehicles (LCVs), Utility Vehicles (UVs) and Cars : Chikhali,Pune - 410501Maharashtra - IndiaPhone : Fax : Email : N.A.Internet : N.A."]]
            # source_name = "smc"
            if source_name and source_name in ['moneycontrol'] and location_data : #skipped 'annualreport'
                try:
                    if not slide_append_flag : ppt_name = self.common.topic(self.common.theme_ppt,company_name,ppt_name)
                    self.prs = Presentation(ppt_name)                
                    if research_title_flag : self.add_title_slide('Research',ppt_name)
                    slides, shapes = self.slide_shapes(11,source_link = data_link)
                    shapes.title.text = self.title     
                    width, height,left,top = Inches(12.3),Inches(5.0),Inches(0.6), Inches(1.5)
                    if source_name == 'moneycontrol':
                        if len(location_data) > 13 : location_data =location_data[:13]
                        cols = 2
                        total_rows = len(location_data)
                        table = shapes.add_table(total_rows,cols,left,top,width,Inches(1.5)).table
                        table.columns[0].width = Inches(4)
                        table.columns[1].width = Inches(8)
                        
                        for i, each in enumerate(location_data):
                            for j in range(len(each)):
                                cell = table.rows[i].cells[j]              
                                paragraph = cell.text_frame.paragraphs[0]
                                cell.text = str(each[j])
                                paragraph.font.size = Pt(11)
                                if i== 0 or j== 0:
                                    paragraph.font.bold = True
                                    paragraph.font.size = Pt(11)
                                if j==0 : paragraph.alignment = PP_ALIGN.CENTER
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
        link = self.research_location(ppt_data, path + ppt_name+'.pptx', data_link,company_name,slide_append_flag,research_title_flag)
        return link

if __name__ == '__main__':
    obj = ResearchLocationPpt()