# -*- coding: utf-8 -*-
from bs4 import BeautifulSoup
import requests
import re, traceback
import json, time
from people.name_checker import GetCompany
from common.get_proxy import GetProxyClass
from helper.cleaner import Cleaner

class KeyPeopleZauba():
    
    def __init__(self):
        self.details = ['company details','share capital & number of employees','listing and annual compliance details','contact details','director details']
        self.name_checker = GetCompany()
        self.proxy_dict = GetProxyClass().getProxy()
        self.cleaner_obj = Cleaner()
    
    def searchZauba(self, company_name):
        output = []
        search_link = ""
        try:
            company_info_list = []
            company_url = ""
            param = {
                "search": company_name,
                "filter": "company"
            }
            print "company name: ", company_name
            search = requests.get("https://www.zaubacorp.com/custom-search", data = param, proxies = self.proxy_dict)
            company_clean_name = self.cleaner_obj.synonymsMatch(company_name, True)
            if "no company found" in str(search.content).lower() and company_clean_name.strip().lower() != company_name.strip().lower():
                print "Search result not found for", company_name
                param = {
                    "search": company_clean_name,
                    "filter": "company"
                }
                print "Now searching for", company_clean_name
                search = requests.get("https://www.zaubacorp.com/custom-search", data = param, proxies = self.proxy_dict)
            soup = BeautifulSoup(search.content,"lxml")
            search_results = []
            search_results = soup.find_all("div")
            if search_results:
                for each_div in search_results:
                    company = {}
                    company["site_link"] = "https://www.zaubacorp.com/"+each_div["id"] 
                    company["company_name"] = str(each_div.text).strip()
                    company_info_list.append(company)
                print json.dumps(company_info_list,indent=4)
                if company_info_list:
                    company_list = [str(each_company["company_name"]) for each_company in  company_info_list]
                    match_name = self.name_checker.getName( company_list, company_name)
                    print "Matched name in zauba: ", match_name
                    if match_name:
                        for each in company_info_list:
                            if match_name.strip().lower() == each["company_name"].strip().lower():
                                company_url = each["site_link"]
                                break
                # elif company_info_list:
                #     company_url = company_info_list[0]["site_link"]
                if company_url:
                    output = self.extractInfoZ(company_url)
        except:
            print traceback.format_exc()
        # print "Output From Zauba ===>\n", output
        return output, company_url

    def covertToFormat(self, result):
        emp_details = result["director details"]
        output = []
        counter = 0
        for each in emp_details:
            counter += 1
            details = {}
            details["title"] = each["designation"]
            details["fullName"] = each["director name"].title() + "@#@upvote:0@#@downvote:0@#@net_result:0@#@id:" + str(time.time()) + "_" + str(counter)
            # details["id"] = each["din"]
            details["joined"] = each["appointment date"]
            details["address"] = ""
            details["image_url"] = "images/icon-person1.png"
            details["department"] = ""
            details["children"] = []
            details["email"] = ""
            details["contact"] = ""
            details["reportsToId"] = None
            output.append(details)
        if output:
            output = self.addRootCompany(output,result)
        return output

    def addRootCompany(self, emp_list, result):
        final_output = [
            {
              "reportsToId":  None, 
              "contact": "", 
              "image_url": "images/company1.jpg", 
              "title": "", 
              "department": "", 
              "fullName": "", 
              "address": "", 
              "children": [],
              # "id": 1, 
              "email": "",
              "crawled_timestamp" : time.time(),
              "source_name" : "zauba"
            } ]
        if "company details" in result and result["company details"]["company name"]:
            final_output[0]["fullName"] = str(result["company details"]["company name"]).title()
        if "contact details" in result and result["contact details"]["address"]:
            final_output[0]["address"] = str(result["contact details"]["address"]).title()
        for each in emp_list:
            final_output[0]["children"].append(each)
        return final_output

    def galvanisation(self, a,b):
        if a.text in b:
            returnvalue = a.text,a
            return returnvalue
    def getnextsibling(self, soup_obj):
        if soup_obj.next_sibling:
            return soup_obj.next_sibling.text
        else:
            return "N/A"
    
    def cleaner(self,json_obj):
        clean = re.compile(r'^-$|login.*|click here.*')
        for key in json_obj:
            if key != "director details":
                for val in json_obj[key]:
                    json_obj[key][val] = re.sub(r'^-$|login.*|click here.*', '', json_obj[key][val])
            else:
                for val in json_obj["director details"]:
                    for keyz in val:
                        val[keyz] = re.sub(r'^-$|login.*|click here.*', '',val[keyz])
        return json_obj
            
    def extractInfoZ(self,link):
        description = []
        result = {}
        response = requests.get(link , proxies = self.proxy_dict)
        soup = BeautifulSoup(response.content,"lxml")
        container = soup.find("div",{"class":"contaier"}).find_next("div")
        #getting the description first
        tag = soup.find("div",{"class":"contaier"}).find_next("div")

        while(True):
            if tag.next_element.name == 'div':
                break
            elif tag.next_element.name == 'br':
                tag = tag.next_element
                continue
            data =  str(tag.next_element).strip()
            if data :
                description.append(data)
            tag = tag.next_element

        # looking for heading and subsequent data
        for tag in container.find_all('h4'):
            head_name = tag.string.strip().lower()
            if head_name in self.details[:3]:
                next_tag = tag.next_element
                while(True):
                    if str(next_tag.name) == 'table':
                        rows = next_tag.find_all('tr')
                        result[head_name] = {}
                        for row in rows:
                            data = row.find_all('td')
                            result[head_name][data[0].string.lower()] = data[1].text.lower()
                        break
                    next_tag = next_tag.next_element
            elif head_name == 'contact details':
                div = tag.next_element.next_element
                info = ["email id","website","address"]
                reg_exp = re.compile(r"email id:(.*)website:(.*)address:(.*)")
                matches = re.findall(reg_exp,div.text.lower().strip())
                result[head_name] = {}
                result[head_name]["email id"] = matches[0][0].strip()
                result[head_name]["website"] = matches[0][1].strip()
                result[head_name]["address"] = matches[0][2].strip()
            
            elif head_name == 'director details':
                result[head_name] = []
                table = tag.find_next('table')
                table_head = table.find('tr').find_all('td')
                headings = [ tag.text.lower().strip() for tag in table_head if tag.text.lower().strip() != ""]
                for row in table.find_all('tr')[1:]:
                    row_data = {}
                    data = row.find_all('td')
                    if data[0].text.isdigit():
                        for i,head in enumerate(headings):
                            row_data[head] = data[i].text
                        result[head_name].append(row_data)
            
        result = self.cleaner(result)
        # print json.dumps(result, indent=4)
        result = self.covertToFormat(result)
        # print json.dumps(result, indent=4)
        return result

if __name__ == '__main__':
    scrap_obj = KeyPeopleZauba()
    res = scrap_obj.searchZauba('intex technologies (india) ltd.')
    print "Final output: ",json.dumps(res, indent=4)
