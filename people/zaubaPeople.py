# -*- coding: utf-8 -*-
from bs4 import BeautifulSoup
import requests
import re, traceback
import json, time
from gearman import GearmanWorker, GearmanClient
import time,datetime
from copy import deepcopy
from common.mongo_get_store import MongoGetStore
from people.name_checker import GetCompany
from common.get_proxy import GetProxyClass
from helper.cleaner import Cleaner

class KeyPeopleZauba():
    
    def __init__(self):
        self.source_name = "zaubacorp"
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
            
        self.mongo_obj = MongoGetStore()
        self.details = ['company details','share capital & number of employees','listing and annual compliance details','contact details','director details']
        self.name_checker = GetCompany()
        self.proxy_dict = GetProxyClass().getProxy()
        self.cleaner_obj = Cleaner()
        self.gm_client = GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["people_zauba"]),self.searchZauba)
    
    def searchZauba(self, gearman_job, job):
        print "call received"
        gearman_data = json.loads(job.data)
        ppt_found_flag = gearman_data.get("ppt_found", False)
        ppt_flag = gearman_data.get("ppt_flag", False)
        try:
            crawl_flag = True
            channel = gearman_data.get("channel","")
            socket_id = gearman_data["socket_id"]
            company_dict = gearman_data["company_dict"]
            company_name = company_dict[0]["company_name"]
            output = {
                "company_id": company_dict[0]["id"],
                "source_name" : self.source_name,
                "company_name" : company_name,
                "source_link" : [ 
                    "https://www.zaubacorp.com"
                ],
                "company_data" : [],
                "crawled_timestamp" : int(datetime.datetime.utcnow().strftime("%s")),
                "worker_data" : gearman_data.get("worker_data", {})
            }
            search_link = ""
            db_data = []
            if "db_data" in gearman_data and self.source_name in gearman_data["db_data"]:
                db_data = gearman_data["db_data"][self.source_name]
            if db_data:
                output = db_data
                print "Got data from ", self.config["people_collection"]
                last_crawl_time = output["crawled_timestamp"]
                # last_crawl_time = 1501686234 #epoch time of 2nd August, 2017
                time_now = int(time.time())
                time_diff = datetime.timedelta(seconds = time_now - last_crawl_time)
                time_diff = time_diff.days
                if time_diff <= 15:
                    crawl_flag = False
                    print " not going to crawl...\n"
                
            if crawl_flag:
                print "getting data.."
                try:
                    company_info_list = []
                    company_url = "https://www.zaubacorp.com"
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
                            output["company_data"] = self.extractInfoZ(company_url)
                            output["crawled_timestamp"] = int(datetime.datetime.utcnow().strftime("%s"))
                            output["source_link"] = [ company_url ]
                except Exception:
                    print "ERROR in crawl",traceback.format_exc()
            # print "Output From Zauba ===>\n", output
            
            output["collection_name"] = self.config["people_collection"]
            print json.dumps(output, indent=4)
            # self.mongo_obj.storeCompanyDataWithSource(output)
            if "_id" in output:
                del output["_id"]
            data_to_send = {
                "socket_id": socket_id,
                "timestamp": gearman_data["timestamp"],
                "data": output,
                "total_calls": gearman_data["total_calls"],
                "channel" : channel,
                "ppt_found" : ppt_found_flag,
                "ppt_flag": ppt_flag,
                "fresh_data" : crawl_flag,
                "company_dict" : company_dict
            }
        except Exception:
            print "Error in searchZauba\n", traceback.format_exc()
            output = {
                'source_link': [],
                'source_name': 'zaubacorp',
                'company_data': [],
                'crawled_timestamp': int(datetime.datetime.utcnow().strftime("%s"))
            }
            total_calls = gearman_data.get("total_calls", "")
            socket_id = gearman_data.get("socket_id", "")
            time_stamp = gearman_data.get("timestamp", "")
            channel = gearman_data.get("channel","")
            data_to_send = {
                "socket_id": socket_id,
                "timestamp": time_stamp,
                "data": output,
                "total_calls": total_calls,
                "channel" : channel,
                "ppt_found" : ppt_found_flag,
                "ppt_flag": ppt_flag,
                "fresh_data" : crawl_flag,
                "company_dict" : company_dict
            }
            
        data_to_send['query'] = gearman_data.get("query","")                       
        if "company_coverage" in gearman_data:
            data_to_send['company_coverage'] = gearman_data.get('company_coverage',False)
            data_to_send['source_file_name'] = gearman_data.get("source_file_name","")
        print "call sent to people_accumulator ...\n"
        self.gm_client.submit_job(str(self.worker_names["people_accumulator"]), json.dumps(data_to_send), background = True)
    
        return json.dumps({})
    
    def replaceIdByPersonId(self, flatten_data):
        try:
            for emp in flatten_data:
                curr_id = emp.get("id", None)
                emp.update({"web_id" : curr_id})
        except Exception:
            print "ERROR in replaceIdByPersonId\n", traceback.format_exc()
        return flatten_data
    
    def covertToFormat(self, result):
        emp_details = result["director details"]
        output = []
        counter = 0
        self.common_fields = {
            "id": 0,
            "reportsToId" : None,
            "title" : "",
            "email" : "",
            "contact" : "",
            "image_url" : "images/icon-person1.png",
            "address" : "",
            "department" : "People",
            "fullName" : "",
            "children" : [],
            "no_of_children" : 0,
            "geography" : "Asia",
            "linkedInUrl":"",
            "twitterHandle":"",
            "city":"",
            "country":"India",
            "country_code":"IN",
            "cxo" : True,
            "source" : self.source_name
        }
        for each in emp_details:
            counter += 1
            details = deepcopy(self.common_fields)
            details["title"] = each["designation"]
            details["fullName"] = each["director name"].title() + "@#@upvote:0@#@downvote:0@#@net_result:0@#@id:" + str(int(time.time())) + "_" + self.source_name + "_" + str(counter)
            # details["id"] = each["din"]
            # details["joined"] = each["appointment date"]
            output.append(details)
        if output:
            output = self.replaceIdByPersonId(output)
            output = self.addRootCompany(output,result)
        return output

    def addRootCompany(self, emp_list, result):
        company_root = deepcopy(self.common_fields)
        if "company details" in result:
            if result["company details"]["company name"]:
                company_root["fullName"] = str(result["company details"]["company name"]).title()
            if result["company details"]["roc"]:
                company_root["city"] = str(result["company details"]["roc"]).strip("roc-").title()
        if "contact details" in result and  result["contact details"]["address"]:
            company_root["address"] = str(result["contact details"]["address"]).title()
            
        company_root["image_url"] = "images/company1.jpg"
        del company_root["id"]
        company_root["root"] = True
        company_root["source"] = self.source_name
        del company_root["cxo"]
        emp_list.insert(0, company_root)
        return emp_list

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
    print "waiting for call..."
    KeyPeopleZauba().gm_worker.work()
    # res = scrap_obj.searchZauba('intex technologies (india) ltd.')
    # print "Final output: ",json.dumps(res, indent=4)
