
# for running this script call run function with json data as argument

import os
import json
import traceback
import requests
from pptx import Presentation
from pptx.util import Inches, Pt, Mm
from pptx.enum.shapes import MSO_SHAPE, MSO_AUTO_SHAPE_TYPE
from pptx.dml.color import ColorFormat, RGBColor
from pptx.enum.text import PP_ALIGN
from common.get_proxy import GetProxyClass
from pymongo import MongoClient
import re

class PersonProfile(object):
    def __init__(self):       
        self.font = 'Calibri'
        self.proxy_dict = GetProxyClass().getProxy()
        self.default_image = 'web/images/icon-person1.png'
        #colors:
            #70,130,180 - steelblue
            #0,0,128 - navy blue
            #0,0,139 - dark blue
            #0,0,102 - dark2 blue
            #0,0,0 - black
            #255,255,255 - white
        # self.default_image = '../web/images/icon-person1.png'
    
    def downloadImage(self, url):
        image_path = self.default_image
        try:
            if url:
                download_path = url.split(".")[-1]
                download_path = self.image_directory + '/' + self.profile_data["info"]["profile"]["name"] + '.' + download_path
                
                with open(download_path, 'wb') as imageFile:
                    imageFile.write(requests.get(url, proxies = self.proxy_dict).content)
                image_path = download_path
        except Exception:
            print "ERROR in Image Download : \n",traceback.format_exc()
        return image_path
    
    def createFolders(self):
        cwd = os.getcwd()
        # print "Directory: ", cwd
        self.directory = "web/docs/profile_ppts/" + self.profile_data["company_id"]
        if cwd.split('/')[-1] == 'ppt':
            self.directory = "profile_ppts/" + self.profile_data["company_id"]
        if not os.path.exists(self.directory):
            os.makedirs(self.directory)
        self.image_directory = self.directory + '/images'
        if not os.path.exists(self.image_directory):
            os.makedirs(self.image_directory)
     
        
    def saveFile(self,prs, data):
        file_path = ""
        try:
            person_name = data["name"].strip().replace(" ","_")
            company_name = data["company"].strip().replace(" ","_")
            ppt_name = person_name + "_" + company_name + '_BGR.pptx'
            file_path = self.directory + '/' + ppt_name
            # print "save filepath >> ",file_path
            if not os.path.exists(file_path):
                prs.save(file_path)
            else:
                print "File already present at :",file_path
        except Exception:
            print "Error in saveFile : \n",traceback.format_exc()
        return file_path
    
    def addImage(self, slide):
        img_path = self.default_image
        url = ""
        if "profile" in self.profile_data['info'] and self.profile_data['info']["profile"] and "img_url" in self.profile_data['info']["profile"] and self.profile_data['info']["profile"]["img_url"]:
            url = self.profile_data['info']["profile"]["img_url"]
            img_path = self.downloadImage(url)
        left = Mm(4)
        top = Mm(4)
        height = Mm(25)
        width = Mm(21)
        pic = slide.shapes.add_picture(img_path, left, top, height=height, width=width)
    
    def addName(self, slide):
        name = self.profile_data["info"]['profile']['name']
        if len(name) > 17:
            left = 25
        else:
            left = 15
        tf = self.addTextBox(slide, [Mm(left),Mm(-6),Mm(80),Inches(2)])
        tf.word_wrap = False
        p = tf.add_paragraph()
        name = name.title()
        p.text = name
        p.font.bold = True
        p.font.color.rgb = RGBColor(70,130,180)
        p.font.size = Pt(18)

    def addDesignation(self, slide):
        tf = self.addTextBox(slide, [Mm(30),Mm(2),Inches(3),Mm(51)])  #Mm(70)
        self.addParaText(tf, self.profile_data["info"]["profile"]["position"],size = 12)
    
    def takeFiveSentence(self, para):
        para_list = para.split(".")
        threshold = 5
        final_list = []
        returnvalue = ''
        if len(para_list) > 5:
            for i in para_list:
                if len(i) > 5 and threshold != 0:
                    final_list.append(i)
                    threshold = threshold - 1
                elif threshold != 0:
                    if final_list:
                        final_list[-1] = final_list[-1] + " " + i
                    else:
                        final_list.append(i)
            returnvalue = ". ".join(final_list)
        else:
            returnvalue = para
        return returnvalue
    
    def addExecSummary(self, slide, top = 24):
        tf = self.addTextBox(slide, [Mm(1),Mm(top),Mm(252),Mm(2)])
        exec_summary = self.takeFiveSentence(self.profile_data["info"]["profile"]["exec_summary"])
        self.addParaText(tf, exec_summary,size = 12)
        
    def addCompanyOverview(self, slide, top = 60):
        tf = self.addTextBox(slide, [Mm(1),Mm(top),Mm(252),Inches(2)])
        if "company_overview" in self.profile_data['info'] and self.profile_data['info']['company_overview']:
            if 'summarized_description' in self.profile_data['info']['company_overview'] and self.profile_data['info']['company_overview']['summarized_description']:
                self.addParaText(tf, self.profile_data['info']['profile']['company'] + " Overview",color = [70,130,180], size = 14, bold = True )
                company_summary = self.takeFiveSentence(self.profile_data["info"]["company_overview"]["summarized_description"])
                self.addParaText(tf, company_summary, size = 12)
            if 'headquarter' in self.profile_data['info']['company_overview'] and self.profile_data['info']['company_overview']['headquarter']:
                self.addHeading(slide, "Headquarter" , [Mm(1),Mm(top+40),Mm(60),Mm(10)])
                tf = self.addTextBox(slide, [Mm(1),Mm(top+47),Mm(160),Inches(2)])
                text = self.profile_data['info']['company_overview']['headquarter']
                self.addParaText(tf, text, color = [30, 144,255], size = 12, bold = False)
            if 'key_financials' in self.profile_data['info'] and self.profile_data['info']['key_financials']:
                if 'revenue' in self.profile_data['info']['key_financials'] and self.profile_data['info']['key_financials']['revenue']:
                    self.addHeading(slide, "Revenue" , [Mm(95),Mm(top+40),Mm(60),Mm(10)])
                    tf = self.addTextBox(slide, [Mm(95),Mm(top+47),Mm(160),Inches(2)])
                    text = self.profile_data['info']['key_financials']['revenue']
                    self.addParaText(tf, text, color = [30, 144,255], size = 12, bold = False)
            if 'employees' in self.profile_data['info']['company_overview'] and self.profile_data['info']['company_overview']['employees']:
                self.addHeading(slide, "Employees" , [Mm(175),Mm(top+40),Mm(60),Mm(10)])
                tf = self.addTextBox(slide, [Mm(175),Mm(top+47),Mm(160),Inches(2)])
                text = self.profile_data['info']['company_overview']['employees']
                self.addParaText(tf, text, color = [30, 144,255], size = 12, bold = False)
                    
    def placeExecAndOverview(self, slide1):
        exec_found = False
        overview_found = False
        if 'profile' in self.profile_data['info'] and self.profile_data['info']['profile']:
            if "exec_summary" in self.profile_data['info']['profile'] and self.profile_data['info']['profile']['exec_summary']:
                exec_found = True
        if 'company_overview' in self.profile_data['info'] and self.profile_data['info']['company_overview']:
            if 'summarized_description' in self.profile_data['info']['company_overview'] and self.profile_data['info']['company_overview']['summarized_description']:
                overview_found = True
        
        if exec_found and overview_found:
            self.addExecSummary(slide1)
            self.addCompanyOverview(slide1)
        else:
            if exec_found:
                self.addExecSummary(slide1)
            elif overview_found:
                self.addCompanyOverview(slide1, top = 24)
            else:
                self.addCompanyOverview(slide1,top = 0)
                    
    def addSkillsandMembership(self, slide):
        if 'skills' in self.profile_data['info'] and self.profile_data['info']['skills']:
            self.addHeading(slide, "Skills", [Mm(2),Mm(24),Mm(245),Mm(10)])
            skills = self.profile_data['info']['skills']
            if len(skills) > 5:
                num_skills = 5
                skills = ", ".join(skills[:5])
            else:
                skills = ", ".join(skills)
            tf = self.addTextBox(slide, [Mm(3),Mm(31),Mm(245),Mm(10)])
            self.addParaText(tf, skills, size = 12)
        if 'membership' in self.profile_data['info'] and self.profile_data['info']['membership']:
            self.addHeading(slide, "Memberships", [Mm(2),Mm(41),Mm(245),Mm(10)])
            memberships = self.profile_data['info']['membership']
            num_memberships = len(memberships)
            tf = self.addTextBox(slide, [Mm(2),Mm(50),Mm(245),Mm(10)])
            if len(memberships) > 5 :
                num_memberships = 5
            for membership in memberships[:num_memberships]:
                self.addParaText(tf, "          -- " + membership['position'],size = 12)
                self.addParaText(tf, "                " + membership['company'] + '\n',size = 10, bold=True)
            
    def addHeading(self, slide, text, dimension_list):
        tf = self.addTextBox(slide, dimension_list)
        p = tf.add_paragraph()
        p.text = text
        p.font.size = Pt(14)
        p.font.bold = True
        p.font.color.rgb = RGBColor(70,130, 180)
        
    def addTextBox(self, slide, dimensions):
        left = dimensions[0]
        top = dimensions[1]
        width = dimensions[2]
        height = dimensions[3]
        txBox = slide.shapes.add_textbox(left, top, width, height)
        tf = txBox.text_frame
        tf.word_wrap = True
        return tf
        
    def addParaText(self, tf, text, color = [30, 144,255], size = 10, bold = False):
        p = tf.add_paragraph()
        p.text = text
        p.font.bold = bold
        p.font.color.rgb = RGBColor(color[0], color[1], color[2])
        p.font.size = Pt(size)
        
    def addLine(self, slide, left, top, width, height):
        left = Mm(28)
        top = Mm(29)
        width = Mm(220)
        height = Mm(0.2)
        shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
        line = shape.line
        line.color.rgb = RGBColor(0, 0, 128)
        line.width = Pt(2.0)
        
    def addBackgroundRectangle(self, slide):
        img_path = "ppt/royal_blue.png"
        left = Mm(1)
        top = Mm(1)
        width = Mm(252)
        height = Mm(188)
        slide.shapes.add_picture(img_path, left, top, height=height, width=width)
        
    def addContactDetails(self, slide):
        tf = self.addTextBox(slide, [Mm(170),Mm(-6),Mm(80),Mm(40)])
        if "contact" in self.profile_data['info'] and self.profile_data['info']['contact']:
            if 'linkedin' in self.profile_data['info']['contact'] and self.profile_data['info']['contact']['linkedin']:
                self.addParaText(tf, 'Contact Info',color = [70,130,180], size = 14, bold = True)
                text = "Linkedin : " + self.profile_data['info']['contact']['linkedin']
                self.addParaText(tf, text, size = 12)
            if 'email' in self.profile_data['info']['contact'] and self.profile_data['info']['contact']['email']:
                text = "Email : " + self.profile_data['info']['contact']['email']
                self.addParaText(tf, text, size = 12)
            if 'twitter' in self.profile_data['info']['contact'] and self.profile_data['info']['contact']['twitter']:
                text = "Twitter : "
                for value in self.profile_data['info']['contact']['twitter']:
                    text = text + value
                    break
                self.addParaText(tf, text, size = 12)
                
    def addExperienceTable(self, slide, top = 84, row = 5):
        if not self.flagExp:
            self.addHeading(slide, "Experience", [Mm(4),Mm(top),Mm(80),Mm(10)])
            shapes = slide.shapes
            length = len(self.profile_data['info']['experience'])
            num_of_rows = length  
            if length > row:
                num_of_rows = row
                self.profile_data['info']['experience'] = self.profile_data['info']['experience'][:num_of_rows]
            num_of_columns = 4
            left = Mm(6)
            top = Mm(top+20)
            width = Mm(240)
            height = Mm(40)
            table = shapes.add_table(num_of_rows+1, num_of_columns, left, top, width, height).table
            table.columns[0].width = Mm(100)
            table.columns[1].width = Mm(60)
            table.columns[2].width = Mm(30)
            table.columns[3].width = Mm(50)
            header = ['position','company','period','year']
            p = table.cell(0, 0).text_frame.paragraphs[0]
            p.text = 'Position'
            p.font.size = Pt(14)
            p.font.color.rgb = RGBColor(255,255,255)
            p.font.bold = True
            p = table.cell(0, 1).text_frame.paragraphs[0]
            p.text = 'Company'
            p.font.size = Pt(14)
            p.font.color.rgb = RGBColor(255,255,255)
            p.font.bold = True
            p = table.cell(0, 2).text_frame.paragraphs[0]
            p.text = 'Period'
            p.font.size = Pt(14)
            p.font.color.rgb  = RGBColor(255,255,255)
            p.font.bold = True
            p = table.cell(0, 3).text_frame.paragraphs[0]
            p.text = 'Year'
            p.font.size = Pt(14)
            p.font.color.rgb  = RGBColor(255,255,255)
            p.font.bold = True
            table.rows[0].height = Mm(13) 
            for i in range(1,num_of_rows+1):
                table.rows[i].height = Mm(8)
                for j in range(num_of_columns):
                    cell = table.cell(i,j)
                    p = cell.text_frame.paragraphs[0]
                    p.text = self.profile_data['info']['experience'][i-1][header[j]]
                    p.font.size = Pt(12)
                    p.font.color.rgb = RGBColor(255,255,255)
                
    def addEducationTable(self, slide, top = 24, row = 2):
        self.addHeading(slide, "Education", [Mm(4),Mm(top),Mm(80),Mm(10)])
        shapes = slide.shapes
        length = len(self.profile_data['info']['education'])
        num_of_rows = length
        if length > row:
            num_of_rows = row
            self.profile_data['info']['education'] = self.profile_data['info']['education'][-num_of_rows:]
        num_of_columns = 4
        left = Mm(6)
        top = Mm(top+20)
        width = Mm(240)
        height = Mm(40)
        table = shapes.add_table(num_of_rows+1, num_of_columns, left, top, width, height).table
        table.columns[0].width = Mm(80)
        table.columns[1].width = Mm(40)
        table.columns[2].width = Mm(80)
        table.columns[3].width = Mm(40)
        header = ['institute','specialization','degree','year']
        p = table.cell(0, 0).text_frame.paragraphs[0]
        p.text = 'Institute'
        p.font.size = Pt(14)
        p.font.color.rgb  = RGBColor(255,255,255)
        p.font.bold = True
        p = table.cell(0, 1).text_frame.paragraphs[0]
        p.text = 'Specialization'
        p.font.size = Pt(14)
        p.font.color.rgb  = RGBColor(255,255,255)
        p.font.bold = True
        p = table.cell(0, 2).text_frame.paragraphs[0]
        p.text = 'Degree'
        p.font.size = Pt(14)
        p.font.color.rgb  = RGBColor(255,255,255)
        p.font.bold = True
        p = table.cell(0, 3).text_frame.paragraphs[0]
        p.text = 'Year'
        p.font.size = Pt(14)
        p.font.color.rgb  = RGBColor(255,255,255)
        p.font.bold = True
        table.rows[0].height = Mm(13) 
        for i in range(1,num_of_rows+1):
            table.rows[i].height = Mm(8)
            for j in range(num_of_columns):
                cell = table.cell(i,j)
                p = cell.text_frame.paragraphs[0]
                p.text = self.profile_data['info']['education'][i-1][header[j]]
                p.font.size = Pt(12)
                p.font.color.rgb  = RGBColor(255,255,255)
                
    def placeEduAndExp(self, prs):
        try:
            returnvalue = 0
            self.edu_found = False
            self.exp_found = False
            self.pub_found = False
            if "education" in self.profile_data['info'] and self.profile_data['info']['education']:
                self.edu_found = True
            if 'experience' in self.profile_data['info'] and self.profile_data['info']['experience']:
                self.exp_found = True
            if 'publications' in self.profile_data['info'] and self.profile_data['info']['publications']:
                self.pub_found = True
            if self.edu_found or self.pub_found or self.exp_found:
                blank_slide_layout = prs.slide_layouts[0]
                self.slide2 = prs.slides.add_slide(blank_slide_layout)
                self.addImage(self.slide2)
                self.addName(self.slide2)
                self.addContactDetails(self.slide2)
                self.addDesignation(self.slide2)
                self.addLine(self.slide2, 1,1,1,1)
                if self.edu_found and self.exp_found:
                    returnvalue = 1
                    self.addPublications(self.slide2)
                    if self.pub_found:
                        self.addHonors(self.slide2)
                    else:
                        self.addHonors(self.slide2, top=24 , num = len(self.profile_data['info'].get('honors',[])))
                    if len(self.profile_data['info']['education']) >= len(self.profile_data['info']['experience']):
                        self.addEducationTable(self.slide2)
                        self.addExperienceTable(self.slide2)
                    else:
                        self.addEducationTable(self.slide2)
                        self.addExperienceTable(self.slide2)
                else:
                    if self.edu_found:
                        self.addEducationTable(self.slide2,top = 24 ,row = 5)
                        self.addPublications1(self.slide2, top = 95)
                        self.addHonors(self.slide2,top=5)
                        returnvalue = 2
                    elif self.exp_found:
                        self.addExperienceTable(self.slide2,top = 24,row = 6)
                        self.addPublications1(self.slide2, top = 95)
                        self.addHonors(self.slide2,top=5)
                        returnvalue = 2
        except Exception, e:
            print traceback.format_exc()
            print "Exception in placing edu and exp : : ", e
        return returnvalue
    
    def addPublications1(self, slide, top = 24, row=4):
        if 'publications' in self.profile_data['info'] and self.profile_data['info']['publications']:
            self.addHeading(slide, "Publications", [Mm(4),Mm(top),Mm(80),Mm(10)])
            publications = self.profile_data['info']['publications']
            num_publications = len(publications)
            tf = self.addTextBox(slide, [Mm(4),Mm(top+10),Mm(240), Mm(10)])
            if len(publications) > 5 :
                num_publications = row
            for publication in publications[:num_publications]:
                p = tf.add_paragraph()
                r = p.add_run()
                r.text = "-- " + publication['title'] + "\n"
                hlink = r.hyperlink
                hlink.address = publication['link']
                p.font.color.rgb = RGBColor(30, 144, 255)
                p.font.size = Pt(12)
                p.level = 1
                self.addParaText(tf, publication['date'] + '\n',size = 10, bold=True)
            
    def addNews(self, slide,height_value = 90):
        if 'news' in self.profile_data['info'] and self.profile_data['info']['news']:
            tf = self.addTextBox(slide, [Mm(3),Mm(height_value),Mm(245),Inches(2)])
            news_heading = "Latest News\n"
            self.addParaText(tf, news_heading, size=14,bold=True)
            num_of_news = len(self.profile_data['info']['news'])
            if num_of_news > 7:
                num_of_news = 7
            for i in range(num_of_news):
                p = tf.add_paragraph()
                r = p.add_run()
                r.text = "-- " + self.profile_data['info']['news'][i]['heading'] + "\n"
                hlink = r.hyperlink
                hlink.address = self.profile_data['info']['news'][i]['link']
                p.font.color.rgb = RGBColor(30, 144, 255)
                p.font.size = Pt(12)
                p.level = 1
                
    def addNews1(self, slide):
        if 'news' in self.profile_data['info'] and self.profile_data['info']['news']:
            tf = self.addTextBox(slide, [Mm(1),Mm(120),Mm(245), Inches(2)])
            news_heading = "Latest News\n"
            self.addParaText(tf, news_heading,color=[70,130,180], size=14,bold=True)
            num_of_news = len(self.profile_data['info']['news'])
            if num_of_news > 5:
                num_of_news = 5
            for i in range(num_of_news):
                p = tf.add_paragraph()
                r = p.add_run()
                r.text = "-- " + self.profile_data['info']['news'][i]['heading'] + "\n"
                hlink = r.hyperlink
                hlink.address = self.profile_data['info']['news'][i]['link']
                p.font.color.rgb = RGBColor(30, 144, 255)
                p.font.size = Pt(12)
                p.level = 1

    def addTweets(self, slide, height_value = 90):
        if 'twitter_details' in self.profile_data['info'] and self.profile_data['info']['twitter_details']:
            twitter = self.profile_data['info']['twitter_details']
            if 'tweets' in twitter and twitter['tweets'] :
                tf = self.addTextBox(slide, [Mm(3),Mm(height_value),Mm(245), Inches(2)])
                tweet_heading = "Recent Tweets\n"
                self.addParaText(tf, tweet_heading, size=14,bold=True)
                num_of_tweets = len(self.profile_data['info']['twitter_details']['tweets'])
                if num_of_tweets > 5:
                    num_of_tweets = 5
                for i in range(num_of_tweets):
                    p = tf.add_paragraph()
                    p.text = "-- " + self.profile_data['info']['twitter_details']['tweets'][i]['tweet']
                    p.font.color.rgb = RGBColor(30, 144, 255)
                    p.font.size = Pt(12)
                    p.level = 1
                    p = tf.add_paragraph()
                    p.text = self.profile_data['info']['twitter_details']['tweets'][i]['time'].split()[0]
                    p.font.color.rgb = RGBColor(30, 144, 255)
                    p.font.size = Pt(10)
                    p.alignment = PP_ALIGN.RIGHT
                    
    def addTweets1(self, slide, height_value = 90):
        if 'twitter_details' in self.profile_data['info'] and self.profile_data['info']['twitter_details']:
            twitter = self.profile_data['info']['twitter_details']
            if 'tweets' in twitter and twitter['tweets'] :
                tf = self.addTextBox(slide, [Inches(10),Inches(0.15),Inches(2.75), Inches(1.5)])
                tweet_heading = "Recent Tweets\n"
                self.addParaText(tf, tweet_heading,color=[70,130,180], size=14,bold=True)
                num_of_tweets = len(self.profile_data['info']['twitter_details']['tweets'])
                if num_of_tweets > 5:
                    num_of_tweets = 5
                for i in range(num_of_tweets):
                    # if i==(num_of_tweets-1):
                    #     p = tf.add_paragraph()
                    #     r = p.add_run()
                    #     r.text = "Read More..."
                    #     hlink = r.hyperlink
                    #     hlink.address = "ppt/profile_ppts/direct_person/Mark_Zuckerberg.pptx/slides/slide2.xml"
                    #     p.font.color.rgb = RGBColor(30, 144, 255)
                    #     p.font.size = Pt(12)
                    #     break
                    p = tf.add_paragraph()
                    p.text = "-- " + self.profile_data['info']['twitter_details']['tweets'][i]['tweet']
                    p.font.color.rgb = RGBColor(30, 144, 255)
                    p.font.size = Pt(12)
                    p.level = 1
                    p = tf.add_paragraph()
                    p.text = self.profile_data['info']['twitter_details']['tweets'][i]['time'].split()[0]
                    p.font.color.rgb = RGBColor(30, 144, 255)
                    p.font.size = Pt(10)
                    p.alignment = PP_ALIGN.RIGHT
                    
    def placeNewsAndTweets(self,prs):
        news_found = False
        tweets_found = False
        if "news" in self.profile_data['info'] and self.profile_data['info']['news']:
            news_found = True
        if 'twitter_details' in self.profile_data['info'] and self.profile_data['info']['twitter_details']:
            if 'tweets' in self.profile_data['info']['twitter_details'] and self.profile_data['info']['twitter_details']['tweets']:
                tweets_found = True
        if news_found or tweets_found:
            blank_slide_layout = prs.slide_layouts[0]
            self.slide3 = prs.slides.add_slide(blank_slide_layout)
            self.addImage(self.slide3)
            self.addName(self.slide3)
            self.addContactDetails(self.slide3)
            self.addDesignation(self.slide3)
            self.addLine(self.slide3, 1,1,1,1)
            # self.addBackgroundRectangle(slide3)
        if news_found and tweets_found:
            if len(self.profile_data['info']['news']) >= len(self.profile_data['info']['twitter_details']['tweets']):
                self.addNews(self.slide3,-2)
                self.addTweets(self.slide3)
            else:
                self.addTweets(self.slide3,-2)
                self.addNews(self.slide3)
        else:
            if news_found:
                self.addNews(self.slide3,-2)
            elif tweets_found:
                self.addTweets(self.slide3, -2)
                
    def placeSkillAndMembership(self,prs):
        if 'membership' in self.profile_data['info'] and self.profile_data['info']['membership']:
                blank_slide_layout = prs.slide_layouts[0]   #0=blank,2=textbox,3=bullet_text_box
                self.slide4 = prs.slides.add_slide(blank_slide_layout)
                self.addImage(self.slide4)
                self.addName(self.slide4)
                self.addContactDetails(self.slide4)
                self.addDesignation(self.slide4)
                self.addLine(self.slide4, 1,1,1,1)
                self.addSkillsandMembership(self.slide4)
        else:
            if 'skills' in self.profile_data['info'] and self.profile_data['info']['skills']:
                if 'news' in self.profile_data['info'] and self.profile_data['info']['news']:
                    self.addSkills(self.slide1)
                else:
                    self.addSkills(self.slide1, left= 1,width=245 )                   
    
    def addSkills(self, slide, left=175 ,width=60):
        if 'skills' in self.profile_data['info'] and self.profile_data['info']['skills']:
            self.addHeading(slide, "Skills", [Mm(left),Mm(120),Mm(width),Mm(10)])
            skills = self.profile_data['info']['skills']
            if len(skills) > 5:
                num_skills = 5
                skills = ", ".join(skills[:5])
            else:
                skills = ", ".join(skills)
            tf = self.addTextBox(slide, [Mm(left),Mm(128),Mm(width),Mm(10)])
            self.addParaText(tf, skills, size = 12)
            
    def addSkills1(self, slide):
        if 'skills' in self.profile_data['info'] and self.profile_data['info']['skills']:
            self.addHeading(slide, "Skills", [Inches(10),Mm(125),Inches(2.75), Inches(1.5)])
            skills = self.profile_data['info']['skills']
            num_skills = len(skills)
            if len(skills) > 5:
                num_skills = 5
            tf = self.addTextBox(slide, [Inches(10),Mm(135),Inches(2.75), Inches(1.5)])
            for skill in skills[:num_skills]:
                self.addParaText(tf, "-- " + skill,size = 12)
            
    def addMemberships(self, slide):
        if 'membership' in self.profile_data['info'] and self.profile_data['info']['membership']:
            self.addHeading(slide, "Memberships", [Inches(10),Mm(5),Inches(2.75), Inches(1.5)])
            memberships = self.profile_data['info']['membership']
            num_memberships = len(memberships)
            tf = self.addTextBox(slide, [Inches(10),Mm(15),Inches(2.75), Inches(1.5)])
            if len(memberships) > 10 :
                num_memberships = 10
            for membership in memberships[:num_memberships]:
                self.addParaText(tf, "-- " + membership['position'],size = 12)
                self.addParaText(tf, "     " + membership['company'] + '\n',size = 10, bold=True)
    
    def addHonors(self, slide, top = 125, num=2):
        if 'honors' in self.profile_data['info'] and self.profile_data['info']['honors']:
            self.addHeading(slide, "Honors", [Inches(10),Mm(top),Inches(2.75), Inches(1.5)])
            honors = self.profile_data['info']['honors']
            num_honors = num
            if len(honors) < num:
                num_honors = len(honors)
            tf = self.addTextBox(slide, [Inches(10),Mm(top+10),Inches(2.75), Inches(1.5)])
            for honor in honors[:num_honors]:
                self.addParaText(tf, "-- " + honor['title'],size = 12)
                self.addParaText(tf, honor['date'] + '\n',size = 10, bold=True)
                
    def addPublications(self, slide):
        if 'publications' in self.profile_data['info'] and self.profile_data['info']['publications']:
            self.addHeading(slide, "Publications", [Inches(10),Mm(5),Inches(2.75), Inches(1.5)])
            publications = self.profile_data['info']['publications']
            num_publications = len(publications)
            tf = self.addTextBox(slide, [Inches(10),Mm(15),Inches(2.75), Inches(1.5)])
            if len(publications) > 5 :
                num_publications = 5
            for publication in publications[:num_publications]:
                p = tf.add_paragraph()
                r = p.add_run()
                r.text = "-- " + publication['title'] + "\n"
                hlink = r.hyperlink
                hlink.address = publication['link']
                p.font.color.rgb = RGBColor(30, 144, 255)
                p.font.size = Pt(12)
                p.level = 1
                self.addParaText(tf, "\n"+publication['date'] + '\n',size = 10, bold=True)
        
    def delete_slide(self,prs,i):
        xml_slides = prs.slides._sldIdLst
        rId = prs.slides._sldIdLst[i].rId
        prs.part.drop_rel(rId)
        del prs.slides._sldIdLst[i]
    
    def createSlide1(self, prs):
        try:
            blank_slide_layout = prs.slide_layouts[0]   #0=blank,2=textbox,3=bullet_text_box
            self.slide1 = prs.slides.add_slide(blank_slide_layout)
            self.addImage(self.slide1)
            self.addName(self.slide1)
            self.addContactDetails(self.slide1)
            self.addDesignation(self.slide1)
            self.addLine(self.slide1, 1,1,1,1)
            self.placeExecAndOverview(self.slide1)
            self.addTweets1(self.slide1)
            self.addNews1(self.slide1)
            self.placeExpIfSlide1Blank()
        except Exception, e:
            print "createSlide1 : : ",  e, traceback.format_exc()
        
    def createSlide2(self, prs):
        try:
            flag = self.placeEduAndExp(prs)
            if self.flagExp and (not self.edu_found) and (not self.exp_found):
                self.delete_slide(prs,1)
            if flag == 0 and self.slide2:
                self.addPublications1(self.slide2,top = 24, row=10)
        except Exception, e:
            print "createSlide2 : : ",  e, traceback.format_exc()
        
    def createSlide3(self, prs):
        try:
            self.placeNewsAndTweets(prs)
        except Exception, e:
            print 'createSlide3 :: ',e, traceback.format_exc()
        
    def createSlide4(self, prs):
        try:
            self.placeSkillAndMembership(prs)
        except Exception, e:
            print 'createSlide4 :: ',e, traceback.format_exc()

    def checkMongo(self, name, company_id):
        mongo_obj = MongoClient()
        coll_obj = mongo_obj["tata_company_data"]["person_ppt"]
        name = re.sub("[^A-Za-z0-9]","",name)
        return_value = coll_obj.find_one(dict(name = name, company_id = company_id))
        mongo_obj.close()
        if return_value:
            return return_value["link"]
        else:
            return ""    
    
    def saveMongo(self,name, company, company_id, link):
        mongo_obj = MongoClient()
        coll_obj = mongo_obj["tata_company_data"]["person_ppt"]
        name = re.sub("[^A-Za-z0-9]","",name)
        company = re.sub("[^A-Za-z0-9 ]","",company)
        coll_obj.insert_one(dict(name = name, company_id = company_id, company_name = company, link = link))
        mongo_obj.close()
        
    def run(self, data):
        print "call to pppt ===================>>>>>-=-=-=-=-="
        company_id = data.get("company_id", "")
        company = data.get("company", "")
        link = self.checkMongo(data["name"], company_id)
        if not link:
            print "generating powerpoint ...\n"
            self.profile_data = data
            prs = Presentation('ppt/profile_template.pptx')
            self.createFolders()
            try:
                self.createSlide1(prs)
                self.createSlide2(prs) 
                #self.createSlide3(prs)
                self.createSlide4(prs)
                self.delete_slide(prs,0)
                file_path = self.saveFile(prs, data)
                link = file_path   #if any changes needed in link to be returned -=- do it here
                print "powerpoint created ... \n", link
                self.saveMongo(data["name"],company, company_id, link)
            except Exception, e:
                print "Exception in ppt : ", e
        return link
            
    def placeExpIfSlide1Blank(self):
        try:
            exec_found = False
            summary_found = False
            self.flagExp = False
            if 'exec_summary' in self.profile_data['info']['profile'] and self.profile_data['info']['profile']['exec_summary']:
                exec_found = True
            if 'summarized_description' in self.profile_data['info']['company_overview'] and self.profile_data['info']['company_overview']['summarized_description']:
                summary_found = True
            if (not exec_found) and (not summary_found):
                if 'experience' in self.profile_data['info'] and self.profile_data['info']['experience']:
                    self.addExperienceTable(self.slide1,top=24)
                    self.flagExp = True
        except Exception, e:
            print traceback.format_exc()

if __name__ == '__main__':
    obj = PersonProfile()
    # for file in os.listdir('./twitter/'):
    #     f = open('./twitter/'+file)
    #     profile_data = json.load(f)
    #     obj.run(profile_data)
    