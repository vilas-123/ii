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

class Financial_Ppt(object):
    
    def __init__(self):
        
        self.theme_ppt ='default.pptx'
        self.title = 'Financial Overview'
        directory_path = './web/docs/'
        folder = 'finance'
        self.directory = directory_path + folder + '/'       
        # if not os.path.exists(directory) : os.makedirs(directory)
        # self.save_ppt_path = directory+'/'
        # print self.title

    def text_style(self,text_frame,title) :              
        
        p = text_frame.add_paragraph()
        run = p.add_run()
        run.text = title.lstrip()
        font = run.font
        font.name = self.font_name
        font.size = Pt(12)
        p.alignment = PP_ALIGN.JUSTIFY
        
    def bullet_style1(self,text_frame,title) :              
        p = text_frame.paragraphs[0]
        text_frame.margin_bottom = Inches(0.05)
        text_frame.margin_top = Inches(0.05)
        run = p.add_run()
        run.text = title.lstrip()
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
        run.text = title.lstrip()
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
        run.text = title.lstrip()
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

    def add_title_slide(self,title,ppt_name):        
        slides, shapes = self.slide_shapes(4)
        shapes.title.text = title
        self.prs.save(ppt_name)

    def financial_overview(self, financial_json, ppt_name, data_link):
        # print "Finance"
        if financial_json:
            self.add_title_slide(self.title, ppt_name)
        findata = financial_json
        slides, shapes = self.slide_shapes(11, source = data_link)
        text_frame = shapes.title.text_frame
        shapes.title.text = self.title
        z=0
        txt=[]
        for d_data in [findata.get('yearly',{}),findata.get('quarterly',{})]:
            if d_data:            
                cat= d_data.keys()
                
                result=[]        
                for c in cat:          
                    for d in d_data[c]:
                        for k,v in d.items():                    
                            result.append([c,k,v])
                            
                n_df= [d for d in result if str(d[1])!="text"]
                txt_df = [d[2] for d in result if str(d[1]) =="text"]
                txt.append(txt_df)
                
                years = [d[1] for d in n_df ]
                graph_title = [d[0] for d in n_df ]
    
                chart_data = ChartData()       
                chart_data.categories = set(years)
                for i in set(graph_title):                
                    # print df.loc[df[1] == i][2];print ""
                    values = [d[2] for d in n_df if str(d[0])== i]
                    # print i
                    # print [d[1] for d in n_df if str(d[0])== i]
                    # print values
                    
                    chart_data.add_series(i, values)
                    
                    y, cx, cy = Inches(2.0), Inches(6), Inches(4.5)
                if z==0:
                    x = Inches(1)
                    c_til="Yearly"
                else:
                    x =Inches(7)
                    c_til="Quarterly"
                z+=1
                chart = slides.shapes.add_chart( XL_CHART_TYPE.LINE_MARKERS_STACKED, x, y, cx, cy, chart_data).chart
                #chart = slides.shapes.add_chart( XL_CHART_TYPE.LINE_STACKED, x, y, cx, cy, chart_data).chart
                
                chart.has_title = True
                chart.chart_title.has_text_frame= True
                tf=chart.chart_title.text_frame
                p = tf.add_paragraph()
                run = p.add_run()
                run.text = c_til
                font = run.font
                font.size = Pt(8) 
                font.bold = False
                
                category_axis = chart.category_axis
                #category_axis.has_major_gridlines = True
                category_axis.minor_tick_mark = XL_TICK_MARK.OUTSIDE
                category_axis.tick_labels.font.italic = True
                category_axis.tick_labels.font.size = Pt(10)
                category_axis.tick_labels.font.bold = True
                
                value_axis = chart.value_axis
                #value_axis.maximum_scale =100000.0
                value_axis.minor_tick_mark = XL_TICK_MARK.OUTSIDE
                value_axis.has_minor_gridlines = True
                
                tick_labels = value_axis.tick_labels
                #tick_labels.number_format = '0"%"'
                tick_labels.font.bold = True
                tick_labels.font.size = Pt(10)
                tick_labels.font.italic = True
                
                chart.has_legend = True
                chart.legend.include_in_layout = False
                chart.series[0].smooth = False
                chart.legend.position = XL_LEGEND_POSITION.RIGHT
                chart.legend.font.size = Pt(8) 
                
                plot = chart.plots[0]
                plot.has_data_labels = True
                data_labels = plot.data_labels
                
                data_labels.font.size = Pt(6)
                #data_labels.font.color.rgb = RGBColor(0x0A, 0x42, 0x80)
                data_labels.position = XL_LABEL_POSITION.INSIDE_END        
        
        #print txt
        # slides1, shapes1 = self.slide_shapes(11, source = data_link)
        # text_frame1 = shapes1.title.text_frame
        # text_frame1.text = self.title
        # body_shape = shapes1.placeholders[1]
        # #tf = body_shape.text_frame
        # k=0
        # width, height = Inches(2),Inches(1.5)
        # left,top = Inches(1.0), Inches(2.5)
        # rgb = [RGBColor(210,105,30),RGBColor(154,205,50)]
        # for item in txt:
        #     if k == 0 :ttl="Yearly"
        #     if k == 1 :
        #         top += height + Inches(1.0)
        #         ttl="Quarterly"
        #     
        #     box = shapes1.add_shape(MSO_SHAPE.ROUND_2_DIAG_RECTANGLE, left, top , width, height)
        #     #box.fill.background()
        #     line = box.line
        #     line.color.rgb = rgb[k]
        #     line.color.brightness = 0.5  # 50% lighter
        #     line.width = Pt(2.5)
        #     fill = box.fill
        #     fill.solid()
        #     fill.fore_color.rgb = rgb[k]
        #     fill.fore_color.brightness = 0.1
        #     fill.transparency = 0.25
        #     #txt_box = slides1.shapes.add_textbox(left, top, width, height)
        #     tf = box.text_frame
        #     tf.word_wrap = True
        #     self.bullet_style1(tf,ttl)
        #     
        #     box1 = shapes1.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left + width, top - Inches(0.5), width + Inches(7.5), height + Inches(0.9))
        #     box1.fill.background()
        #     line1 = box1.line
        #     line1.color.rgb = rgb[k]
        #     line1.color.brightness = 0.5  # 50% lighter
        #     line1.width = Pt(2.5)
        #     
        #     txt_box1 = slides1.shapes.add_textbox(left + width, top - Inches(0.5), width + Inches(7.5), height + Inches(0.9))            
        #     tf1 = txt_box1.text_frame
        #     tf1.word_wrap = True
        #     for it in item:
        #         self.bullet_style2(tf1,it)
        #     k += 1    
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
        ppt_data = json_data["data"]
        data_link = json_data["data_link"]
        save_ppt_path = tcsppt_obj.getPathWithID(self.directory, company_id)
        if save_in_other:
            save_ppt_path = './web/docs/All/'
            save_ppt_path = tcsppt_obj.getPathWithID(save_ppt_path, company_id)
        else:
           prs_arg =  self.topic("./ppt/default.pptx",company_name,save_ppt_path + ppt_name + ".pptx")
        self.prs = Presentation(prs_arg)
        link = self.financial_overview(ppt_data, save_ppt_path + ppt_name +'.pptx', data_link)
        if not save_in_other:
            self.deleteSlide(link, 0)
            # self.topic(link,company_name)
        return link

if __name__ == '__main__':
    ppt_name='finance'   
    with open('financial.json') as json_data:
        financial_data = json.load(json_data)
        financial_json = json.dumps(financial_data) 
        print Financial_Ppt().main(financial_json, ppt_name)
