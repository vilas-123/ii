import requests
import json
from helper.cleaner import Cleaner
import re
from helper.country_abbr import nameChanger

def discoverCall(session, company_name):
	company_name = company_name.lower()
	search_string = str("%2525 ".join(company_name.split())+"%2525").lower()
	result = session.get("https://go.discoverydb.com/eui/api/rest/search/quicksearch?searchString={}".format(search_string))
	result_dict = json.loads(result.text)
	output = []
	if "_embedded" in result_dict.keys():
		result_dict = result_dict["_embedded"]["quickSearchResultList"]
		output = searchResult(session, result_dict, company_name)
	return output

def searchResult(session,result_dict, company_name):
	cln_obj = Cleaner()
	output = []
	for each in result_dict:
		disp_name = re.sub(r'[^A-Za-z]'," ",each["displayName"])
		disp_name = " ".join(disp_name.split()).lower()
		if each["entityType"] == 'COMPANY' and any(map(lambda x: x in company_name, disp_name.split())):
			details = {}
			details["stripped_url"]= ""
			details["site_link"] = str(each["_links"]["self"]["href"])
			company_info = session.get(details["site_link"]).json()
			details["company_url"] = str(company_info["websiteUrl"].encode("utf-8"))
			details["stripped_url"] = transformURL(str(company_info["websiteUrl"]))
			details["address"] = str(extractAddress(company_info["location"])).lower()
			details["city"] = str(company_info["location"]["city"]).lower()
			details["country"] = str(company_info["location"]["countryName"]).lower()
			details["company_name"] = str(each["displayName"]).lower()
			details["stripped_name"] = cln_obj.synonymsMatch(str(each["displayName"]), True)
			details["stripped_country"] = nameChanger(details["country"])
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
	try:
		if url:
			regexp = re.compile(r'(?:https?:\/\/)?(?:www\.)(.+)')
			corrected_url = re.search(regexp,url).group(1).rstrip('/')
	except:
		print "Exception occurred"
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
# company_name = "tcs"
# result = discoverCall(session, company_name)
# print json.dumps(result, indent = 4)
	
	