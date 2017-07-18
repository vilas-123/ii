import requests
import json
import pdb
import sys
import pprint
import time
from copy import deepcopy
from people.constructTree import ConstructTree
import traceback
from common.get_proxy import GetProxyClass


class KeyPeopleDiscover(object):
    
    def __init__(self):
        self.proxy_dict = GetProxyClass().getProxy()
        self.tree_obj = ConstructTree()
        self.default_person_image = "images/icon-person1.png"
        self.default_company_image = "images/company1.jpg"
        # self.node_obj = Node()
    
    def getJson(self, org_chart_data, department, address_data):
        if department.endswith('OrgChart'):
            department = department.replace('OrgChart', '')
        for each in org_chart_data:
            curr_id = each["person"]["id"]
            each["person"]["contact"] = ""
            each["person"]["email"] = ""
            each["person"]["address"] = ""
            for item in address_data:
                if item["id"] == curr_id:
                    if 'location' in item:
                        each["person"]["address"] = self.extractAddress(item["location"])
                    if 'email' in item:
                        each["person"]["email"] = item["email"]
                        
                    if "officeTelNumber" in item:
                        each["person"]["contact"] = item["officeTelNumber"]
                        
                    break
            each["person"]["department"] = department
            each["person"]["children"] = []
            if each["person"]["portraitFilename"]:
                if each["person"]["portraitFilename"].startswith('/'):
                    image_url = "https://cdn1.aws.discoverydb.com" + each["person"]["portraitFilename"]
                else:
                    image_url = "https://cdn1.aws.discoverydb.com/" + each["person"]["portraitFilename"]
            else:
                image_url = self.default_person_image
            each["person"]["image_url"] = image_url
            del each["person"]["_links"]
            del each["person"]["portraitFilename"]
            del each["person"]["level"]
            if "reportsToId" not in each['person']:
                each['person']["reportsToId"] = None
            self.flatten_data.append(each['person'])
            if each["reporters"]:
                self.getJson( each["reporters"], department, address_data)	
    
    # def getJsonNew(self, session, org_chart_data, department):
    
    def extractAddress(self, address):
        if "stateProvinceRegion" in address.keys() and address["stateProvinceRegion"]:
            address = ", ".join([address["streetAddress1"],address["city"],address["stateProvinceRegion"],address["countryName"]])
        else:
            address = ", ".join([address["streetAddress1"],address["city"],address["countryName"]])
        return address.encode("utf-8")

    def addRootNode(self, company_root):
        for i in self.flatten_data:
            if not i["reportsToId"]:
                i["reportsToId"] = company_root["id"]
        self.flatten_data.append(company_root)

    def processTree(self, tree):
        if tree:
            tree[0]["table"] = False
            all_single = self.checkAllSingle(tree)
            if all_single:
                no_of_children = 10
                tree = self.tree_obj.start(self.flatten_data, no_of_children)
                tree[0]["table"] = True
            if not tree[0]["table"]:
                children = tree[0]["children"]
                
                increase_data = False
                for child in children:
                    if not child["children"]:
                        increase_data = True
                if increase_data:
                    no_of_children = 6
                    tree = self.tree_obj.start(self.flatten_data, no_of_children)
        return tree
    
    
    def checkAllSingle(self, tree):
        all_single = True
        children = tree[0]["children"]
        for child in children:
            if child["children"]:
                all_single = False
                break
        return all_single
        
    def addUpvoteKeys(self):
        counter = 0
        for person_dict in self.flatten_data:
            counter += 1
            person_dict["fullName"] = person_dict["fullName"] + "@#@upvote:0@#@downvote:0@#@net_result:0@#@id:" + str(time.time()) + "_" + str(counter)
        

    def start(self, session, company_url):
        output = []
        try:
            company_id = company_url.split('/')
            company_id = company_id[-1]
            # print company_id
            # self.getCxo(company_id)
            # raw_input("---")
            address_url = "https://go.discoverydb.com/eui/api/rest/companies/" + company_id + "/employees?departmentId=1"
            address_data = session.get(address_url, proxies = self.proxy_dict)
            address_data = json.loads(address_data.text)
            company_name = ""
            company_image_url = self.default_company_image
            if '_embedded' in address_data and 'personGridRowDTOList' in address_data["_embedded"] and address_data["_embedded"]['personGridRowDTOList']:
                address_data = address_data["_embedded"]['personGridRowDTOList']
                company_name = address_data[0]["company"]["name"]
                # if "iconFileName32" in address_data[0]["company"] and address_data[0]["company"]["iconFileName32"]:
                #     if address_data[0]["company"]["iconFileName32"].startswith('/'):
                #         company_image_url = "https://cdn1.aws.discoverydb.com" + address_data[0]["company"]["iconFileName32"]
                #     else:
                #         company_image_url = "https://cdn1.aws.discoverydb.com/" + address_data[0]["company"]["iconFileName32"]
            else:
                address_data = []
            # print json.dumps(address_data[0], indent = 4)
            if address_data:
                company_data = session.get(company_url, proxies = self.proxy_dict)
                company_data = json.loads(company_data.text)
                company_data = company_data["_links"]
                org_chart_urls = []
                org_chart = {}
                for k,v in company_data.iteritems():
                    for href,url in v.iteritems():
                        if url.startswith(company_url + "/orgchart?departmentId=") and k == "Information TechnologyOrgChart":
                            temp = {}
                            temp["department"] = k
                            temp["url"] = url
                            org_chart_urls.append(temp)
                            dep_chart = session.get(url, proxies = self.proxy_dict)
                            dep_chart = json.loads(dep_chart.text)
                            org_chart[k] = dep_chart["employees"]
                # with open('temp.json','w') as f:
                #     json.dump(org_chart, f, indent = 2)
                # self.flatten_data = []
                a = time.time()
                self.flatten_data = []
                for dep,structure in org_chart.iteritems():
                    self.org_chart = structure
                    self.getJson(structure, dep, address_data)
                # print json.dumps(self.org_chart, indent=4)
                # with open("key_people.json","w") as f:
                #     json.dump(self.flatten_data,f, indent =4)
                # print "time taken : ",time.time()-a
                # session.close()
                # if self.org_chart:
                #     output = self.org_chart
                # else:
                #     output = []
                #add company name as root
                company_root = {
                    "reportsToId": None, 
                    "title": "", 
                    "children": [], 
                    "email": "", 
                    "contact": "", 
                    "address": "", 
                    "department": "", 
                    "image_url": company_image_url, 
                    "fullName": company_name, 
                    "id": 1,
                    "crawled_timestamp" : time.time(),
                    "source_name" : "discover"
                }
                self.addUpvoteKeys()                
                # print json.dumps(self.flatten_data, indent = 4)
                self.addRootNode(company_root)
                # print json.dumps(self.flatten_data, indent =4)
                
                no_of_children = 3
                tree = self.tree_obj.start(self.flatten_data, no_of_children)
                tree = self.processTree(tree)
                if tree:
                    output = tree
                # print json.dumps(tree, indent = 4)
        except Exception:
            print traceback.format_exc()
        return output
    
    def getCxo(self, company_id):
        cxo = []
        url = "https://go.discoverydb.com/eui/api/rest/companies/" + str(company_id) + "/employees"
        # url = "https://go.discoverydb.com/eui/api/rest/companies/" + "5424" + "/employees"
        employee_data = session.get(url)
        employee_data = json.loads(employee_data.text)
        if "_embedded" in employee_data and employee_data["_embedded"] and "personGridRowDTOList" in employee_data["_embedded"] and employee_data["_embedded"]["personGridRowDTOList"]:
            for emp in employee_data["_embedded"]["personGridRowDTOList"]:
                title = emp["title"].split()
                title = [i.lower().strip() for i in title]
                if "chief" in title:
                    cxo.append(emp)
        return cxo
    
    def getCxoTest(self, session):
        url = "BlahBlah/5424"
        self.start(session, url)
        
