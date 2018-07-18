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
    
class HeatmapPpt(object):
    def __init__(self):
        self.title = 'Heatmap'
        self.common = Common()
        self.heatmap_keys = ['tier','industry','hq_region','global_footprint','client_sites','icp_products','sfdc_snapshot','sfdc_analysis','shared_assets','revenue_dist']
        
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
        
    def background_block(self,shapes,left,top,width,height,color = RGBColor(240,248,255)):
        shape = shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, height)
        shape.fill.solid()
        shape.fill.fore_color.rgb = color
        line = shape.line
        line.color.rgb = RGBColor(51,153,255)
        line.color.brightness = 0.5
        
    def line (self,shapes,left,top,width,height):        
        shape = shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left+Inches(0.1), top+height/2, width-Inches(0.2), Inches(0.0005))
        shape = shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, height)
        shape.fill.solid()
        line = shape.line
        line.color.rgb = RGBColor(255,255,255)
        line.color.brightness = 0.5
        
    def heading_design(self, slides, shapes, left_dim, top_dim , width_dim , height_dim , data):        
        left = Inches(left_dim)
        top = Inches(top_dim)   
        width = Inches(width_dim)
        height = Inches(height_dim)       
        self.background_block(shapes,left,top,width,height)
        height = Inches(0.5)
        cols = 3
        total_rows = 2
        table = shapes.add_table(total_rows,cols,left+Inches(0.05),top+Inches(0.08),width-Inches(0.25),height).table
        table.columns[0].width = Inches(2.0)
        table.columns[1].width = Inches(2.0)
        table.columns[2].width = Inches(2.0)
        key_mapping={"tier" : "status","hq_region":"region","client_sites":"client sites stats"}
        table_data = [[],[]]
        for dt in data:
            table_data[1].append(str(key_mapping.get(dt[0],dt[0])).replace("_"," ").upper())
            table_data[0].append(str(dt[1]).replace("_"," ").title())
        for i in range(len(table_data)):
            d = table_data[i]
            for j in range(3):
                cell = table.rows[i].cells[j]
                cell.fill.background()               
                paragraph = cell.text_frame.paragraphs[0]
                cell.text = d[j]
                if i==0:                    
                    paragraph.font.size = Pt(12)
                    if not d[j]:
                        cell.text = 'NO DATA'
                        paragraph.font.color.rgb = RGBColor(211,211,211	)
                    else :
                        paragraph.font.color.rgb = RGBColor(51,153,255)
                if i==1:                    
                    paragraph.font.size = Pt(12)
                    paragraph.font.color.rgb = RGBColor(0, 0, 0)
                paragraph.alignment = PP_ALIGN.CENTER
       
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
        text_frame.margin_bottom = Inches(0.08)
        p.alignment = PP_ALIGN.CENTER
     
    def block_data (self,slides,shapes,left_dim,top_dim,width,height,data,key):
        section_heading= {
            "icp_products":'Products with potential to sell based on ICP',
            'current_intent':'Conversation Points',
            'shared_assets':'Shared Assets',
            'revenue_dist':'Revenue Analysis (in US$M)'            
        }
        self.text_block(slides.shapes.add_textbox(left_dim, top_dim, width,Inches(0.3)),section_heading[key],True)
        if data:
            if key in ['icp_products','revenue_dist']: 
                cols = 2
                total_rows = len(data.keys())
                if len(data.keys()) > 5 : total_rows = 5
                table = shapes.add_table(total_rows,cols,left_dim+Inches(0.03),top_dim+Inches(0.5),width+Inches(0.5),Inches(0.5)).table
                table.columns[0].width = width/2 - Inches(0.03)
                table.columns[1].width = width/2 - Inches(0.03)
                if key == 'icp_products':                
                    for i, each in enumerate(data):
                        for j in range(cols):
                            cell = table.rows[i].cells[j]
                            cell.fill.background()               
                            paragraph = cell.text_frame.paragraphs[0]
                            paragraph.font.color.rgb = RGBColor(0, 0, 0)
                            run = paragraph.add_run()
                            if j == 0 :
                                run.text = str(each.title())                            
                                paragraph.font.bold = True
                                paragraph.alignment = PP_ALIGN.CENTER
                            if j == 1 and data[each].get('link','') :
                                run.text = 'Go To Product Marketing'
                                hlink = run.hyperlink
                                hlink.address = data[each].get('link','')
                                paragraph.font.color.rgb = RGBColor(51,153,255)
                                run.font.bold = False                            
                                paragraph.font.underline = False
                            paragraph.font.size = Pt(11)
                        if i == total_rows-1 : break
                if key == 'revenue_dist':
                    for i, key in enumerate(data.keys()):
                        for j in range(2):
                            cell = table.rows[i].cells[j]
                            cell.fill.background()               
                            paragraph = cell.text_frame.paragraphs[0]
                            paragraph.font.color.rgb = RGBColor(0, 0, 0)
                            run = paragraph.add_run()
                            if j == 0 : run.text = str(key)
                            if j == 1 :
                                run.text = str(data[key])
                                paragraph.alignment = PP_ALIGN.CENTER
                            paragraph.font.size = Pt(11)
                        if i == total_rows-1 : break
            if key == 'current_intent': 
                if len(data) >5: data = data[:5]
                cols = 1
                total_rows = len(data)
                table = shapes.add_table(total_rows,cols,left_dim+Inches(0.03),top_dim+Inches(0.5),width+Inches(0.5),Inches(0.5)).table
                table.columns[0].width = width - Inches(0.03)
                for i,each in enumerate(data):
                    cell = table.rows[i].cells[0]
                    cell.fill.background()
                    paragraph = cell.text_frame.paragraphs[0]
                    paragraph.font.size = Pt(11)
                    paragraph.font.color.rgb = RGBColor(0, 0, 0)
                    run = paragraph.add_run()
                    run.text = str(each)
                    
            if key == 'shared_assets':
                data_keys = data.keys()
                if len(data_keys) > 2 :
                    for key in data_keys[2:]: del data[key]               

                cols = 2
                total_rows = len(data.keys())
                table = shapes.add_table(total_rows,cols,left_dim+Inches(0.03),top_dim+Inches(0.5),width+Inches(0.5),Inches(0.5)).table
                table.columns[0].width = width/2 - Inches(0.03)
                table.columns[1].width = width/2 - Inches(0.03)
                i=0
                for key, assets in data.items():
                    for j in range(2):
                        cell = table.rows[i].cells[j]
                        cell.fill.background()                                       
                        if j == 0 :
                            paragraph = cell.text_frame.paragraphs[0]
                            paragraph.font.size = Pt(11)
                            paragraph.font.color.rgb = RGBColor(0, 0, 0)
                            run = paragraph.add_run()
                            run.text = str(key)
                        if j == 1 :
                            text_frame = cell.text_frame
                            k=0
                            for each_asset, link in assets.items():
                                if k > 2: continue
                                if k==0 : paragraph = cell.text_frame.paragraphs[0]
                                else :paragraph = text_frame.add_paragraph()
                                run = paragraph.add_run()
                                run.text = str(each_asset)
                                hlink = run.hyperlink
                                hlink.address = link
                                paragraph.font.size = Pt(11)
                                paragraph.font.color.rgb = RGBColor(0, 0, 0)
                                k += 1
                    i +=1
                   
        else: self.text_block(slides.shapes.add_textbox(left_dim, top_dim+Inches(1.0), width,Inches(0.3)),'No Data',False,RGBColor(211,211,211))
    
    def block(self, slides, shapes, left_dim, top_dim , width , height , data):        
        self.background_block(shapes,left_dim,top_dim,width,height)
        self.block_data(slides,shapes,left_dim,top_dim,width,height/2,data[0][1],data[0][0])
        self.line (shapes,left_dim,top_dim,width,height)
        self.block_data(slides,shapes,left_dim, top_dim+height/2, width,height/2,data[1][1],data[1][0])
       
    def sfdc_snapshot(self, slides, shapes, left_dim, top_dim , width , height , data):
        self.background_block(shapes,left_dim,top_dim,width,height)
        self.text_block(slides.shapes.add_textbox(left_dim, top_dim, width, height),'SFDC Snapshot',True)
        if data:
            data.insert(0,['','Total Opportunities','Unique Products','Total MRC'])
            cols = 4
            total_rows = 4
            table = shapes.add_table(total_rows,cols,left_dim+Inches(0.03),top_dim+Inches(1.0),width+Inches(1.0),Inches(0.5)).table
            table.columns[0].width = Inches(1.20)
            table.columns[1].width = Inches(1.20)
            table.columns[2].width = Inches(0.88)
            table.columns[3].width = Inches(0.82)
            for i, each in enumerate(data):
                for j in range(cols):
                    cell = table.rows[i].cells[j]
                    cell.fill.background()               
                    paragraph = cell.text_frame.paragraphs[0]
                    cell.text = str(each[j])
                    paragraph.font.size = Pt(11)
                    if i==0 : paragraph.font.color.rgb = RGBColor(51,153,255)
                    else : paragraph.font.color.rgb = RGBColor(0, 0, 0)
                    if i>0 and j>0:paragraph.alignment = PP_ALIGN.CENTER
        else: self.text_block(slides.shapes.add_textbox(left_dim, top_dim+Inches(1.0), width,Inches(0.3)),'No Data',False,RGBColor(211,211,211))
        
    def heatmap(self,heatmap_json, ppt_name, data_link,company_name,slide_append_flag):
        if heatmap_json:
            heatmap_data_check = [k for k,v in heatmap_json.items() if v and k in self.heatmap_keys]
            try :    
                if heatmap_data_check:
                    if not slide_append_flag : ppt_name = self.common.topic(self.common.theme_ppt,company_name,ppt_name)
                    self.prs = Presentation(ppt_name)
                    self.add_title_slide(self.title, ppt_name)
                    slides, shapes = self.slide_shapes(11, source_link = data_link)
                    text_frame = shapes.title.text_frame
                    self.title_style(text_frame, self.title)
                    width = 6.1;left_dim = 0.6;top_dim = 1.5;height = 1.0
                    for index,top_block_data in enumerate([['tier','industry','hq_region'],['account_rtm','global_footprint','client_sites']]):
                        temp_data = list()
                        for each in top_block_data : temp_data.append([each,heatmap_json.get(each,'')])
                        temp_left = left_dim
                        if index > 0 : temp_left=left_dim+width+0.06
                        self.heading_design(slides,shapes,temp_left,top_dim,width,height,temp_data)
                    
                    # width = 4; top_dim += height + 0.08; height= 4.0
                    width = 6.1; top_dim += height + 0.08; height= 4.0
                    # import pdb;pdb.set_trace()
                    temp_data = [['icp_products',heatmap_json.get('icp_products',{})],['current_intent', heatmap_json.get('current_intent',[])]]
                    self.block(slides,shapes,Inches(left_dim),Inches(top_dim),Inches(width),Inches(height),temp_data)
                    
                    # left_dim += width +0.06;                    
                    # self.sfdc_snapshot(slides,shapes,Inches(left_dim),Inches(top_dim),Inches(width+0.14),Inches(height),heatmap_json.get('sfdc_snapshot',[]))
                    # self.sfdc_snapshot(slides,shapes,Inches(left_dim),Inches(top_dim),Inches(width+0.14),Inches(height),[])   #patch, skiping sfdc snapshot in ppt
                   
                    # left_dim += width +0.2;
                    left_dim += width +0.05;
                    temp_data = [['shared_assets',heatmap_json.get('shared_assets',{})],['revenue_dist',heatmap_json.get('revenue_dist',{})]]
                    self.block(slides,shapes,Inches(left_dim),Inches(top_dim),Inches(width),Inches(height),temp_data) 
                    self.prs.save(ppt_name)
            except Exception:
                    print "ERROR in Heatmap : \n",traceback.format_exc()
        else : ppt_name = ''
        
        # import pdb;pdb.set_trace()
        return ppt_name
        
    def main(self,json_data, func_to_call,ppt_name, prs,company_id, tcsppt_obj,slide_append_flag = True):
        ppt_data = json_data["data"]
        data_link = json_data["data_link"]
        company_name = json_data["company_name"]
        path = "./web/docs/All"
        path = tcsppt_obj.getPathWithID(path, company_id)
        link = self.heatmap(ppt_data, path + ppt_name+'.pptx', data_link,company_name,slide_append_flag)
        return link

if __name__ == '__main__':
    obj = HeatmapPpt()