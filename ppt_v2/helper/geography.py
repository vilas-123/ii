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
# from ppt.geo import GeographicalMap
import pycountry
from ppt_v2.common.common import Common


import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import cartopy
import cartopy.io.shapereader as shpreader
import cartopy.crs as ccrs
import random
import numpy as np

class GeographicalMap():
    
    def __init__(self):        
        with open("./ppt_v2/ppt_template/colours.json") as colours:
            self.colour_hex = json.load(colours)
            
    def getCountry(self, dict_of_countries):
        list_company_countries = []
        # dict_of_countries = json.loads(dict_of_countries)
        for continent in dict_of_countries:
            list_company_countries.extend(dict_of_countries[continent])
        return list_company_countries
    
    def plotMap(self, ax):
        ax.add_feature(cartopy.feature.OCEAN)
        ax.set_extent([-150, 60, -25, 60])
        shpfilename = shpreader.natural_earth(resolution='110m', category='cultural', name='admin_0_countries')
        reader = shpreader.Reader(shpfilename)
        countries = reader.records()        
        return countries
    
    def getColour(self, list_company_countries):
        colour_hex_value = random.sample(range(1,len(self.colour_hex["colours_code"])),len(list_company_countries))
        # print 
        return colour_hex_value
    
    def generateMap(self , dict_of_countries, img_path):
        plt.gcf().clear()
        ax = plt.axes(projection=ccrs.PlateCarree())
        countries = self.plotMap(ax)
        list_company_countries = self.getCountry(dict_of_countries)
        colour_list = self.getColour(list_company_countries)
        for index,country in enumerate(countries):
            if "ISO_A2" in country.attributes.keys() : tmp_label = 'ISO_A2'
            else : tmp_label = 'iso_a2'
            if country.attributes[tmp_label] in list_company_countries:
                if "ADM0_A3" in country.attributes.keys() : tmp_label1 = 'ADM0_A3'
                else : tmp_label1 = 'adm0_a3'
                ax.add_geometries(country.geometry, ccrs.PlateCarree(),facecolor = self.colour_hex["colours_code"][index],label = country.attributes[tmp_label1])                
                if "ISO_A3" in country.attributes.keys() : tmp_label2 = 'ISO_A3'
                else : tmp_label2 = 'iso_a3'
                ax.text(country.geometry.centroid.bounds[0] - 5,  country.geometry.centroid.bounds[1] ,country.attributes[tmp_label2] , transform=ccrs.Geodetic(),fontsize = 4,
                bbox=dict(facecolor='white', alpha=0.2, boxstyle='round'))
            else:
                ax.add_geometries(country.geometry, ccrs.PlateCarree(),facecolor = '#ffffff')
        data = np.arange(3000).reshape((300,10))
        plt.imshow(data)
        plt.tight_layout()
        plt.savefig(str(img_path), bbox_inches='tight',pad_inches = 0,dpi = 300, transparent = True)
        # plt.show()
