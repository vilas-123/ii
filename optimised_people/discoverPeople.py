import json
import sys
from copy import deepcopy
# from optimised_people.constructTree import ConstructTree
import traceback
import itertools
from incf.countryutils import transformations
import time,datetime
from gearman import GearmanWorker, GearmanClient
from common.network_IO_requests import Helper

class KeyPeopleDiscover(Helper):

    def __init__(self):
        super(KeyPeopleDiscover,self).__init__()
        self.source_name = "discover"
        # self.tree_obj = ConstructTree()
        self.default_person_image = "images/icon-person1.png"
        self.default_company_image = "images/company1.jpg"
        # self.node_obj = Node()
        self.gm_client = GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task("tata_people_discover",self.start)

    def getJson(self, org_chart_data, department, address_data):
        if department.endswith('OrgChart'):
            department = department.replace('OrgChart', '')
        for each in org_chart_data:
            curr_id = each["person"]["id"]
            each["person"]["contact"] = ""
            each["person"]["email"] = ""
            each["person"]["address"] = ""
            each["person"]["department"] = department
            each["person"]["source"] = self.source_name
            each["person"]["children"] = []
            each["person"]["linkedInUrl"] = ""
            each["person"]["twitterHandle"] = ""
            each["person"]["cxo"] = False
            if department == "C-Suite":
                each["person"]["cxo"] = True
            for item in address_data:
                if item["id"] == curr_id:
                    if 'location' in item:
                        each["person"]["address"] = self.extractAddress(item["location"])
                        if "city" in item["location"] and not item["location"]["city"].startswith("Locked"):
                            each["person"]["city"] = item["location"]["city"]
                        if "countryName" in item["location"] and not item["location"]["countryName"].startswith("Locked"):
                            each["person"]["country"] = item["location"]["countryName"]
                        if "isoCountryCode" in item["location"] and not item["location"]["isoCountryCode"].startswith("Locked"):
                            each["person"]["country_code"] = item["location"]["isoCountryCode"]
                            if each["person"]["country_code"]:
                                try:
                                    each["person"]["geography"] = transformations.cca_to_ctn(str(each["person"]["country_code"]))
                                except Exception,e :
                                    print "Error in getting geography:\n", traceback.format_exc()
                    if 'email' in item:
                        each["person"]["email"] = item["email"]
                    if "linkedInUrl" in each and not item["linkedInUrl"].startswith("Locked"):
                        each["person"]["linkedInUrl"] = item["linkedInUrl"]
                    if "twitterHandle" in each and not item["twitterHandle"].startswith("Locked"):
                        each["person"]["twitterHandle"] = item["twitterHandle"]
                    if "mobileTelNumber" in item:
                        each["person"]["contact"] = item["mobileTelNumber"]
                    elif "officeTelNumber" in item:
                        each["person"]["contact"] = item["officeTelNumber"]

                    break
            if "portraitFilename" in each["person"] and each["person"]["portraitFilename"]:
                image_url = "https://cdn1.aws.discoverydb.com/" + str(each["person"]["portraitFilename"]).strip("/")
            else:
                image_url = self.default_person_image
            each["person"]["image_url"] = image_url
            del each["person"]["_links"]
            del each["person"]["portraitFilename"]
            del each["person"]["level"]
            if "reportsToId" not in each['person']:
                each['person']["reportsToId"] = None
            department_key = department.replace(" ","_")
            if department_key not in self.flatten_data:
                self.flatten_data[department_key] = []
            self.flatten_data[department_key].append(each['person'])
            each["person"]["no_of_children"] = 0
            if each["reporters"]:
                each["person"]["no_of_children"] = len(each["reporters"])
                self.getJson( each["reporters"], department, address_data)

    # def getJsonNew(self, session, org_chart_data, department):

    def extractAddress(self, location):
        address = ""
        key_fields = ["streetAddress1", "streetAddress2", "city", "countryName"]
        present_keys = filter(lambda x: x in location, key_fields)
        address = ", ".join( [location[key] for key in present_keys if location[key] and not location[key].startswith("Locked")] )
        return address.encode("utf-8")

    def addCompanyRoot(self, company_info, flatten_data):
        company_root = {
                    # "id": 1,
                    "reportsToId" : None,
                    "title" : "",
                    "email" : "",
                    "contact" : "",
                    "image_url" : self.default_company_image,
                    "address" : "",
                    "department" : "",
                    "fullName" : "",
                    "children" : [],
                    "geography" : "",
                    "linkedInUrl":"",
                    "twitterHandle":"",
                    "city":"",
                    "country":"",
                    "country_code":"",
                    "root": True,
                    "source": self.source_name
                }
        if "fullName" in company_info:
            company_root["fullName"] = company_info["fullName"]
        if "location" in company_info and company_info["location"]:
            company_root["address"] = self.extractAddress(company_info["location"])
            if "city" in company_info["location"] and not company_info["location"]["city"].startswith("Locked"):
                company_root["city"] = company_info["location"]["city"]
            if "countryName" in company_info["location"] and not company_info["location"]["countryName"].startswith("Locked"):
                company_root["country"] = company_info["location"]["countryName"]
            if "isoCountryCode" in company_info["location"] and not company_info["location"]["isoCountryCode"].startswith("Locked"):
                company_root["country_code"] = company_info["location"]["isoCountryCode"]
                if company_root["country_code"]:
                    try:
                        company_root["geography"] = transformations.cca_to_ctn(str(company_root["country_code"]))
                    except Exception,e :
                        print "Error in getting geography:\n", traceback.format_exc()
        flatten_data.insert(0,company_root)
        return flatten_data

    # def processTree(self, tree, flatten_data):
    #     if tree:
    #         tree[0]["table"] = False
    #         all_single = self.checkAllSingle(tree)
    #         if all_single:
    #             no_of_children = 10
    #             tree = self.tree_obj.start(flatten_data, no_of_children)
    #             tree[0]["table"] = True
    #         if not tree[0]["table"]:
    #             children = tree[0]["children"]
    # 
    #             increase_data = False
    #             for child in children:
    #                 if not child["children"]:
    #                     increase_data = True
    #             if increase_data:
    #                 no_of_children = 6
    #                 tree = self.tree_obj.start(flatten_data, no_of_children)
    #     return tree


    def checkAllSingle(self, tree):
        all_single = True
        children = tree[0]["children"]
        for child in children:
            if child["children"]:
                all_single = False
                break
        return all_single

    def addUpvoteKeys(self, company_data):
        counter = 0
        for person_dict in company_data:
            counter += 1
            person_dict["fullName"] = person_dict["fullName"] + "@#@upvote:0@#@downvote:0@#@net_result:0@#@id:" + str(int(time.time())) + "_" + self.source_name + "_" + str(counter)
        return company_data

    def removeIndependentDict(self, flatten_data):
        output = deepcopy(flatten_data)
        for emp in flatten_data:
            curr_id = emp["id"]


    def replaceIdByPersonId(self, flatten_data):
        try:
            for emp in flatten_data:
                curr_id = emp.get("id", None)
                emp.update({"web_id" : curr_id})
        except Exception:
            print "ERROR in replaceIdByPersonId\n", traceback.format_exc()
        return flatten_data

    def removeLockedContent(self, flatten_data):
        try:
            flatten_data = [i for i in flatten_data if i["fullName"].lower().strip() != "locked content"]
        except Exception:
            print traceback.format_exc()
        return flatten_data

    def crawlData(self,output,company_url,company_id,data_source):
        try:
            address_data = {}
            flatten_data = []
            address_url = "https://go.discoverydb.com/eui/api/rest/companies/" + company_id + "/employees"
            _,status_code,address_data = self.requestHandler("discover",address_url,timeout=20,type_json=True,session_obj_needed=True)
            company_image_url = self.default_company_image
            if '_embedded' in address_data and 'personGridRowDTOList' in address_data["_embedded"] and address_data["_embedded"]['personGridRowDTOList']:
                address_data = address_data["_embedded"]['personGridRowDTOList']
            if address_data:
                _,status_code,company_data = self.requestHandler("discover",company_url,timeout=20,type_json=True,session_obj_needed=True)
                # company_data = json.loads(company_data.text)
                company_links = company_data["_links"]
                org_chart_urls = []
                org_chart = {}
                for k,v in company_links.iteritems():
                    for href,url in v.iteritems():
                        if url.startswith(company_url + "/orgchart?departmentId=") and k in ["Information TechnologyOrgChart", "FinanceOrgChart", "TEDDOrgChart", "C-SuiteOrgChart"]:
                            temp = {}
                            temp["department"] = k
                            temp["url"] = url
                            org_chart_urls.append(temp)
                            _,status_code,dep_chart = self.requestHandler("discover",url,timeout=20,type_json=True,session_obj_needed=True)
                            #dep_chart = json.loads(dep_chart.text)
                            org_chart[k] = dep_chart["employees"]
                a = time.time()
                self.flatten_data = {}
                for dep,structure in org_chart.iteritems():
                    self.org_chart = structure
                    self.getJson(structure, dep, address_data)
                flatten_data = list(itertools.chain.from_iterable(self.flatten_data.values()))
                flatten_data = self.removeLockedContent(flatten_data)
                flatten_data = self.replaceIdByPersonId(flatten_data)
                flatten_data = self.addUpvoteKeys(flatten_data)
                flatten_data = self.addCompanyRoot(company_data, flatten_data)
                
            if flatten_data:
                output["company_data"] = flatten_data
                output["source_link"] = [data_source]
        except Exception:
            print "ERROR in crawl\n",traceback.format_exc()
        return output


    def start(self, gearman_job, job):
        print "call received"
        gearman_data = json.loads(job.data)
        gearman_data["source_name"] =  self.source_name
        output = {
            "company_id": gearman_data["company_id"],
            "source_name" : self.source_name,
            "company_name" : gearman_data["company_name"],
            "source_link" : [
            ],
            "company_data" : [],
            "crawled_timestamp" : int(datetime.datetime.utcnow().strftime("%s")),
        }
        try:
            company_url = gearman_data["site_link"].get("discover","")
            company_name = gearman_data["company_name"]
            print "company_name ::",company_name
            if company_url:
                company_id = company_url.split('/')
                company_id = company_id[-1]
                data_source = "https://go.discoverydb.com/eui/#/company/" + str(company_id)
                output  = self.crawlData(output,company_url,company_id,data_source)
                print "Count ::",len(output["company_data"])
        except Exception:
            print "ERROR in start()\n",traceback.format_exc()
        gearman_data["data"] = output
        print "call sent to people_accumulator ...\n"
        self.gm_client.submit_job("tata_people_accumulator", json.dumps(gearman_data), background = True)
        return ""

    def getCxo(self, company_id):
        cxo = []
        url = "https://go.discoverydb.com/eui/api/rest/companies/" + str(company_id) + "/employees"
        # url = "https://go.discoverydb.com/eui/api/rest/companies/" + "5424" + "/employees"
        _,status_code,employee_data = self.requestHandler("discover",url,timeout=20,type_json=True,session_obj_needed=True)
        #employee_data = json.loads(employee_data.text)
        if "_embedded" in employee_data and employee_data["_embedded"] and "personGridRowDTOList" in employee_data["_embedded"] and employee_data["_embedded"]["personGridRowDTOList"]:
            for emp in employee_data["_embedded"]["personGridRowDTOList"]:
                title = emp["title"].split()
                title = [i.lower().strip() for i in title]
                if "chief" in title:
                    cxo.append(emp)
        return cxo

if __name__ == '__main__':
    obj = KeyPeopleDiscover()
    print "waiting for call..."
    KeyPeopleDiscover().gm_worker.work()
