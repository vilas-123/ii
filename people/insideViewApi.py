import json, time
import requests, traceback
from common.get_proxy import GetProxyClass
from common.mongo_get_store import MongoGetStore
import time,datetime
from gearman import GearmanWorker, GearmanClient

class InsideViewApi(object):
    def __init__(self):
        self.source_name = "insideview"
        self.mongo_obj = MongoGetStore()
        self.proxy_dict = GetProxyClass().getProxy()
        self.header = {
            "accessToken" : "f9/igAU8y2MSSQV8ajL3jnjHwPIOXjGfTd9lNDt+rGeyK9GFon3p2+T5A7Q5EumQ/HQc7ZPJcB/Zo1083djIAH1uvu46g70LR3DcBhpxq43GI2f4kgGdAIfnojwKZeqm8uI7HEhkE9xpENiHCjv9ReDOpbAzHaWnLYilB6XAmeo=.eyJmZWF0dXJlcyI6IntcIk9yaWdpblwiOlwiY2hyb21lLWV4dGVuc2lvbjovL2ZoYmpnYmlmbGluamJkZ2dlaGNkZGNibmNkZGRvbW9wXCIsXCJpcEFkZHJlc3NcIjpcIjE3Mi4xOS4wLjE5MVwifSIsImNsaWVudElkIjoiMTJpZTBtdXQ2MWltbXF2ZXFvaHEiLCJncmFudFR5cGUiOiJjcmVkIiwidHRsIjoiMTIwOTYwMCIsImlhdCI6IjE1MDA5MDMyODMiLCJqdGkiOiJmMjAzYzdjMi1mMGVhLTRiZmQtOTA2OS1lOGQ0ZjliNjMzYTEifQ==",
            "Accept" : "application/json"
        }
        self.url = "https://api.insideview.com/api/v1/target/contacts"
        with open("./web/config.json") as filename:
            self.config = json.load(filename)

        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)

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
        self.gm_worker.register_task(str(self.worker_names["people_insideview"]),self.run)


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
            temp = {
                "id": 0,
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
                "cxo":False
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
            if temp["fullName"]:
                output.append(temp)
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
        data = requests.post(self.url, data = params, headers = self.header, proxies = self.proxy_dict)
        data = json.loads(data.text)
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
                curr_id = emp.get("id", None)
                emp.update({"web_id" : curr_id})
        except Exception:
            print "ERROR in replaceIdByPersonId\n", traceback.format_exc()
        return flatten_data

    def run(self, gearman_job, job):
        print "call received"
        gearman_data = json.loads(job.data)
        ppt_found_flag = gearman_data.get("ppt_found", False)
        ppt_flag = gearman_data.get("ppt_flag", False)
        try:
            crawl_flag = True
            socket_id = gearman_data["socket_id"]
            channel = gearman_data.get("channel","")
            company_dict = gearman_data["company_dict"]
            company_name = company_dict[0]["company_name"]
            output = {
                "company_id": company_dict[0]["id"],
                "source_name" : self.source_name,
                "company_name" : company_name,
                "source_link" : [
                    "https://www.insideview.com"
                ],
                "company_data" : [],
                "crawled_timestamp" : int(datetime.datetime.utcnow().strftime("%s")),
                "worker_data" : gearman_data.get("worker_data", {})

            }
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
                company_data = []
                departments = [1,2,3,4,5,6,7]
                cxo_data = self.getCxo(company_name)
                for dept in departments:
                    company_data.extend(self.getDeptData(company_name, dept, cxo_data))
                if company_data:
                    company_data = self.replaceIdByPersonId(company_data)
                    company_data = self.addRootCompany(company_data, company_name)
                    output["company_data"] = company_data
                    output["crawled_timestamp"] = int(datetime.datetime.utcnow().strftime("%s"))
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
                "company_dict" : company_dict,
                "query_details": gearman_data.get("query_details",{})
            }
        except Exception:
            print "ERROR in run()", traceback.format_exc()
            output = {
                'source_link': [],
                'source_name': 'insideview',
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
                "company_dict" : company_dict,
                "query_details": gearman_data.get("query_details",{})
            }

        data_to_send['query'] = gearman_data.get("query","")
        if "company_coverage" in gearman_data:
            data_to_send['company_coverage'] = gearman_data.get('company_coverage',False)
            data_to_send['source_file_name'] = gearman_data.get("source_file_name","")
        print "call sent to people_accumulator ...\n"
        self.gm_client.submit_job(str(self.worker_names["people_accumulator"]), json.dumps(data_to_send), background = True)
        return json.dumps({})

    def getCxo(self, company_name):
        print "getting cxo..."
        cxo_data = []
        departments = [1,2,3,4,5,6,7]
        params = {
                "companyName" : company_name,
                "jobLevels" : 1,
                "resultsPerPage" : 500
            }
        resp = requests.post(self.url, data = params, headers = self.header, proxies = self.proxy_dict)
        if resp.status_code == 200 and "json" in dir(resp):
            data = resp.json()
            if "contacts" in data:
                cxo_data = data["contacts"]
        return cxo_data


    def getDeptData(self, company_name, dept_id, cxo_data):
        output = []
        try:
            data = self.hitApi(company_name, dept_id, cxo_data)
            # if len(data) < 6:
            #     data = self.hitApi(company_name, True)
            # print json.dumps(data, indent = 4)
            dept = self.dept_mapping[int(dept_id)]
            print dept
            output = self.processData(data, dept)
            # print json.dumps(output, indent = 4)
            print "Length: ", len(output)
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
