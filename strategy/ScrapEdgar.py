# -*- coding: utf-8 -*-
from bs4 import BeautifulSoup as bs, NavigableString, Tag
import requests
from unidecode import unidecode
import traceback
import re
import string
from gensim.summarization import summarize
from nltk.stem.porter import *
from nltk.tokenize import sent_tokenize
# from nltk.stem import WordNetLemmatizer
import json
from fuzzywuzzy import process


class ScrapEdgar(object):
    
    def __init__(self):
        self.headings_to_explore = {
            "business":["description of business"],
            "risk factors": [] ,
            "unresolved staff comments": ["unresolved sec staff comments"],
            "properties" : [],
            "managements discussion and analysis of financial condition and results of operations":[],
            "quantitative and qualitative disclosures about market risk":[]
            }
        self.url_prefix = "https://www.sec.gov"
        self.business_headings = ['overview', 'strategi', 'competit', 'research', 'develop', 'market', 'distribut', 'futur', 'enhanc']
        self.management_headings = ['overview', 'highlight', 'futur', 'strategi']
        self.comp_names = json.load(open('strategy/10-k-name.json'))
        self.form_10k = json.load(open('strategy/10-k.json'))
        # url_10k =  self.extract_10k_url(url_prefix,url)
        # self.business_headings = ['strategi']
        # self.management_headings = ['strategi']
    # def extract_10k_url(self,url):    
    #     output = ""
    #     try:
    #         resp = requests.get(url)
    #         soup = bs(resp.content,"lxml")
    #         rows = soup.find("table", {"class":"tableFile"}).find_all("tr")
    #         output = rows[1].find("a")["href"]
    #     except Exception as e:
    #         print "Problem while fetching data from sec.gov"
    #         traceback.print_exc()
    #     if output:
    #         output =  self.url_prefix + output
    #     return output                
    
    def word_check(self, text, word_dict):
        output = ""
        text = text.replace("\n"," ")
        for key,value in word_dict.items():
            if text in key or text in value:
                output = key
        return output
    
    def split_list(self,bold_tags): 
        res = {}
        try:
            output = []
            res = {}
            regexp = re.compile(r"i?t?em\s?[127]\s?[ab]?\s?\.?\s?(?:\W+)?(?:([a-z][\w\s]+))?$",re.I)
            next_will_have = False
            style = ""
            for index,tag in enumerate(bold_tags):
                tag_text = unidecode(tag.text).translate(None, string.punctuation).lower()
                if tag_text:
                    tag_text = tag_text.strip()
                    search_obj = ""
                    search_obj = re.search(regexp,tag_text)
                    if next_will_have:
                        if self.word_check(tag_text, self.headings_to_explore):
                                if tag.has_attr("style"):
                                    if style == "":
                                        style = tag["style"]
                                    if style == tag["style"]:
                                        output.append((self.word_check(tag_text, self.headings_to_explore),bold_tags.index(tag)))
                                        # print tag_text, "=-=-=-" ,bold_tags.index(tag)
                                else:
                                    output.append((self.word_check(tag_text, self.headings_to_explore),bold_tags.index(tag)))
                                next_will_have = False
                    elif search_obj:
                        if search_obj.group(1) and search_obj.group(1).strip():
                            # print repr(search_obj.group(1))
                            if self.word_check(search_obj.group(1).strip().lower(),self.headings_to_explore):
                                output.append((self.word_check(search_obj.group(1).strip().lower(),self.headings_to_explore),bold_tags.index(tag)))
                        else:
                            next_will_have = True
            # print output               
            item_present = any([True if data[0] == "unresolved staff comments" else False for data in output])
            if item_present:
                output.remove(output[3])
            for indx in range(len(output)  - 1):
                if output[indx][0] == "unresolved staff comments" or output[indx][0] == "properties":
                    continue
                res[output[indx][0]] =  bold_tags[output[indx][1] + 1:output[indx + 1][1]]
        
        except Exception as e:
            print "Error in Split list"
            print traceback.print_exc()
        
        return res
    
    def transform_data_tag(self,data):
        out_text = ""
        if data.text:
            out_text = unidecode(data.text)
            out_text = re.sub(r"\W+","",out_text).strip()
        return out_text
    
    def modfiy_soup(self,soup):
        all_tables = soup.find_all("table")
        for table in all_tables:
            all_tr = table.find_all("tr")
            all_tr = [data for data in all_tr if unidecode(data.text).translate(None, string.punctuation).lower().strip() != ""]
            if len(all_tr) > 1:
                table.extract()
        # with open("test.html","w") as test:
        #     test.write(str(soup))
        return soup
    
    def clearHeading(self,headings_subheadings_ending_data, selected_list):
        # wordnet_lemmatizer = WordNetLemmatizer()
        stemmer = PorterStemmer()
        new_heading_list = []
        for index, tag in enumerate(headings_subheadings_ending_data):
            text = tag.text
            text = unidecode(text).translate(None, string.punctuation).lower().strip().split()
            text =  list(map(lambda x : stemmer.stem(x), text))
            match = len(set(text) & set(selected_list))
            if match:
                    new_heading_list.append([headings_subheadings_ending_data[index],headings_subheadings_ending_data[index+1]])
                    
        return new_heading_list
    
    def getHeadings(self,headings_subheadings_ending):
       if "business" in headings_subheadings_ending.keys():
           new_business_headings = self.clearHeading(headings_subheadings_ending["business"],self.business_headings)
           headings_subheadings_ending["business"] = new_business_headings
       if "managements discussion and analysis of financial condition and results of operations" in headings_subheadings_ending.keys():
           new_management_headings = self.clearHeading(headings_subheadings_ending["managements discussion and analysis of financial condition and results of operations"],self.management_headings)
           headings_subheadings_ending["managements discussion and analysis of financial condition and results of operations"] = new_management_headings
       return headings_subheadings_ending
    
    def remove_string(self, string):
        output = ""
        regexp = re.compile()
        return output
    
    def extract_info(self,tag1, tag2):
        out_text = [" "]
        # out_text = ""
        output = {}
        tag = tag1.next_element.next_element
        try:
            while(True):
                 if tag == tag2:
                     break
                 elif isinstance(tag,NavigableString):
                     text =  unidecode(tag)
                     regexp = re.compile(r'[*-]',re.I)
                     text = re.sub(regexp,"",text).strip()
                     if text:
                         out_text.append(text)
                         # out_text = out_text + text 
                     tag = tag.next_element
                 else:
                     tag = tag.next_element
        except Exception as e:
            print e , "Error while fetching next element" , tag1, tag2
        heading = unidecode(tag1.text).replace('\n', " ")
        text = ""
        try:
            text =  summarize(" ".join(out_text).replace('\n', " "), ratio=0.5 , split = False)
            # text =  summarize(out_text.replace('\n', " "), ratio=0.5 , split = False)

        except Exception as e:
            print  "error in extract_info", e
            # print traceback.print_exc()
        if text:
            # text = text.lstrip(heading)
            regexp = re.compile(r'^'+heading+'\b')
            text = re.sub(regexp,"",text)
            sent_tokens = sent_tokenize(heading)
            if len(sent_tokens) < 2:
                output = {"heading":heading, "text" : text}          
        return output
    
    def remove_nested_bold(self,tag_list):
        output = []
        tag_list_parent = list(map(lambda x: x.parent,tag_list))
        for index,tag in enumerate(tag_list_parent):
            if tag not in tag_list:
                output.append(tag_list[index])
        return output
    
    def extract_tags(self, input_name):      
        output = {"business":[], "risk factors": [], "managements discussion and analysis of financial condition and results of operations" : []}
        company_name = process.extract(input_name.lower(), self.comp_names[input_name[0].lower()], limit=1)
        print company_name
        url = ""
        if company_name[0][1] >= 90:
            url = self.form_10k[company_name[0][0]]
        print url
        fetch_url = ""
        try:
            resp = requests.get(url)
            soup = bs(resp.content,"lxml")
            rows = soup.find("table", {"class":"tableFile"}).find_all("tr")
            fetch_url = rows[1].find("a")["href"]
        except Exception as e:
            print "Problem while fetching data from sec.gov"
        if fetch_url:
            fetch_url =  self.url_prefix + fetch_url
        try:
            resp = requests.get(fetch_url)
            soup = bs(resp.content,"lxml")
            soup = self.modfiy_soup(soup)
            all_bold_tags =  soup.find_all(style = re.compile(r"font-weight:bold;",re.I))
            # extend the list for bold and strong tags
            if not all_bold_tags:
                 all_bold_tags = soup.find_all("b")
            all_bold_tags = [data for data in all_bold_tags if unidecode(data.text).translate(None, string.punctuation).lower().strip() != ""]
            # print all_bold_tags
            # print all_bold_tags[190].next_element.next_element
            headings_subheadings_ending = self.split_list(all_bold_tags)
            # print headings_subheadings_ending.keys()
            for heading in headings_subheadings_ending:
                 headings_subheadings_ending[heading] = self.remove_nested_bold(headings_subheadings_ending[heading])
            headings_subheadings_ending = self.getHeadings(headings_subheadings_ending)
            # print headings_subheadings_ending.keys()
            for heading in headings_subheadings_ending:
                if heading == "risk factors":
                    #=-=-=-=-=-=-=-=-=-=-=-=-=-=- DONE SOMETHING
                    # continue
                    # headings_subheadings_ending['risk factors'] = self.remove_nested_bold(headings_subheadings_ending["risk factors"])
                    sub_head = [ data.text for data in headings_subheadings_ending['risk factors'] if unidecode(data.text).strip()[-1] == "."]
                    output["risk factors"] = list(map(lambda  x: unidecode(x).replace('\n', " "), sub_head))
                else:
                    list_of_things = list(map(lambda x: self.extract_info(x[0],x[1]), headings_subheadings_ending[heading]))
                    #=-=-=-=-=-=-=-=-=-=-=-=-=-=- DONE SOMETHING
                    output[heading] = [data for  data in list_of_things if data]
        except Exception as e:
            print "Error in extract_tags",e
        output =  self.format_changer(output)
        return output
    
    def create_sub_text(self,key, list_of_data_dict):
        len_of_list = len(list_of_data_dict)
        if len_of_list > 2 and key != "risk factors":
            list_of_data_dict = list_of_data_dict[:2]
        elif len_of_list > 3 and key == "risk factors":
            list_of_data_dict = list_of_data_dict[:3]
        sub_text = []
        sub_heading = []
        if key == "risk factors":
            sub_text = [{
                "heading":"Risk",
                "subtext":list_of_data_dict
                }]
        else:
            for data in list_of_data_dict:
                sent_tokens = sent_tokenize(data["text"].lstrip("."))
                data_template = {
                    "heading":data["heading"],
                    "subtext": sent_tokens[:3] if len(sent_tokens)>3 else sent_tokens
                    # "sub_text":data["text"]
                }
                sub_text.append(data_template)
                sub_heading.append(data["heading"])
        if key == "risk factors":
            sub_heading = ""
        else:
            sub_heading = " and ".join(sub_heading) 
        
        output = {
            "subtext":sub_text,
            "sub_heading": sub_heading
        }
        return output
    
    def contd_format(self, key, list_of_data_dict):
        len_of_list = len(list_of_data_dict)
        if len_of_list > 3:
            index = 4
        else:
            index = 3
        data_template = [
            {
                "text":key,
                "subtext": self.create_sub_text(key, list_of_data_dict[:2])
            },
            {
                "text":key + " continued",
                "subtext": self.create_sub_text(key, list_of_data_dict[2:index])
            }
        ]  
        return data_template
    
    def format_changer(self, output_dict):
        diff_format_output = []
        key_seq = ["business", "risk factors" , "managements discussion and analysis of financial condition and results of operations"]
        new_key_seq = [key for key in key_seq if output_dict[key]]
        set_diff = set(key_seq) - set(new_key_seq)
        if set_diff:
            new_key_seq.extend(list(set_diff))
        for key in key_seq:
            if not output_dict[key]:
                data = {
                    "text":key,
                    "subtext":{}
                }
                diff_format_output.append(data)
                if len(diff_format_output) == 2 :
                    break
            else:
                list_of_data_dict = output_dict[key]
                number_of_points  =len(list_of_data_dict)
                if number_of_points > 2 :
                    if len(diff_format_output) == 0:
                        data = self.contd_format(key,list_of_data_dict)
                        diff_format_output.extend(data)
                        break
                    else:
                        sub_text = self.create_sub_text(key,output_dict[key])
                        data = {
                            "text":key,
                            "subtext": sub_text
                        }
                        diff_format_output.append(data)
                        break
                else:
                    sub_text = self.create_sub_text(key,output_dict[key])
                    data = {
                        "text":key,
                        "subtext": sub_text
                        }
                    diff_format_output.append(data)
                    if len(diff_format_output) == 2 :
                        break
                    

        return diff_format_output
    

if __name__ == "__main__":
    obj = ScrapEdgar()
    # output = obj.extract_tags("csc holdings")
    # print json.dumps(output,indent = 4)
    data_10k = json.load(open("strategy/10-k.json",'r'))
    comp = ""
    URL = ""
    result = []
    try:
        for index,company in enumerate(data_10k):
            if index == 10:
                break
            # url = obj.extract_10k_url(data_10k[company])
            # URL =url
            comp = company
            # if url[-3:] != "htm":
            #     print "10k form not an HTML for :: ", comp
            #     continue
            info = obj.extract_tags(company)
            print "10k form not an HTML for :: =-=--=--=-=-=-=-=-=- ", company
            print json.dumps(info, indent = 4)
            # if not info:
            #     print "10k could not be processed for(Empty dictionary)  :: ", comp
            #     continue
            result.append(info)
            # print json.dumps(result, indent = 4)
    except Exception as e:
        print "Exception in main ::" ,e ,comp 
        print traceback.print_exc()
    
    with open("result.json","w") as res:
        print "Number of results got :: ", len(result)
        res.write(json.dumps(result, indent = 4))