# -*- coding: utf-8 -*-
from bs4 import BeautifulSoup as bs, NavigableString, Tag, Comment
import requests
from unidecode import unidecode
import traceback
import re
import string
from gensim.summarization import summarize
from nltk.stem.porter import *
from nltk.tokenize import sent_tokenize
import nltk
from helper.cleaner import Cleaner
import json
from fuzzywuzzy import process, fuzz
import csv
import many_stop_words
import time
from common.get_proxy import GetProxyClass

class ScrapEdgar(object):
    
    def __init__(self):
        self.headings_to_explore = {
            "business":["description of business"],
            "risk factors": [] ,
            "unresolved staff comments": ["unresolved sec staff comments"],
            "properties" : ["description of property"]
            }
        self.url_prefix = "https://www.sec.gov"
        self.business_headings = ['strategi', 'competit', 'research', 'develop', 'market', 'distribut', 'futur', 'enhanc','polici']
        self.management_headings = ['highlight', 'futur', 'strategi']
        self.comp_names = json.load(open('strategy/10-k-name.json'))
        self.form_10k = json.load(open('strategy/10-k.json'))
        self.cleaner_obj = Cleaner()
        self.proxy_dict = GetProxyClass().getProxy()
    

    
    def it_is_a_table(self,rows):
        output = False
        threshold_cols =  2
        for row in rows:
            td = row.find_all('td')
            td_with_content = [tag for tag in td if not self.empty_tag(tag)]
            if len(td_with_content) > 2:
                output = True
                break
        return output
        
    def empty_tag(self,tag, extract = False):
        reg_exp = re.compile(r"[^a-z0-9]",re.I)
        text_in_tag = [re.sub(reg_exp,"",x).strip() for x in tag.text.split()]
        text_in_tag = list(filter(lambda x: x,text_in_tag))
        if text_in_tag:
            return False
        if extract :
            tag.extract()
        return True
        
    def cleanTables(self, soup):
        """
        Takes a table, finds if that table is actually a table or list in table tag, if a table then delete from html else convert that table into paragraph
        """
        all_tables = soup.find_all("table")
        for table in all_tables:
            all_rows = table.find_all("tr")
            if self.it_is_a_table(all_rows):
                table.extract()
            else:    
                tr_with_content = [tag for tag in all_rows if not self.empty_tag(tag,extract=True)]
                for row in tr_with_content:
                    cols = row.find_all("td")
                    cols = [data for data in cols if not self.empty_tag(data, extract= True)]
                    inside_cols = [data.unwrap() for data in cols]
                table.unwrap()
        return soup
    
    def word_check(self, text, word_dict):
        output = ""
        text = text.replace("\n"," ")
        for key,value in word_dict.items():
            if text in key or text in value:
                output = key
        return output
    
    def split_list(self,bold_tags): 
        res = {}
        # print bold_tags
        try:
            output = {}
            res = {}
            regexp = re.compile(r"i?t?e?m(?:\s+)?[127](?:\s+)?[ab]?(?:\s+)?\.?(?:\s+)?(?:\W+)?(?:([a-z][\w\s]+))?$",re.I)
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
                                        if self.word_check(tag_text, self.headings_to_explore) not in output.keys():
                                            output[self.word_check(tag_text, self.headings_to_explore)] = bold_tags.index(tag)
                                        # print tag_text, "=-=-=-" ,bold_tags.index(tag)
                                else:
                                    if self.word_check(tag_text, self.headings_to_explore) not in output.keys():
                                            output[self.word_check(tag_text, self.headings_to_explore)] = bold_tags.index(tag)
                                next_will_have = False
                    elif search_obj:
                        if search_obj.group(1) and search_obj.group(1).strip():
                            # print repr(search_obj.group(1))
                            if self.word_check(search_obj.group(1).strip().lower(),self.headings_to_explore):
                                if self.word_check(tag_text, self.headings_to_explore) not in output.keys():
                                            output[self.word_check(search_obj.group(1).strip().lower(),self.headings_to_explore)] = bold_tags.index(tag)
                        else:
                            next_will_have = True
            output = output.items()
            output = sorted(output, key = lambda x : x[1])
            # print output
            item_present = any([True if data[0] == "unresolved staff comments" else False for data in output])
            if item_present and len(output)>3:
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
    
    # def modfiy_soup(self,soup):
    #     all_tables = soup.find_all("table")
    #     for table in all_tables:
    #         all_tr = table.find_all("tr")
    #         all_tr = [data for data in all_tr if unidecode(data.text).translate(None, string.punctuation).lower().strip() != ""]
    #         if len(all_tr) > 1:
    #             table.extract() 
    #     return soup
    
    def clearHeading(self,headings_subheadings_ending_data, selected_list):
        stemmer = PorterStemmer()
        new_heading_list = []
        for index, tag in enumerate(headings_subheadings_ending_data):
            text = tag.text
            text = unidecode(text).translate(None, string.punctuation).lower().strip().split()
            text =  list(map(lambda x : stemmer.stem(x), text))
            match = len(set(text) & set(selected_list))
            # print new_heading_list
            if match and index < len(headings_subheadings_ending_data)-1:
                new_heading_list.append([headings_subheadings_ending_data[index],headings_subheadings_ending_data[index+1]])
                    
        return new_heading_list
    
    def getHeadings(self,headings_subheadings_ending):
       if "business" in headings_subheadings_ending.keys():
           new_business_headings = self.clearHeading(headings_subheadings_ending["business"],self.business_headings)
           headings_subheadings_ending["business"] = new_business_headings
           # print new_business_headings
       if "managements discussion and analysis of financial condition and results of operations" in headings_subheadings_ending.keys():
           new_management_headings = self.clearHeading(headings_subheadings_ending["managements discussion and analysis of financial condition and results of operations"],self.management_headings)
           headings_subheadings_ending["managements discussion and analysis of financial condition and results of operations"] = new_management_headings
       return headings_subheadings_ending
    
    def remove_string(self, string):
        output = ""
        regexp = re.compile()
        return output
    
    def check_text(self, text):
        final_text = ""
        text = re.sub(r"\s{2,}"," ",text)
        temp_text = text.translate(None, string.punctuation)
        regexp = re.compile(r"page|pageno|table of contents", re.I)
        search = re.search(regexp, temp_text)
        if not search:
            regexp = re.compile(r"item\s?(?:\d{1,2}?)[a-c]?\.?", re.I)
            text = re.sub(regexp, "",text).strip()
            if text: 
                sent_tokens = sent_tokenize(text)
                tokens = nltk.word_tokenize(sent_tokens[0])
                if len(tokens)>4:
                    final_text = text
        return final_text
    
    def extract_info(self,tag1 ,tag2):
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
                     text = text.replace("\n"," ")
                     text = re.sub(r"\s{2,}"," ",text)
                     # print repr(text)
                     # sent_tokenize
                     if text:
                         out_text.append(text)
                         # out_text = out_text + text 
                     tag = tag.next_element
                 else:
                     tag = tag.next_element
        except Exception as e:
            print e , "Error while fetching next element" , tag1, tag2
        heading = unidecode(tag1.text).replace('\n', " ")
        heading = re.sub(r"\s{2,}"," ",heading)
        heading = heading.rstrip(". 0")
        # print heading
        text = ""
        sent_tokens = sent_tokenize(" ".join(out_text))
        # print sent_tokens
        # print sent_tokens
        try:
            if  out_text:
                if len(sent_tokens)>3:
                    text =  summarize(" ".join(out_text).replace('\n', " "), ratio=0.7 , split = False)
                # text =  summarize(out_text.replace('\n', " "), ratio=0.5 , split = False)
                else:
                    text = " ".join(out_text)

        except Exception as e:
            print  "error in extract_info", e
            # traceback.print_exc()
        text = self.check_text(text)
        if text:
            # text = text.lstrip(heading)
            regexp = re.compile(r'^(\s+)?'+heading,re.I)
            regexp2 = re.compile(r'^(\s+)?\d(\s+)?\.?')
            text = re.sub(regexp,"",text)
            text = re.sub(regexp2,"",text)
            sent_tokens_text = sent_tokenize(text)
            sent_tokens_text = [x for x in sent_tokens if x[-1] != ":"]
            sent_tokens = sent_tokenize(heading)
            heading_token = heading.split()
            if len(heading_token) <7 and len(sent_tokens) < 2 and text and sent_tokens_text:
                output = {"heading":heading.title(), "text" :text}
                # print output
        return output
    
    def remove_nested_bold(self,tag_list):
        output = []
        tag_list_parent = list(map(lambda x: x.parent,tag_list))
        for index,tag in enumerate(tag_list_parent):
            if tag not in tag_list:
                output.append(tag_list[index])
        return output
    
    def merge_bold_tags(self, html, bold_list_1,bold_list_2):
        bold_list_1_ind = [(data,html.index(str(data))) for data in bold_list_1]
        bold_list_2_ind = [(data,html.index(str(data))) for data in bold_list_2]
        bold_list_merge = bold_list_1_ind + bold_list_2_ind
        bold_list_merge_sorted = sorted(bold_list_merge,key = lambda x : x[1])
        bold_list_merge_sorted = [data[0] for data in bold_list_merge_sorted]
        return bold_list_merge_sorted
    
    def extract_tags(self, input_name):      
        input_name = unidecode(input_name.lower())
        regexp = re.compile(r'^[a|an|the]\b',re.I)
        input_name_without_det = re.sub(regexp,"",input_name)
        output = {"business":[], "risk factors": []}
        
        company_name = list(map(lambda x : (x,fuzz.ratio(input_name,x)), self.comp_names[input_name[0].lower()]))
        company_name = sorted(company_name, key = lambda x: x[1], reverse = True)[0]
        # print company_name, "direct match"
        company_name_without_det = list(map(lambda x : (x,fuzz.ratio(input_name_without_det,x)), self.comp_names[input_name_without_det[0].lower()]))
        company_name_without_det = sorted(company_name_without_det, key = lambda x: x[1], reverse = True)[0]
        url = ""
        # if company_name[0][1] >= 90:
        #     url = self.form_10k[company_name[0][0]]
        if company_name[1] >= 90:
            url = self.form_10k[company_name[0]]
        elif company_name_without_det[1] >= 90:
            url = self.form_10k[company_name_without_det[0]]
        else:
            flag = True
            country_flag = False
            input_name_clean = self.cleaner_obj.synonymsMatch(input_name,flag, country_flag)
            comp_names = self.comp_names[input_name[0]]
            comp_names_clean =  list(map(lambda x : self.cleaner_obj.synonymsMatch(x,flag, country_flag), comp_names))
            # company_name = process.extract(input_name_clean, comp_names_clean, limit=5)
            company_name = list(map(lambda x : (x,fuzz.ratio(input_name_clean,x)), comp_names_clean))
            # print company_name
            company_name = sorted(company_name, key = lambda x: x[1], reverse = True)[:5]
            print company_name
            # print "clean company_name", company_name
            # print company_name
            if company_name[0][1] >= 90:
                company_name = filter(lambda x: x[1] == company_name[0][1],company_name)
                # print "clean input :: " , input_name_clean, "clean company_name ::", company_name
                company_name_index = [comp_names_clean.index(x) for x in comp_names_clean if x in [data[0] for data in company_name]]
                not_clean_comp = [comp_names[i] for i in company_name_index]
                print not_clean_comp
                if len(not_clean_comp)>1:
                    company_name = process.extractOne(input_name, not_clean_comp)
                    url = self.form_10k[company_name[0]]
                else:
                    
                    url = self.form_10k[not_clean_comp[0]]

        try:
            print url
            resp = requests.get(url,proxies = self.proxy_dict)
            soup = bs(resp.content,"lxml")
            rows = soup.find("table", {"class":"tableFile"}).find_all("tr")
            url = rows[1].find("a")["href"]
        except Exception as e:
            print "Problem while fetching data from sec.gov"
        if url:
            url =  self.url_prefix + url
        try:
            resp = requests.get(url,proxies = self.proxy_dict)
            soup = bs(resp.content,"lxml")
            soup = self.cleanTables(soup)
            comments=soup.find_all(string=lambda text:isinstance(text,Comment))
            for c in comments:
                c.extract()
            all_bold_tags =  soup.find_all(style = re.compile(r"bold",re.I))
            # print "all_bold_tags : : : ",all_bold_tags
            # extend the list for bold and strong tags
            other_bold_tags = soup.find_all("b")
            
            if all(list(map(lambda x : bool(x),[all_bold_tags, other_bold_tags]))):
                all_bold_tags = self.merge_bold_tags(str(soup),list(set(all_bold_tags)), list(set(other_bold_tags)))
            else:
                all_bold_tags = other_bold_tags if not all_bold_tags else all_bold_tags
            
            all_bold_tags = [ data for data in all_bold_tags if unidecode(data.text).translate(None, string.punctuation).lower().strip() != "" ]
            # print all_bold_tags
            headings_subheadings_ending = self.split_list(all_bold_tags)
            # print headings_subheadings_ending.keys()
            for heading in headings_subheadings_ending:
                 headings_subheadings_ending[heading] = self.remove_nested_bold(headings_subheadings_ending[heading])

            headings_subheadings_ending = self.getHeadings(headings_subheadings_ending)
            # print headings_subheadings_ending.keys()
            for heading in headings_subheadings_ending:
                if heading == "risk factors":
                    sub_head = [ data.text for data in headings_subheadings_ending['risk factors'] if unidecode(data.text).strip()[-1] == "." and not data.text.strip().split()[-1].istitle()]
                    output["risk factors"] = list(map(lambda  x: unidecode(x).replace('\n', " "), sub_head))
                    output["risk factors"] = list(map(lambda  x: self.check_text(x), output["risk factors"]))
                    output["risk factors"] = [data for data in output["risk factors"] if data]
                else:
                    list_of_things = list(map(lambda x: self.extract_info(x[0],x[1]), headings_subheadings_ending[heading]))
                    #=-=-=-=-=-=-=-=-=-=-=-=-=-=- DONE SOMETHING
                    list_of_things = [data for data in list_of_things if data]
                    # print list_of_things
                    temp_keys = []
                    temp = []
                    for data in list_of_things:
                        if data["heading"] in temp_keys:
                            continue
                        else:
                            temp.append(data)
                            temp_keys.append(data["heading"])
                    list_of_things = temp
                    output[heading] = list_of_things
        except Exception as e:
            print "Error in extract_tags",e
            traceback.print_exc()
        output =  self.format_changer(output)
        if output :
            output = {"data":output,"source_link":[url]}
        return output
    
    def create_sub_text(self,key, list_of_data_dict):
        len_of_list = len(list_of_data_dict)
        if len_of_list > 2 and key != "risk factors":
            list_of_data_dict = list_of_data_dict[:2]
        elif len_of_list > 3 and key == "risk factors":
            list_of_data_dict = list_of_data_dict[:4]
        sub_text = []
        sub_heading = []
        if key == "risk factors":
            sub_text = [{
                "heading":"Risk",
                "subtext": list(map(lambda x: x.replace("\n",""), list_of_data_dict))
                }]
        else:
            for data in list_of_data_dict:
                sent_tokens = sent_tokenize(data["text"].lstrip("."))
                sent_tokens = [x for x in sent_tokens if x[-1] != ":"]
                # print sent_tokens
                sent_tokens = list(map(lambda x: x.replace("\n",""), sent_tokens))
                data_template = {
                    "heading":data["heading"],
                    "subtext": sent_tokens[:4] if len(sent_tokens)>3 else sent_tokens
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
    
    def contd_format(self, key, list_of_data_dict,vote_string):
        len_of_list = len(list_of_data_dict)
        if len_of_list > 3:
            index = 4
        else:
            index = 3
        data_template = [
            {
                "text":key.title() + vote_string + "0",
                "subtext": self.create_sub_text(key, list_of_data_dict[:2])
            },
            {
                "text":key.title() + " Continued" + vote_string + "1",
                "subtext": self.create_sub_text(key, list_of_data_dict[2:index])
            }
        ]  
        return data_template
    
    def format_changer(self, output_dict):
        diff_format_output = []
        # print output_dict 
        vote_string = "@#@upvote:0@#@downvote:0@#@net_result:0@#@id:"
        key_seq = ["business", "risk factors" ]
        new_key_seq = [key for key in key_seq if output_dict[key]]
        set_diff = set(key_seq) - set(new_key_seq)
        if set_diff:
            new_key_seq.extend(list(set_diff))
            key_seq = new_key_seq
        print key_seq
        for i,key in enumerate(key_seq):
            if not output_dict[key]:
                continue
            else:
                list_of_data_dict = output_dict[key]
                number_of_points  =len(list_of_data_dict)
                if number_of_points > 2 :
                    if len(diff_format_output) == 0:
                        data = self.contd_format(key,list_of_data_dict,vote_string)
                        diff_format_output.extend(data)
                        break
                    else:
                        sub_text = self.create_sub_text(key,output_dict[key])
                        data = {
                            "text":key.title() + vote_string + str(i),
                            "subtext": sub_text
                        }
                        if sub_text:
                            diff_format_output.append(data)
                        break
                else:
                    sub_text = self.create_sub_text(key,output_dict[key])
                    data = {
                        "text":key.title() + vote_string + str(i),
                        "subtext": sub_text
                        }
                    if sub_text:
                        diff_format_output.append(data)
                    if len(diff_format_output) == 2 :
                        break
                    

        return diff_format_output
    

if __name__ == "__main__":
    obj = ScrapEdgar()
    # f = open('Rev_File_Sample.csv', 'rb')
    # reader = csv.reader(f)
    # headers = reader.next()
    result = []
    # reader = ["alphabet", "twitter", "Facebook", "bank of america corporation", "iternational business machines", "microsoft corporation","oracle corporation", "yahoo", "wal mart stores", "boeing co","general motors company"]
    reader = ["alphabet"]
    from random import shuffle
    # reader = json.load(open('strategy/10-k.json','r'))
    # reader = reader.keys()
    # shuffle(reader)
    for index,row in enumerate(reader):
        if index == 100:
            break
        try:
            output = obj.extract_tags(row)
            print "=-=--=-=--=-=-=--=\n",json.dumps(output,indent = 4)
            result.append(output)
        except Exception as e:
            print e
            # traceback.print_exc()
        raw_input("PAUSE")
        # break
    with open("result.json","w") as res:
        print "Number of results got :: ", len(result)
        res.write(json.dumps(result, indent = 4))
        