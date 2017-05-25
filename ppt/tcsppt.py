from pptx import Presentation
from pptx.chart.data import ChartData
from pptx.enum.chart import XL_CHART_TYPE,XL_LABEL_POSITION,XL_LEGEND_POSITION,XL_TICK_MARK
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE
from pptx.util import Inches,Pt
from pptx.dml.color import RGBColor
import json
import os
import ast
import collections
from gearman import GearmanWorker

socketIO = SocketIO('localhost', 8054, transports=['websocket'])

class SocketConnection(object):
    def connect(self):
        socketIO.emit('authenticate', {'token': 'bot'})

    def disconnect(self):
        socketIO.disconnect()

class Ppt(object):
    def __init__(self):
        if not os.path.isfile('default.pptx') : self.prs = Presentation();self.prs.save('default.pptx')
        self.prs = Presentation('default.pptx') #opens existing ppt    
        self.title_list=['Company Overview','Financial Overview','SWOT Analysis','Strategy','ICT','Key People']
        self.gm_worker = GearmanWorker(["localhost:4730"])
        self.gm_worker.register_task("tata_ppt",self.powerpuffpoint)
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=12)
        self.max_tabs = 9
        self.path = ""
        #self.data= {}
        # self.pos={}
        # self.prs = Presentation()
        # self.title_only_slide_layout = self.prs.slide_layouts[5]                  #5
        # self.left = Inches(0.67)  
        # self.top = Inches(2.0)
        # self.width = Inches(5)
        # self.height = Inches(0.9)
        # self.horizontalLine=self.left+self.width/10      
        # self.nodeCounter=0
        # self.subtractor=0
        # self.companyName=""      
        # self.lineWidth=0
        # self.pageLimit=4
        # self.nodeLifter=1234440
        # self.addslide()
        
        self.font_name = 'Calibri'
        self.title_font_size = Pt(18)
        self.subtitle_font_size = Pt(18)
        self.text_font_size  = Pt(18)
        self.legend_font_size  = Pt(11)
        self.lable_font_size  = Pt(11)
        self.table_text_font_size  = Pt(12)
     
    def powerpuffpoint(self, job, gm_job):
        json_data = json.loads(gm_job.data)
        data = json_data["data"]
        ppt_name= json_data["ppt_name"]
        tab_label = json_data["tab_label"]
        channel = json_data["channel"]
        socket = json_data["socketid"]
        redis_keys = self.redis_obj.keys(pattern = ppt_name)
        if ppt_name not in redis_keys:
            self.redis_obj.setex(session_id, self.ttl, json.dumps([tab_label]))
        else:
            exist_data = json.loads(self.redis_obj.get(ppt_name))
            exist_data = exist_data + [tab_label]
            self.redis_obj.setex(session_id, self.ttl, json.dumps(exist_data))
        if data:
            self.genrate_ppt(data, tab_label, ppt_name)
        if len(exist_data) == self.max_tabs:
            if channel == "ui":
                socketIO.emit("tata_ppt",dict(path = self.path, socketid = socket))
            
        
    def slide_shapes(self,layout):
        slide_layout = self.prs.slide_layouts[layout]
        slide = self.prs.slides.add_slide(slide_layout)
        shapes = slide.shapes
        return slide , shapes
    
    def title(self):
        slides, shapes=self.slide_shapes(0)  
        shapes.title.text = "Hello, World!"
        subtitle = slides.placeholders[1]    
        subtitle.text = "python-pptx was here!"
        self.prs.save('hello.pptx')
    
    def company_overview(self,overview_json,ppt_name):
        #parsed = json.loads(overview_json);print json.dumps(parsed, indent=4, sort_keys=True)
        overview_data = json.loads(overview_json)   #print json.dumps(overview_data['overview'], indent=4, sort_keys=True);        
        data = {k: v for k, v in overview_data['overview'].items() if v}
        
        slides, shapes = self.slide_shapes(1)
        shapes.title.text = self.title_list[0]

        cols = 2
        rows = len(data.keys())+1
        left = Inches(0.5)
        top = Inches(1.5)
        width = Inches(7.0)
        height = Inches(0.5)       
        table = shapes.add_table(rows, cols, left, top, width, height).table
        
        # set column widths
        table.columns[0].width = Inches(2.0)
        table.columns[1].width = Inches(7.0)
       
        #table.cell(0, 0).text_frame.auto_size=True
        #table.cell(0, 0).text_frame.word_wrap=True
  
        table.cell(0, 0).text ='Key Facts'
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
            
            table.cell(i, 0).text = k.title().replace("_", " ")
            table.cell(i, 1).text = value
            i += 1
        
        self.prs.save(ppt_name+'.pptx')
        
    def financial_overview(self, findata, ppt_name):
        
        findata = ast.literal_eval(findata)
        #print type(findata)
        for k in findata["yearly"]:
           
            slide = self.prs.slides.add_slide(self.prs.slide_layouts[5])
            cat_list = findata["yearly"][k]
            #first txbox
                                                         # left  # top  width = height = Inches(2)                       
            title_txBox = slide.shapes.add_textbox(Inches(4), Inches(0.2), Inches(2), Inches(2))
            title_tf = title_txBox.text_frame
            p = title_tf.add_paragraph()
            run = p.add_run()
            run.text = "Financial Overview:Yearly"
            font = run.font
            font.size = Pt(24)
            font.bold = True 
            #second txbox
            title_txBox = slide.shapes.add_textbox(Inches(4), Inches(0.8), Inches(2), Inches(2))
            title_tf = title_txBox.text_frame
            title_p = title_tf.add_paragraph()
            title_p.text = k
            title_p.font.size = Pt(20) 
            #sub_txbox                                       # left  # top  width = height = Inches(2)
            sub_txBox = slide.shapes.add_textbox(Inches(3), Inches(2), Inches(4), Inches(2))
            sub_tf = sub_txBox.text_frame
            sub_tf.text = [val for v in cat_list for key,val in v.iteritems()][-1]
            sub_p = sub_tf.add_paragraph()
            sub_p.font.size = Pt(10)
               
            val_tuple = tuple([val for v in cat_list for val in v.values()][:-1])
            key_list = [j for i in cat_list for j in i][:-1]
            
            # define chart data ---------------------
            chart_data = ChartData()
            chart_data.categories = key_list
            chart_data.add_series('Series 1', val_tuple)
            
            # add chart to slide --------------------
            x, y, cx, cy = Inches(2), Inches(2.5), Inches(6), Inches(4.5)
            
            chart = slide.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, x, y, cx, cy, chart_data).chart
            
            plot = chart.plots[0]
            plot.has_data_labels = True

            data_labels = plot.data_labels
            #data_labels.font.bold = True            
            data_labels.font.size = Pt(10)
            data_labels.font.color.rgb = RGBColor(0x00, 0x00, 0x00)
            data_labels.position = XL_LABEL_POSITION.INSIDE_END
            
            
            category_axis = chart.category_axis
            category_axis.tick_labels.font.bold = True
            category_axis.tick_labels.font.size = Pt(12)
            #category_axis.has_major_gridlines = True
            #category_axis.minor_tick_mark = XL_TICK_MARK.OUTSIDE
            
            
            value_axis = chart.value_axis
            value_axis.has_minor_gridlines = True
            value_axis.minor_tick_mark = XL_TICK_MARK.OUTSIDE
            
            tick_labels = value_axis.tick_labels
            tick_labels.font.bold = True
            tick_labels.font.size = Pt(12)
