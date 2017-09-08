from pptx import Presentation
from pptx.chart.data import ChartData
from pptx.enum.chart import XL_CHART_TYPE,XL_LABEL_POSITION,XL_LEGEND_POSITION,XL_TICK_MARK
from pptx.enum.text import PP_ALIGN,MSO_ANCHOR, MSO_AUTO_SIZE
from pptx.enum.shapes import MSO_SHAPE,PP_PLACEHOLDER
from pptx.util import Inches,Pt,Mm
from pptx.dml.color import RGBColor
import itertools
from pptx.enum.dml import MSO_THEME_COLOR
import math
import json
import os

class Ict_Ppt(object):
    
    def __init__(self):
        
        self.theme_ppt ='default.pptx'
        self.title = 'ICT'
        directory_path = './web/docs/'
        folder = 'ict'
        self.directory = directory_path + folder + '/'  
        # if not os.path.exists(directory) : os.makedirs(directory)
        # self.save_ppt_path = directory+'/'
        # print self.title

    def graph_style(self,text_frame,title) :              
        
        p = text_frame.paragraphs[0]
        run = p.add_run()
        run.text = str(title).lstrip()
        font = run.font
        font.size = Pt(10)
        p.alignment = PP_ALIGN.JUSTIFY

    def mid_block_style(self,text_frame,title) :              
        
        p = text_frame.add_paragraph()
        run = p.add_run()
        run.text = str(title).lstrip()
        font = run.font
        font.size = Pt(10)
        p.alignment = PP_ALIGN.CENTER
        
    def mid_block_style_bold(self,text_frame,title) :              
        
        p = text_frame.add_paragraph()
        run = p.add_run()
        run.text = str(title).lstrip()
        font = run.font
        font.size = Pt(10)
        font.bold = True
        p.alignment = PP_ALIGN.CENTER        
        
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
        p.alignment = PP_ALIGN.CENTER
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
                run.text = kwargs.get('source')
                hlink = run.hyperlink
                hlink.address = kwargs.get('source')
                font = run.font
                font.size = Pt(10)
                font.bold = False      
        return slide , shapes 

    def delete_slide(self,i):   
        rId = self.prs.slides._sldIdLst[i].rId
        self.prs.part.drop_rel(rId)
        del self.prs.slides._sldIdLst[i]
        
    def add_title_slide(self,title,ppt_name):        
        slides, shapes = self.slide_shapes(4)
        shapes.title.text = title
        self.prs.save(ppt_name)

    def ict(self, ict_json, ppt_name, data_link):
        #self.delete_slide(0)
        ict_data = ict_json
                        
        if ict_data.get('byFunction',[]) or ict_data.get('bySegment',{}) or ict_data.get('byChannel',[]):
            self.add_title_slide(self.title,ppt_name) 
            slides, shapes = self.slide_shapes(11, source = data_link)
            text_frame = shapes.title.text_frame
            shapes.title.text = self.title
            segment_total = 0
            byfunction_total = 0
    
            g_left,g_top = Inches(0.5), Inches(1.0)         
            for key,data in sorted(ict_data.items()):
                left,top = g_left,g_top 
                width, height = Inches(4),Inches(2.8)            
                if key == 'byFunction' and data:
                     box = shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top , width+Inches(0.4), height)
                     box.fill.background()
                     line = box.line
                     line.color.rgb = RGBColor(128,128,128)
                     line.color.brightness = 0.5  # 50% lighter
                     line.width = Pt(0.5)
                     txt_box = slides.shapes.add_textbox(left, top, width, height)
                     tf = txt_box.text_frame
                     tf.word_wrap = True
                     self.bullet_style1(tf,"Total ICT Budget Spend By" + key.replace("by", " ").lstrip())
                 
                     left += Inches(0.2)  
                     top += Inches(0.5)
                     width = Inches(1.0)
                     height = Inches(0.4)
                   
                     name = [d['name'] for d in data if d['name'] != 'Total ICT Expenditure' and d['name'] !="" and d['y'] !=""]
                     y = [d['y'] for d in data if d['name'] != 'Total ICT Expenditure' and d['name'] !="" and d['y'] !="" ]          
                     
                     # if y:byfunction_total=sum(map(float,y))
                                
                     total_ict = [d['y'] for d in data if d['name'] == 'Total ICT Expenditure']
                     #print total_ict
                     r=255
                     g=99
                     b=71
                     #print type(name)
                     if type(y) is list:                     
                          for i in range(len(y)):                          
                              shape = shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, height)
                              #shape.text = y[i]
                              tf = shape.text_frame
                              tf.word_wrap = True
                              self.graph_style(tf,y[i])
                              
                              fill = shape.fill
                              fill.solid()
                              fill.fore_color.rgb = RGBColor(r,g,b)
                              g = g+10
                              
                              txt_box = slides.shapes.add_textbox(left+width+Inches(0.01), top, width+Inches(1.5), height)
                              tf = txt_box.text_frame
                              tf.word_wrap = True
                              self.graph_style(tf,name[i])
                                                        
                              top = top + height - Inches(0.1)
                          #print list_function
                elif key == 'bySegment' and data:
                    myList=[]
                    for k,v in data.items():
                        t1 = k.title()
                        t0 = v.get('value',"")                   
                        if t0 and t1 : myList.append([t0, t1])
                        # subSegment=v.get('subSegment')
                        # if subSegment and t0:
                        #     for item in subSegment:
                        #         t2 = item['value']
                        #         t3 = item['name'].title()                        
                        #         myList.append([t0, t1, t2, t3])
                        # if k.title()== 'Other':
                    #print myList
                    if myList:    
                        left=Inches(3.0)
                        box = shapes.add_shape(MSO_SHAPE.RECTANGLE, left+width+Inches(1.1), top , width+Inches(0.4), height)
                        box.fill.background()
                        line = box.line
                        line.color.rgb = RGBColor(128,128,128)
                        line.color.brightness = 0.5  # 50% lighter
                        line.width = Pt(0.5)
                        txt_box = slides.shapes.add_textbox(left+width+Inches(1.1), top, width, height)
                        tf = txt_box.text_frame
                        tf.word_wrap = True
                        self.bullet_style1(tf,"Total ICT Budget Spend By" + key.replace("by", " ").lstrip())
                        
                        left += Inches(0.2)  
                        top += Inches(0.5)
                        width = Inches(1.0)
                        height = Inches(0.4)
                                                  
                        n2 = [[d[0],d[1]] for d in myList ]
                       
                        n2.sort()
                        unique_mylist = list(n2 for n2,_ in itertools.groupby(n2))
                        
                        name = [d[1] for d in unique_mylist ]
                        y = [d[0] for d in unique_mylist ]
                        
                        #print name, y
                        # if y:segment_total=sum(map(float,y))
                            
                        r=0
                        g=153
                        b=153
                       
                        if type(y) is list:                     
                              for i in range(len(y)):                          
                                  shape = shapes.add_shape(MSO_SHAPE.RECTANGLE, left+width+Inches(4.1), top, width, height)
                                  tf = shape.text_frame
                                  tf.word_wrap = True
                                  self.graph_style(tf,y[i])
                                 
                                  
                                  fill = shape.fill
                                  fill.solid()
                                  fill.fore_color.rgb = RGBColor(r,g,b)
                                  g = g+10
                                  
                                  txt_box = slides.shapes.add_textbox(left+width+Inches(5.1), top, width+Inches(1.4), height)
                                  tf = txt_box.text_frame
                                  tf.word_wrap = True
                                  self.graph_style(tf,name[i])
                                                            
                                  top = top + height - Inches(0.1)
                              #print list_segment   
                            
                if key == 'byChannel' and data:
                        box = shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top+height+Inches(0.1), Inches(12), Inches(3))
                        box.fill.background()
                        line = box.line
                        line.color.rgb = RGBColor(128,128,128)
                        line.color.brightness = 0.5  # 50% lighter
                        line.width = Pt(0.5)
                        txt_box = slides.shapes.add_textbox(left, top+height+Inches(0.1), Inches(12), Inches(1))
                        tf = txt_box.text_frame
                        tf.word_wrap = True
                        self.bullet_style1(tf,"Total ICT Budget Spend By" + key.replace("by", " ").lstrip())
                        text_frame1 = shapes.title.text_frame                 
                        if data:    
                            name = [d['name'] for d in data if d['name'] != 'Total ICT Expenditure' and d['name'] !="" and d['y'] !=""]
                            y = [d['y'] for d in data if d['name'] != 'Total ICT Expenditure' and d['name'] !="" and d['y'] !=""]          
                            #print name
                            #print y
                            total_ict = [d['y'] for d in data if d['name'] == 'Total ICT Expenditure']
                           
                            
                            chart_data = ChartData()
                            chart_data.categories = name
                            chart_data.add_series('Series 1', tuple(y))       
                            x, y, cx, cy = left, Inches(2.5), Inches(9.5), Inches(3)
                            chart = shapes.add_chart(XL_CHART_TYPE.PIE, x, top+height+Inches(0.3), cx, cy, chart_data).chart                   
                            
                            chart.has_title = True
                            chart.chart_title.has_text_frame= True
                            tf=chart.chart_title.text_frame
                            p = tf.add_paragraph()
                            run = p.add_run()
                            run.text = str(total_ict[0]) +' Total ICT Expenditure' 
                            font = run.font                   
                            font.bold = False                   
                                                      
                            chart.has_legend = True
                            chart.legend.position = XL_LEGEND_POSITION.RIGHT               
                            chart.legend.include_in_layout = False
                            
                            chart.plots[0].has_data_labels = True               
                            data_labels = chart.plots[0].data_labels  
                            data_labels.number_format = '0%'
                            data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
                          
                            chart.legend.font.size = Pt(11)
                            data_labels.font.size = Pt(11)               
                            data_labels.font.color.rgb = RGBColor(0x0A, 0x42, 0x80)
            #------Total ICT ------
    
            # if segment_total != 0 and byfunction_total != 0:
            #     r=255
            #     g=0
            #     b=255                   
            #     left=Inches(3.0)
            #     
            #     box = shapes.add_shape(MSO_SHAPE.RECTANGLE, left+width+Inches(1.0), g_top, width+Inches(2.0), height+Inches(2.4))
            #     box.fill.background()
            #     line = box.line
            #     line.color.rgb = RGBColor(128,128,128)
            #     line.color.brightness = 0.5  # 50% lighter
            #     line.width = Pt(0.5)
            #     txt_box = slides.shapes.add_textbox(left+width+Inches(1.0), g_top, width+Inches(2.0), height)
            #     tf = txt_box.text_frame
            #     tf.word_wrap = True
            #     self.bullet_style1(tf,"Total ICT Budget".lstrip())
            # 
            #     
            #     left += Inches(0.2)  
            #     g_top += Inches(0.5)
            #     width = Inches(1.0)
            #     height = Inches(0.4)
            #     
            #     external=(byfunction_total/segment_total)*100
            #     external = round(external,2)
            #     color=[RGBColor(128,128,128),RGBColor(153,204,255)]
            #     for l in range(2):
            #         tp= g_top
            #         if l== 0:  
            #             lft=left+width + Inches(1.3)
            #             h = math.floor(external)/30
            #             h2= 1.5
            #             if h <= 35: h = 0.5
            #             elif h > 35 and h <= 70: h = 0.8
            #             else : h = 1.2      
            #         else :
            #             lft=left+width + Inches(2)
            #             tp= g_top+Inches(h)
            #             h = abs(h - 1.5)
            #             external = 100-external
            #             h2 = h
            #         
            #         #print dir(MSO_SHAPE)
            #         shape1 = shapes.add_shape(MSO_SHAPE.DOUBLE_BRACE, lft , tp, width, Inches(h2))
            #         shape1.fill.background()
            #         line1 = shape1.line
            #         line1.color.rgb = color[l]
            #         line1.color.brightness = 0.5  # 50% lighter
            #         line1.width = Pt(2.5)
            #         
            #         shape = shapes.add_shape(MSO_SHAPE.RECTANGLE, left+width+Inches(1.7), tp, width, Inches(h))
            #         tf = shape.text_frame
            #         tf.word_wrap = True
            #         self.graph_style(tf,str(external))
            #           
            #         fill = shape.fill
            #         fill.solid()
            #         fill.fore_color.rgb =color[l]
            #         
            #     txt_box = slides.shapes.add_textbox(left+width+Inches(0.8), g_top+Inches(1.2), width+Inches(2.0), height)
            #     tf = txt_box.text_frame
            #     tf.word_wrap = True
            #     #self.mid_block_style(tf,str(segment_total))
            #     self.mid_block_style(tf,'Total ICT Budget Split')
            #     self.mid_block_style_bold(tf,'$mn '+str(segment_total))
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
    
    def main(self,json_data, function_name,ppt_name, prs,company_id,tcsppt_obj, save_in_other = False):
        self.save_in_other = save_in_other
        company_name = json_data["company_name"]
        ppt_data = json_data["data"]
        data_link = json_data["data_link"]
        save_ppt_path = tcsppt_obj.getPathWithID(self.directory, company_id)
        if save_in_other:
            save_ppt_path = './web/docs/All/'
            save_ppt_path = tcsppt_obj.getPathWithID(save_ppt_path, company_id)
        else:
            prs = self.topic('./ppt/default.pptx', company_name, save_ppt_path + ppt_name + ".pptx")
        self.prs = Presentation(prs)
        # print ppt_name
        link = self.ict(ppt_data, save_ppt_path + ppt_name +'.pptx', data_link)
        if not save_in_other:
            self.deleteSlide(link, 0)
        return link
            
if __name__ == '__main__':
    ppt_name='ict'   
    with open('ict.json') as json_data:
        ict_data = json.load(json_data)
        ict_json = json.dumps(ict_data) 
        print Ict_Ppt().main(ict_json, ppt_name)