if __name__ == '__main__':
    obj = KeyPeopleDiscover()
    headers = {"Accept":"text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                "Connection":"keep-alive",
                "Content-Type":	"application/x-www-form-urlencoded",
                "User-Agent":"Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:53.0) Gecko/20100101 Firefox/53.0"
            }
    auth = {
                "username":"neeraj.jain@tatacommunications.com",
                "password":"Insights@123",
                "_spring_security_remember_me":True,
                "submit":"Login"
            }
    session = requests.Session()
    session.post("https://go.discoverydb.com/eui/api/authentication", params = auth, headers = headers)
    obj.getCxoTest(session)
    session.close()
    # 
    # company_name = "Oracle Financial Services Software"#"oracle"
    # company_search_link  = "https://go.discoverydb.com/eui/api/rest/search/quicksearch?searchString=" + company_name
    # search_result = session.get(company_search_link)
    # search_result = json.loads(search_result.text)
    # search_result = search_result["_embedded"]["quickSearchResultList"][0] #selecting result with best match need to add functionality here, to see if a match actually found
    # company_url = search_result["_links"]["self"]["href"]
    # print "company_url : ",company_url #"8"
    # 
    # obj = KeyPeopleDiscover()
    # a = time.time()
    # result = obj.start(session, company_url)
    # print "time taken by discover.org :",time.time()-a
    # with open('output_people.json','w') as f:
    #     json.dump(result, f, indent = 2)
        
    # print json.dumps(result, indent = 4)
    
    