import json
import requests
from discoverPeople import KeyPeopleDiscover
from kablePeople import KeyPeopleKable

class KeyPeople():
	
	def __init__(self):
		self.obj_discover = KeyPeopleDiscover()
		self.obj_kable = KeyPeopleKable()
	
	def getKeyPeople(self, input_dict):
		discover_session = input_dict["discover"]["session"]
		discover_url = input_dict["discover"]["company_url"]
		kable_session = input_dict["kable"]["session"]
		kable_url = input_dict["kable"]["company_url"]
		
		discover_result = self.obj_discover.start(discover_session, discover_url)
		if discover_result and discover_result["Information TechnologyOrgChart"]:
			print "inside discover"
			result = discover_result
			print "From Discover ==>"
			print json.dumps(result, indent=4)
		elif self.obj_kable.extractEmployee(kable_session, kable_url):
			print "data not found from discover"
			print "inside kable"
			result = self.obj_kable.extractEmployee(kable_session, kable_url)
			print "From Kable ==>"
			print json.dumps(result, indent=4)
		else:
			print "no result found"
	
	def loginDiscover(self,company_name):
		auth = {
					"username":"neeraj.jain@tatacommunications.com",
					"password":"Tata@123",
					"_spring_security_remember_me":"true",
					"submit":"Login"
				}
		session = requests.Session()
		session.post("https://go.discoverydb.com/eui/api/authentication", params = auth)
		company_search_link  = "https://go.discoverydb.com/eui/api/rest/search/quicksearch?searchString=" + company_name
		search_result = session.get(company_search_link)
		search_result = json.loads(search_result.text)
		search_result = search_result["_embedded"]["quickSearchResultList"][0] #selecting result with best match need to add functionality here, to see if a match actually found
		company_url = search_result["_links"]["self"]["href"]
		print "login discover"
		return session, company_url

	def loginKable(self, company_name):
		auth = {
		"pwd":"evs@1234",
		"rme":"true",
		"uid":"Smriti.singh@tatacommunications.com"
		}
		req_obj = requests.Session()
		req_obj.get("https://intelligence.kable.co.uk/Account/GetBillingWithLogin/", params = auth)
		company_url = "http://intelligence.kable.co.uk/ict-client-prospector/ClientProspectorQuery?DimensionIdNumber=&AppliedDimensions=&SearchTerms={}&SearchByExactWord=false&ExpandMore=&ReturnContracts=false&PageNumber=&RecordsPerPage=&SortKeyName=&SortDirection=&Filters=&CompareFilters=&EqlExpression=&ItEventsRequired=false&MyprospectorId=&GraphList=false".format(company_name)
		print "login kable"
		return req_obj, company_url
	
if __name__ == '__main__':
	obj = KeyPeople()
	company_name = "tata communications"
	input = {"discover":{},"kable":{}}
	input["discover"]["session"], input["discover"]["company_url"] = obj.loginDiscover(company_name)
	input["kable"]["session"], input["kable"]["company_url"] = obj.loginKable(company_name)
	print input
	obj.getKeyPeople(input)
	