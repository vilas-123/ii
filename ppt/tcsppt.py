from pptx import Presentation
from pptx.chart.data import ChartData
from pptx.enum.chart import XL_CHART_TYPE,XL_LABEL_POSITION,XL_LEGEND_POSITION,XL_TICK_MARK
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE,PP_PLACEHOLDER
from pptx.util import Inches,Pt
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_THEME_COLOR
import math
import json
import os
import ast
import glob
import collections
import matplotlib
matplotlib.use('Agg') 
import matplotlib.pyplot as plt
import cartopy
import cartopy.io.shapereader as shpreader
import cartopy.crs as ccrs
import random
import numpy as np
import pandas as pd
from ppt.geo import GeographicalMap
from gearman import GearmanWorker
import redis
import requests
import traceback
from socketIO_client import SocketIO
import pickle
import re
# socketIO = SocketIO('localhost', 8054, transports=['websocket'])
# socketIO2 = SocketIO('localhost', 8077, transports=['websocket'])
class SocketConnection(object):
    def connect(self):
        socketIO.emit('authenticate', {'token': 'bot'})

    def disconnect(self):
        socketIO.disconnect()

class Ppt(object):
    def __init__(self):
         #opens existing ppt    
        self.title_list=['Company Overview','Financial Overview','SWOT Analysis','Strategy','ICT','Key People', "Client Relation", "Recent Development", "Geographical Presence"]
        self.gm_worker = GearmanWorker(["localhost:4730"])
        self.gm_worker.register_task("tata_ppt",self.powerpuffpoint)
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=12)
        self.max_tabs = 9
        self.path = "docs/All/"
        with open("./web/ui_config.json") as config:
            self.config = json.load(config)
        self.dic_slide_id = {}
        self.sorted_list = ["Company Overview","Financial Overview:Yearly","Financial Overview:Quarterly","SWOT Analysis","Strategy","ICT\nExpenditure By Channel","ICT\nExpenditure By Function","ICT\nExpenditure By Segment","Key People","Recent Development\nYearly Developments","Geographical Presence"]
        
        self.font_name = 'Calibri'          
        self.legend_font_size  = Pt(8)
        self.lable_font_size  = Pt(8)        
        self.table_header_font_size  = Pt(10)
        self.table_text_font_size  = Pt(12)
        self.min_rows=4
        self.max_rows=8
        
        self.data={}#self.openFile()[0]
        self.ttl = 800000
        self.ttl_all = 900
        self.geo_obj = GeographicalMap()
        self.ax = plt.axes(projection=ccrs.PlateCarree())
        self.redis_tab_label = ["company_name", "overview", "finance", "swot", "strategy", "ict",  "key_people", "recent_development", "geographic", "client_relation"  ]
        
        self.pos = {}
        self.left = 0      
        self.levels = {}
        self.level = 0
        self.availableImages = []
        self.pageLimit = 3
        self.image_ppl_path = "./web/people_images/"
        self.logo_path = "./ppt/logo.png"
        
        
    def pptNameCreator(self, data):
        # if isinstance(data, list):
        #     pptName = data[0]["company_name"]
        # else:
        #     pptName = data["company_name"]
        pptName = str(data['ppt_name'])
        pptName = re.sub(r'[^A-Za-z0-9 ]',r'_',pptName)
        pptName = re.sub(r'\s',r'',pptName)
        return pptName

        
    def powerpuffpoint(self, job, gm_job):
        try:
            json_data = json.loads(gm_job.data)
            # print json_data
            data = json_data["data"]
            ppt_name = str(json_data["ppt_name"])
            # ppt_name =  self.pptNameCreator(json_data)                     #str(json_data["ppt_name"])
            tab_label = str(json_data["tab_label"])
            channel = json_data["channel"]
            socket = json_data["socket_id"]
            response = dict(
                response_text = "Please get the Report here : http://" + str(self.config["serverip"]) + ":" + str(self.config["serverport"]) + "/docs/All/" + str(ppt_name).replace(".", "") + ".pptx",
                socket_id = socket,
                channel = channel,
                return_flag = "0",
                data_present_flag = False
            )
            exist_data = []
            redis_keys = self.redis_obj.keys(pattern = ppt_name)
            if not os.path.isfile('./ppt/default.pptx') : self.prs = Presentation();self.prs.save('./ppt/default.pptx')
            print tab_label
            self.prs = Presentation('./ppt/default.pptx')
            self.bullet_slide_layout = self.prs.slide_layouts[1]
            if ppt_name not in redis_keys:
                self.redis_obj.setex(ppt_name, self.ttl, json.dumps([tab_label]))
            else:
                exist_data = json.loads(self.redis_obj.get(ppt_name))
                exist_data = exist_data + [tab_label]
                self.redis_obj.setex(ppt_name, self.ttl, json.dumps(exist_data))
            if data:
                self.genrate_ppt(json.dumps(data), tab_label, ppt_name)
                self.redis_obj.setex(ppt_name+"_"+tab_label, self.ttl_all, json.dumps(data))
              
            if len(exist_data) == self.max_tabs:
                               
                print "reache !!!!!!!!!!!"

                # path = "../web/docs/All/" + str(ppt_name) + ".pptx"
                # prs = Presentation(path)
                if not os.path.isfile("../web/docs/All/" + ppt_name + ".pptx"):
                    self.prs = Presentation('./ppt/default.pptx')
                    # self.prs = Presentation("../web/docs/All/" + ppt_name + ".pptx")

                self.bullet_slide_layout = self.prs.slide_layouts[1]
                for tab in self.redis_tab_label:
                    r_key = str(ppt_name)+"_"+tab
                    if self.redis_obj.exists(r_key):
                        self.all_ppt(self.redis_obj.get(r_key), tab, ppt_name)
                if channel == "ui": # emit ppt to the location - tata   
                    socketIO = SocketIO('localhost', 8054, transports=['websocket'])
                    socketIO.emit("tata_ppt",dict(path = self.path + str(ppt_name) + ".pptx", sId = socket))
                    socketIO.disconnect()
                    del socketIO
                else:# emit ppt to the location - tatabot
                    print "emitting", response
                    socketIO = SocketIO('localhost', 8077, transports=['websocket'])
                    socketIO.emit("ppt_created",json.dumps(response))
                    socketIO.disconnect()
                    del socketIO
                if "req_obj_kable" in json_data:
                    pickle.loads(json_data["req_obj_kable"]).close()
                if "req_obj_discover" in json_data:
                    pickle.loads(json_data["req_obj_discover"]).close()
                if "req_obj_iv" in json_data:
                    req_obj_iv = pickle.loads(json_data["req_obj_iv"])
                    if req_obj_iv:
                        req_obj_iv.close()
                
        except Exception as e:
            print e, traceback.format_exc()
        return ""
            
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
        
    def bullet_style1(self,text_frame,title) :              
        p = text_frame.add_paragraph()
        text_frame.margin_bottom = Inches(0.05)
        text_frame.margin_top = Inches(0.05)
        run = p.add_run()
        run.text = title.lstrip()
        font = run.font
        font.name = self.font_name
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
        font.name = self.font_name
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
        font.name = self.font_name
        font.size = Pt(10)
        font.bold = False 
        font.italic  = False
        font.underline = False
        p.alignment = PP_ALIGN.JUSTIFY
        p.level = 3
        
    def slide_shapes(self,layout):
        slide_layout = self.prs.slide_layouts[layout]
        slide = self.prs.slides.add_slide(slide_layout)
        shapes = slide.shapes
        slide.shapes.add_picture(self.logo_path, Inches(11), Inches(0.3), Inches(2))
        if layout!=0:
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
            font.name = self.font_name
            font.size = self.table_header_font_size
            font.bold = False
        #print dir(slide.notes_slide._placeholders)
        return slide , shapes
    
    def delete_slide(self,i):   
        rId = self.prs.slides._sldIdLst[i].rId
        self.prs.part.drop_rel(rId)
        del self.prs.slides._sldIdLst[i]

    def topic(self, company_json, ppt_name):
        print "*"*100
        self.delete_slide(0)
        data = json.loads(company_json)
        print "Topic called::'", data
        slides, shapes=self.slide_shapes(0)
        text_frame = shapes.title.text_frame
        p = text_frame.paragraphs[0]
        run = p.add_run()
        run.text = data["company_name"].title()
        run.font.color.rgb = RGBColor(204, 82, 0)
        font = run.font
        font.name = self.font_name
        font.size = Pt(50)
        # font.bold = False
        font.italic = True
        p.alignment = PP_ALIGN.CENTER
        #shapes.title.text = data["company_name"].title()
        #subtitle = slides.placeholders[1]    
        #subtitle.text = "python-pptx was here!"
        self.prs.save(ppt_name+'.pptx')

    
    def company_overview(self,overview_json,ppt_name):
        # parsed = json.loads(overview_json);print json.dumps(parsed, indent=4, sort_keys=True)
        overview_data = json.loads(overview_json)   #print json.dumps(overview_data['overview'], indent=4, sort_keys=True);        
        data = {k: v for k, v in overview_data['overview'].items() if v}
        ft1=['website','founded','employees','headquarter','address','geographic_presence','class']
        ft2=['summarized_description','description']
        
        for d in[ft1,ft2]:
            slides, shapes = self.slide_shapes(1)
            #shapes.title.text = self.title_list[0] 
            text_frame = shapes.title.text_frame
            self.title_style(text_frame,self.title_list[0])
            
            cols = 2
            #rows = len(data.keys())+1
            rows = len(d)+1
            left = Inches(1.5)
            top = Inches(2)
            width = Inches(10.0)
            height = Inches(0.5)       
            table = shapes.add_table(rows, cols, left, top, width, height).table
            
            # set column widths
            table.columns[0].width = Inches(3.0)
            table.columns[1].width = Inches(7.0)
           
            #table.cell(0, 0).text_frame.auto_size=True
            #table.cell(0, 0).text_frame.word_wrap=True
      
            table.cell(0, 0).text ='Key Facts'
            cell = table.rows[0].cells[0]
            paragraph = cell.text_frame.paragraphs[0]
            paragraph.font.size = self.table_text_font_size
            paragraph.alignment = PP_ALIGN.JUSTIFY
                
            i=1
            for k,v in data.items():
                if k in d:
                    #table.cell(i,0).fill.background()          
                    if type(v) is list  : value = ", ".join(v)
                    else: value= v    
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
    
    
    def client_relation(self,overview_json,ppt_name):
        #parsed = json.loads(overview_json);print json.dumps(parsed, indent=4, sort_keys=True)
        overview_data = json.loads(overview_json)   #print json.dumps(overview_data['overview'], indent=4, sort_keys=True);
        data = {k: v for k, v in overview_data.items() if v}
        
        slides, shapes = self.slide_shapes(1)
        #shapes.title.text = self.title_list[0] 
        text_frame = shapes.title.text_frame
        self.title_style(text_frame,self.title_list[6])

        cols = 2
        rows = len(data.keys())+1
        left = Inches(1.5)
        top = Inches(1.5)
        width = Inches(10.0)
        height = Inches(0.5)       
        table = shapes.add_table(rows, cols, left, top, width, height).table
        
        # set column widths
        table.columns[0].width = Inches(3.0)
        table.columns[1].width = Inches(7.0)
       
        #table.cell(0, 0).text_frame.auto_size=True
        #table.cell(0, 0).text_frame.word_wrap=True
  
        table.cell(0, 0).text ='Service Label'
        table.cell(0, 1).text ='Value (m$)'
        i=1
        for k,v in data.items():
            #table.cell(i,0).fill.background()
            if type(v) is list  : value = ", ".join(v)
            else: value= v    
            for j in [0,1]:
                cell = table.rows[i].cells[j]
                paragraph = cell.text_frame.paragraphs[0]
                paragraph.font.size = self.table_text_font_size
                paragraph.font.color.rgb = RGBColor(12, 34, 56)
                paragraph.alignment = PP_ALIGN.JUSTIFY
            table.cell(i, 0).text = k.title().replace("_", " ")
            table.cell(i, 1).text = str(value)
            i += 1
        
        self.prs.save(ppt_name+'.pptx')
        
        
    def financial_overview(self, findata, ppt_name):
        findata = json.loads(findata)
            #print d_data
        slides, shapes=self.slide_shapes(1)
        text_frame = shapes.title.text_frame
        self.title_style(text_frame,self.title_list[1])
        z=0
        txt=[]
        
        for d_data in [findata.get("yearly", {}),findata.get("quarterly", {})]:
             if d_data:  
                cat= d_data.keys()
                
                result=[]        
                for c in cat:          
                    for d in d_data[c]:
                        for k,v in d.items():                    
                            result.append([c,k,v])
                
                df = pd.DataFrame(result)
                
                n_df = df.loc[df[1] != "text"]
                txt_df = df.loc[df[1] == "text"]
                #print txt_df[2]
                txt.append(txt_df[2])
                
                chart_data = ChartData()       
                chart_data.categories = set(n_df[1])
                for i in set(n_df[0]):
                    # print df.loc[df[1] == i][2];print ""
                    chart_data.add_series(i, n_df.loc[n_df[0] == i][2])
                
                if z==0:
                    x, y, cx, cy = Inches(1), Inches(2.5), Inches(5), Inches(4)
                    c_til="Yearly"
                else:
                    x, y, cx, cy = Inches(7), Inches(2.5), Inches(5), Inches(4)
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
                font.name = self.font_name
                font.size = self.lable_font_size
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
                chart.legend.font.size = self.legend_font_size
                
                plot = chart.plots[0]
                plot.has_data_labels = True
                data_labels = plot.data_labels
                
                data_labels.font.size = Pt(6)
                #data_labels.font.color.rgb = RGBColor(0x0A, 0x42, 0x80)
                data_labels.position = XL_LABEL_POSITION.INSIDE_END        
            
        #print txt
        slides1, shapes1=self.slide_shapes(1)
        text_frame1 = shapes1.title.text_frame
        self.title_style(text_frame1,self.title_list[1])
        body_shape = shapes1.placeholders[1]
        tf = body_shape.text_frame
        k=0
        for item in txt:
            if k == 0 : ttl="Yearly"
            if k == 1 : ttl="Quarterly"
            self.bullet_style2(tf,ttl)
            for it in item:
                self.bullet_style3(tf,it)
            k += 1    
        self.prs.save(ppt_name +'.pptx')
        