#---------------------------------quarterly
        for k in findata['quarterly']:
                slide = self.prs.slides.add_slide(self.prs.slide_layouts[5])
                cat_list = findata['quarterly'][k]
                #first txbox
                                                         # left  # top  width = height = Inches(2)                       
                title_txBox = slide.shapes.add_textbox(Inches(4), Inches(0.2), Inches(2), Inches(2))
                title_tf = title_txBox.text_frame
                p = title_tf.add_paragraph()
                run = p.add_run()
                run.text = "Financial Overview:Quarterly"
                font = run.font
                font.size = Pt(24)
                font.bold = True
                #second txbox
                title_txBox = slide.shapes.add_textbox(Inches(4), Inches(0.8), Inches(2), Inches(2))
                title_tf = title_txBox.text_frame
          
                title_p = title_tf.add_paragraph()
                #title_p.font.bold =True
                title_p.text = k
                title_p.font.size = Pt(20) 
                #font.bold = True
                #subtitle txbox
                sub_txBox = slide.shapes.add_textbox(Inches(3), Inches(2), Inches(4), Inches(2))
                sub_tf = sub_txBox.text_frame
                sub_tf.text = [val for v in cat_list for key,val in v.iteritems()][-1]
                sub_p = sub_tf.add_paragraph()
                sub_p.font.size = Pt(10)
                # input for chart:
                val_tuple = tuple([val for v in cat_list for val in v.values()][:-1])
                key_list = [j for i in cat_list for j in i][:-1]
                
                # define chart data ---------------------
                chart_data = ChartData()
               
                chart_data.categories = key_list
                
                chart_data.add_series('Series 1', val_tuple)
                #format for chart
               
                
                # add chart to slide --------------------
                x, y, cx, cy = Inches(2), Inches(2.5), Inches(6), Inches(4.5)
                chart=slide.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, x, y, cx, cy, chart_data)
                plot = chart.chart.plots[0]
                plot.has_data_labels = True
    
                data_labels = plot.data_labels
                #data_labels.font.bold = True            
                data_labels.font.size = Pt(10)
                data_labels.font.color.rgb = RGBColor(0x00, 0x00, 0x00)
                data_labels.position = XL_LABEL_POSITION.INSIDE_END
                
                category_axis = chart.chart.category_axis
                category_axis.has_major_gridlines = True
                category_axis.minor_tick_mark = XL_TICK_MARK.OUTSIDE
                category_axis.tick_labels.font.bold = True
                category_axis.tick_labels.font.size = Pt(12)
                
                value_axis = chart.chart.value_axis
                value_axis.has_minor_gridlines = True
                value_axis.minor_tick_mark = XL_TICK_MARK.OUTSIDE
                
                tick_labels = value_axis.tick_labels
                tick_labels.font.bold = True
                tick_labels.font.size = Pt(12)
                        
        self.prs.save(ppt_name +'.pptx')     
    
    def swot_analysis(self,swot_json,ppt_name):
        swot_data = json.loads(swot_json)   #print json.dumps(overview_data['overview'], indent=4, sort_keys=True);        
        data = {k: v for k, v in swot_data['swot'].items() if v}
        
        for k,v in data.items():
            slides, shapes = self.slide_shapes(1)
            shapes.title.text = self.title_list[2]
            body_shape = shapes.placeholders[1]
            tf = body_shape.text_frame
            
            tf.margin_bottom = Inches(0.08)
            tf.margin_left = 0
            tf.word_wrap = False
            
            tf.text = k.title().replace("_", " ")    
            if type(v) is list:
                for element in v:
                     if type(element) is dict:                       
                        p = tf.add_paragraph()
                        run = p.add_run()
                        run.text = element.get('Title')
                        font = run.font
                        font.name = self.font_name
                        font.size = self.text_font_size 
                        p.level = 2 
            prs = Presentation('default.pptx')
            self.prs.save("/".join(ppt_name.split("/")[:-2] + ppt_name.split("/")[-1:])+'.pptx')
            
    def chunks(self,l, n):
        # For item i in a range that is a length of l,
        for i in range(0, len(l), n):
            # Create an index range for l of n items:
            yield l[i:i+n]

    def ict(self,ict_json,ppt_name):
        
        ict_data = json.loads(ict_json)
        for key,data in sorted(ict_data.items()):           
            if key == 'byFunction' or key == 'byChannel':
                            
                slides, shapes=self.slide_shapes(1)
                shapes.title.text = self.title_list[4]
                slides.placeholders[1] .text = "Expenditure By" + key.replace("by", " ").title()
                #print dir(shapes.title.text)
                
                name = [d['name'] for d in data if d['name'] != 'Total ICT Expenditure']
                y = [d['y'] for d in data if d['name'] != 'Total ICT Expenditure']          
                
                total_ict = [d['y'] for d in data if d['name'] == 'Total ICT Expenditure']
                
                chart_data = ChartData()
                chart_data.categories = name
                chart_data.add_series('Series 1', tuple(y))       
                x, y, cx, cy = Inches(1), Inches(2.5), Inches(8.5), Inches(4)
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
                chart.legend.position = XL_LEGEND_POSITION.LEFT               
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
                left = Inches(0.5)
                top = Inches(2.5)
                width = Inches(7.0)
                height = Inches(0.5)
                #print len(list(self.chunks(myList, rows)))
                
                for lst_element in list(self.chunks(myList, rows)):
                   
                    lst_element.insert(0, ['US$M','Segments','US$M','Sub-Segments'])
                    slides, shapes=self.slide_shapes(1)
                    shapes.title.text = self.title_list[4]
                    slides.placeholders[1] .text = "Expenditure By" + key.replace("by", " ").title()             
                    table = shapes.add_table(len(lst_element), cols, left, top, width, height).table                   
                    # set column widths
                    table.columns[0].width = Inches(1.0)
                    table.columns[1].width = Inches(2.5)
                    table.columns[2].width = Inches(1.0)
                    table.columns[3].width = Inches(4.5)
   
                    i=0
                    for item in lst_element :
                        for j in range(len(item)):
                            cell = table.rows[i].cells[j]
                            paragraph = cell.text_frame.paragraphs[0]
                            paragraph.font.size = self.table_text_font_size
                            paragraph.font.color.rgb = RGBColor(12, 34, 56)
                           
                            if lst_element[i-1][1] != lst_element[i][1] and (j==0 or j==1):
                                table.cell(i, j).text = item[j]
                            elif j==2 or j==3: table.cell(i, j).text = item[j]                            
                        i += 1                        
                    self.prs.save(ppt_name+'.pptx')
            
    def recentDev(self,redevdata,ppt_name):
        dev_data = collections.OrderedDict(sorted(redevdata.items()))
        for k,v in dev_data.items():
            slide = self.prs.slides.add_slide(self.prs.slide_layouts[4])
            
            title_txBox = slide.shapes.add_textbox(Inches(4), Inches(0), Inches(2), Inches(2))
            title_tf = title_txBox.text_frame
            title_p = title_tf.add_paragraph()
            title_p.font.bold =True
            title_p.text = "Yearly Developments"
            title_p.font.size = Pt(20) 
            
            cols = 1
            rows = 2
            
            left = Inches(0.5)
            top = Inches(1)
            width = Inches(7.0)
            height = Inches(0.5)       
            table = slide.shapes.add_table(rows, cols, left, top, width, height).table
            
            # set column widths
            table.columns[0].width = Inches(9)
            # table.columns[1].width = Inches(5.0)
            
            # write column headings
            
            table.cell(0, 0).text = k
            # table.cell(0, 1).text = 'Bar'
            
            # write body cells
            val = "".join(v[:7])
            table.cell(1, 0).text = val
            # table.cell(1, 1).text = 'Qux'
           
        self.prs.save(ppt_name+'.pptx')

    #     
    # def addslide(self):
    #    self.slide = self.prs.slides.add_slide(self.title_only_slide_layout)
    #    self.shapes = self.slide.shapes
    #    self.shapes.title.text = "{0}{1}".format(self.companyName,' Key People Graph')     
    #    
    #      
    # def nodeAdder(self,parentName="",children=[]):        
    #     for child in children:
    #         self.nodeCreator(parentName,"{0}{1}{2}".format(child["fullName"],"\n",child["title"]))
    #         if child["children"]:
    #             self.nodeAdder("{0}{1}{2}".format(child["fullName"],"\n",child["title"]),child["children"])
    #         
    # def nodeCreator(self,parentName,childName):             
    #     self.positionChanger(parentName)
    #     if parentName not in self.pos:
    #       self.companyName=parentName
    #       self.shapes.title.text = "{0}{1}".format(parentName,' Key People Graph')
    #       self.pos[parentName]={"left":self.left,"top":self.top,"width":self.width,"height":self.height}
    #       self.addNode(parentName,True)
    #       self.positionChanger(parentName)
    #     if childName not in self.pos:
    #       left=(self.pos[parentName]["left"]+ self.pos[parentName]["width"]/10 )
    #       self.lineWidth= self.pos[parentName]["width"]/10
    #       top=(self.pos[parentName]["top"])
    #       width=(self.pos[parentName]["width"])
    #       height=(self.pos[parentName]["height"])         
    #       self.pos[childName]={"left":left,"top":top,"width":width,"height":height}         
    #       self.addNode(childName)   
    #        
    # def positionChanger(self,parentName):
    #    for keys in self.pos:         
    #       self.pos[keys]["top"]=(self.pos[keys]["top"]+ (self.pos[keys]["height"]+ self.pos[parentName]["height"]/2))
    #       
    # def addNode(self,node,ignore=False):       
    #    if self.nodeCounter ==self.pageLimit:
    #       self.nodeCounter=0
    #       self.addslide()
    #       self.subtractor+=1         
    #    left=self.pos[node]["left"]      
    #    top=self.pos[node]["top"]-(self.subtractor*(self.nodeLifter*self.pageLimit))
    #    width=self.pos[node]["width"]
    #    height=self.pos[node]["height"]
    #    shape = self.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    #    shape.text = node
    #    
    #    if not ignore:
    #       shape = self.shapes.add_shape(MSO_SHAPE.RECTANGLE, left-self.lineWidth, (self.pos[node]["top"]+height/2)-(self.subtractor*(self.nodeLifter*self.pageLimit)), self.lineWidth, Inches(0.009))
    #    
    #       for position in range(Inches(0.67),left,self.lineWidth):
    #          shape = self.shapes.add_shape(MSO_SHAPE.RECTANGLE, position, top-height/2,  Inches(0.01),height+height/2)
    #       
    #    self.nodeCounter+=1
    #          
    # def printer(self,ppt_name):      
    #    #self.prs.save('facebookKeyPeoplePPT.pptx')
    #    self.prs.save(ppt_name+'.pptx')
    #   
    # def key_people(self,data,ppt_name):
    #     if type(data) is list:
    #         self.data=data[0]
    #     elif type(data) is dict:
    #         self.data=data
    #     parentName=self.data["fullName"]        
    #     self.nodeAdder(parentName,self.data["children"])
    #     self.printer(ppt_name)
     
        
    def strategy(self,stretegy_data,ppt_name):

        for eachStretegy in stretegy_data:
            slides, shapes = self.slide_shapes(1)
            shapes.title.text = self.title_list[3]
            body_shape = shapes.placeholders[1]
            tf = body_shape.text_frame

            tf.margin_bottom = Inches(0.08)
            tf.margin_left = 0
            tf.word_wrap = False

            text = eachStretegy["text"]
            # send text to print
            #print "+++", text
            tf.text = text

            subtext1 = eachStretegy["sub_text"]
            if subtext1:
                subHeading = subtext1["sub_heading"]
                if subHeading:
                    #print "---", subHeading
                    p = tf.add_paragraph()
                    p.text = subHeading
                    p.level = 1
                    p.font.size = Pt(18)
                    # send subheading to print

                subtext2 = subtext1["sub_text"]
                if subtext2:
                    if isinstance(subtext2, list):
                        for each in subtext2:
                            text2 = each["text"]
                            #print "***", text2
                            # send text2 to print
                            p = tf.add_paragraph()
                            p.text = text2
                            p.level = 2
                            p.font.size = Pt(15)
                            subtext3 = each["sub_text"]
                            #print "%%%", subtext3
                            # send subtext3 to print
                            for line in subtext3:
                                p = tf.add_paragraph()
                                p.text = line
                                p.level = 3
                                p.font.size = Pt(12)
                    else:
                        if isinstance(subtext2, dict):
                            text2 = subtext2["text"]
                           #print "***", text2
                            p = tf.add_paragraph()
                            p.text = text2
                            p.level = 2
                            p.font.size = Pt(15)
                            # send text2 to print
                            subtext3 = subtext2["sub_text"]
                            #print "%%%", subtext3
                            # send subtext3 to print
                            for line in subtext3:
                                p = tf.add_paragraph()
                                p.text = line
                                p.level = 3
                                p.font.size = Pt(12)
                                
                    self.prs.save(ppt_name+'.pptx')
                    
    # def create_directory(self,directory):  
    #   if not os.path.exists(directory) : os.makedirs(directory)
    #
        
    def genrate_ppt(self, data_json,tab_lable,ppt_name):
        tab_lable = "../web/docs/" + tab_lable
        if not os.path.exists(tab_lable) : os.makedirs(tab_lable)
        if os.path.isfile(tab_lable+'/'+ppt_name+'.pptx') : os.remove(tab_lable+'/'+ppt_name+'.pptx')
        
        if tab_lable == 'overview' : self.company_overview(data_json,tab_lable+'/'+ppt_name)
        if tab_lable == 'financial' : self.financial_overview(data_json,tab_lable+'/'+ppt_name)
        if tab_lable == 'swot' : self.swot_analysis(data_json,tab_lable+'/'+ppt_name)
        if tab_lable == 'ict' : self.ict(data_json,tab_lable+'/'+ppt_name)
       # if tab_lable == 'key_people' : self.key_people(data_json,tab_lable+'/'+ppt_name)
        if tab_lable == 'recent_devlopment' : self.recentDev(data_json,tab_lable+'/'+ppt_name)
        if tab_lable == 'strategy' : self.strategy(data_json,tab_lable+'/'+ppt_name)
        
