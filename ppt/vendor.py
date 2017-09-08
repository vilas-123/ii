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
import os, traceback

class Vendor_Ppt(object):
    
    def __init__(self):
        
        self.theme_ppt ='default.pptx'
        self.title = 'Financial Overview'
        directory_path = './web/docs/'
        folder = 'vendor'
        self.directory = directory_path + folder + '/'       

    def text_style(self,text_frame,title) :              
        
        p = text_frame.add_paragraph()
        run = p.add_run()
        run.text = str(title).lstrip()
        font = run.font
        font.name = self.font_name
        font.size = Pt(12)
        p.alignment = PP_ALIGN.JUSTIFY
        
    def bullet_style1(self,text_frame,title) :              
        p = text_frame.paragraphs[0]
        text_frame.margin_bottom = Inches(0.05)
        text_frame.margin_top = Inches(0.05)
        run = p.add_run()
        run.text = str(title).lstrip()
        font = run.font
        font.size = Pt(14)
        font.bold = True 
        font.italic  = False
        font.underline = False
        p.alignment = PP_ALIGN.JUSTIFY
        p.level = 1
    
    def bullet_style2(self,text_frame,title) :              
        p = text_frame.add_paragraph()
        run = p.add_run()
        run.text = str(title).lstrip()
        font = run.font
        font.size = Pt(12)
        font.bold = False 
        font.italic  = False
        font.underline = False
        p.alignment = PP_ALIGN.JUSTIFY
        p.level = 2
     
    def bullet_style3(self,text_frame,title) :              
        p = text_frame.add_paragraph()
        run = p.add_run()
        run.text = str(title).lstrip()
        font = run.font
        font.size = Pt(10)
        font.bold = False 
        font.italic  = False
        font.underline = False
        p.alignment = PP_ALIGN.JUSTIFY
        p.level = 3
                  
    def slide_shapes(self,layout,**kwargs):
        try:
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
                    if kwargs.get('source'): 
                        txBox = slide.shapes.add_textbox(Inches(1), Inches(6.85), Inches(11.5), Inches(2))
                        tf = txBox.text_frame
                        tf.auto_size=True
                        tf.fit_text=True
                        tf.word_wrap=True
                        p = tf.paragraphs[0]
                        p.alignment = PP_ALIGN.RIGHT
                        run = p.add_run()
                        run.font.color.rgb = RGBColor(0, 0, 0)
                        source_link = ""
                        if kwargs.get('source'):
                            source_link = kwargs.get('source').encode('utf-8')
                        run.text = "Source Link"
                        hlink = run.hyperlink
                        
                        hlink.address = source_link
                        font = run.font
                        font.size = Pt(10)
                        font.bold = False
        except Exception:
            print "ERROR in slide_shapes : \n",traceback.format_exc()
        return slide , shapes 

    def add_title_slide(self,title,ppt_name):        
        slides, shapes = self.slide_shapes(4)
        shapes.title.text = title
        self.prs.save(ppt_name)

    def title_style(self, text_frame, title) :              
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
    def vendor(self, vendor_json, ppt_name, data_link):
        # print "Finance"
        vendor_data_list=[]
        vendor_data = vendor_json
        if vendor_data :
            for cat in vendor_data:
                category = cat.get('category',"")
                vendorList = cat.get('vendorList',[])
                if vendorList:
                    for ven in vendorList:
                        vendor=ven.get("vendor_name","")
                        product_list = ven.get("product_list",[])
                        if product_list:
                            for product in product_list:                        
                                if vendor_data_list : last = vendor_data_list[-1]
                                else :last =["","",""]
                                new = [category,vendor,product]
                                if len([i for i, j in zip(last, new) if i == j]) < 3:vendor_data_list.append(new)
                        else : vendor_data_list.append([category,vendor,""])
                else : vendor_data_list.append([category,"",""])
        
        if vendor_data_list:
            self.add_title_slide("Vendor Landscape",ppt_name)
            # print subsidiary_row_list            
            slide_list = self.chunks_by_rows(vendor_data_list,15,5)
            for vendor_data_list in slide_list:
                if slide_list.index(vendor_data_list) == 2 :break
                
                slides, shapes = self.slide_shapes(11, source = data_link)
                text_frame = shapes.title.text_frame
                self.title_style(text_frame, "Vendor Landscape")
                cols = 3
                total_rows = len(vendor_data_list)+1
                left = Inches(0.5)
                top = Inches(1.4)
                width = Inches(12.5)
                height = Inches(0.2)  
                table = shapes.add_table(total_rows, cols, left, top, width, height).table    
                table.columns[0].width = Inches(4)
                table.columns[1].width = Inches(4)
                table.columns[2].width = Inches(4.5)
                for i, value in enumerate(["CATEGORY","VENDOR","PRODUCT"]):
                    cell = table.rows[0].cells[i]
                    paragraph = cell.text_frame.paragraphs[0]
                    paragraph.font.size = Pt(12)
                    table.cell(0, i).text = value
                for value in vendor_data_list:
                    for c in range (0,3):
                        index = vendor_data_list.index(value)
                        line = index +1
                        cell = table.rows[line].cells[c]
                        paragraph = cell.text_frame.paragraphs[0]
                        paragraph.font.size = Pt(10)
                        paragraph.alignment = PP_ALIGN.JUSTIFY
                        paragraph.level = 1
                        if str(value[c]) != vendor_data_list[index-1][c]: table.cell(line, c).text = str(value[c])   
        self.prs.save(ppt_name)
        return ppt_name
    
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
       
    def main(self, json_data, function_name,ppt_name,prs_arg,company_id,tcsppt_obj,save_in_other = False):
       
        self.save_in_other = save_in_other
        company_name = json_data["company_name"]
        ppt_data = json_data["data"]["company_data"]
        # data_link = json_data["data"]["source_link"]
        data_link = json_data["data_link"]

        save_ppt_path = tcsppt_obj.getPathWithID(self.directory, company_id)
        if save_in_other:
            save_ppt_path = './web/docs/All/'
            save_ppt_path = tcsppt_obj.getPathWithID(save_ppt_path, company_id)
        else:
           prs_arg =  self.topic("ppt/default.pptx",company_name,save_ppt_path + ppt_name + ".pptx")
        self.prs = Presentation(prs_arg)
        link = self.vendor(ppt_data, save_ppt_path + ppt_name +'.pptx', data_link)
        if not save_in_other:
            self.deleteSlide(link, 0)
        return link

if __name__ == '__main__':
    ppt_name='finance'   
    with open('vendor.json') as json_data:
        vendor_data = json.load(json_data)
        print Vendor_Ppt().main(vendor_data,"vendor","oracle_corporation_BGR","./ppt/default.pptx","b3JhY2xlIGNvcnBvcmF0aW9uX3JlZHdvb2QgY2l0eV91bml0ZWQgc3RhdGVzIG9mIGFtZXJpY2E=","<__main__.GenPPT object at 0x7f83ae631f10>",False)
