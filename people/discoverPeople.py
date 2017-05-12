import requests
import json
import pdb
import sys
import pprint
import time

class KeyPeopleDiscover(object):
    
    def __init__(self):
        pass
    
    def getJson(self, session, org_chart_data, department):
        if department.endswith('OrgChart'):
            department = department.replace('OrgChart', '')
        for each in org_chart_data:
            # print each["person"]["fullName"]
            person_link = "https://go.discoverydb.com/eui/api/rest/persons/" + str(each["person"]["id"])
            person_info = session.get(person_link)
            person_info = json.loads(person_info.text)
            address = person_info["location"]
            address = self.extractAddress(address)
            each["person"]["address"] = address
            each["person"]["department"] = department
            if person_info["portraitFilename"]:
                image_url = "https://cdn1.aws.discoverydb.com/" + person_info["portraitFilename"]
            else:
                image_url = ""
            each["person"]["image_url"] = image_url
            del each["person"]["_links"]
            del each["person"]["portraitFilename"]
            del each["person"]["level"]
            # self.flatten_data[department].append(each['person'])
            if "reportsToId" not in each['person']:
                each['person']["reportsToId"] = None
            self.flatten_data.append(each['person'])
            if each["reporters"]:
                self.getJson(session, each["reporters"], department)	
    
    # def getJsonNew(self, session, org_chart_data, department):
    
    def extractAddress(self, address):
        if "stateProvinceRegion" in address.keys():
            address = ", ".join([address["streetAddress1"],address["city"],address["stateProvinceRegion"],address["countryName"]])
        else:
            address = ", ".join([address["streetAddress1"],address["city"],address["countryName"]])
        return address.encode("utf-8")

    def start(self, session, company_url):
        company_data = session.get(company_url)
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
                    dep_chart = session.get(url)
                    dep_chart = json.loads(dep_chart.text)
                    org_chart[k] = dep_chart["employees"]
        with open('temp.json','w') as f:
            json.dump(org_chart, f, indent = 2)
        self.flatten_data = []
        a = time.time()
        for dep,structure in org_chart.iteritems():
            self.getJson(session, structure, dep)
        # with open("key_people.json","w") as f:
        #     json.dump(self.flatten_data,f, indent =4)
        # print "time taken : ",time.time()-a
        session.close()
        if self.flatten_data:
            output = self.flatten_data
        else:
            output = []
        return output
        
if __name__ == '__main__':
    headers = {"Accept":"text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                "Connection":"keep-alive",
                "Content-Type":	"application/x-www-form-urlencoded",
                "User-Agent":"Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:53.0) Gecko/20100101 Firefox/53.0"
            }
    auth = {
                "username":"neeraj.jain@tatacommunications.com",
                "password":"Tata@123",
                "_spring_security_remember_me":"true",
                "submit":"Login"
            }
    session = requests.Session()
    session.post("https://go.discoverydb.com/eui/api/authentication", params = auth, headers = headers)
    
    company_name = "tata communications"
    company_search_link  = "https://go.discoverydb.com/eui/api/rest/search/quicksearch?searchString=" + company_name
    search_result = session.get(company_search_link)
    search_result = json.loads(search_result.text)
    search_result = search_result["_embedded"]["quickSearchResultList"][0] #selecting result with best match need to add functionality here, to see if a match actually found
    company_url = search_result["_links"]["self"]["href"]
    print "company_url : ",company_url #"8"

    obj = KeyPeopleDiscover()
    result = obj.start(session, company_url)
    print json.dumps(result, indent = 4)
    
    