# ************************************* in 2 slides        
        # z=0
        # for d_data in [findata['yearly'],findata['quarterly']]:
        #     #print d_data
        #     slides, shapes=self.slide_shapes(1)
        #     text_frame = shapes.title.text_frame
        #     if z==0 : tt = ":Yearly"
        #     else : tt = ":Quarterly"
        #     self.title_style(text_frame,self.title_list[1]+tt)
        #     
        #     z+=1
        #     cat= d_data.keys()
        # 
        #     result=[]        
        #     for c in cat:          
        #         for d in d_data[c]:
        #             for k,v in d.items():                    
        #                 result.append([c,k,v])
        # 
        #     df = pd.DataFrame(result)          
        #     n_df = df.loc[df[1] != "text"]
        #     
        #     chart_data = ChartData()       
        #     chart_data.categories = set(n_df[1])
        #     for i in set(n_df[0]):
        #         # print df.loc[df[1] == i][2];print ""
        #         chart_data.add_series(i, n_df.loc[n_df[0] == i][2])
        #     
        #     x, y, cx, cy = Inches(1), Inches(2.5), Inches(10), Inches(4)
        #     chart = slides.shapes.add_chart( XL_CHART_TYPE.LINE_MARKERS_STACKED, x, y, cx, cy, chart_data).chart
        #     #chart = slides.shapes.add_chart( XL_CHART_TYPE.LINE_STACKED, x, y, cx, cy, chart_data).chart
        #     category_axis = chart.category_axis
        #     #category_axis.has_major_gridlines = True
        #     category_axis.minor_tick_mark = XL_TICK_MARK.OUTSIDE
        #     category_axis.tick_labels.font.italic = True
        #     category_axis.tick_labels.font.size = Pt(10)
        #     category_axis.tick_labels.font.bold = True
        #     
        #     value_axis = chart.value_axis
        #     #value_axis.maximum_scale =100000.0
        #     value_axis.minor_tick_mark = XL_TICK_MARK.OUTSIDE
        #     value_axis.has_minor_gridlines = True
        #     
        #     tick_labels = value_axis.tick_labels
        #     #tick_labels.number_format = '0"%"'
        #     tick_labels.font.bold = True
        #     tick_labels.font.size = Pt(10)
        #     tick_labels.font.italic = True
        #     
        #     chart.has_legend = True
        #     chart.legend.include_in_layout = False
        #     chart.series[0].smooth = False
        #     chart.legend.position = XL_LEGEND_POSITION.RIGHT
        #     chart.legend.font.size = self.legend_font_size
        #     
        #     plot = chart.plots[0]
        #     plot.has_data_labels = True
        #     data_labels = plot.data_labels
        #     
        #     data_labels.font.size = Pt(6)
        #     #data_labels.font.color.rgb = RGBColor(0x0A, 0x42, 0x80)
        #     data_labels.position = XL_LABEL_POSITION.INSIDE_END        
        #     
        #     self.prs.save(ppt_name +'.pptx')  
        
