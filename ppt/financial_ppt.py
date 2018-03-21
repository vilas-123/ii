from pptx import Presentation
from pptx.chart.data import ChartData
from pptx.enum.chart import XL_CHART_TYPE,XL_LABEL_POSITION,XL_LEGEND_POSITION,XL_TICK_MARK
from pptx.enum.text import PP_ALIGN,MSO_ANCHOR, MSO_AUTO_SIZE
from pptx.enum.shapes import MSO_SHAPE,PP_PLACEHOLDER
from pptx.util import Inches,Pt
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_THEME_COLOR
from ppt.common import Common
import math
import json
import os
import traceback

class Financial_Ppt(object):
    
    def __init__(self):        
        self.title = 'Financial Overview'     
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
                    run.text = 'Source Link'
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

    def financial_overview(self, financial_json, ppt_name, data_link,company_name,slide_append_flag):        
        findata = financial_json
        yearly = findata.get('yearly',{})
        quarterly = findata.get('quarterly',{})
        insights = findata.get('insights',{})
        insights = insights.get('insights',[])       
        country_pie_dict = findata.get('country_pie_dict',[])
        if yearly or quarterly or insights or country_pie_dict:
            try :
                if not slide_append_flag : ppt_name = self.common.topic(self.common.theme_ppt,company_name,ppt_name)
                self.prs = Presentation(ppt_name)
                self.add_title_slide(self.title, ppt_name)
                        
                if yearly or quarterly :
                    slides, shapes = self.slide_shapes(11, source = data_link)
                    text_frame = shapes.title.text_frame
                    shapes.title.text = self.title
                    z=0
                    txt=[]
                    for d_data in [yearly,quarterly]:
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
                    self.prs.save(ppt_name)
                    
                if insights or country_pie_dict :                
                    myList=[]
                    slides, shapes = self.slide_shapes(11, source = data_link)
                    text_frame = shapes.title.text_frame
                    shapes.title.text = self.title 
                    if country_pie_dict:
                        for d in country_pie_dict:                            
                            country_name = [d['country_name'] for d in country_pie_dict if d['country_name'] !="" and d['revenue'] !=""]
                            revenue = [d['revenue'] for d in country_pie_dict if d['country_name'] !="" and d['revenue'] !=""]
                        myList =[country_name,revenue]
                    if insights :
                        insights = ["Insights"] + insights                    
                        cols = 1
                        rows = len(insights)
                        left = Inches(0.5)
                        top = Inches(1.4)
                        if not myList : width = Inches(12.5)
                        else : width = Inches(6)
                        height = Inches(0.5)       
                        table = shapes.add_table(rows, cols, left, top, width, height).table    
                        table.columns[0].width = width
                        
                        cell = table.rows[0].cells[0]
                        paragraph = cell.text_frame.paragraphs[0]
                        table.cell(0, 0).text = str(insights[0])
                        for line in range(1,rows):
                            if line:
                                cell = table.rows[line].cells[0]
                                paragraph = cell.text_frame.paragraphs[0]
                                paragraph.font.size = Pt(10)
                                paragraph.alignment = PP_ALIGN.JUSTIFY
                                paragraph.level = 1
                                table.cell(line, 0).text = str(insights[line])                
                    if myList:
                        top = Inches(1.4)                        
                        left = Inches(0.5)
                        if not insights : width = Inches(11.5)
                        else :
                            left = Inches(6.5)
                            width = Inches(6)             
                        txt_box = slides.shapes.add_textbox(left, top, width, Inches(1))
                        tf = txt_box.text_frame
                        # tf.word_wrap = True
                        p = tf.paragraphs[0]
                        run = p.add_run()
                        run.text = 'Revenue By Country' 
                        font = run.font                   
                        font.bold = True
                        font.size = Pt(16)
                        font.color.rgb = RGBColor(0x0A, 0x42, 0x80)
                        
                        text_frame1 = shapes.title.text_frame                       
                        chart_data = ChartData()
                        chart_data.categories = myList[0]
                        chart_data.add_series('Series 1', tuple(myList[1]))       
                        x, y, cx, cy = left, Inches(2.5), width, Inches(3)
                        chart = shapes.add_chart(XL_CHART_TYPE.PIE, x, top+Inches(1.3), cx, cy, chart_data).chart   
                                                  
                        chart.has_legend = True
                        chart.legend.position = XL_LEGEND_POSITION.RIGHT               
                        chart.legend.include_in_layout = False
                        
                        chart.plots[0].has_data_labels = True               
                        data_labels = chart.plots[0].data_labels  
                        data_labels.number_format = '0%'
                        data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
                      
                        chart.legend.font.size = Pt(11)
                        data_labels.font.size = Pt(11)               
                        data_labels.font.color.rgb = RGBColor(255, 255, 255)
                    self.prs.save(ppt_name)
            
            except Exception as e:
                print "ERROR in Financial : \n", traceback.format_exc()
        else : ppt_name = ''        
        return ppt_name
       
    def main(self, json_data, function_name,ppt_name,prs_arg,company_id,tcsppt_obj,slide_append_flag = True):        
        company_name = json_data["company_name"]
        ppt_data = json_data["data"]
        data_link = json_data["data_link"]
        path = "./web/docs/All"
        path = tcsppt_obj.getPathWithID(path, company_id)
        link = self.financial_overview(ppt_data, path + ppt_name +'.pptx', data_link,company_name,slide_append_flag)
        return link

if __name__ == '__main__':
    ppt_name='finance'   
    # with open('financial.json') as json_data:
    #     financial_data = json.load(json_data)
    #     financial_json = json.dumps(financial_data) 
    #     print Financial_Ppt().main(financial_json, ppt_name)
