# -*- coding: utf-8 -*-
from bs4 import BeautifulSoup
import requests
import re
import json
from common.zauba import zaubaSearch

class Extractor():
    
    def __init__(self):
        self.details = ['company details','share capital & number of employees','listing and annual compliance details','contact details','director details']
        self.zaubaSearch = zaubaSearch()
    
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
    
    def covertToFormat(self, result):
        output = []
        for each in result:
            details = {}
            details["title"] = each["designation"]
            details["address"] = ""
            details["image_url"] = ""
            details["fullName"] = each["director name"]
            details["id"] = each["din"]
            output.append(details)
        return output

    def extractInfoZ(self,company_name):
        searchInfo = self.zaubaSearch.searchResult(company_name)
        print "Company Name: ",searchInfo[0]["company_name"]
        link = searchInfo[0]["site_link"]
        description = []
        result = {}
        response = requests.get(link)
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
        result = result['director details']
        result = self.covertToFormat(result)
        print json.dumps(result,indent=4)

if __name__ == '__main__':
    scrap_obj = Extractor()
    scrap_obj.extractInfoZ("genpact")
    # scrap_obj.extractInfoZ('https://www.zaubacorp.com/company/ACC-LIMITED/L26940MH1936PLC002515')
