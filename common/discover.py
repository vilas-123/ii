import requests
import json 
	
def discoverCall(session, company_name):
	result = session.get("https://go.discoverydb.com/eui/api/rest/search/quicksearch?searchString={}".format(company_name))
	result_dict = json.loads(result.text)["_embedded"]["quickSearchResultList"]
	return searchResult(session, result_dict)	
	
def searchResult( session,result_dict):
	output = []
	for each in result_dict:
		if each["entityType"] == 'COMPANY':
			details = {}
			details["site_link"] = str(each["_links"]["self"]["href"])
			company_info = session.get(details["site_link"]).json()
			details["company_url"] = str(company_info["websiteUrl"])
			details["address"] = str(extractAddress(company_info["location"]))
			details["company_name"] = str(each["displayName"])
			details["ticker"] = ""
			output.append(details)
	return output

def extractAddress(address):
	address = ", ".join([address["streetAddress1"],address["city"],address["stateProvinceRegion"],address["countryName"]])
	return address