class GeographyDesign():
    
    def __init__(self):
        self.geo_obj = GeographicalMap()
        self.common = Common()
        
    def slideShapes(self,layout,**kwargs):
        slide_layout = self.prs.slide_layouts[layout]
        slide = self.prs.slides.add_slide(slide_layout)
        shapes = slide.shapes
        if layout not in [0,4]:
            txBox = slide.shapes.add_textbox(Inches(1), Inches(7), Inches(10.5), Inches(2))
            tf = txBox.text_frame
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

    def addTitleSlide(self,title,ppt_name):        
        slides, shapes = self.slideShapes(4)
        shapes.title.text = title
        self.prs.save(ppt_name)    
    
    def titleStyle(self, text_frame, title) :              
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
    
    def addGeographyTable(self, shapes, dict_of_countries, left_dim, top_dim, width_dim, height_dim):
        rows = len(dict_of_countries) + 1
        cols = 2
        left = Inches(left_dim)
        top = Inches(top_dim)
        width = Inches(width_dim)
        height = Inches(height_dim)
        table = shapes.add_table(rows, cols, left, top, width, height).table
        table.cell(0, 1).fill.solid()
        table.cell(0, 1).fill.fore_color.rgb = RGBColor(80, 80, 80)
        table.cell(0, 1).text = "\n" + "Presence" + "\n"
        table.cell(0, 0).fill.solid()
        table.cell(0, 0).fill.fore_color.rgb = RGBColor(80, 80, 80)
        table.cell(0, 0).text = "\n" + "Continent Name" + "\n"
        full_name_country_dict = self.getCountryNameList(dict_of_countries)
        cell = table.rows[0].cells[0]
        paragraph = cell.text_frame.paragraphs[0]
        paragraph.font.size = Pt(12)
        paragraph.alignment = PP_ALIGN.CENTER
        paragraph.font.bold = True
        cell.text_frame.word_wrap = True
        cell = table.rows[0].cells[1]
        paragraph = cell.text_frame.paragraphs[0]
        paragraph.font.size = Pt(12)
        paragraph.alignment = PP_ALIGN.CENTER
        paragraph.font.bold = True
        cell.text_frame.word_wrap = True        
        for index, continent_name in enumerate(full_name_country_dict):
            table.cell(index + 1, 0).text = continent_name.title()
            cell = table.rows[index + 1].cells[0]
            paragraph = cell.text_frame.paragraphs[0]
            paragraph.font.size = Pt(10)
            paragraph.alignment = PP_ALIGN.CENTER
            table.cell(index + 1, 1).text = ", ".join(full_name_country_dict[continent_name]).title()
            cell = table.rows[index + 1].cells[1]
            paragraph = cell.text_frame.paragraphs[0]
            paragraph.font.size = Pt(10)
            paragraph.alignment = PP_ALIGN.CENTER
        
    def getCountryNameList(self, dict_of_countries):
        full_name_country_dict = {}
        for continent_name in dict_of_countries:
            countries_name_list = []
            for country in pycountry.countries:
                if str(country.alpha_2) in dict_of_countries[continent_name]:
                    countries_name_list.append(country.name)
            full_name_country_dict[continent_name] = countries_name_list
        return full_name_country_dict
    
    def grouped_dict(self,data):        
        big_dict={}
        for each in data:
            for k,v in each.items():
                if not big_dict.has_key(k):big_dict.update({k:[v]})
                else:
                    lists = []
                    lists = big_dict.get(k)
                    lists.append(v)
                    big_dict.update({k:lists})
        return big_dict
    
    def grouped_slide_data(self,data):
        matrix=[]
        grouped_slide_data = list()
        limit1 =30
        limit2 = 120
        for key in data:
            for value in data.get(key,list()) : matrix.append({str(key):str(value)})
        if len(matrix) > limit1:
            grouped_slide_data.append(self.grouped_dict([matrix[i]for i in range(0,limit1)]))
            lists = [matrix[i]for i in range(limit1,len(matrix))]
            chunked_list = list(self.chunks(lists,limit2))          
            for each in chunked_list:
                grouped_slide_data.append(self.grouped_dict(each))
        else : grouped_slide_data.append(data)
        return grouped_slide_data
        
    def chunks(self,l, n):
        for i in range(0, len(l), n):
            yield l[i:i + n]
            
    def geographyMap(self,dict_of_countries,ppt_name, data_link,company_name,slide_append_flag):
        if "source_link" in dict_of_countries:del dict_of_countries["source_link"]
        if dict_of_countries : slides_data = self.grouped_slide_data(dict_of_countries)
        else : slides_data =[]
        if slides_data:
            try :
                if not slide_append_flag : ppt_name = self.common.topic(self.common.theme_ppt,company_name,ppt_name)
                self.prs = Presentation(ppt_name)
                self.addTitleSlide("Geographical Presence", ppt_name)
                i=0
                for each in slides_data :
                    dict_of_countries = each
                    slides, shapes = self.slideShapes(11, source_link = data_link)
                
                    text_frame = shapes.title.text_frame
                    self.titleStyle(text_frame, "Geographical Presence")
                    shapes = slides.shapes
                    if i > 0:self.addGeographyTable(shapes, dict_of_countries,left_dim = 0.5, top_dim = 1.4, width_dim = 12.4, height_dim = 1.5)               
                    if i==0:
                        self.addGeographyTable(shapes, dict_of_countries,left_dim = 0.5, top_dim = 2.8, width_dim = 5, height_dim = 1.5)
                        if ppt_name :
                            img_path = '.'+ ppt_name.split('.')[1]+ '.jpeg'
                            self.geo_obj.generateMap(dict_of_countries, img_path)
                            left, top, height  = Inches(5.6),Inches(2.8),Inches(2.9)
                            if img_path : pic = slides.shapes.add_picture(img_path, left, top, height=height)
                    i += 1
                self.prs.save(ppt_name)
            except Exception:
                print "ERROR in Geography : \n",traceback.format_exc()
        else : ppt_name = ''
        return ppt_name
       
    def main(self,json_data,path,slide_append_flag = False):
        ppt_data = json_data["data"]
        company_name = json_data["company_name"]
        data_link = json_data["data_link"]
        link = self.geographyMap(ppt_data,path,data_link,company_name,slide_append_flag)
        return link
    
if __name__ == '__main__':
    with open('geodata.json') as json_data:
        geo_data = json.load(json_data)
        print GeographyDesign().main(geo_data, "geography")
# if __name__ == '__main__':
#     with open("geodata.json","r") as filename:
#         dict_of_countries = json.load(filename)
#     obj = GeographicalMap()
#     obj.generateMap(dict_of_countries)