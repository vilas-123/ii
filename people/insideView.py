import requests
import json
import re
import sys
import pprint
import traceback
from common.get_proxy import GetProxyClass

class InsideViewEmployees(object):
    
    def __init__(self):
        self.proxy_dict = GetProxyClass().getProxy()
    
    def extractAddress(self, address):
        address = ""
        keys = ["streetAddress1", "city", "countryName"]
        if all(map(lambda x: x in address and address[x], keys)):
            address = ", ".join([address["streetAddress1"],address["city"],address["countryName"]])
        return address
    
    def addRootCompany(self, emp_list):
        final_output = [
            {
              "reportsToId":  None, 
              "contact": "", 
              "image_url": "images/company1.jpg", 
              "title": "", 
              "department": "", 
              "fullName": "", 
              "address": "", 
              "children": [],
              # "id": 1, 
              "email": ""
            } ]
        for each in emp_list:
            final_output[0]["children"].append(each)
        return final_output

    def processData(self, employee_list):
        output = []
        for emp in employee_list:
            temp = {}
            temp["address"] = ""
            temp["email"] =""
            temp["image_url"] = "images/icon-person1.png"
            temp["fullName"] = emp["name"]
            temp["title"] = emp["title"]
            # temp["id"] = emp["employmentId"]
            temp["department"] = "Information Technology"
            temp["reportsToId"] = None
            if "imageUrl" in emp:
                temp["image_url"] = "https://my.insideview.com" + emp["imageUrl"]
            if "address" in emp["executiveAddress"]:
                temp["address"] = emp["executiveAddress"]["address"]
            if "execEmail" in emp:
                temp["email"] = emp["execEmail"]
            temp["children"] = []
            temp["contact"] = ""
            temp["joined"] = ""
            output.append(temp)
        if output:
            output = self.addRootCompany(output)
        return output
    
    def fetchData(self, session, company_url):
        company_data = session.get(company_url, proxies = self.proxy_dict)
        company_data = json.loads(company_data.text)
        # print "list len of employees : ",len(company_data["executiveInfos"])
        max_people = company_data["count"]
        # print "total employees : ",max_people
        #call again to get all employees
        company_url = company_url.replace("end=4","end="+str(max_people))
        # print "*"*50
        # print company_url
        # print "*"*50
        company_data = session.get(company_url, proxies = self.proxy_dict)
        company_data = json.loads(company_data.text)
        # print "list len of employees : ",len(company_data["executiveInfos"])
        employee_data = self.processData(company_data["executiveInfos"])
        return employee_data
    
    def start(self, session, company_url):
        employee_data = []
        try:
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
        except:
            print traceback.format_exc()
        return employee_data

    def searchInsideView(self, session, company_name):
        url = "https://my.insideview.com/iv/autoCompleteCompany.do?callFunction=globalAutoComplete&searchString=" + company_name
        result = session.get(url, proxies = self.proxy_dict)
        result = json.loads(result.text)
        if result:
            result = [item for item in result if item["type"] == "company"]
        return result
        
if __name__ == '__main__':
    iv_obj = InsideViewEmployees()
    
    # login_data = dict(userId = "Pritesh.saparia@tatacommunications.com",password ="$Insightsdb17")
    # session = requests.Session()
    # session.post("https://my.insideview.com/iv/login.do", login_data, headers={'Connection':'close'})
    # 
    # company_name = "genpact"
    # search_result = iv_obj.searchInsideView(session, company_name)
    # # print json.dumps(search_result, indent = 4)
    # company_id = search_result[0]["id"]
    # #url with IT filter(C-level, senior executives and VP only)
    # company_url = "https://my.insideview.com/iv/companyinfo.do?methodToCall=overview&id=" + company_id
    # #url with all departments(C-level, senior executives and VP only)
    # # company_url = "https://my.insideview.com/iv/getCurrentCompanyPeopleInfo.iv?filter=%7B%22clevel%22%3Atrue%2C%22personalFirstDegree%22%3Atrue%2C%22personalSecondDegree%22%3Atrue%2C%22personalTeam%22%3Atrue%2C%22coWorkers%22%3Atrue%2C%22prevCoWorkers%22%3Atrue%2C%22previousTeamCoWorker%22%3Atrue%2C%22refAccounts%22%3Atrue%2C%22education%22%3Atrue%2C%22sort%22%3A2%2C%22unConnected%22%3Atrue%2C%22seniorExec%22%3Atrue%2C%22vp%22%3Atrue%2C%22sales%22%3Atrue%2C%22marketing%22%3Atrue%2C%22finance%22%3Atrue%2C%22hr%22%3Atrue%2C%22research%22%3Atrue%2C%22operations%22%3Atrue%2C%22it%22%3Atrue%2C%22otherFunction%22%3Atrue%7D&start=0&end=4&ppcStart=0&esStart=0&targetCompanyId=" + company_id
    # 
    # 
    # 
    # result = iv_obj.start(session, company_url)
    # print json.dumps(result, indent = 4)
    # session.close()
    
    