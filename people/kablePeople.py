import requests
import json

class KeyPeopleKable():
	
	def __init__(self):
		pass
	
	def extractEmployee(self, session, url):
		result = []
		node_name = ""
		summary_link = "http://intelligence.kable.co.uk/ict-client-prospector/Summary?Id="+url
		# search_response = session.get(url)
		# intermediate_res = search_response.json()
		# if "ClientProspectors" in intermediate_res and intermediate_res["ClientProspectors"] is not None:
		# 	if len(intermediate_res["ClientProspectors"]) > 0:
		# 		node_name = str(intermediate_res["ClientProspectors"][0]["ClientProspectorProperties"]["P_CompanyUrlNode"])
		# if node_name:
		# 	summary_link += "?Id="+ node_name
		summary_response = session.get(summary_link).json()
		if "KeyEmployees" in summary_response.keys() and summary_response["KeyEmployees"] is not None:
			keyEmp = summary_response["KeyEmployees"]
			for each in keyEmp:
				details = {}
				details["joined"] = ""
				details["id"] = each["Id"]
				details["fullName"] = each["FullName"]
				details["title"] = each["JobTitle"]
				if each["Joined"] is not None:
					details["joined"] = each["Joined"]
				details["reportsToId"] = None
				details["address"] = ""
				details["image_url"] = ""
				details["department"] = ""
				details["email"] = ""
				details["contact"] = ""
				details["children"] = []
				result.append(details)
		return result
		

if __name__ == '__main__':
	obj = KeyPeopleKable()
	auth = {
	"pwd":"evs@1234",
	"rme":"true",
	"uid":"Smriti.singh@tatacommunications.com"
	}
	req_obj = requests.Session()
	req_obj.get("https://intelligence.kable.co.uk/Account/GetBillingWithLogin/", params = auth)
	
	name = "genpact"
	url = "http://intelligence.kable.co.uk/ict-client-prospector/ClientProspectorQuery?DimensionIdNumber=&AppliedDimensions=&SearchTerms={}&SearchByExactWord=false&ExpandMore=&ReturnContracts=false&PageNumber=&RecordsPerPage=&SortKeyName=&SortDirection=&Filters=&CompareFilters=&EqlExpression=&ItEventsRequired=false&MyprospectorId=&GraphList=false".format(name)
	result = obj.extractEmployee(req_obj, url)
	print json.dumps(result, indent=4)
	req_obj.close()
	
	
	