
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
import subprocess
from ppt.tcsppt import GenPPT


class PersonProfile(object):
    def __init__(self):
        self.font = 'Calibri'
        self.default_image = 'web/images/icon-person1.png'
        self.slide_width = 340
        self.slide_height = 190
        self.left = 3
        self.line = 0.2
        self.proxy_dict=GetProxyClass().getProxy()
        self.tcsppt_obj = GenPPT()
        with open("./web/config.json") as filename:
            self.config = json.load(filename)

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
        self.directory = "web/docs/profile_ppts/" + self.profile_data.get("company_id","")
        if cwd.split('/')[-1] == 'ppt':
            self.directory = "profile_ppts/" + self.profile_data["company_id"]
        if not os.path.exists(self.directory):
            os.makedirs(self.directory)
        self.image_directory = self.directory + '/images'
        if not os.path.exists(self.image_directory):
            os.makedirs(self.image_directory)

    def saveFile(self,prs, data):
        file_path = ""
        if data and "name" in data and "company" in data:
            try:
                person_name = data["name"].strip().replace(" ","_")
                company_name = data["company"].strip().replace(" ","_")
                ppt_name = person_name + "_" + company_name + '_BGR.pptx'
                file_path = self.directory + '/' + ppt_name
                # print "save filepath >> ",file_path
                if not os.path.exists(file_path):
                    prs.save(file_path)
                    self.tcsppt_obj.savePDF(file_path)
                else:
                    print "File already present at :",file_path
            except Exception:
                print "Error in saveFile : \n",traceback.format_exc()
        return file_path


    def checkMongo(self, name, company_id):
        ppt_link = ""
        if self.config["mongo_security_flag"]:
            mongo_obj = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        else:
            mongo_obj = MongoClient()
        # mongo_obj = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        coll_obj = mongo_obj["tata_company_data"]["person_ppt"]
        name = re.sub("[^A-Za-z0-9]","_",name.strip().lower())
        return_value = coll_obj.find_one(dict(name = name, company_id = company_id))
        mongo_obj.close()
        if return_value and "link" in return_value and os.path.exists(return_value["link"]):
            ppt_link =  return_value["link"]
            if not os.path.exists(re.sub('pptx?$','pdf',ppt_link)):
                self.tcsppt_obj.savePDF(ppt_link)
        return ppt_link

    def saveMongo(self,name, company, company_id, link):
        mongo_obj = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        coll_obj = mongo_obj["tata_company_data"]["person_ppt"]
        name = re.sub("[^A-Za-z0-9]","_",name.strip().lower())
        company = re.sub("[^A-Za-z0-9 ]","",company)
        coll_obj.insert_one(dict(name = name, company_id = company_id, company_name = company, link = link))
        mongo_obj.close()

    def delete_slide(self,prs,i):
        xml_slides = prs.slides._sldIdLst
        rId = prs.slides._sldIdLst[i].rId
        prs.part.drop_rel(rId)
        del prs.slides._sldIdLst[i]

    def slide_and_shapes(self,prs,layout=0):
    	'''return slide and shapes for presentation'''
    	slide_layout = prs.slide_layouts[layout]
    	slide = prs.slides.add_slide(slide_layout)
    	shapes = slide.shapes
    	return slide, shapes

    def paragraph_objects(self,p,**kwargs):
        if kwargs is not None:
           if kwargs.get('text') : p.text = kwargs.get('text')
           if kwargs.get('alignment') : p.alignment = kwargs.get('alignment')
           if kwargs.get('level') : p.level  = kwargs.get('level')
           if kwargs.get('line_spacing') : p.line_spacing = kwargs.get('line_spacing')
           if kwargs.get('space_after') : p.space_after  = kwargs.get('space_after')
           if kwargs.get('space_before') : p.space_before = kwargs.get('space_before')

    def text_frame_objects(self,tf,**kwargs):
        if kwargs is not None:
           if kwargs.get('text') : tf.text = kwargs.get('text')
           if kwargs.get('auto_size') :tf.auto_size = kwargs.get('auto_size')
           if kwargs.get('fit_text') : tf.fit_text  = kwargs.get('fit_text')
           if kwargs.get('word_wrap') : tf.word_wrap = kwargs.get('word_wrap')
           if kwargs.get('margin_bottom') : tf.margin_bottom  = kwargs.get('margin_bottom')
           if kwargs.get('margin_left') : tf.margin_left = kwargs.get('margin_left')
           if kwargs.get('margin_right') : tf.margin_right = kwargs.get('margin_right')
           if kwargs.get('vertical_anchor') : tf.vertical_anchor = kwargs.get('vertical_anchor')

    def shape_objects(self,shape,**kwargs):
        fill = shape.fill
        line = shape.line
        if kwargs is not None:
            if kwargs.get('background') : shape.fill.background()
            if kwargs.get('solid') : fill.solid()
            if kwargs.get('rgb_color') : fill.fore_color.rgb = kwargs.get('rgb_color')
            if kwargs.get('theme_color') : fill.fore_color.theme_color = kwargs.get('theme_color')
            if kwargs.get('brightness') : fill.fore_color.brightness = kwargs.get('brightness')
            if kwargs.get('transparency') : fill.transparency = kwargs.get('transparency')
            if kwargs.get('line_background') : line.fill.background()
            if kwargs.get('line_solid') : line.fill.solid()
            if kwargs.get('line_fill_fore') : line.fill.fore_color = kwargs.get('line_fill_fore')
            if kwargs.get('line_rgb_color') : line.color.rgb =  kwargs.get('line_rgb_color')
            if kwargs.get('line_theme_color') : line.color.theme_color =  kwargs.get('line_theme_color')
            if kwargs.get('line_brightness') : line.color.brightness =  kwargs.get('line_brightness')  # 50% lighter
            if kwargs.get('line_width') : line.width = kwargs.get('line_width')
            if kwargs.get('rotation') : shape.rotation = kwargs.get('rotation')

    def run_objects(self,paragraph,**kwargs):
        run = paragraph.add_run()
        font = run.font
        if kwargs is not None:

            if kwargs.get('text') :
                if isinstance(kwargs.get('text'), int):
                    run.text = str(kwargs.get('text'))
                else:
                    run.text = kwargs.get('text')
            if kwargs.get('hyperlink') : run.hyperlink.address = kwargs.get('hyperlink')
            if kwargs.get('bold') : font.bold = kwargs.get('bold')
            if kwargs.get('italic') : font.italic  = kwargs.get('italic')
            if kwargs.get('underline') : font.underline = kwargs.get('underline')
            if kwargs.get('name') : font.name = kwargs.get('name')
            if kwargs.get('size') : font.size = kwargs.get('size')
            if kwargs.get('rgb_color') : font.color.rgb  = kwargs.get('rgb_color')
            if kwargs.get('theme_color') : font.color.theme_color  = kwargs.get('theme_color')
            if kwargs.get('language_id') : font.font.language_id  = kwargs.get('language_id')

    def dynamic_data(self,para,limit):
        if len(para) > limit :
            para_list = para.split(".")
            text =""
            if len(para_list) > 1 :
                new_para =""
                para_list_len =[len(sent) for sent in para_list]
                c=0
                index = 0
                for i in para_list_len:
                    c += i
                    if c > limit: break
                    new_para += para_list[index]+" "
                    index +=1
                para = new_para
        return para
    def dynamic_list_data(self,data_list,word_limit):
        content_len = 0
        data = []
        if data_list and word_limit :
            for item in data_list:
                content_len += len(item)
                if content_len > word_limit : break
                data.append(item)
        return data

    def profile_block(self,data):
        print '''Profile for presentation'''
        slides = self.slide1
        shapes = self.slide1_shapes

        # url = self.profile_data['info']["profile"]["img_url"]
        # img_path = self.downloadImage(url)
        img_url = data.get('img_url',"")
        print img_url
        if img_url : img_path = self.downloadImage(img_url)
        else : img_path = self.default_image
        margin_left = 1.5; margin_top = 2
        left = self.left ;top = 0; width = 22;height = 30
        shapes.add_picture(img_path, Mm(left), Mm(top), Mm(width), Mm(height))

        middle_left = left + width + margin_left;
        middle_top = top + margin_top;
        middle_width = 75 ;
        middle_box = shapes.add_textbox(Mm(middle_left), Mm(middle_top), Mm(middle_width), Mm(height))
        middle_tf = middle_box.text_frame
        name_para = middle_tf.paragraphs[0]
        self.text_frame_objects(middle_tf,auto_size=True,fit_text=True,word_wrap=True )
        self.run_objects(name_para,text = data.get('name',""),bold =True, size=Pt(16),rgb_color=RGBColor(255,255,255))
        self.run_objects(middle_tf.add_paragraph(),text = data.get('position',""),size=Pt(12),rgb_color=RGBColor(255,255,255))

        limit = 300
        font_size = 12
        exec_summary = data.get('exec_summary',"")
        new_exec_summary = self.dynamic_data(exec_summary,limit)
        if not new_exec_summary : font_size = 6.5
        else :
            line_left = middle_left+middle_width
            line_top = top + 4
            self.add_line(shapes,RGBColor(255,255,255),line_left,line_top,(self.line+1),(height - line_top))
            exec_summary = new_exec_summary

        right_left = middle_left + middle_width + margin_left
        right_width = 125
        right_box = shapes.add_textbox(Mm(right_left), Mm(middle_top), Mm(right_width), Mm(height))
        right_tf = right_box.text_frame
        right_para = right_tf.paragraphs[0]
        self.text_frame_objects(right_tf,auto_size=True,fit_text=True,word_wrap=True )
        self.run_objects(right_para,text = exec_summary, size=Pt(font_size),rgb_color=RGBColor(255,255,255))

        self.other_details_top = height
        self.experience_block_width = right_left + right_width
        self.talking_points_block_left =  self.experience_block_width
        self.experience_block_top = height

    def experience_data(self,data):
        experience_list=[]
        for item in data:
            string=""
            position = item.get("position","")
            company = item.get("company","")
            year = item.get("year","")
            if "unknown" in year.lower():
                year.replace('unknown',"")
                year.replace('-',"")
            if "present" in year.lower(): string="Working"
            else : string ="Worked"
            if position :string +=" as "+position.title()
            if company :string +=" in "+company.title()
            if year: string += " from "+ year
            if string : experience_list.append(string)
        return experience_list

    def experience_block(self,data):
        print '''Experience for presentation'''
        slides = self.slide1
        shapes = self.slide1_shapes
        left = self.left
        top = self.experience_block_top -5
        width = self.experience_block_width
        height = self.experience_block_top
        data = self.experience_data(data)

        box = shapes.add_textbox(Mm(left), Mm(top), Mm(width), Mm(height))
        tf = box.text_frame
        self.text_frame_objects(tf,auto_size=True,fit_text=True,word_wrap=True )
        c = 0
        limit = 4
        word_limit = 600
        if data:
            striped_data = self.dynamic_list_data(data,word_limit)
            if striped_data : data = striped_data
            else : data = data[0]
            for line in data:
                if c == limit: break
                p = tf.add_paragraph()
                self.run_objects(p,text = " *  ",size=Pt(12),rgb_color = RGBColor(0,191,255), bold=True)
                self.run_objects(p,text = line,size=Pt(10),rgb_color = RGBColor(66,66,66), bold=True)
                c += 1

        self.other_details_top += height
        self.add_line(shapes,RGBColor(204,229,250),left,self.other_details_top,width,self.line)


    def other_detail_data(self,info):
        # import pdb;pdb.set_trace();
        list_dict = []
        personal_list = []
        personal_attributes = info.get('personal_attributes',list())
        languages = info.get('languages',list())
        wikipedia = info.get('wikidata',dict())
        wikipedia = wikipedia.get('infobox',dict())
        hobbies = info.get('hobbies',list())
        interests_dict = info.get('interests',dict())

        if wikipedia :
            for k in ['birth_date','spouse','children','languages']:
                txt = ''
                data = wikipedia.get(k,"")
                if data and  k == 'birth_date' :txt = 'Born on : '+ data
                if data and  k == 'spouse' :txt = 'Spouse : '+ data
                if data and  k == 'children' :txt = 'Children : '+ data
                if k == 'languages':
                    if data : txt = 'Languages : '+ data
                    if languages : txt = 'Languages : '+ ', '.join(languages)
                if txt : personal_list.append(txt)
        txt=''
        if hobbies:
            word_count = 0
            for each in hobbies:
                if (word_count + len(each)) < 225:
                    word_count += len(each)
                    txt += each +', '
                else : break
            txt = 'Hobbies & Interests : '+ txt.strip().rstrip(",")
            personal_list.append(txt)

        txt=''
        word_limit = 150
        for i in range(0,len(personal_list)):word_limit -= 10
        if personal_attributes:
            word_count = 0
            for each in personal_attributes:
                if (word_count + len(each)) < word_limit and word_count < word_limit:
                    word_count += len(each)
                    txt += each +', '
                else : pass
            txt = 'Personal Attributes : '+ txt
            personal_list.append(txt)

        if personal_list : list_dict.append({"key":'personal',"data" :personal_list,"total_word_count": len(' '.join(personal_list)),"no_of_line":len(personal_list)})

        contact_dict = info.get('contact',dict())
        if contact_dict :
            social = list()
            twitter_list = contact_dict.get('twitter_id', list())
            linkedin = contact_dict.get('linkedin', "")
            followers_count = info.get("twitter_details",{}).get("followers_count","")
            twitter_msg = "Active on Twitter with " + followers_count + " followers" if followers_count else "Active on Twitter"
            if twitter_list : social.append(twitter_msg)
            else : social.append("Not found on Twitter")
            if linkedin : social.append("Active on Linkedin")
            else : social.append("Not found on Linkedin")
            if social : list_dict.append({"key":"social","data" : social,"total_word_count": len(' '.join(social)),"no_of_line":len(social)})

        other_detail_list = ['skills','education','volunteer_experience','patents','honors','publications','membership','projects','certifications']
        i=0
        for detail_key in other_detail_list :
            data = info.get(detail_key,list())
            if data :
                # if detail_key == 'education' : data = [item.get('degree',"") if not item.get('institute',"") else item.get('degree',"")+" from "+item.get('institute',"") for item in data if item.get('degree',"")]
                if detail_key == 'education' : data = [item.get('degree',"")+" from "+ item.get('institute',"") if item.get('institute',"") and item.get('degree',"") else "Completed "+ item.get('degree',"") if not item.get('institute',"") else  "Attended "+ item.get('institute',"") for item in data if item.get('degree',"") or item.get('institute',"") ]

                if detail_key == 'volunteer_experience' : data = [item.get('position',"")+" in "+ item.get('company',"") if item.get('company',"") and item.get('position',"") else item.get('position',"") for item in data if item.get('position',"")]

                if detail_key == 'patents': data =[item.get('title',"") +" on "+ item.get('issue_date',"") if item.get('title',"") and item.get('issue_date',"") else item.get('title',"") for item in data if item.get('title',"")]

                if detail_key == 'honors': data = [str(unicode(item.get('title',""))) if not item.get('date',"") else str(unicode(item.get('title',"")))+" in "+str(unicode(item.get('date',""))) for item in data if item.get('title',"")]

                if detail_key == 'publications': data = [item.get('title',"") if not item.get('publisher',"") else item.get('title',"")+" published in "+item.get('publisher',"") for item in data if item.get('title',"")]

                if detail_key == 'membership': data = [item.get('company',"") if not item.get('position',"") else item.get('position',"")+" of "+item.get('company',"") for item in data if item.get('company',"")]

                if detail_key == 'projects': data =[item.get('title',"") +" on "+ item.get('issue_date',"") if item.get('title',"") and item.get('issue_date',"") else item.get('title',"") for item in data if item.get('title',"")]

                if detail_key == 'certifications': data =[item.get('title',"") +" on "+ item.get('issue_date',"") if item.get('title',"") and item.get('issue_date',"") else item.get('title',"") for item in data if item.get('title',"")]

                if data : list_dict.append({"key":str(detail_key),"data" :data,"total_word_count": len(' '.join(data)),"no_of_line":len(data)})

                i += 1

        if contact_dict :
            contact = list()
            for key in ["website","mobile","phone","email"]:
                value = [str(i) for i in contact_dict.get(key,[])]
                if value : contact.append(key+" : "+', '.join(value))
            if contact : list_dict.append({"key":"contact","data" : contact,"total_word_count": len(' '.join(contact)),"no_of_line":len(contact)})

        if interests_dict:
            interests = list()
            groups = [item.get('name') for item in interests_dict.get('groups', list()) if item.get('name',"")]
            influencers = [item.get('name') for item in interests_dict.get('influencers', list()) if item.get('name',"")]
            each_limit = 140
            text = ""
            for index, values in enumerate([groups,influencers]):
                if index == 0 and groups: text = "Groups : "
                if index == 1 and influencers: text = "Influencers : "
                for each in values:
                    if len(text +each +", ") < each_limit:
                        text = text +each +", "
                if text: interests.append(text)

            if interests : list_dict.append({"key":"interests","data" : interests,"total_word_count": len(' '.join(interests)),"no_of_line":len(interests)})

        chunked_list=[]
        chunked_list_count = 0
        list_dict_length = len(list_dict)
        if list_dict_length > 6:
            list_dict_length -= 1
            last_element_flag = False
            while (chunked_list_count < list_dict_length):
                index = chunked_list_count
                data = list_dict[index+1].get('data',[])
                key = list_dict[index+1].get('key')
                if key == 'skills' and len(data) > 4 :
                    data = data[0:5]
                    list_dict[index+1].update({"data" : data ,"total_word_count": len(' '.join(data)),"no_of_line":len(data)})
                # if index < len(list_dict) and list_dict[index].get('no_of_line') < 3 and list_dict[index+1].get('no_of_line') < 2:
                if index < len(list_dict) and list_dict[index].get('total_word_count') < 100 and list_dict[index+1].get('total_word_count') < 100 :
                    if index == list_dict_length-1: last_element_flag = True
                    chunked_list.append([list_dict[index],list_dict[index+1]])
                    chunked_list_count +=2
                else:
                    chunked_list.append([list_dict[index]])
                    chunked_list_count +=1

            if not last_element_flag : chunked_list.append([list_dict[list_dict_length]])

        else :
             while (chunked_list_count < len(list_dict)):
                chunked_list.append([list_dict[chunked_list_count]])
                chunked_list_count +=1


        if chunked_list : list_dict = chunked_list
        print(json.dumps(list_dict))
        return list_dict

    def other_details_block(self,data):
        print '''Other Detail for presentation'''

        slides = self.slide1
        shapes = self.slide1_shapes
        left = self.left
        top = self.other_details_top
        width = self.experience_block_width
        height = self.slide_height - top

        count = len(data)
        if count > 3:
            block_width = width/3
            block_height = height/2
            limit = 5
            word_limit = 300
        else :
            block_width = width/count  if count != 0 else width
            block_height = height - 10
            limit = 10
            word_limit = 600

        for i in range(0,count):
            if i == 6 :break
            if i == 3 :
                top += block_height
                left = self.left
                top_line_left = left
                for j in range(0,3):
                    self.add_line(shapes,RGBColor(204,229,250),top_line_left + 2,top - 2,block_width - 5,(self.line - 0.1))
                    top_line_left += block_width
            if i in range(1,6) and i != 3 : left += block_width

            box = shapes.add_textbox(Mm(left), Mm(top), Mm(block_width), Mm(block_height))
            for j in range(0,len(data[i])):
                box_heading = data[i][j]['key'].upper()
                box_data = data[i][j]['data']
                striped_data = self.dynamic_list_data(box_data,word_limit)
                if striped_data : box_data = striped_data
                else : box_data = box_data[0]
                tf = box.text_frame
                self.text_frame_objects(tf,auto_size=True,fit_text=True,word_wrap=True )
                if j== 0 : para = tf.paragraphs[0]
                if j== 1 :
                    self.run_objects(tf.add_paragraph(),text = "",size=Pt(10),rgb_color = RGBColor(0,191,255), bold=True)
                    para = tf.add_paragraph()
                self.run_objects(para,text = box_heading,bold =True, size=Pt(12),rgb_color=RGBColor(0,191,255))
                self.run_objects(tf.add_paragraph(),text = "",size=Pt(10),rgb_color = RGBColor(0,191,255), bold=True)
                c = 0
                for line in box_data:
                    # if c == limit: break
                    p = tf.add_paragraph()
                    self.run_objects(p,text = " -  ",size=Pt(12),rgb_color = RGBColor(0,191,255), bold=True)
                    self.run_objects(p,text = line,size=Pt(10),rgb_color = RGBColor(66,66,66), bold=True)
                    c += 1

            if i in [0,1,3,4] and i != count-1:
                line_left = left+block_width
                line_top = top + 2
                self.add_line(shapes,RGBColor(204,229,250),line_left,line_top,(self.line - 0.1),block_height-5)

    def talking_points_data(self,news,twitter_details):
        tweets = twitter_details.get('tweets',list())
        data_dict = dict()
        if tweets:
            data = [tweet.get('tweet',"") for tweet in tweets if tweet.get('tweet',"")]
            if data : data_dict.update({'tweets':data})
        if news :
            data = [n.get('heading',"") for n in news ]
            if data : data_dict.update({'news':data})
        return data_dict

    def talking_points_block(self,data):
        print '''Talking Points Block for presentation'''
        slides = self.slide1
        shapes = self.slide1_shapes
        left = self.talking_points_block_left + 6
        top = 2
        width = self.slide_width - self.experience_block_width - 8
        height = self.other_details_top + 1
        margin = 2

        rectangle = shapes.add_shape(MSO_SHAPE.RECTANGLE,Mm(left),Mm(top),Mm(width),Mm(height))
        self.shape_objects(rectangle,solid = True,rgb_color=RGBColor(255,255,255),line_background=True,line_solid=True,line_rgb_color=RGBColor(176,196,222))

        for i in [0,1]:
            left += margin
            top += margin
            width -= margin*2
            height -= margin*2
            if i == 0:
                inner_rectangle = shapes.add_shape(MSO_SHAPE.RECTANGLE,Mm(left),Mm(top),Mm(width),Mm(height))
                self.shape_objects(inner_rectangle,solid = True,rgb_color=RGBColor(204,229,250),line_background=True,line_solid=True,line_rgb_color=RGBColor(204,229,250))
            if i == 1:
                tweets =  data.get('tweets',list())
                if tweets :
                    heading = "Tweets"
                    data_list = tweets
                else :
                    heading = "News"
                    data_list = data.get('news',list())

                box = shapes.add_textbox(Mm(left), Mm(top), Mm(width), Mm(height))
                tf = box.text_frame
                self.text_frame_objects(tf,auto_size=True,fit_text=True,word_wrap=True )
                para = tf.paragraphs[0]
                self.run_objects(para,text = heading ,bold =True, size=Pt(16),rgb_color=RGBColor(0,191,255))

                word_limit = 300
                striped_data = self.dynamic_list_data(data_list,word_limit)
                if striped_data : data_list = striped_data
                else : data = data_list[0]

                for line in data_list:
                    p = tf.add_paragraph()
                    self.run_objects(p,text = " -  ",size=Pt(12),rgb_color = RGBColor(0,191,255), bold=True)
                    split_line = line.split(' ')
                    regex = re.compile(r'^(http:\/\/www\.|https:\/\/www\.|http:\/\/|https:\/\/)?[a-z0-9]+([\-\.]{1}[a-z0-9]+)*\.[a-z]{2,5}(:[0-9]{1,5})?(\/.*)?$')
                    url = filter(regex.search,split_line)
                    if url:
                        line_list=[]
                        split_line = line.split(str(url[0]))
                        line_list = [split_line[0],str(url[0]),split_line[1]]
                    else : line_list=[line]
                    for l in  line_list:
                        if line_list.index(l)==1:
                            self.run_objects(p,text = l,size=Pt(10),rgb_color = RGBColor(66,66,66), bold=True,hyperlink=l)
                        else :
                            self.run_objects(p,text = l,size=Pt(10),rgb_color = RGBColor(66,66,66), bold=True)

    def company_details_data(self,data):
        company_detail = []
        for d in ['email','mobile','phone','website','revenue','employees','headquarter','geographic_presence','address']:
            if data.get(d,"") :
                company_detail.append([d.replace("_", " ").title(),data.get(d)])

        summarized_description = data.get('summarized_description',"")
        description = data.get('description',"")
        if company_detail: limit = 300
        else : limit = 600
        if summarized_description : company_description = self.dynamic_data(summarized_description,limit)
        elif description : company_description = self.dynamic_data(description,limit)
        else :  company_description = ""

        return company_detail,company_description

    def company_details_block(self,data,company_name):
        print '''Company Detailsfor presentation'''
        slides = self.slide1
        shapes = self.slide1_shapes
        left = self.talking_points_block_left + 6
        top = self.other_details_top + 5
        width = self.slide_width - self.experience_block_width - 14
        height = self.slide_height - top
        margin = 2
        company_detail,company_description = self.company_details_data(data)
        if company_description or company_detail:
            middle_box = shapes.add_textbox(Mm(left), Mm(top), Mm(width), Mm(10))
            tf = middle_box.text_frame
            self.text_frame_objects(tf,auto_size=True,fit_text=True,word_wrap=True )
            p = tf.add_paragraph()
            self.run_objects(p,text = company_name.title(),size=Pt(14),rgb_color = RGBColor(66,66,66), bold=True)
            top += 10

        if company_description:
            middle_height = height
            if company_detail : middle_height = height - 77
            middle_box = shapes.add_textbox(Mm(left), Mm(top), Mm(width), Mm(middle_height))
            tf = middle_box.text_frame
            self.text_frame_objects(tf,auto_size=True,fit_text=True,word_wrap=True )
            p = tf.add_paragraph()
            self.run_objects(p,text = company_description,size=Pt(10),rgb_color = RGBColor(66,66,66), bold=True)
            top += middle_height

        if company_detail:
            if company_description :
                self.add_line(shapes,RGBColor(176,196,222),left,(top),width,(self.line - 0.1))
                middle_height = height - middle_height
            else : middle_height = height

            middle_box = shapes.add_textbox(Mm(left), Mm(top), Mm(width), Mm(middle_height))
            tf = middle_box.text_frame
            self.text_frame_objects(tf,auto_size=True,fit_text=True,word_wrap=True )
            for line in company_detail:
                p = tf.add_paragraph()
                self.run_objects(p,text = line[0]+' : ',size=Pt(10),rgb_color = RGBColor(66,66,66), bold=True)
                self.run_objects(p,text = line[1],size=Pt(10),rgb_color = RGBColor(66,66,66), bold=True)

    def blue_background (self,shapes):
        left = top = Mm(0)
        rectangle = shapes.add_shape(MSO_SHAPE.RECTANGLE,left,top,Mm(self.slide_width), Mm(self.slide_height))
        self.shape_objects(rectangle)

    def white_background (self,shapes):
        top = self.experience_block_top
        left = self.left - 1
        width = self.slide_width - left - 6.2
        height = self.slide_height - self.experience_block_top - left
        rectangle = shapes.add_shape(MSO_SHAPE.RECTANGLE,Mm(left),Mm(top),Mm(width),Mm(height))
        self.shape_objects(rectangle,solid = True,rgb_color=RGBColor(255,255,255))

    def add_line(self,shapes,rgb_color,left,top,width,height):
        rectangle = shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,Mm(left),Mm(top),Mm(width),Mm(height))
        self.shape_objects(rectangle,solid = True,rgb_color=rgb_color,line_background=True,line_solid=True,line_rgb_color=rgb_color)

    def createSlide(self,prs):
        other_detail_data_list = list()
        # import pdb; pdb.set_trace()
        try:
            info = self.profile_data.get('info',dict())
            other_detail_data = self.other_detail_data(info)
            if len(other_detail_data) > 6:

                other_detail_data_list.append(other_detail_data[:7])
                if len(other_detail_data[6:]) > 6: other_detail_data_list.append(other_detail_data[6:13])
                else: other_detail_data_list.append(other_detail_data[6:])

            else:
                 other_detail_data_list.append(other_detail_data)

            for other_detail_data in  other_detail_data_list:
                self.slide1, self.slide1_shapes = self.slide_and_shapes(prs)
                self.blue_background(self.slide1_shapes)
                self.profile_block(info.get('profile',dict()))
                self.white_background(self.slide1_shapes)
                self.experience_block(info.get('experience',list()))
                self.other_details_block(other_detail_data)
                talking_points_data = self.talking_points_data(info.get('news',list()),info.get('twitter_details',dict()))
                if talking_points_data : self.talking_points_block(talking_points_data)
                else : self.other_details_top -= 15
                company_overview = info.get('company_overview',dict())
                company = self.profile_data.get('company',"")
                self.company_details_block(company_overview, company)

            self.delete_slide(prs,0)
        except Exception:
            print "ERROR in createSlide",traceback.format_exc()

    def run(self, data):
        print "call to pppt ===================>>>>>-=-=-=-=-="
        company_id = data.get("company_id", "")
        company = data.get("company", "")
        link = ""
        try:
            if "name" in data and data["name"]:
                link = self.checkMongo(data.get("name",""), company_id)
            if not link:
                print "generating powerpoint ...\n"
                self.profile_data = data
                prs = Presentation('ppt/profile_template.pptx')
                self.createFolders()
                self.createSlide(prs)
                file_path = self.saveFile(prs, data)
                link = file_path   #if any changes needed in link to be returned -=- do it here
                print "powerpoint created ... \n", link
                if link:
                    self.saveMongo(data.get("name",""),company, company_id, link)
        except Exception, e:
            print "Exception in ppt : ", traceback.format_exc()
        return link

if __name__ == '__main__':
    obj = PersonProfile()