# *********************************  bar graph      
#         for k in findata["yearly"]:
#            
#             slides, shapes = self.slide_shapes(1)
#             # slide = self.prs.slides.add_slide(self.prs.slide_layouts[5])
#             
#             cat_list = findata["yearly"][k]
#             #first txbox
#             title_tf = shapes.title.text_frame
#             self.title_style(title_tf,self.title_list[1]+":Yearly")
#             # left  # top  width = height = Inches(2)                       
#             sub_tf = shapes.title.text_frame
#             self.subtitle_style(sub_tf,k)
#             # title_txBox = slide.shapes.add_textbox(Inches(4), Inches(0.2), Inches(2), Inches(2))
#             # title_tf = title_txBox.text_frame
#             self.text_style(sub_tf,[val for v in cat_list for key,val in v.iteritems()][-1])
#  
#             # sub_p.font.size = Pt(10)
#                
#             val_tuple = tuple([val for v in cat_list for val in v.values()][:-1])
#             key_list = [j for i in cat_list for j in i][:-1]
#             
#             # define chart data ---------------------
#             chart_data = ChartData()
#             chart_data.categories = key_list
#             chart_data.add_series('Series 1', val_tuple)
#             
#             # add chart to slide --------------------
#             x, y, cx, cy = Inches(2), Inches(2.5), Inches(10), Inches(4.5)
#             
#             chart = slides.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, x, y, cx, cy, chart_data).chart
#             
#             plot = chart.plots[0]
#             plot.has_data_labels = True
# 
#             data_labels = plot.data_labels
#             #data_labels.font.bold = True            
#             data_labels.font.size = Pt(10)
#             data_labels.font.color.rgb = RGBColor(0x00, 0x00, 0x00)
#             data_labels.position = XL_LABEL_POSITION.INSIDE_END
#             
#             
#             category_axis = chart.category_axis
#             category_axis.axis_title.text_frame.text = "Year"
#             category_axis.tick_labels.font.bold = True
#             category_axis.tick_labels.font.size = Pt(12)
#             #category_axis.has_major_gridlines = True
#             #category_axis.minor_tick_mark = XL_TICK_MARK.OUTSIDE
#             
#             
#             value_axis = chart.value_axis
#             if "format" in findata and "currency" in findata:
#                 value_axis.axis_title.text_frame.text = findata["currency"]+" "+ (findata["format"]).title()
#             value_axis.has_minor_gridlines = True
#             value_axis.minor_tick_mark = XL_TICK_MARK.OUTSIDE
#             
#             tick_labels = value_axis.tick_labels
#             tick_labels.font.bold = True
#             tick_labels.font.size = Pt(12)
# #---------------------------------quarterly
#         #if 'quarterly' in findata and findata['quarterly']:
#         for k in findata['quarterly']:
#             slides, shapes = self.slide_shapes(1)
#             # slide = self.prs.slides.add_slide(self.prs.slide_layouts[5])
#             
#             cat_list = findata["quarterly"][k]
#             #first txbox
#             title_tf = shapes.title.text_frame
#             self.title_style(title_tf,self.title_list[1]+":Quarterly")
#             # left  # top  width = height = Inches(2)                       
#             sub_tf = shapes.title.text_frame
#             self.subtitle_style(sub_tf,k)
#             
#             self.text_style(sub_tf,[val for v in cat_list for key,val in v.iteritems()][-1])
#             # input for chart:
#             val_tuple = tuple([val for v in cat_list for val in v.values()][:-1])
#             key_list = [j for i in cat_list for j in i][:-1]
#             # define chart data ---------------------
#             chart_data = ChartData()
#            
#             chart_data.categories = key_list
#             
#             chart_data.add_series('Series 1', val_tuple)
#             #format for chart
#            
#             
#             # add chart to slide --------------------
#             x, y, cx, cy = Inches(2), Inches(2.5), Inches(10), Inches(4.5)
#             chart=slides.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, x, y, cx, cy, chart_data)
#             plot = chart.chart.plots[0]
#             plot.has_data_labels = True
# 
#             data_labels = plot.data_labels
#             #data_labels.font.bold = True            
#             data_labels.font.size = Pt(10)
#             data_labels.font.color.rgb = RGBColor(0x00, 0x00, 0x00)
#             data_labels.position = XL_LABEL_POSITION.INSIDE_END
#             
#             category_axis = chart.chart.category_axis
#             category_axis.axis_title.text_frame.text = "Quarterly"
#             category_axis.has_major_gridlines = True
#             category_axis.minor_tick_mark = XL_TICK_MARK.OUTSIDE
#             category_axis.tick_labels.font.bold = True
#             category_axis.tick_labels.font.size = Pt(12)
#             
#             value_axis = chart.chart.value_axis
#             if "format" in findata and "currency" in findata:
#                 value_axis.axis_title.text_frame.text = findata["currency"]+" "+ (findata["format"]).title()
#             #value_axis.has_minor_gridlines = True
#             value_axis.minor_tick_mark = XL_TICK_MARK.OUTSIDE
#             
#             tick_labels = value_axis.tick_labels
#             tick_labels.font.bold = True
#              tick_labels.font.size = Pt(12)
#                         
#         self.prs.save(ppt_name +'.pptx')     
 
    def __fillBackgroundColor1__(self, body_shape):
        body_shape.fill.solid()
        body_shape.fill.fore_color.rgb = RGBColor(0x3F, 0x2c, 0x36)
        body_shape.fill.fore_color.theme_color = MSO_THEME_COLOR.ACCENT_1
        body_shape.fill.fore_color.brightness = 0.85
        
    def swot_analysis(self,swot_json, ppt_name):
        swot_data = json.loads(swot_json)   #print json.dumps(overview_data['overview'], indent=4, sort_keys=True);        
        data = {k: v for k, v in swot_data['swot'].items() if v}
        wordlimit_perslide=2000
        for k in ["strengths_summarized", "weaknesses_summarized","opportunities_summarized","threats_summarized"]:
            if k in data:
                v = data[k]
                #tf.text = k.title().replace("_", " ")   
                # if type(v) is list:
                #     cnt = 0;
                #     for element in v:
                #         count = 0
                #         if type(element) is dict:
                #             if cnt == 2 or cnt == 0 :
                #                 if cnt == 2:
                #                     cnt = 0;
                #                 slides, shapes = self.slide_shapes(1)
                #                 #shapes.title.text = self.title_list[2]
                #                 text_frame = shapes.title.text_frame
                #                 self.title_style(text_frame,self.title_list[2])
                #                 
                #                 body_shape = shapes.placeholders[1]
                #                 # body_shape.fill.solid()
                #                 # body_shape.fill.fore_color.rgb = RGBColor(0xff, 0x99, 0xcc)
                #                 # body_shape.fill.fore_color.theme_color = MSO_THEME_COLOR.ACCENT_1
                #                 # body_shape.fill.fore_color.brightness = 0.85
                #                 # import pdb
                #                 # pdb.set_trace()
                #                 tf = body_shape.text_frame
                #                 
                #                 # tf.margin_bottom = Inches(0.08)
                #                 # tf.margin_left = 0
                #                 # tf.word_wrap = False
                #                 
                #                 self.bullet_style1(tf, k.title().replace("_", " ") )
                #             self.bullet_style2(tf,element.get('Title'))
                #             self.bullet_style3(tf,element.get('Description'))
                #             cnt = cnt + 1;
                ns=1
                part2=""
                count=0
                i=0
                if type(v) is list:
                    for element in v:
                        i +=1
                        if ns==1:                        
                            slides, shapes = self.slide_shapes(1)
                            #shapes.title.text = self.title_list[2]
                            text_frame = shapes.title.text_frame
                            self.title_style(text_frame,self.title_list[2])                
                            body_shape = shapes.placeholders[1]
                            tf = body_shape.text_frame
                            self.bullet_style1(tf, k.title().replace("_", " ") )
                            ns=0
                                              
                        #print len(element.get('Title')) + len(element.get('Description'))
                        if part2 !="":
                            count=count+len(part2)
                            self.bullet_style3(tf,part2)
                            part2=""
                            
                        count=count +len(element.get('Title'))+len(element.get('Description'))
                        
                        if count < wordlimit_perslide:                         
                            self.bullet_style2(tf,element.get('Title'))
                            self.bullet_style3(tf,element.get('Description'))
                        else :
                            #print(count - wordlimit_perslide)
                            part1= element.get('Description')[:-(count - wordlimit_perslide)]
                            part2= element.get('Description')[-(count - wordlimit_perslide):]
                            part2_list = part2.split()
                            part1_list = part1.split()               
                            if len(part1_list) !=0 :
                                insert = part1_list[-1]+ part2_list[0]
                                part1_list[-1] = ""
                            else :
                                insert = part2_list[0]
                                
                            part2_list[0] = insert
                            part1 = ' '.join(part1_list)
                            part2 =' '.join(part2_list)
                            
                            self.bullet_style2(tf,element.get('Title'))
                            self.bullet_style3(tf,part1)                    
                            ns=1    
                            count=0
                
                        if part2 !="" and i==len(v):
                            slides, shapes = self.slide_shapes(1)
                            #shapes.title.text = self.title_list[2]
                            text_frame = shapes.title.text_frame
                            self.title_style(text_frame,self.title_list[2])                
                            body_shape = shapes.placeholders[1]
                            tf = body_shape.text_frame
                            self.bullet_style1(tf, k.title().replace("_", " ") )
                            self.bullet_style3(tf,part2)
                    
            self.prs.save(ppt_name+'.pptx')
            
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
        
    def ict(self,ict_json,ppt_name):
        
        ict_data = json.loads(ict_json)
        for key,data in sorted(ict_data.items()):           
            if key == 'byFunction' or key == 'byChannel':
                            
                slides, shapes=self.slide_shapes(1)
                #shapes.title.text = self.title_list[4]
                text_frame = shapes.title.text_frame
                self.title_style(text_frame,self.title_list[4])
                
                #slides.placeholders[1] .text = "Expenditure By" + key.replace("by", " ").title()
                #print dir(shapes.title.text)
                text_frame1 = shapes.title.text_frame
                self.subtitle_style(text_frame1,"Expenditure By" + key.replace("by", " ").title())
                
                name = [d['name'] for d in data if d['name'] != 'Total ICT Expenditure']
                y = [d['y'] for d in data if d['name'] != 'Total ICT Expenditure']          
                
                total_ict = [d['y'] for d in data if d['name'] == 'Total ICT Expenditure']
                
                chart_data = ChartData()
                chart_data.categories = name
                chart_data.add_series('Series 1', tuple(y))       
                x, y, cx, cy = Inches(1), Inches(2.5), Inches(10), Inches(4)
                chart = shapes.add_chart(XL_CHART_TYPE.PIE, x, y, cx, cy, chart_data).chart
                #chart = shapes.add_chart(XL_CHART_TYPE.DOUGHNUT_EXPLODED, x, y, cx, cy, chart_data).chart
                
                chart.has_title = True
                chart.chart_title.has_text_frame= True
                tf=chart.chart_title.text_frame
                p = tf.add_paragraph()
                run = p.add_run()
                run.text = str(total_ict[0]) +' Total ICT Expenditure' 
                font = run.font
                font.name = self.font_name
                font.size = self.lable_font_size
                font.bold = False
                
                #chart.chart_title.text_frame.text = str(total_ict[0]) +' Total ICT Expenditure'              
                
                chart.has_legend = True
                chart.legend.position = XL_LEGEND_POSITION.RIGHT               
                chart.legend.include_in_layout = False
                
                chart.plots[0].has_data_labels = True               
                data_labels = chart.plots[0].data_labels  
                data_labels.number_format = '0%'
                data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
                #print dir(data_labels )
                chart.legend.font.size = self.legend_font_size
                data_labels.font.size = self.lable_font_size
                chart.legend.font.name = self.font_name 
                data_labels.font.name = self.font_name  
                data_labels.font.color.rgb = RGBColor(0x0A, 0x42, 0x80)
                self.prs.save(ppt_name+'.pptx')
                
            elif key == 'bySegment':
                myList=[]
                for k,v in data.items():
                    t1 = k.title()
                    t0 = v.get('value')
                    subSegment=v.get('subSegment')
                    if subSegment:
                        for item in subSegment:
                            t2 = item['value']
                            t3 = item['name'].title()                        
                            myList.append([t0, t1, t2, t3])
                    if k.title()== 'Other':
                        myList.append([t0, t1,'-', '-'])
                
                #other_index = [item[1] for item in myList].index("Other")
                myList.append(myList.pop([item[1] for item in myList].index("Other")))                        
                
                #print len(myList)                                                   
                rows =  12  
                cols = 4
                left = Inches(1.5)
                top = Inches(2.5)
                width = Inches(10.0)
                height = Inches(0.5)
                #print len(list(self.chunks(myList, rows)))
                
                #for lst_element in list(self.chunks(myList, rows)):
                for lst_element in list(self.chunks_by_rows(myList)):
                   
                    lst_element.insert(0, ['US$M','Segments','US$M','Sub-Segments'])
                    slides, shapes=self.slide_shapes(1)
                    #shapes.title.text = self.title_list[4]
                    text_frame = shapes.title.text_frame
                    self.title_style(text_frame,self.title_list[4])
                    
                    #slides.placeholders[1] .text = "Expenditure By" + key.replace("by", " ").title()
                    text_frame1 = shapes.title.text_frame
                    self.subtitle_style(text_frame1,"Expenditure By" + key.replace("by", " ").title())
                    
                    table = shapes.add_table(len(lst_element), cols, left, top, width, height).table                   
                    # set column widths
                    table.columns[0].width = Inches(1.0)
                    table.columns[1].width = Inches(2.5)
                    table.columns[2].width = Inches(1.0)
                    table.columns[3].width = Inches(5.5)
   
                    i=0
                    for item in lst_element :
                        for j in range(len(item)):
                            cell = table.rows[i].cells[j]
                            paragraph = cell.text_frame.paragraphs[0]
                            paragraph.font.size = self.table_text_font_size
                            paragraph.font.color.rgb = RGBColor(12, 34, 56)
                            paragraph.alignment = PP_ALIGN.JUSTIFY
                            if lst_element[i-1][1] != lst_element[i][1] and (j==0 or j==1):
                                table.cell(i, j).text = item[j]
                            elif j==2 or j==3: table.cell(i, j).text = item[j]                            
                        i += 1                        
                    self.prs.save(ppt_name+'.pptx')
            
   
    def recentDev(self,redevdata,ppt_name):
        redevdata = json.loads(redevdata)
        # print redevdata
        # import pdb
        # pdb.set_trace()
        max_rows= 10
        min_rows = 4
        dev_data = collections.OrderedDict(sorted(redevdata.items()))
        for k,v in dev_data.items():
            
            chunk_list = self.chunks_by_rows(v)                
            for val in chunk_list:                                
                slides, shapes = self.slide_shapes(1)
                text_frame = shapes.title.text_frame
                self.title_style(text_frame,self.title_list[7])            
                self.subtitle_style(text_frame,"Yearly Developments")
                 
                rows = len (val)+1
                cols = 1                         
                left = Inches(1.5)
                top = Inches(2)
                width = Inches(10.0)
                height = Inches(0.5)            
                table = slides.shapes.add_table(rows, cols, left, top, width, height).table            
                table.columns[0].width = Inches(10) 
                table.cell(0, 0).text = k
                
                i=1           
                for value in val:      
                    table.cell(i, 0).text = value
                    cell = table.rows[i].cells[0]
                    paragraph = cell.text_frame.paragraphs[0]
                    paragraph.font.size = self.table_text_font_size
                    paragraph.font.color.rgb = RGBColor(12, 34, 56)
                    paragraph.alignment = PP_ALIGN.JUSTIFY
                    i +=1    
    
            self.prs.save(ppt_name+'.pptx')
    
    def __fillBackgroundColor__(self, body_shape):
        body_shape.fill.solid()
        body_shape.fill.fore_color.rgb = RGBColor(0x3F, 0x2c, 0x36)
        body_shape.fill.fore_color.theme_color = MSO_THEME_COLOR.ACCENT_1
        body_shape.fill.fore_color.brightness = 0.85
    
    def strategy(self, strategy_data, ppt_name):
        strategy_data = json.loads(strategy_data)
        # strategy_data = strategy_data['data']
        slides, shapes = self.slide_shapes(1)
        text_frame = shapes.title.text_frame
        self.title_style(text_frame, self.title_list[3])
        body_shape = shapes.placeholders[1]
        self.__fillBackgroundColor__(body_shape)

        tf = body_shape.text_frame

        tf.margin_bottom = Inches(0.08)
        tf.margin_left = 0
        tf.word_wrap = False

        lengthDict = self.doStrategy(strategy_data, tf)
        self.doStrategy(strategy_data, tf, True, lengthDict)

        self.prs.save(ppt_name+'.pptx')

    def doStrategy(self, strategy_data, tf, doPrint=False, lengthDict=0):
        k = 0
        for eachStretegy in strategy_data:
            if "text" in eachStretegy:
                text = eachStretegy["text"]
                # send text to print
                if doPrint:
                    # print "+++", text
                    tf.text = text.title()
                    tf.paragraphs[0].font.size = Pt(14)
                    

            if "subtext" in eachStretegy:
                subtext1 = eachStretegy["subtext"]
                if subtext1:
                    if "sub_heading" in subtext1:
                        subHeading = subtext1["sub_heading"]
                        if subHeading:
                            if doPrint:
                                p = tf.add_paragraph()
                                p.text = subHeading
                                p.level = 1
                                p.font.size = Pt(12)
                    if "subtext" in subtext1:
                        subtext2 = subtext1["subtext"]
                        if subtext2:
                            if isinstance(subtext2, list):
                                for each in subtext2:
                                    if "heading" in each:
                                        text2 = each["heading"]
                                        # send text2 to print
                                        if doPrint:
                                            # print "***", text2
                                            p = tf.add_paragraph()
                                            p.text = text2
                                            p.level = 2
                                            p.font.size = Pt(10)
                                            p.font.bold = True
                                            p = tf.add_paragraph() # Add the new Line
                                            p.font.size = Pt(10)
                                    if "subtext" in each:
                                        subtext3 = each["subtext"]
                                        # send subtext3 to print

                                        if doPrint:
                                            # print "%%%", subtext3
                                            self.__printTextinSlide__(tf, subtext3)

                                            if self.takeNewSlide(k, lengthDict):
                                                ##############################
                                                # print "______________ADD NEW SLIDE----------------"
                                                slides, shapes = self.slide_shapes(1)
                                                # shapes.title.text = self.title_list[3]
                                                text_frame = shapes.title.text_frame
                                                self.title_style(text_frame, self.title_list[3])
                                                body_shape = shapes.placeholders[1]
                                                tf = body_shape.text_frame

                                                tf.margin_bottom = Inches(0.08)
                                                tf.margin_left = 0
                                                tf.word_wrap = False

                                                self.__fillBackgroundColor__(body_shape)
                                                ##############################
                                        k = k + 1
        return k

    def takeNewSlide(self, k, lengthDict):
        if k == lengthDict - 1:
            return False
        else:
            return True

    def __printTextinSlide__(self, tf, txtList):
        for line in txtList:
            p = tf.add_paragraph()
            p.text = line
            p.level = 3
            p.font.size = Pt(12)
            # p = tf.add_paragraph() # Add the new Line
            # p.font.size = Pt(12)

    def key_people(self,key_data,ppt_name):
        self.pos={}
        self.levels={}
        self.availableImages=[]
        key_data = json.loads(key_data)
        if type(key_data) is list:
            data=key_data[0]
        elif type(key_data) is dict:
            data=key_data
        parentName=data["fullName"].encode("utf-8")        
        self.availableImages=glob.glob(self.image_ppl_path+ '*.png')
        self.availableImages.extend(glob.glob(self.image_ppl_path+ '*.jpg'))
        self.nodeAdder(parentName, data["children"])
        self.nodePosition(ppt_name,str(parentName).replace("."," "))
        self.printer(ppt_name)
       
    def nodeAdder(self,parentName="",children=[]):        
        for child in children:
            self.nodeCreator(parentName,"{0}{1}{2}{1}{3}".format(child["fullName"].encode("utf-8"),",,",child["title"].encode("utf-8"),child["image_url"].encode("utf-8")))
            if child["children"]:
                self.nodeAdder("{0}{1}{2}{1}{3}".format(child["fullName"].encode("utf-8"),",,",child["title"].encode("utf-8"),child["image_url"].encode("utf-8")),child["children"])
           
    def nodeCreator(self,parentName,childName):      
        if parentName not in self.pos:
          self.companyName=parentName         
          self.pos[parentName]={"level":self.level}          
        if childName not in self.pos:
          level=(self.pos[parentName]["level"]+ 1 )                
          self.pos[childName]={"level":level}   
          self.setLevels(childName)   
         
    def setLevels(self,childName):       
        if self.pos[childName]["level"] not in self.levels:
            self.levels[self.pos[childName]["level"]] = [childName]
        else:
            self.levels[self.pos[childName]["level"]].append(childName)
            
    def nodePosition(self, ppt_name,companyName):
        page=0
        check =True
        nodeCounter=1
        left = Inches(2.3)
        top = Inches(2)
        width=Inches(1.3)
        height=Inches(1.2) 
        for levels in self.levels:        
            for nodeinfo in self.levels[levels]:
                if not nodeCounter%3:                    
                    if not nodeCounter%6:
                        if page<self.pageLimit:
                            left = Inches(2.3)
                            top = Inches(2)
                            self.addslide()
                            self.addNode(companyName,nodeinfo,left,top,width,height)
                            nodeCounter=1
                            page+=1
                        else:
                            self.printer(ppt_name)
                    else:                        
                        left = Inches(2.3)
                        top = top +Inches(2.5)
                        self.addNode(companyName,nodeinfo,left,top,width,height)
                        nodeCounter+=1                      
                        
                else:
                    if check:             
                        self.addslide()
                        page+=1
                        self.addNode(companyName,nodeinfo,left,top,width,height)
                        check=False                        
                    else:                        
                        left=left+Inches(3)
                        self.addNode(companyName,nodeinfo,left,top,width,height)
                        nodeCounter+=1
                      
    def downloadImage(self, name,url):        
        imageResponse=requests.get(url)
        if imageResponse.status_code == 200 :
            with open(self.image_ppl_path+name, 'wb') as imageFile:
                    imageFile.write(imageResponse.content)
                    return True
        else:
            return False
                        
    def addNode(self,companyName, nodeinfo,left,top,width,height):
        image=True
        name,designation,url=nodeinfo.split(",,")[0].strip(),nodeinfo.split(",,")[1].strip(),nodeinfo.split(",,")[-1].strip()
        nameWithCompanyName=str(name+"_"+companyName).replace(" ","_")
        for imagePaths in self.availableImages:
            imageName = imagePaths.split("/")[-1].split(".")[0]
            if imageName == nameWithCompanyName:
                image=False
                pic=self.slide.shapes.add_picture(imagePaths, left, top,width, height)
                break
        
        if image:
            try:
               if url:
                    if "png" == url.split(".")[-1]:
                        if self.downloadImage(nameWithCompanyName+".png", url):
                            pic=self.slide.shapes.add_picture(self.image_ppl_path + nameWithCompanyName +".png", left, top,width, height)
                        else:
                            pic=self.slide.shapes.add_picture(self.image_ppl_path + "default.jpg", left, top,width, height)
                    else:
                        if self.downloadImage(nameWithCompanyName+".jpg", url):
                            pic=self.slide.shapes.add_picture(self.image_ppl_path+nameWithCompanyName+".jpg", left, top,width, height)
                        else:
                            pic=self.slide.shapes.add_picture(self.image_ppl_path + "default.jpg", left, top,width, height)
            except Exception:
                pic=self.slide.shapes.add_picture(self.image_ppl_path + "default.jpg", left, top,width, height)
                print "IMAGE NOT FOUND"
            
        nodetext="{0}".format(name)
        textBox=self.shapes.add_textbox(left, top+Inches(1.3),  Inches(1.3), 0)
        self.nodeFormatting(textBox,nodetext,color=1)
        # print len(designation.split())
        # if len(designation.split())>5:
        if "," in designation:
            designation,domain=designation.split(",")[0].strip(),designation.split(",")[1].strip()
            nodetext="{0}".format(designation)
            textBox=self.shapes.add_textbox(left-Inches(0.9), top+Inches(1.5), Inches(3), 0)#left-Inches(0.9)
            self.nodeFormatting(textBox,nodetext,color=0)
            if len(domain.split())>5:
                domain=domain.split()
                count=1
                position=""
                check=False
                shifter=0
                for word in domain:
                    if count <4:
                        position= position+" "+word.strip()
                        count+=1
                        check=True
                    else:
                        check=False
                        nodetext="{0}".format(position.strip())
                        textBox=self.shapes.add_textbox(left-Inches(1.35), top+Inches(1.6+(0.1*shifter)), Inches(4), 0)#left-Inches(0.9)
                        self.nodeFormatting(textBox,nodetext,color=0)
                        position=word.strip()
                        count =1
                        shifter+=1
                if check:
                    nodetext="{0}".format(position.strip())
                    textBox=self.shapes.add_textbox(left-Inches(1.35), top+Inches(1.6+(0.1*shifter)), Inches(4), 0)
                    self.nodeFormatting(textBox,nodetext,color=0)
                
            else:
                nodetext="{0}".format(domain.strip())
                textBox=self.shapes.add_textbox(left-Inches(1.35), top+Inches(1.6), Inches(4), 0)#left-Inches(0.9)
                self.nodeFormatting(textBox,nodetext,color=0)
            
            
        else:
            designation=designation.split()
            count=1
            position=""
            check=False
            shifter=0
            for word in designation:
                if count <4:
                    position= position+" "+word.strip()
                    count+=1
                    check=True
                else:
                    check=False
                    nodetext="{0}".format(position.strip())
                    textBox=self.shapes.add_textbox(left-Inches(0.9), top+Inches(1.5+(0.1*shifter)), Inches(3), 0)
                    self.nodeFormatting(textBox,nodetext,color=0)
                    position=word.strip()
                    count =1
                    shifter+=1
            if check:
                nodetext="{0}".format(position.strip())
                textBox=self.shapes.add_textbox(left-Inches(0.9), top+Inches(1.5+(0.1*shifter)), Inches(3), 0)
                self.nodeFormatting(textBox,nodetext,color=0)
        
                
        # else:
        #     nodetext="{0}".format(designation.strip())
        #     textBox=self.shapes.add_textbox(left-Inches(0.9), top+Inches(1.5), Inches(3), 0)
        #     self.nodeFormatting(textBox,nodetext,color=0)

        #print nodetext
        
    def nodeFormatting(self,textBox,data,color):         
        text_frame = textBox.text_frame        
        p = text_frame.paragraphs[0]
        run = p.add_run()
        font = run.font
        font.name = 'Times New Roman'        
        if color==1:
            font.size = Pt(10)
            font.bold = True
            font.italic = None
            font.color.theme_color = MSO_THEME_COLOR.ACCENT_2
        else:
            font.size = Pt(9)
            font.bold = True            
            font.italic = None
            font.color.theme_color = MSO_THEME_COLOR.ACCENT_4
        run.text = data.strip()
        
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
        #tf.text = "This is text inside a textbox"
        #print dir(tf)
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
           
    def printer(self,ppt_name):      
        self.prs.save(ppt_name+'.pptx')
        
    def geographyMap(self,dict_of_countries,ppt_name):
        img_path = ppt_name + '.jpeg'
        self.geo_obj.generateMap(dict_of_countries, img_path)
        slides, shapes = self.slide_shapes(1)        
        #shapes.title.text = self.title_list[0] 
        text_frame = shapes.title.text_frame
        self.title_style(text_frame,self.title_list[8])
        # left = Inches(0)
        # top = Inches(1.5)
        # height = Inches(4)
                        
        left = Inches(1.5)
        top = Inches(2.5)
        height = Inches(4)
        pic = slides.shapes.add_picture(img_path, left, top, height=height)
        self.prs.save(ppt_name+'.pptx')
        
    def getText(self, prs , path):
        # making dict for each slide describing its Id and position in slide
        slideIdList = []
        length = len(prs.slides)
        for index,slide in enumerate(prs.slides):
            slideIdList.append(slide.slide_id)
            for shape in slide.shapes:
                if shape.has_text_frame:
                    heading = str(shape.text.strip())
                    if heading:
                        if heading not in self.dic_slide_id.keys():
                            self.dic_slide_id[heading] =  [[slide.slide_id,prs.slides.index(slide)]]
                        else:
                            self.dic_slide_id[heading].append([slide.slide_id,prs.slides.index(slide)])
                        break
        min_value = sorted(self.dic_slide_id.values())[0][0]
        # for heading in self.sorted_list:
        #         print str(self.dic_slide_id[heading]) + " " + heading + "\n"
        
        self.move_slide( prs , slideIdList , path)
            
    def move_slide(self , prs, slideIdList , path):
        
        # reading xml and xmlIndex of slides from presentation
        slideNo = 0
        slideDict = self.dic_slide_id
        xmlSlideIdList = []
        xml_slides = prs.slides._sldIdLst
        slides = list(xml_slides)

        sld_all=[]
        for slide in slides:
            xmlSlideIdList.append(slide.id)               
        
        for slide in slides:
            xmlSlideIdList.append(slide.id)
            
        # sorting xml of slides
        for sec in self.sorted_list[::-1]:
            sectionList1 = []
            for key,val in slideDict.items():
                # print key
                if sec in key:
                    sectionList1.append(slideDict[key])
            # print(sectionList1)
            sectionIds = []
            for secList in sectionList1:
                for sectionSlide in secList:
                    sectionIds.append(sectionSlide[1])           
            # print sec
            # print sectionIds
            sld_all.append(sectionIds)

            # for sectionIndex in sectionIds[::-1]:
            # #for sectionIndex in sectionIds:    
            #     #print sectionIndex
            #     xml_slides.remove(slides[sectionIndex])
            #     xml_slides.insert(slideNo , slides[sectionIndex])
            #     slideNo =+ 1
        
        slideNo1=1
        for si in sld_all[::-1]:
            for sectionIndex in si:
            #for sectionIndex in sectionIds:    
                #print sectionIndex
                xml_slides.remove(slides[sectionIndex])
                xml_slides.insert(slideNo1 , slides[sectionIndex])
                # print(sectionIndex,slideNo1)
                slideNo1 += 1
                
        prs.save(path)
        
        # # reading new xml order of slides
        # prs = Presentation(path)
        # finalxmlSlideIdList = []
        # xml_slides = prs.slides._sldIdLst
        # slides = list(xml_slides)
        # for slide in slides:
        #     finalxmlSlideIdList.append(slide.id)
        # #print(len(finalxmlSlideIdList))
        # 
        # # moving top slide to bottom
        # xml_slides.remove(slides[0])
        # xml_slides.insert(len(finalxmlSlideIdList) , slides[0])
        # prs.save(path)
        
    def genrate_ppt(self, data_json,tab_lable,ppt_name):
        tab_lable = "./web/docs/" + tab_lable
        print tab_lable
        if not os.path.exists(tab_lable) : os.makedirs(tab_lable)
        if os.path.isfile(tab_lable+'/'+ppt_name+'.pptx') : os.remove(tab_lable+'/'+ppt_name+'.pptx')
        
        if tab_lable.endswith('overview') : self.company_overview(data_json,tab_lable+'/'+ppt_name)
        if tab_lable.endswith('finance') : self.financial_overview(data_json,tab_lable+'/'+ppt_name)
        if tab_lable.endswith('swot') : self.swot_analysis(data_json,tab_lable+'/'+ppt_name)
        if tab_lable.endswith('ict') : self.ict(data_json,tab_lable+'/'+ppt_name)
        if tab_lable.endswith('key_people') : self.key_people(data_json,tab_lable+'/'+ppt_name)
        if tab_lable.endswith('recent_development') : self.recentDev(data_json,tab_lable+'/'+ppt_name)
        if tab_lable.endswith('strategy') : self.strategy(data_json,tab_lable+'/'+ppt_name)
        if tab_lable.endswith('client_relation') : self.client_relation(data_json,tab_lable+'/'+ppt_name)
        if tab_lable.endswith('geographic') : self.geographyMap(data_json,tab_lable+'/'+ppt_name)
    
    def all_ppt(self,data_json,tab_lable,ppt_name):
     
        folder = "./web/docs/" + "All"
        print folder, tab_lable
        if not os.path.exists(folder) : os.makedirs(folder)
        # if os.path.isfile(folder+'/'+ppt_name+'.pptx') : os.remove(folder+'/'+ppt_name+'.pptx')
        if tab_lable.endswith('company_name') : self.topic(data_json,folder+'/'+ppt_name)
        if tab_lable.endswith('overview') : self.company_overview(data_json,folder+'/'+ppt_name)
        if tab_lable.endswith('finance') : self.financial_overview(data_json,folder+'/'+ppt_name)
        if tab_lable.endswith('swot') : self.swot_analysis(data_json,folder+'/'+ppt_name)
        if tab_lable.endswith('ict') : self.ict(data_json,folder+'/'+ppt_name)
        if tab_lable.endswith('key_people') : self.key_people(data_json,folder+'/'+ppt_name)
        if tab_lable.endswith('recent_development') : self.recentDev(data_json,folder+'/'+ppt_name)
        if tab_lable.endswith('strategy') : self.strategy(data_json,folder+'/'+ppt_name)
        if tab_lable.endswith('client_relation') : self.client_relation(data_json,folder+'/'+ppt_name)       
        if tab_lable.endswith('geographic') : self.geographyMap(data_json,folder+'/'+ppt_name)


