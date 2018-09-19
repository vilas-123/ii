import json, time
import requests, traceback
from common.get_proxy import GetProxyClass
import time,datetime
from gearman import GearmanWorker, GearmanClient

class InsideViewApi(object):
    def __init__(self):
        self.source_name = "insideview"
        self.proxy_dict = GetProxyClass().getProxy()
        self.header = {
            "accessToken" : "f9/igAU8y2MSSQV8ajL3jnjHwPIOXjGfTd9lNDt+rGeyK9GFon3p2+T5A7Q5EumQ/HQc7ZPJcB/Zo1083djIAH1uvu46g70LR3DcBhpxq43GI2f4kgGdAIfnojwKZeqm8uI7HEhkE9xpENiHCjv9ReDOpbAzHaWnLYilB6XAmeo=.eyJmZWF0dXJlcyI6IntcIk9yaWdpblwiOlwiY2hyb21lLWV4dGVuc2lvbjovL2ZoYmpnYmlmbGluamJkZ2dlaGNkZGNibmNkZGRvbW9wXCIsXCJpcEFkZHJlc3NcIjpcIjE3Mi4xOS4wLjE5MVwifSIsImNsaWVudElkIjoiMTJpZTBtdXQ2MWltbXF2ZXFvaHEiLCJncmFudFR5cGUiOiJjcmVkIiwidHRsIjoiMTIwOTYwMCIsImlhdCI6IjE1MDA5MDMyODMiLCJqdGkiOiJmMjAzYzdjMi1mMGVhLTRiZmQtOTA2OS1lOGQ0ZjliNjMzYTEifQ==",
            "Accept" : "application/json"
        }
        self.url = "https://api.insideview.com/api/v1/target/contacts"
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        
        self.dept_mapping = {
                                1:"Sales",
                                2:"Marketing",
                                3:"Finance",
                                4:"Human Resources",
                                5:"Engineering and Research",
                                6:"Operations and administration",
                                7:"Information Technology"
                            }
        self.gm_client = GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task("tata_people_insideview",self.run)


    def addRootCompany(self, data, company_name):
        company_root = {
            # "id": 1,
            "reportsToId" : None,
            "title" : "",
            "email" : "",
            "contact" : "",
            "image_url" : "images/company1.jpg",
            "address" : "",
            "department" : "",
            "fullName" : company_name,
            "children" : [],
            "geography" : "",
            "linkedInUrl":"",
            "twitterHandle":"",
            "city":"",
            "country":"",
            "country_code":"",
            "cxo":False,
            "root":True,
            "source":self.source_name
            }
        data.insert(0,company_root)
        return data

    def processData(self, employee_list, dept):
        output = []
        counter = 0
        for emp in employee_list:
            counter += 1
            import pdb; pdb.set_trace()
            temp = {
                "id": 0,
                "web_id" : 0,
                "reportsToId" : None,
                "title" : "",
                "email" : "",
                "contact" : "",
                "image_url" : "images/icon-person1.png",
                "address" : "",
                "department" : "",
                "fullName" : "",
                "children" : [],
                "no_of_children" : 0,
                "geography" : "",
                "linkedInUrl":"",
                "twitterHandle":"",
                "city":"",
                "country":"",
                "country_code":"",
                "source":self.source_name,
                "cxo":False,
                "source_link" : "https://www.insideview.com"
            }
            temp["fullName"] = emp["fullName"] + "@#@upvote:0@#@downvote:0@#@net_result:0@#@id:" + str(int(time.time())) + "_" + self.source_name + "_" + str(counter)
            if "titles" in emp:
                temp["title"] = emp["titles"][0]
            # temp["id"] = None
            temp["department"] = dept
            temp["reportsToId"] = None
            if "imageUrl" in emp:
                if not emp["imageUrl"].startswith("http"):
                    temp["image_url"] = "https://my.insideview.com" + emp["imageUrl"]
                else:
                    temp["image_url"] = emp["imageUrl"]
            temp["address"] = self.extractAddress(emp)
            if "execEmail" in emp:
                temp["email"] = emp["execEmail"]
            temp["cxo"] = emp["cxo"]
            if "country" in emp:
                temp["country"] = emp["country"]
            if "city" in emp:
                temp["city"] = str(emp["city"]).title()
            if temp["fullName"]: output.append(temp)
        company_name = ""
        return output
    
    def extractAddress(self, address):
        address = ""
        keys = ["state", "city", "country"]
        if all(map(lambda x: x in address and address[x], keys)):
            address = ", ".join([address["city"],address["state"],address["country"]])
        return address
    
    def hitApi(self, company_name, dept_id, cxo_data, increase_data = False):
        output = []
        job_levels = [1,2,3,4]
        #excluding 1 for cxo
        if increase_data:
            pass
            # print "hitting API again !!!"
            # job_levels = [1,2,3,4]
        
        params = {
                "companyName" : company_name,
                "jobFunctions" : dept_id,
                "jobLevels" : job_levels,
                "resultsPerPage" : 10
            }
        # print json.dumps(params, indent = 4)
        #commented ----------------
        # data = requests.post(self.url, data = params, headers = self.header, proxies = self.proxy_dict)
        # data = json.loads(data.text)
        data = {}
        #commented ----------------
        #getting cxo
        # params["jobLevels"] = [1]
        # cxo = requests.post(self.url, data = params, headers = self.header, proxies = self.proxy_dict)
        # cxo_res = json.loads(cxo.text)
        if "contacts" in data:
            output = data["contacts"]
            # res_cxo = [ emp for emp in output if emp in cxo_data ]
            for each_emp in output:
                for each_cxo in cxo_data:
                    each_emp.update({"cxo": False})
                    if each_emp["id"] == each_cxo["id"]:
                        each_emp.update({"cxo": True})
                        break
        return output
    
    def replaceIdByPersonId(self, flatten_data):
        try:
            for emp in flatten_data:
                curr_id = emp.get("id", 0)
                emp.update({"web_id" : curr_id})
        except Exception:
            print "ERROR in replaceIdByPersonId\n", traceback.format_exc()
        return flatten_data
    
    def run(self, gearman_job, job):
        print "call received"
        gearman_data = json.loads(job.data)
        gearman_data["source_name"] =  self.source_name
        
        try:
            company_name =gearman_data["company_name"]
            print "company_name : ",company_name
            output = {
                "company_id": gearman_data["company_id"],
                "source_name" : self.source_name,
                "company_name" : company_name,
                "source_link" : [],
                "crawled_timestamp" : int(datetime.datetime.utcnow().strftime("%s")),
                "company_data" : []
            }
            company_data = []
            departments = [1,2,3,4,5,6,7]
            cxo_data = self.getCxo(company_name)
            for dept in departments:
                company_data.extend(self.getDeptData(company_name, dept, cxo_data))
            if company_data:
                company_data = self.replaceIdByPersonId(company_data)
                company_data = self.addRootCompany(company_data, company_name)
                output["company_data"] = company_data
                output["source_link"] = ["https://www.insideview.com"]
            print "Count ::",len(output["company_data"])
        except Exception:
            print "ERROR in run()", traceback.format_exc()
        gearman_data["data"] = output
        print "call sent to people_accumulator ...\n"
        self.gm_client.submit_job("tata_people_accumulator", json.dumps(gearman_data), background = True)
        return json.dumps({})

    def getCxo(self, company_name):
        cxo_data = []
        departments = [1,2,3,4,5,6,7]
        params = {
                "companyName" : company_name,
                "jobLevels" : 1,
                "resultsPerPage" : 500
            }
        try:
            # resp = requests.post(self.url, data = params, headers = self.header, proxies = self.proxy_dict)
            # if resp.status_code == 200 and "json" in dir(resp):
            #     data = resp.json()
            #     if "contacts" in data: cxo_data = data["contacts"]
            pass
        except Exception:
            print traceback.format_exc()
        return cxo_data
        

    def getDeptData(self, company_name, dept_id, cxo_data):
        output = []
        try:
            data = self.hitApi(company_name, dept_id, cxo_data)
            # if len(data) < 6:
            #     data = self.hitApi(company_name, True)
            # print json.dumps(data, indent = 4)
            dept = self.dept_mapping[int(dept_id)]
            output = self.processData(data, dept)
            # print json.dumps(output, indent = 4)
        except Exception:
            print traceback.format_exc()
        return output
if __name__ == '__main__':
    print "waiting for call..."
    InsideViewApi().gm_worker.work()
    
# """
# ======================
# Job Level           ID
# ======================
# C-Level             1
# Senior Executive    2
# VP                  3
# Director            4
# Manager             5
# Board Member        6
# Other               7
# ==================================
# Job Function                    ID
# ==================================
# Sales                           1
# Marketing                       2
# Finance                         3
# Human Resources 	            4
# Engineering & Research          5
# Operations & Administration     6
# IT                              7
# Other                           8
# 
# """