if __name__ == '__main__':
    #r=json.dumps(data, ensure_ascii=False) #converts dict to json array
    with open('overview.json') as json_data:
       overview_data = json.load(json_data)
    overview_json = json.dumps(overview_data)
    
    with open('swot.json') as json_data:
       swot_data = json.load(json_data)
    swot_json = json.dumps(swot_data)
    
    with open('financial.json') as json_data:
        financial_data = json.load(json_data)
    financial_json = json.dumps(financial_data)
    
    with open('ict.json') as json_data:
        ict_data = json.load(json_data)
    ict_json = json.dumps(ict_data)
    
    with open("redev.json") as redev_data:
        redevdata = json.load(redev_data)
        #print type(redevdata)

    with open("sample_key_people.json","r") as file:
        keydata = json.load(file)
        
    with open('IMB.json') as json_data:
        strategy_data = json.load(json_data)    
        #print(strategy_data)
       
    p = Ppt()    
    p.genrate_ppt(ict_json,'ict','ict')
    p.genrate_ppt(overview_json,'overview','overview')
    p.genrate_ppt(swot_json,'swot','swot')
    p.genrate_ppt(financial_json,'financial','financial1')
    p.genrate_ppt(redevdata,'recent_devlopment','recent_devlopment')
    # p.genrate_ppt(keydata,'key_people','key_people')
    p.genrate_ppt(strategy_data,'strategy','strategy')



