import requests
import json

def discoverCall(session, company_name):
	result = session.get("https://go.discoverydb.com/eui/api/rest/search/quicksearch?searchString={}".format(company_name))
	result_dict = json.loads(result.text)["_embedded"]["quickSearchResultList"]
	output = searchResult(session, result_dict)	
	return output

def searchResult(session,result_dict):
	output = []
	for each in result_dict:
		if each["entityType"] == 'COMPANY':
			details = {}
			details["site_link"] = str(each["_links"]["self"]["href"])
			company_info = session.get(details["site_link"]).json()
			details["company_url"] = str(company_info["websiteUrl"])
			details["address"] = str(extractAddress(company_info["location"]))
			details["city"] = company_info["location"]["city"]
			details["company_name"] = str(each["displayName"])
			details["ticker"] = ""
			output.append(details)
	return output

def extractAddress(address):
	address = ", ".join([address["streetAddress1"],address["city"],address["stateProvinceRegion"],address["countryName"]])
	return address.encode("utf-8")

# # # # headers = {"Accept":"text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
# # # # 			"Connection":"keep-alive",
# # # # 			"Content-Type":	"application/x-www-form-urlencoded",
# # # # 			"User-Agent":"Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:53.0) Gecko/20100101 Firefox/53.0"
# # # # 		}
# # # # auth = {
# # # # 			"username":"neeraj.jain@tatacommunications.com",
# # # # 			"password":"Tata@123",
# # # # 			"_spring_security_remember_me":"true",
# # # # 			"submit":"Login"
# # # # 		}
# # # # session = requests.Session()
# # # # session.post("https://go.discoverydb.com/eui/api/authentication", params = auth, headers = headers)
# # # # 
# # # # company_name = "light information systems"
# # # # result = discoverCall(session, company_name)
# # # # print json.dumps(result, indent = 4)
# # # # 	
	