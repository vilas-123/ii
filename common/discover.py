import requests
import json
import re

def discoverCall(session, company_name):
	result = session.get("https://go.discoverydb.com/eui/api/rest/search/quicksearch?searchString={}".format(company_name))
	result_dict = json.loads(result.text)
	output = []
	if "_embedded" in result_dict.keys():
		result_dict = result_dict["_embedded"]["quickSearchResultList"]
		output = searchResult(session, result_dict)	
	return output

def searchResult(session,result_dict):
	output = []
	for each in result_dict:
		if each["entityType"] == 'COMPANY':
			details = {}
			details["site_link"] = str(each["_links"]["self"]["href"])
			company_info = session.get(details["site_link"]).json()
			details["company_url"] = transformURL(str(company_info["websiteUrl"]))
			details["address"] = str(extractAddress(company_info["location"])).lower()
			details["city"] = str(company_info["location"]["city"]).lower()
			details["country"] = str(company_info["location"]["countryName"]).lower()
			details["company_name"] = str(each["displayName"]).lower()
			details["ticker"] = ""
			output.append(details)
	return output

def extractAddress(address):
	if "stateProvinceRegion" in address.keys():
		address = ", ".join([address["streetAddress1"],address["city"],address["stateProvinceRegion"],address["countryName"]])
	else:
		address = ", ".join([address["streetAddress1"],address["city"],address["countryName"]])
	return address.encode("utf-8")

def transformURL(url):
    corrected_url = url
    if url:
        regexp = re.compile(r'(?:https?://)?(?:www.)?(\w+\.[\w\./]+)')
        corrected_url = re.search(regexp,url).group(1).rstrip('/')
    return corrected_url

# auth = {
# 			"username":"neeraj.jain@tatacommunications.com",
# 			"password":"Tata@123",
# 			"_spring_security_remember_me":"true",
# 			"submit":"Login"
# 		}
# session = requests.Session()
# session.post("https://go.discoverydb.com/eui/api/authentication", params = auth)
# 
# company_name = "google"
# result = discoverCall(session, company_name)
# print json.dumps(result, indent = 4)
	
	