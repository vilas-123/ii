import requests
import json, time
import traceback
from common.get_proxy import GetProxyClass

class KeyPeopleKable():
	
	def __init__(self):
		self.proxy_dict = GetProxyClass().getProxy()

	def extractAddress(self, company_data):
		address = ""
		keys = ["AddressLine1","Country"]
		if all(map(lambda x: x in address and address[x], keys)):
			address = ", ".join([company_data["AddressLine1"],company_data["Country"]])
			if "City" in company_data and company_data["City"]:
				address = ", ".join([company_data["AddressLine1"],company_data["City"],company_data["Country"]])
		return address
	
	def addRootCompany(self, emp_list, summary_response):
		final_output = [
			{
			  "reportsToId":  None, 
			  "contact": summary_response["TelephoneNumber"], 
			  "image_url": "images/company1.jpg", 
			  "title": "", 
			  "department": "", 
			  "fullName": summary_response["Title"], 
			  "address": self.extractAddress(summary_response), 
			  "children": [],
			  # "id": 1, 
			  "email": "",
			  "crawled_timestamp" : time.time(),
			  "source_name" : "kable"
			} ]
		for each in emp_list:
			final_output[0]["children"].append(each)
		return final_output

	def extractEmployee(self, session, url, kable_source):
		result = []
		try:
			node_name = ""
			summary_link = "http://intelligence.kable.co.uk/ict-client-prospector/Summary?Id="+url
			summary_response = session.get(summary_link, proxies = self.proxy_dict)
			if summary_response.status_code == 200:
				summary_response = summary_response.json()
				if "KeyEmployees" in summary_response.keys() and summary_response["KeyEmployees"]:
					keyEmp = summary_response["KeyEmployees"]
					counter = 0
					for each in keyEmp:
						counter += 1
						details = {}
						details["joined"] = ""
						# details["id"] = each["Id"]
						details["fullName"] = each["FullName"] + "@#@upvote:0@#@downvote:0@#@net_result:0@#@id:" + str(time.time()) + "_" + str(counter)
						details["title"] = each["JobTitle"]
						if each["Joined"] is not None:
							details["joined"] = each["Joined"]
						details["reportsToId"] = None
						details["address"] = ""
						details["image_url"] = "images/icon-person1.png"
						details["department"] = ""
						details["email"] = ""
						details["contact"] = ""
						details["children"] = []
						result.append(details)
			else:
				print "response code from kable : ",summary_response.status_code,":",summary_response.reason
			
			if result:
				result = self.addRootCompany(result, summary_response)
		except Exception:	
			print traceback.format_exc()
		return result

if __name__ == '__main__':
	obj = KeyPeopleKable()
	name=""
	auth = {
	"pwd":"evs@1234",
	"rme":"true",
	"uid":"Smriti.singh@tatacommunications.com"
	}
	# company_name = "genpact"
	# req_obj = requests.Session()
	# req_obj.get("https://intelligence.kable.co.uk/Account/GetBillingWithLogin/", params = auth)
	# url = "http://intelligence.kable.co.uk/ict-client-prospector/ClientProspectorQuery?DimensionIdNumber=&AppliedDimensions=&SearchTerms={}&SearchByExactWord=false&ExpandMore=&ReturnContracts=false&PageNumber=&RecordsPerPage=&SortKeyName=&SortDirection=&Filters=&CompareFilters=&EqlExpression=&ItEventsRequired=false&MyprospectorId=&GraphList=false".format(company_name)
	# search_response = req_obj.get(url, proxies = self.proxy_dict)
	# intermediate_res = search_response.json()
	# if "ClientProspectors" in intermediate_res and intermediate_res["ClientProspectors"] is not None:
	# 	if len(intermediate_res["ClientProspectors"]) > 0:
	# 		node_name = str(intermediate_res["ClientProspectors"][0]["ClientProspectorProperties"]["P_CompanyUrlNode"])
	# if node_name:
	# 	name = node_name
	# if not name:
	# 	print "compnay not found"
	# else:
	# 	result = obj.extractEmployee(req_obj, name)
	# 	print json.dumps(result, indent=4)
	# req_obj.close()
	# 
	
	