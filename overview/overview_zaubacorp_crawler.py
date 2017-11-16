# -*- coding: utf-8 -*-
from bs4 import BeautifulSoup
import requests
import re, traceback
import json, time
from gearman import GearmanWorker, GearmanClient
from preprocess.summarization_gensim import Summarize
import time,datetime
from copy import deepcopy
from common.mongo_get_store import MongoGetStore
from people.name_checker import GetCompany
from common.get_proxy import GetProxyClass
from helper.cleaner import Cleaner

class OverViewZaubacorp(object):
    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.details = ['company details','share capital & number of employees','listing and annual compliance details','contact details','director details']
        self.proxy_dict = GetProxyClass().getProxy()
        self.cleaner_obj = Cleaner()
        self.summarize_obj = Summarize()
        self.gm_client = GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["overview_zaubacorp"]) , self.extractInfoZ)
    
    def extractInfoZ(self , gearman_job, job):
        data_dict = json.loads(job.data)
        data_dict["data"] = {}
        data_dict["crawler_type"] = "overview"
        data_dict["crawler_name"] = "zaubacorp"
        company_name = ""
        company_cnn = ""
        unique_id = data_dict["unique_id"]
        data_from_mongo = data_dict[unique_id].get("zaubacorp", {})
        crawl_status = data_dict[unique_id].get("zaubacorp_crawl_status", True)
        data_dict["fresh_data"] = True if crawl_status else False
        company_dict = data_dict["company_data"]
        site_link = ""
        
        if company_dict:
            company_name = company_dict[0]["company_name"]
            company_id = company_dict[0]["id"]
            site_link = company_dict[0]["site_link"].get("zauba", "")

        if crawl_status:
            try:
                description = []
                result = {}
                overview_json = json.load(open("./overview/overview.json", "r"))
                if site_link:
                    response = requests.get(site_link , proxies = self.proxy_dict)
                    overview_data = self.getOverviewData(response)
                    result["overview_data"] = overview_data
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
                    
                    if "company details" in result:
                        overview_json["overview"]["founded"] = result["company details"].get("date of incorporation", "")
                        overview_json["overview"]["class"] = result["company details"].get("class of company", "")
                        overview_json["overview"]["address"] = result["contact details"].get("address", "")
                        overview_json["overview"]["industry_type"] = result["company details"].get("company sub category", "")
                    overview_json["overview"]["description"] = result.get("overview_data", "")
                    overview_json["source_link"].append(site_link)
                    
                    if "description" in overview_json["overview"] and overview_json["overview"]["description"]:
                        overview_json["overview"]["description"] = overview_json["overview"]["description"].replace('"', '&quot;')
                        overview_json["overview"]["summarized_description"] = self.summarize_obj.run(overview_json["overview"]["description"])

                data_dict["data"] = overview_json
            except Exception:
                    print "ERROR in extractInfoZ\n", traceback.format_exc()
        else:
            data_dict["data"] = data_from_mongo
        print "Data sent"
        self.gm_client.submit_job(str(self.worker_names["overview_accumulator"]), json.dumps(data_dict), background= True)
        
        return json.dumps({})
  
            
    def cleaner(self,json_obj):
        clean = re.compile(r'^-$|login.*|click here.*')
        for key in json_obj:
            if key != "director details" and isinstance(json_obj[key],dict):
                for val in json_obj[key]:
                    json_obj[key][val] = re.sub(r'^-$|login.*|click here.*', '', json_obj[key][val])
            else:
                for val in json_obj["director details"]:
                    for keyz in val:
                        val[keyz] = re.sub(r'^-$|login.*|click here.*', '',val[keyz])
        return json_obj

    def getOverviewData(self , response):
        soup = BeautifulSoup(response.content,"lxml")
        tagg = soup.find('div',{'class':'container information'})
        for child in tagg.find_all("div"):
                   child.decompose()
        overview = (tagg.get_text())
        return overview

if __name__ == '__main__':
    scrap_obj = OverViewZaubacorp()
    print "waiting for call...."
    scrap_obj.gm_worker.work()
            