import requests
import json
import re
import sys
import pprint
class InsideViewEmployees(object):
    
    def __init__(self):
        pass
    
    def getJson(self, session, org_chart_data, department):
        for each in org_chart_data:
            # print each["person"]["fullName"]
            person_link = "https://go.discoverydb.com/eui/api/rest/persons/" + str(each["person"]["id"])
            person_info = session.get(person_link)
            person_info = json.loads(person_info.text)
            address = person_info["location"]
            address = self.extractAddress(address)
            each["person"]["address"] = address
            if person_info["portraitFilename"]:
                image_url = "https://cdn1.aws.discoverydb.com/" + person_info["portraitFilename"]
            else:
                image_url = ""
            each["person"]["image_url"] = image_url
            del each["person"]["_links"]
            del each["person"]["portraitFilename"]
            del each["person"]["level"]
            self.flatten_data[department].append(each['person'])
            if each["reporters"]:
                self.getJson(session, each["reporters"], department)	
    
    def extractAddress(self, address):
        address = ", ".join([address["streetAddress1"],address["city"],address["countryName"]])
        return address
    
    
    def processData(self, employee_list):
        output = []
        for emp in employee_list:
            temp = {}
            temp["fullName"] = emp["name"]
            temp["title"] = emp["title"]
            temp["id"] = emp["employmentId"]
            temp["department"] = "Information Technology"
            temp["reportsToId"] = None
            temp["image_url"] = "https://my.insideview.com" + emp["imageUrl"]
            if "address" in emp["executiveAddress"]:
                temp["address"] = emp["executiveAddress"]["address"]
            else:
                temp["address"] = ""
            output.append(temp)
            
        return output
    
    def fetchData(self, session, company_url):
        company_data = session.get(company_url)
        company_data = json.loads(company_data.text)
        # print "list len of employees : ",len(company_data["executiveInfos"])
        max_people = company_data["count"]
        # print "total employees : ",max_people
        #call again to get all employees
        company_url = company_url.replace("end=4","end="+str(max_people))
        # print "*"*50
        # print company_url
        # print "*"*50
        company_data = session.get(company_url)
        company_data = json.loads(company_data.text)
        # print "list len of employees : ",len(company_data["executiveInfos"])
        employee_data = self.processData(company_data["executiveInfos"])
        return employee_data
    
    def start(self, session, company_url):
        print "company_url :",company_url
        company_id = re.search(r'\&id\=(\d+)',company_url)
        # print company_id
        company_id = company_id.group(1)
        company_url = "https://my.insideview.com/iv/getCurrentCompanyPeopleInfo.iv?filter=%7B%22clevel%22%3Atrue%2C%22it%22%3Atrue%2C%22personalFirstDegree%22%3Atrue%2C%22personalSecondDegree%22%3Atrue%2C%22personalTeam%22%3Atrue%2C%22coWorkers%22%3Atrue%2C%22prevCoWorkers%22%3Atrue%2C%22previousTeamCoWorker%22%3Atrue%2C%22refAccounts%22%3Atrue%2C%22education%22%3Atrue%2C%22sort%22%3A2%2C%22unConnected%22%3Atrue%2C%22seniorExec%22%3Atrue%2C%22vp%22%3Atrue%7D&start=0&end=4&ppcStart=0&esStart=0&targetCompanyId=" + company_id
        print "inside insideView"
        employee_data = self.fetchData(session, company_url)
        if not employee_data:
            #with only IT filter no other filter on employee position
            company_url = "https://my.insideview.com/iv/getCurrentCompanyPeopleInfo.iv?filter=%7B%22it%22%3Atrue%2C%22personalFirstDegree%22%3Atrue%2C%22personalSecondDegree%22%3Atrue%2C%22personalTeam%22%3Atrue%2C%22coWorkers%22%3Atrue%2C%22prevCoWorkers%22%3Atrue%2C%22previousTeamCoWorker%22%3Atrue%2C%22refAccounts%22%3Atrue%2C%22education%22%3Atrue%2C%22sort%22%3A2%2C%22unConnected%22%3Atrue%2C%22clevel%22%3Atrue%2C%22seniorExec%22%3Atrue%2C%22vp%22%3Atrue%2C%22director%22%3Atrue%2C%22manager%22%3Atrue%2C%22other%22%3Atrue%2C%22board%22%3Atrue%7D&start=0&end=4&ppcStart=0&esStart=0&targetCompanyId=" + company_id
            employee_data = self.fetchData(session, company_url)
        return employee_data
        
    
    def searchInsideView(self, session, company_name):
        url = "https://my.insideview.com/iv/autoCompleteCompany.do?callFunction=globalAutoComplete&searchString=" + company_name
        result = session.get(url)
        result = json.loads(result.text)
        if result:
            result = [item for item in result if item["type"] == "company"]
        return result
        
if __name__ == '__main__':
    iv_obj = InsideViewEmployees()
    
    login_data = dict(userId = "Pritesh.saparia@tatacommunications.com",password ="$Insightsdb17")
    session = requests.Session()
    session.post("https://my.insideview.com/iv/login.do", login_data, headers={'Connection':'close'})
    
    company_name = "religare"
    search_result = iv_obj.searchInsideView(session, company_name)
    # print json.dumps(search_result, indent = 4)
    company_id = search_result[0]["id"]
    #url with IT filter(C-level, senior executives and VP only)
    company_url = "https://my.insideview.com/iv/companyinfo.do?methodToCall=overview&id=" + company_id
    #url with all departments(C-level, senior executives and VP only)
    # company_url = "https://my.insideview.com/iv/getCurrentCompanyPeopleInfo.iv?filter=%7B%22clevel%22%3Atrue%2C%22personalFirstDegree%22%3Atrue%2C%22personalSecondDegree%22%3Atrue%2C%22personalTeam%22%3Atrue%2C%22coWorkers%22%3Atrue%2C%22prevCoWorkers%22%3Atrue%2C%22previousTeamCoWorker%22%3Atrue%2C%22refAccounts%22%3Atrue%2C%22education%22%3Atrue%2C%22sort%22%3A2%2C%22unConnected%22%3Atrue%2C%22seniorExec%22%3Atrue%2C%22vp%22%3Atrue%2C%22sales%22%3Atrue%2C%22marketing%22%3Atrue%2C%22finance%22%3Atrue%2C%22hr%22%3Atrue%2C%22research%22%3Atrue%2C%22operations%22%3Atrue%2C%22it%22%3Atrue%2C%22otherFunction%22%3Atrue%7D&start=0&end=4&ppcStart=0&esStart=0&targetCompanyId=" + company_id
    
    
    
    result = iv_obj.start(session, company_url)
    print json.dumps(result, indent = 4)
    session.close()
    # print json.dumps(result, indent = 4)
    
    