if __name__ == '__main__':
    try:
        Ppt().gm_worker.work()
    except Exception as e:
        print traceback.format_exc()
        print "\n Error in main !!!! ",e,"\n"
    
    
    
    
    
    
    #r=json.dumps(data, ensure_ascii=False) #converts dict to json array
    # with open('overview.json') as json_data:
    #    overview_data = json.load(json_data)
    # overview_json = json.dumps(overview_data)
    # 
    # with open('swot.json') as json_data:
    #    swot_data = json.load(json_data)
    # swot_json = json.dumps(swot_data)
    # 
    # with open('financial.json') as json_data:
    #     financial_data = json.load(json_data)
    # financial_json = json.dumps(financial_data)
    # 
    # with open('ict.json') as json_data:
    #     ict_data = json.load(json_data)
    # ict_json = json.dumps(ict_data)
    # 
    # with open("redev.json") as redev_data:
    #     redevdata = json.load(redev_data)
    #     #print type(redevdata)
    # 
    # with open("sample_key_people.json","r") as file:
    #     keydata = json.load(file)
    #     
    # with open('IMB.json') as json_data:
    #     strategy_data = json.load(json_data)    
    #     #print(strategy_data)
    #    
    # ppt_name='new'    
    # Ppt().genrate_ppt(overview_json,'overview',ppt_name)    
    # Ppt().genrate_ppt(financial_json,'financial',ppt_name)
    # Ppt().genrate_ppt(swot_json,'swot',ppt_name)
    # Ppt().genrate_ppt(ict_json,'ict',ppt_name)
    # Ppt().genrate_ppt(strategy_data,'strategy',ppt_name)
    # Ppt().genrate_ppt(redevdata,'recent_devlopment',ppt_name)
    # Ppt().genrate_ppt(keydata,'key_people',ppt_name)
    # p = Ppt()  
    # p.all_ppt(overview_json,'overview',ppt_name)    
    # p.all_ppt(financial_json,'financial',ppt_name)
    # p.all_ppt(swot_json,'swot',ppt_name)
    # p.all_ppt(ict_json,'ict',ppt_name)
    # p.all_ppt(strategy_data,'strategy',ppt_name)
    # p.all_ppt(redevdata,'recent_devlopment',ppt_name)
    # p.all_ppt(keydata,'key_people',ppt_name)



