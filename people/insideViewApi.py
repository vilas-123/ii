import json, time
import requests, traceback
from common.get_proxy import GetProxyClass


class InsideViewApi(object):
    def __init__(self):
        self.proxy_dict = GetProxyClass().getProxy()
        self.header = {
            "accessToken" : "SMijj1xAnXCJ+IJA+M9sI8CTNRKY5gzlHQVpkpK367V91ftIKKGKI+nG+8XqWA0rRGcirniXwCvLx0y/a9lXj9wLZGD+pDBj11abLawhtZeZvCeLBghBK7q5BCPgJYekZ53XZ3vDqotALOtui/bYQbHVwF9gtaDestH+O9/hMBE=.eyJmZWF0dXJlcyI6IntcIk9yaWdpblwiOlwiY2hyb21lLWV4dGVuc2lvbjovL2ZoYmpnYmlmbGluamJkZ2dlaGNkZGNibmNkZGRvbW9wXCIsXCJpcEFkZHJlc3NcIjpcIjE3Mi4xOS40LjE2N1wifSIsImNsaWVudElkIjoiMWExa3RmMTBicGt2NWowcWUzM20iLCJncmFudFR5cGUiOiJjcmVkIiwidHRsIjoiMTIwOTYwMCIsImlhdCI6IjE0OTc2MDc0NzIiLCJqdGkiOiI4ZGRlYmY4Ni1hN2Y3LTRiYTQtYTdiNi0zMzMxZDhhZmI0Y2QifQ==",
            "Accept" : "application/json"
        }
        self.url = "https://api.insideview.com/api/v1/target/contacts"


    def addRootCompany(self, emp_list, company_name):
        final_output = [
            {
              "reportsToId":  None, 
              "contact": "", 
              "image_url": "images/company1.jpg", 
              "title": "", 
              "department": "", 
              "fullName": company_name, 
              "address": "", 
              "children": [],
              # "id": 1, 
              "email": "",
              "crawled_timestamp" : time.time(),
              "source_name" : "iv"
            } ]
        
            
        for each in emp_list:
            final_output[0]["children"].append(each)
        return final_output

    def processData(self, employee_list):
        output = []
        counter = 0
        for emp in employee_list:
            counter += 1
            temp = {}
            temp["address"] = ""
            temp["email"] =""
            temp["image_url"] = "images/icon-person1.png"
            temp["fullName"] = emp["fullName"] + "@#@upvote:0@#@downvote:0@#@net_result:0@#@id:" + str(time.time()) + "_" + str(counter)
            temp["title"] = ""
            if "titles" in emp:
                temp["title"] = emp["titles"][0]
            # temp["id"] = None
            temp["department"] = "Information Technology"
            temp["reportsToId"] = None
            if "imageUrl" in emp:
                temp["image_url"] = "https://my.insideview.com" + emp["imageUrl"]
            temp["address"] = self.extractAddress(emp)
            if "execEmail" in emp:
                temp["email"] = emp["execEmail"]
            temp["children"] = []
            temp["contact"] = ""
            temp["joined"] = ""
            output.append(temp)
        company_name = ""
        
        if employee_list and "companyName" in employee_list[0]:
            company_name = employee_list[0]["companyName"]
            
        if output:
            output = self.addRootCompany(output, company_name)
        return output
    
    def extractAddress(self, address):
        address = ""
        keys = ["state", "city", "country"]
        if all(map(lambda x: x in address and address[x], keys)):
            address = ", ".join([address["city"],address["state"],address["country"]])
        return address
    
    def hitApi(self, company_name, increase_data = False):
        output = []
        job_levels = [1,2,3]
        if increase_data:
            print "hitting API again !!!"
            job_levels = [1,2,3,4]
        
        params = {
                "companyName" : company_name,
                "jobFunctions" : 7,
                "jobLevels" : job_levels
            }
        # print json.dumps(params, indent = 4)
        data = requests.post(self.url, data = params, headers = self.header, proxies = self.proxy_dict)
        data = json.loads(data.text)
        
        if "contacts" in data:
            output = data["contacts"]
        return output
        
    def run(self, company_name):
        output = []
        try:
            data = self.hitApi(company_name)
            if len(data) < 6:
                data = self.hitApi(company_name, True)
            output = self.processData(data)
        except Exception:
            print traceback.format_exc()
        return output
        # print json.dumps(data, indent = 4)
        
if __name__ == '__main__':
    InsideViewApi().run("oracle")