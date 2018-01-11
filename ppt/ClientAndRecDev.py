from pptx import Presentation
from pptx.chart.data import ChartData
from pptx.enum.chart import XL_CHART_TYPE,XL_LABEL_POSITION,XL_LEGEND_POSITION,XL_TICK_MARK
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE,PP_PLACEHOLDER
from pptx.util import Inches,Pt
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_THEME_COLOR
import json
import os
import collections

class CrAndRdPpt(object):
    def __init__(self):
         #opens existing ppt    
        self.path = {
            "client_relation":"./web/docs/client_relation",
            "recent_development":"./web/docs/recent_development"
            }
        # with open("../web/ui_config.json") as config:
            # self.config = json.load(config)

        self.font_name = 'Calibri'          
        self.legend_font_size  = Pt(8)
        self.lable_font_size  = Pt(8)        
        self.table_header_font_size  = Pt(10)
        self.table_text_font_size  = Pt(12)
        self.min_rows = 3
        self.max_rows = 8
        
        self.data={}#self.openFile()[0]
        self.ttl = 800000
        self.ttl_all = 900
        self.pos = {}
        self.left = 0      
        self.levels = {}
        self.level = 0
        self.availableImages = []
        self.pageLimit = 3
        self.logo_path = "logo.png"
        self.prs = ""

            
    def title_style(self,text_frame,title) :              
        p = text_frame.paragraphs[0]
        text_frame.margin_bottom = Inches(0.05)
        text_frame.margin_top = Inches(0.05)
        run = p.add_run()
        run.text = title.lstrip()
        font = run.font
        font.name = self.font_name
        font.size = Pt(22)
        font.bold = True 
        font.italic  = False
        font.underline = False
        p.alignment = PP_ALIGN.CENTER
        p.level = 1
        p.line_spacing = 1
        p.space_after = 0
        p.space_before = 0
        
    def subtitle_style(self,text_frame,title) :              
        p = text_frame.add_paragraph()
        run = p.add_run()
        run.text = title.lstrip()
        font = run.font
        font.name = self.font_name
        font.size = Pt(18)
        font.bold = False 
        font.italic  = False
        font.underline = False

    def text_style(self,text_frame,title) :              
        
        p = text_frame.add_paragraph()
        run = p.add_run()
        run.text = title.lstrip()
        font = run.font
        font.name = self.font_name
        font.size = Pt(12)
        p.alignment = PP_ALIGN.JUSTIFY
        
        
    def slide_shapes(self,layout,**kwargs):
        slide_layout = self.prs.slide_layouts[layout]
        slide = self.prs.slides.add_slide(slide_layout)
        shapes = slide.shapes
        # slide.shapes.add_picture(self.logo_path, Inches(11), Inches(0.3), Inches(2))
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
        #print dir(slide.notes_slide._placeholders)
        return slide , shapes
    
    def delete_slide(self,i):   
        rId = self.prs.slides._sldIdLst[i].rId
        self.prs.part.drop_rel(rId)
        del self.prs.slides._sldIdLst[i]


    
    def clientRelation(self,overview_json, data_link, ppt_name):
        
        data = overview_json
        ft2=["annual_revenue_converted", "vpn", "ucc_sip_t", "ethernet", "ill",
                             "ipl_lease", "colo_ind", "idc_hosting", "colo_intl", "international_ip",
                             "vs_ipt", "uni_conf", "npl_lease", "mss", "ghcc",
                             "iru", "video_connect", "inmarsat", "izo_private", "saas",
                             "mobile_new","cdn", "voice_serv_esa_gr", "o_m", "mobile_core",
                             "broadcasting_solution", "media_mgmt", "cam"
                             ]
        ft2 = [x for x in ft2 if x in data.keys()]
        ft2 = filter(lambda x : str(data[x]).replace("-","").strip(),ft2)
        if len(ft2) > 6: 
            ft1 = [ft2[:len(ft2)/2],ft2[len(ft2)/2+1:]]
        else:
            ft1 = [ft2]
        
        if ft1:
            self.add_title_slide("Client Relation",ppt_name)
        
        for d in ft1:
            slides, shapes = self.slide_shapes(11, source = data_link)
            #shapes.title.text = self.title_list[0] 
            text_frame = shapes.title.text_frame
            self.title_style(text_frame,"Client Relations")
            
            cols = 2
            #rows = len(data.keys())+1
            rows = len(d)+1
            left = Inches(1.5)
            top = Inches(2)
            width = Inches(10.0)
            height = Inches(0.5)       
            table = shapes.add_table(rows, cols, left, top, width, height).table

            table.columns[0].width = Inches(3.0)
            table.columns[1].width = Inches(7.0)

            cell = table.rows[0].cells[0]
            paragraph = cell.text_frame.paragraphs[0]
            paragraph.font.size = self.table_text_font_size
            paragraph.alignment = PP_ALIGN.JUSTIFY
            table.cell(0, 0).text = "Field"
            
            cell = table.rows[0].cells[1]
            paragraph = cell.text_frame.paragraphs[0]
            paragraph.font.size = self.table_text_font_size
            paragraph.alignment = PP_ALIGN.JUSTIFY
            table.cell(0, 1).text = "Value"
            
            i=1
            for k,v in data.items():
                if k in d:
                    #table.cell(i,0).fill.background()          
                    if type(v) is list  : value = ", ".join(v)
                    else: value= str(v)    
                    for j in [0,1]:
                        cell = table.rows[i].cells[j]
                        paragraph = cell.text_frame.paragraphs[0]
                        paragraph.font.size = self.table_text_font_size
                        paragraph.font.color.rgb = RGBColor(0x3F, 0x2c, 0x36)            
                        paragraph.alignment = PP_ALIGN.JUSTIFY
                        
                    table.cell(i, 0).text = k.title().replace("_", " ")
                    table.cell(i, 1).text = value
                    i += 1
            
            self.prs.save(ppt_name+'.pptx')
        return ppt_name +'.pptx'
 
    def __fillBackgroundColor1__(self, body_shape):
        body_shape.fill.solid()
        body_shape.fill.fore_color.rgb = RGBColor(0x3F, 0x2c, 0x36)
        body_shape.fill.fore_color.theme_color = MSO_THEME_COLOR.ACCENT_1
        body_shape.fill.fore_color.brightness = 0.85

            
    def delete_slide(self,i):   
        rId = self.prs.slides._sldIdLst[i].rId
        self.prs.part.drop_rel(rId)
        del self.prs.slides._sldIdLst[i]
   
    def chunks(self,l, n):
         # For item i in a range that is a length of l,
         for i in range(0, len(l), n):
             # Create an index range for l of n items:
             yield l[i:i+n]
 
    def chunks_by_rows(self, l):
         chunks=list(self.chunks(l,self.max_rows))
         if len(chunks)>1 and len(chunks[-1]) < self.min_rows:
             chunks[-2] = chunks[-2] + chunks[-1]
             chunks.pop()
         return  chunks
        
    def chunklist_by_wordlimit(self,element_list,max_word = 1900,max_rows = 8):
        new_list = [[]]
        count=0
        row = 0
        for element in element_list:
            if len(element) > max_word:continue
            count += len(element)
            row +=1
            if count <=max_word and row < max_rows : new_list[-1].append(element)
            else :
                new_list.append([element])
                count = len(element)
                row = 0
        return new_list
    
    def redev_data(self,data,max_word = 1900):
        chunk_list=[[]]
        count=0   
        for k,v in data.items():
            for each in v:              
                count += len(each)
                if count > max_word :
                    chunk_list.append([])
                    count = len(each)               
                chunk_list[-1].append([k,each])                                             
        return chunk_list
    
    def recentDev(self,redevdata, data_link, ppt_name):

        intent_data_graph = redevdata.get('intent_data_graph',{})
        if 'intent_data_graph' in redevdata:
            del redevdata['intent_data_graph']        
        if redevdata or intent_data_graph:
            self.add_title_slide("Recent Developments",ppt_name)
            
        if intent_data_graph:
            try:
                slides, shapes = self.slide_shapes(11, source = data_link)
                text_frame = shapes.title.text_frame
                self.title_style(text_frame,"Recent Developments")            
                # self.subtitle_style(text_frame,"Weekly Intent Chart")
                
                chart_data = ChartData()
                series_list = intent_data_graph.keys()            
                for index, series in enumerate(series_list):
                    series_value_list = intent_data_graph.get(series,[])
                    score = [int(each.get('score','0')) for each in series_value_list]                       
                    if index == 0 :                    
                        week = [each.get('week','') for each in series_value_list]
                        chart_data.categories = set(week)
                    chart_data.add_series(series,score)
                    if index == 3 :break
                    
                x, y, cx, cy = Inches(1), Inches(1.5), Inches(10), Inches(4.5)
                chart = slides.shapes.add_chart( XL_CHART_TYPE.LINE_MARKERS, x, y, cx, cy, chart_data).chart
                chart.has_title = True
                chart.chart_title.has_text_frame= True
                tf=chart.chart_title.text_frame
                p = tf.add_paragraph()
                run = p.add_run()
                run.text = "Weekly Intent Chart"
                font = run.font
                font.size = Pt(14) 
                font.bold = False
                
                category_axis = chart.category_axis
                #category_axis.has_major_gridlines = True
                category_axis.minor_tick_mark = XL_TICK_MARK.OUTSIDE
                category_axis.tick_labels.font.italic = True
                category_axis.tick_labels.font.size = Pt(10)
                category_axis.tick_labels.font.bold = True
                
                value_axis = chart.value_axis
                # value_axis.maximum_scale =100.0
                # value_axis.major_unit = 10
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
                chart.legend.font.size = Pt(12) 
                
                plot = chart.plots[0]
                plot.has_data_labels = True
                data_labels = plot.data_labels
                
                data_labels.font.size = Pt(6)
                #data_labels.font.color.rgb = RGBColor(0x0A, 0x42, 0x80)
                data_labels.position = XL_LABEL_POSITION.LEFT  
                self.prs.save(ppt_name+'.pptx')
            except Exception as e:
                print "EXCEPTION :::", traceback.format_exc()
        
        if redevdata :
            max_rows= 8
            min_rows = 5
            dev_data = collections.OrderedDict(reversed(sorted(redevdata.items())))
            dev_data = self.redev_data(dev_data)
            # if len(dev_data) > 3: dev_data = dev_data[:3]
            if dev_data:
                for slide_data in dev_data:
                    slides, shapes = self.slide_shapes(11, source = data_link)
                    text_frame = shapes.title.text_frame
                    self.title_style(text_frame,"Recent Developments")            
                    self.subtitle_style(text_frame,"Yearly Developments")
                    cols = 2
                    total_rows = len(slide_data)+1
                    left = Inches(0.5)
                    top = Inches(1.5)
                    width = Inches(12.5)
                    height = Inches(0.2)  
                    table = shapes.add_table(total_rows, cols, left, top, width, height).table    
                    table.columns[0].width = Inches(4)
                    table.columns[1].width = Inches(8.5)
                    for i, value in enumerate(["Year","Recent Development"]):
                        cell = table.rows[0].cells[i]
                        paragraph = cell.text_frame.paragraphs[0]
                        paragraph.font.size = Pt(12)
                        table.cell(0, i).text = value
                    for value in slide_data:
                        for c in range (0,2):
                            index = slide_data.index(value)
                            line = index +1
                            cell = table.rows[line].cells[c]
                            paragraph = cell.text_frame.paragraphs[0]
                            paragraph.font.size = Pt(10)
                            paragraph.alignment = PP_ALIGN.JUSTIFY
                            paragraph.level = 1
                            if value[c].encode('ascii', 'ignore') != slide_data[index-1][c].encode('ascii', 'ignore') : table.cell(line, c).text = value[c].encode('ascii', 'ignore')                 
                self.prs.save(ppt_name+'.pptx')
            
            # import pdb;pdb.set_trace()
            # # ++++++++++++++++++++++++++++++year-wise slides
            # dev_data = collections.OrderedDict(sorted(redevdata.items()))            
            # for k,v in dev_data.items():
            #     
            #     # chunk_list = self.chunks_by_rows(v)
            #     chunk_list = self.chunklist_by_wordlimit(v)                
            #     for val in chunk_list[:3]:                                
            #         slides, shapes = self.slide_shapes(11, source = data_link)
            #         text_frame = shapes.title.text_frame
            #         self.title_style(text_frame,"Recent Developments")            
            #         self.subtitle_style(text_frame,"Yearly Developments")
            #          
            #         rows = len (val)+1
            #         cols = 1                         
            #         left = Inches(0.5)
            #         top = Inches(1.5)
            #         width = Inches(12.5)
            #         height = Inches(0.5)            
            #         table = slides.shapes.add_table(rows, cols, left, top, width, height).table            
            #         table.columns[0].width = Inches(12.5) 
            #         table.cell(0, 0).text = k
            #         i=1           
            #         for value in val:
            #             table.cell(i, 0).text = str(value.encode("utf-8")).replace('\n','')
            #             cell = table.rows[i].cells[0]
            #             paragraph = cell.text_frame.paragraphs[0]
            #             paragraph.font.size = self.table_text_font_size
            #             paragraph.font.color.rgb = RGBColor(12, 34, 56)
            #             paragraph.alignment = PP_ALIGN.LEFT
            #             i +=1    
            #     self.prs.save(ppt_name+'.pptx')
            
        return ppt_name+'.pptx'
    
    def __fillBackgroundColor__(self, body_shape):
        body_shape.fill.solid()
        body_shape.fill.fore_color.rgb = RGBColor(0x3F, 0x2c, 0x36)
        body_shape.fill.fore_color.theme_color = MSO_THEME_COLOR.ACCENT_1
        body_shape.fill.fore_color.brightness = 0.85

    def add_title_slide(self,title,ppt_name):        
        slides, shapes = self.slide_shapes(4)
        shapes.title.text = title
        self.prs.save(ppt_name+'.pptx')    
        
    def addslide(self):
        self.blank_slide_layout = self.prs.slide_layouts[5]
        self.slide = self.prs.slides.add_slide(self.blank_slide_layout)
        self.shapes = self.slide.shapes
        self.shapes.title.text = "{0}".format('Key People')
        self.shapes.title.size=Pt(15)
        self.shapes.title.theme_color = MSO_THEME_COLOR.ACCENT_2
        self.slide.shapes.add_picture(self.logo_path, Inches(11), Inches(0.3), Inches(2))
 
        txBox = self.slide.shapes.add_textbox(Inches(1), Inches(7), Inches(10.5), Inches(2))
        tf = txBox.text_frame

        tf.auto_size=True
        tf.fit_text=True
        tf.word_wrap=True
        p = tf.paragraphs[0]
        run = p.add_run()
        run.text = "Analyst POV : " 
        font = run.font
        font.name = self.font_name
        font.size = self.table_header_font_size
        font.bold = False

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
        
    def genrate_ppt(self, data_json, function_name,ppt_name,prs_arg,company_id, tcsppt_obj, save_in_other = False):
        # print "In client relation ::", prs_arg
        # self.prs = Presentation(prs_arg)
        self.save_in_other = save_in_other
        ppt_data = data_json["data"]
        
        if 'intent_data' in ppt_data:
            del ppt_data['intent_data']
        # if 'intent_data_graph' in ppt_data:
        #     del ppt_data['intent_data_graph']
        company_name = data_json["company_name"]
        data_link = data_json["data_link"]
        path = self.path[function_name]
        path = tcsppt_obj.getPathWithID(path, company_id)
        if save_in_other:
            path = "./web/docs/All"
            path = tcsppt_obj.getPathWithID(path, company_id)
        else:
            prs_arg = self.topic("ppt/default.pptx",company_name, path + ppt_name + ".pptx")
        self.prs = Presentation(prs_arg)
        # if os.path.isfile(path +ppt_name+'.pptx'):
        #     os.remove(path +ppt_name+'.pptx')
        if function_name == 'recent_development':
            link = self.recentDev(ppt_data, data_link, path + ppt_name)
        if function_name == 'client_relation':
            link = self.clientRelation(ppt_data, data_link, path +ppt_name)
        if not save_in_other:
            self.deleteSlide(link, 0)


if __name__ == '__main__':
    pass

    

