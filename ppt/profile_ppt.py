import os
import json
import traceback
from pptx import Presentation
from pptx.util import Inches, Pt, Mm
from pptx.enum.shapes import MSO_SHAPE, MSO_AUTO_SHAPE_TYPE
from pptx.dml.color import ColorFormat, RGBColor
from pptx.enum.text import PP_ALIGN

class PersonProfile(object):
    def __init__(self):       
        self.font = 'Calibri'    
        
        self.default_image = 'web/images/icon-person1.png'
    
    def downloadImage(self, url):
        image_path = self.default_image
        try:
            if url:
                download_path = url.split(".")[-1]
                download_path = self.image_directory + '/' + self.profile_data["info"]["profile"]["name"] + '.' + download_path
                
                with open(download_path, 'wb') as imageFile:
                    imageFile.write(requests.get(url).content)
                image_path = download_path
        except Exception:
            print "ERROR in Image Download : \n",traceback.format_exc()
        return image_path
    
    def createFolders(self):
        cwd = os.getcwd()
        print "Directory: ", cwd
        if cwd.split('/')[-1] == 'tata':
            self.directory = "web/docs/profile_ppts/" + self.profile_data["company"]
        if cwd.split('/')[-1] == 'ppt':
            self.directory = "profile_ppts/" + self.profile_data["company"]
        if not os.path.exists(self.directory):
            os.makedirs(self.directory)
        self.image_directory = self.directory + '/images'
        if not os.path.exists(self.image_directory):
            os.makedirs(self.image_directory)
     
        
    def saveFile(self,prs):        
        file_path = self.directory + '/' + self.profile_data["info"]["profile"]["name"] + '.pptx'
        prs.save(file_path)
    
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
        tf = self.addTextBox(slide, [Mm(34),Mm(-6),Inches(2),Inches(2)])
        tf.word_wrap = False
        p = tf.add_paragraph()
        name = self.profile_data["name"].split()
        name = [i.title() for i in name]
        name = ' '.join(name)
        p.text = name
        p.font.bold = True
        p.font.color.rgb = RGBColor(255, 255, 255)
        p.font.size = Pt(18)

    def addDesignation(self, slide):
        tf = self.addTextBox(slide, [Mm(30),Mm(2),Mm(70),Mm(51)])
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
    
    def addExecSummary(self, slide):
        tf = self.addTextBox(slide, [Mm(1),Mm(24),Mm(252),Mm(2)])
        exec_summary = self.takeFiveSentence(self.profile_data["info"]["profile"]["exec_summary"])
        self.addParaText(tf, exec_summary,size = 12)
        
    def addCompanyOverview(self, slide):
        tf = self.addTextBox(slide, [Mm(1),Mm(60),Mm(252),Inches(2)])
        if "company_overview" in self.profile_data['info'] and self.profile_data['info']['company_overview']:
            if 'summarized_description' in self.profile_data['info']['company_overview'] and self.profile_data['info']['company_overview']['summarized_description']:
                self.addParaText(tf, self.profile_data['info']['profile']['company'] + " Overview", size = 14, bold = True )
                company_summary = self.takeFiveSentence(self.profile_data["info"]["company_overview"]["summarized_description"])
                self.addParaText(tf, company_summary, size = 12)
                if 'headquarter' in self.profile_data['info']['company_overview'] and self.profile_data['info']['company_overview']['headquarter']:
                    self.addHeading(slide, "Headquarter" , [Mm(1),Mm(100),Mm(60),Mm(10)])
                    tf = self.addTextBox(slide, [Mm(1),Mm(107),Mm(160),Inches(2)])
                    text = self.profile_data['info']['company_overview']['headquarter']
                    self.addParaText(tf, text, color = [255,255,255], size = 12, bold = False)
                if 'key_financials' in self.profile_data['info'] and self.profile_data['info']['key_financials']:
                    if 'revenue' in self.profile_data['info']['key_financials'] and self.profile_data['info']['key_financials']['revenue']:
                        self.addHeading(slide, "Revenue" , [Mm(95),Mm(100),Mm(60),Mm(10)])
                        tf = self.addTextBox(slide, [Mm(95),Mm(107),Mm(160),Inches(2)])
                        text = self.profile_data['info']['key_financials']['revenue']
                        self.addParaText(tf, text, color = [255,255,255], size = 12, bold = False)
                if 'employees' in self.profile_data['info']['company_overview'] and self.profile_data['info']['company_overview']['employees']:
                    self.addHeading(slide, "Employees" , [Mm(175),Mm(100),Mm(60),Mm(10)])
                    tf = self.addTextBox(slide, [Mm(175),Mm(107),Mm(160),Inches(2)])
                    text = self.profile_data['info']['company_overview']['employees']
                    self.addParaText(tf, text, color = [255,255,255], size = 12, bold = False)
                    
    def addSkillsandMembership(self, slide):
        if 'skills' in self.profile_data['info'] and self.profile_data['info']['skills']:
            self.addHeading(slide, "Skills", [Mm(2),Mm(5),Mm(245),Mm(10)])
            skills = self.profile_data['info']['skills']
            if len(skills) > 5:
                num_skills = 5
                skills = ", ".join(skills[:5])
            else:
                skills = ", ".join(skills)
            tf = self.addTextBox(slide, [Mm(3),Mm(12),Mm(245),Mm(10)])
            self.addParaText(tf, skills, size = 12)
        if 'membership' in self.profile_data['info'] and self.profile_data['info']['membership']:
            self.addHeading(slide, "Memberships", [Mm(2),Mm(23),Mm(245),Mm(10)])
            memberships = self.profile_data['info']['membership']
            num_memberships = len(memberships)
            tf = self.addTextBox(slide, [Mm(2),Mm(32),Mm(245),Mm(10)])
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
        p.font.color.rgb = RGBColor(255, 255, 255)
        
    def addTextBox(self, slide, dimensions):
        left = dimensions[0]
        top = dimensions[1]
        width = dimensions[2]
        height = dimensions[3]
        txBox = slide.shapes.add_textbox(left, top, width, height)
        tf = txBox.text_frame
        tf.word_wrap = True
        return tf
        
    def addParaText(self, tf, text, color = [255,255,255], size = 10, bold = False):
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
        line.color.rgb = RGBColor(255, 255, 255)
        line.width = Pt(2.0)
        
    def addBackgroundRectangle(self, slide):
        img_path = "ppt/royal_blue.png"
        left = Mm(1)
        top = Mm(1)
        width = Mm(252)
        height = Mm(188)
        slide.shapes.add_picture(img_path, left, top, height=height, width=width)
        
    def addContactDetails(self, slide):
        tf = self.addTextBox(slide, [Mm(180),Mm(-6),Mm(70),Mm(40)])
        if "contact" in self.profile_data['info'] and self.profile_data['info']['contact']:
            if 'linkedin' in self.profile_data['info']['contact'] and self.profile_data['info']['contact']['linkedin']:
                self.addParaText(tf, 'Contact Info', size = 14, bold = True)
                text = "Linkedin : " + self.profile_data['info']['contact']['linkedin']
                self.addParaText(tf, text, size = 12)
            if 'email' in self.profile_data['info']['contact'] and self.profile_data['info']['contact']['email']:
                text = "Email : " + self.profile_data['info']['contact']['linkedin']
                self.addParaText(tf, text, size = 12)
                
    def addExperienceTable(self, slide):
        self.addHeading(slide, "Experience", [Mm(4),Mm(65),Mm(80),Mm(10)])
        shapes = slide.shapes
        num_of_rows = len(self.profile_data['info']['experience']) + 1
        if len(self.profile_data['info']['experience']) > 5:
            num_of_rows = 5
            self.profile_data['info']['experience'] = self.profile_data['info']['experience'][:5]
        num_of_columns = 4
        left = Mm(6)
        top = Mm(85)
        width = Mm(240)
        height = Mm(40)
        table = shapes.add_table(num_of_rows, num_of_columns, left, top, width, height).table
        table.columns[0].width = Mm(100)
        table.columns[1].width = Mm(60)
        table.columns[2].width = Mm(30)
        table.columns[3].width = Mm(50)
        header = ['position','company','period','year']
        p = table.cell(0, 0).text_frame.paragraphs[0]
        p.text = 'Position'
        p.font.size = Pt(12)
        p = table.cell(0, 1).text_frame.paragraphs[0]
        p.text = 'Company'
        p.font.size = Pt(12)
        p = table.cell(0, 2).text_frame.paragraphs[0]
        p.text = 'Period'
        p.font.size = Pt(12)
        p = table.cell(0, 3).text_frame.paragraphs[0]
        p.text = 'Year'
        p.font.size = Pt(12)
        for i in range(1,num_of_rows):
            for j in range(num_of_columns):
                cell = table.cell(i,j)
                p = cell.text_frame.paragraphs[0]
                p.text = self.profile_data['info']['experience'][i-1][header[j]]
                p.font.size = Pt(12)
                
    def addEducationTable(self, slide):
        self.addHeading(slide, "Education", [Mm(4),Mm(5),Mm(80),Mm(10)])
        shapes = slide.shapes
        num_of_rows = len(self.profile_data['info']['education']) + 1
        if len(self.profile_data['info']['education']) > 2:
            num_of_rows = 3
            self.profile_data['info']['education'] = self.profile_data['info']['education'][-2:]
        num_of_columns = 4
        left = Mm(6)
        top = Mm(25)
        width = Mm(240)
        height = Mm(40)
        table = shapes.add_table(num_of_rows, num_of_columns, left, top, width, height).table
        table.columns[0].width = Mm(80)
        table.columns[1].width = Mm(40)
        table.columns[2].width = Mm(80)
        table.columns[3].width = Mm(40)
        header = ['institute','specialization','degree','year']
        p = table.cell(0, 0).text_frame.paragraphs[0]
        p.text = 'Institute'
        p.font.size = Pt(12)
        p = table.cell(0, 1).text_frame.paragraphs[0]
        p.text = 'Specialization'
        p.font.size = Pt(12)
        p = table.cell(0, 2).text_frame.paragraphs[0]
        p.text = 'Degree'
        p.font.size = Pt(12)
        p = table.cell(0, 3).text_frame.paragraphs[0]
        p.text = 'Year'
        p.font.size = Pt(12)
        for i in range(1,num_of_rows):
            for j in range(num_of_columns):
                cell = table.cell(i,j)
                p = cell.text_frame.paragraphs[0]
                p.text = self.profile_data['info']['education'][i-1][header[j]]
                p.font.size = Pt(12)
            
    def addNews(self, slide):
        if 'news' in self.profile_data['info'] and self.profile_data['info']['news']:
            tf = self.addTextBox(slide, [Mm(3),Mm(-2),Mm(245),Inches(2)])
            news_heading = "Latest News\n"
            self.addParaText(tf, news_heading, size=14,bold=True)
            num_of_news = len(self.profile_data['info']['news'])
            if num_of_news > 5:
                num_of_news = 5
            for i in range(num_of_news):
                p = tf.add_paragraph()
                r = p.add_run()
                r.text = "-- " + self.profile_data['info']['news'][i]['heading'] + "\n"
                hlink = r.hyperlink
                hlink.address = self.profile_data['info']['news'][i]['link']
                p.font.color.rgb = RGBColor(255, 255, 255)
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
                    p.font.color.rgb = RGBColor(255, 255, 255)
                    p.font.size = Pt(12)
                    p.level = 1
                    p = tf.add_paragraph()
                    p.text = self.profile_data['info']['twitter_details']['tweets'][i]['time'].split()[0]
                    p.font.color.rgb = RGBColor(255, 255, 255)
                    p.font.size = Pt(10)
                    p.alignment = PP_ALIGN.RIGHT
    
    def run(self, data):
        print "\n\ngenerating powerpoint ...\n\n"
        
        prs = Presentation()
        self.profile_data = data
        self.createFolders()
        # print "*"*50
        # print "data for slide1 >>>> ",self.profile_data
        # print "*"*50
        # try:
        blank_slide_layout = prs.slide_layouts[6]
        print "in slide1"
        slide1 = prs.slides.add_slide(blank_slide_layout)
        self.addBackgroundRectangle(slide1)
        self.addImage(slide1)
        self.addName(slide1)
        self.addContactDetails(slide1)
        self.addDesignation(slide1)
        self.addLine(slide1, 1,1,1,1)
        self.addExecSummary(slide1)
        self.addCompanyOverview(slide1)
        
        slide2 = prs.slides.add_slide(blank_slide_layout)
        self.addBackgroundRectangle(slide2)
        self.addEducationTable(slide2)
        self.addExperienceTable(slide2)
        news_found = False
        tweets_found = False
        
        if "news" in self.profile_data['info'] and self.profile_data['info']['news']:
            news_found = True
        if 'tweets' in self.profile_data['info']['twitter_details'] :
            tweets_found = True

        if news_found or tweets_found:
            slide3 = prs.slides.add_slide(blank_slide_layout)
            self.addBackgroundRectangle(slide3)
        if news_found and tweets_found:
            self.addNews(slide3)
            self.addTweets(slide3)
        else:
            if news_found:
                self.addNews(slide3)
            elif tweets_found:
                self.addTweets(slide3, -2)
        
        if 'membership' in self.profile_data['info'] and self.profile_data['info']['membership']:
            slide4 = prs.slides.add_slide(blank_slide_layout)
            self.addBackgroundRectangle(slide4)
            self.addSkillsandMembership(slide4)
        self.saveFile(prs)
        print "\n\npowerpoint created ... \n\n"
        # except Exception, e:
        #     print "Exception in ppt : ", e

if __name__ == '__main__':
    with open('ppt.json') as f:
        profile_data = json.load(f)
    obj = PersonProfile()
    obj.run(profile_data)
    