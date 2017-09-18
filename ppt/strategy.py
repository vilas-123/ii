from pptx import Presentation
from pptx.enum.text import PP_ALIGN,MSO_ANCHOR, MSO_AUTO_SIZE
from pptx.enum.shapes import MSO_SHAPE,PP_PLACEHOLDER
from pptx.util import Inches,Pt
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_THEME_COLOR
import json
import os
import traceback
from pprint import pprint    
    
    
class StrategyPpt():
    def __init__(self):
        self.theme_ppt ='default.pptx'
        self.path = './web/docs/strategy/'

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

    def deleteSlide(self,prs_path, index):
        try:
            prs = Presentation(prs_path)
            rId = prs.slides._sldIdLst[index].rId
            prs.part.drop_rel(rId)
            del prs.slides._sldIdLst[index]
            prs.save(prs_path)
        except Exception:
            print "ERROR in deleteSlide",traceback.format_exc()
        
    def add_title_slide(self,title,ppt_name, path):        
        slides, shapes = self.slide_shapes(4)
        shapes.title.text = title
        self.prs.save(path + ppt_name+'.pptx')    

    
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
    
    def designRectangleHead(self,slides, shapes, left_dim, top_dim, width_dim, height_dim, text, font_size, rgb_line = [1, 1, 1], rgb_background = [1, 1, 1]):
        left = Inches(left_dim)
        top = Inches(top_dim)
        width = Inches(width_dim)
        height = Inches(height_dim)
        shape = shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
        shape.fill.solid()
        shape.fill.fore_color.rgb = RGBColor(rgb_background[0], rgb_background[1], rgb_background[2])
        shape.fill.fore_color.brightness = 0.5
        shape.line.color.rgb = RGBColor(rgb_line[0], rgb_line[1], rgb_line[2])
        # txt_box = slides.shapes.add_textbox(left, top , width, height)
        text_frame = shape.text_frame
        text_frame.text = text
        paragraph = text_frame.paragraphs[0]
        paragraph.font.color.rgb = RGBColor(0, 0, 0)
        paragraph.font.size = Pt(font_size)
        paragraph.alignment = PP_ALIGN.CENTER
        paragraph.font.bold = True
        text_frame.word_wrap = True
        
    def designRectangleText(self,slides, shapes, left_dim, top_dim, width_dim, height_dim, text, font_size, rgb_line = [1, 1, 1], rgb_background = [1, 1, 1], brightness_level = 1):
        left = Inches(left_dim)
        top = Inches(top_dim)
        width = Inches(width_dim)
        height = Inches(height_dim)
        shape = shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
        shape.fill.solid()
        shape.fill.fore_color.rgb = RGBColor(rgb_background[0], rgb_background[1], rgb_background[2])
        shape.fill.fore_color.brightness = brightness_level
        shape.line.color.rgb = RGBColor(rgb_line[0], rgb_line[1], rgb_line[2])
        text_frame = shape.text_frame
        for index,paragraph_data in enumerate(text):
            paragraph = text_frame.add_paragraph()
            paragraph = text_frame.paragraphs[index]
            paragraph.text = str(index + 1) + ".  " +paragraph_data
            text_frame.auto_size = MSO_AUTO_SIZE.TEXT_TO_FIT_SHAPE
            paragraph.font.color.rgb = RGBColor(0, 0, 0)
            paragraph.font.bullet = True
            paragraph.font.size = Pt(15)
            paragraph.alignment = PP_ALIGN.LEFT
            paragraph.font.bold = False
            text_frame.word_wrap = True

    def strategyDesign(self, strategy_data, ppt_name, data_link, path):
        # print "in strategyDesign"
        more ="For More Details Click Below Source Link"
        if strategy_data:
            self.add_title_slide("Strategy",ppt_name, path)
        ind = 0
        for data in strategy_data:
            ind += 1
            slides, shapes = self.slide_shapes(11, source = data_link)
            text_frame = shapes.title.text_frame
            self.title_style(text_frame,"Strategy")
            shapes = slides.shapes
            # self.designRectangle(slides, shapes, left_dim = 0.6, top_dim = 1, width_dim = 12, height_dim = 0.5, text = data["text"], font_size = 22)
            addNewBox = True
            if len( data["subtext"]["subtext"]) == 1:
                addNewBox = False
            heading = data["subtext"]["subtext"]
            if not addNewBox:
                # for one table
                addNewBox = False
            heading = data["subtext"]["subtext"]            
            if not addNewBox:
                if len(heading[0]["subtext"]) > 6 : heading[0]["subtext"]= heading[0]["subtext"][0:6]
                if ind == len(strategy_data): heading[0]["subtext"].append(more)
                #center box upper
                self.designRectangleHead(slides, shapes, left_dim = 0.6, top_dim = 3, width_dim = 2.5, height_dim = 1.5, text = heading[0]["heading"], font_size = 18,rgb_line = [210,105,3], rgb_background = [210,105,3])
                #center box lower
                self.designRectangleText(slides, shapes, left_dim = 3.1, top_dim = 2, width_dim = 10, height_dim = 4, text = heading[0]["subtext"] , font_size = 13, rgb_line = [210, 105, 30], rgb_background = [1, 1, 1], brightness_level = 1)

            else:
                if len(heading[0]["subtext"]) > 4 : heading[0]["subtext"]=heading[0]["subtext"][0:4]
                if len(heading[1]["subtext"]) > 4 : heading[1]["subtext"]=heading[1]["subtext"][0:4]
                if ind == len(strategy_data): heading[1]["subtext"].append(more)
            # for two table
                #left box upper
                self.designRectangleHead(slides, shapes, left_dim = 0.6, top_dim = 2, width_dim = 2.5, height_dim = 1.5, text = heading[0]["heading"], font_size = 18,rgb_line = [210,105,3], rgb_background = [210,105,3])
                #left box lower
                self.designRectangleText(slides, shapes, left_dim = 3.1, top_dim = 1.5, width_dim = 10, height_dim = 2.5, text = heading[0]["subtext"] , font_size = 13, rgb_line = [255, 168, 0], rgb_background = [1, 1, 1], brightness_level = 1)
                #right box upper #orange=> 210 105 30
                self.designRectangleHead(slides, shapes, left_dim = 0.6, top_dim = 4.5, width_dim = 2.5, height_dim = 1.5, text = heading[1]["heading"], font_size = 18,rgb_line = [154, 205, 5], rgb_background = [154, 205, 5])
                #right box lower            
                self.designRectangleText(slides, shapes, left_dim = 3.1, top_dim = 4.2, width_dim = 10, height_dim = 2.5, text = heading[1]["subtext"] , font_size = 13, rgb_line = [154, 205, 50], rgb_background = [1, 1, 1], brightness_level = 1)

        self.prs.save(path + ppt_name+'.pptx')

        return path + ppt_name+'.pptx'
    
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
    
    def strategyPpt(self,json_data, func_to_call,ppt_name, prs, company_id, tcsppt_obj, save_in_other = False):
        self.save_in_other = save_in_other
        company_name = json_data["company_name"]
        ppt_data = json_data["data"]["data"]
        data_link = json_data["data_link"]
        # print ppt_data, " :: DATA"
        path = tcsppt_obj.getPathWithID(self.path, company_id)
        if save_in_other:
            path = './web/docs/All/'
            path = tcsppt_obj.getPathWithID(path, company_id)
        else:
            prs = self.topic('./ppt/default.pptx', company_name, path + ppt_name + ".pptx")
        self.prs = Presentation(prs)
        # print ppt_name
        link = self.strategyDesign(ppt_data, ppt_name, data_link, path)
        if not save_in_other:
            self.deleteSlide(link, 0)
            # self.topic(link,company_name)
        # print link
        return link

if __name__ == '__main__':
    with open('strategy.json') as json_data:
        overview_data = json.load(json_data)
        overview_json = json.dumps(overview_data) 
        print StrategyPpt().strategyPpt(overview_json, "strategy")