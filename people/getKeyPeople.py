import json
import requests
from discoverPeople import KeyPeopleDiscover
from kablePeople import KeyPeopleKable
from zaubaPeople import KeyPeopleZauba
from bs4 import BeautifulSoup

class KeyPeople():
	
	def __init__(self):
		self.obj_discover = KeyPeopleDiscover()
		self.obj_kable = KeyPeopleKable()
		self.obj_zauba = KeyPeopleZauba()
	
	def getKeyPeople(self, input_dict):
		discover_session = input_dict["discover"]["session"]
		discover_url = input_dict["discover"]["company_url"]
		kable_session = input_dict["kable"]["session"]
		kable_url = input_dict["kable"]["company_url"]
		zauba_url = input_dict["zauba"]["company_url"]
		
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
		elif zauba_url and self.obj_zauba.extractInfoZ(zauba_url):
			print "data not found from discover and kable"
			print "inside zauba"
			print self.obj_zauba.extractInfoZ(zauba_url)
		else:
			print "no data found"
	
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

	def serachZauba(self, company_name):
		search = requests.get("https://www.zaubacorp.com/companysearchresults/"+company_name)
		response = BeautifulSoup(search.content,"lxml")
		table = response.table
		result = ""
		if table and table.find_all('tr'):
			result = table.find_all('tr')
		limit = [10 if len(result) > 10 else len(result)]
		output = []
		for i in range(1, len(result)):
			company = {}
			company["company_url"] = ""
			company["ticker"] = ""
			company["site_link"] = result[i].find('a')['href']
			company["company_name"] = result[i].find('a').find('h5').string
			company["address"] = result[i].find_all("td")[2].text
			output.append(company)
		if output:
			return output[0]["site_link"]
		else:
			return ""
	
if __name__ == '__main__':
	obj = KeyPeople()
	company_name = "tata communications"
	input = {"discover":{},"kable":{}, "zauba":{}}
	input["discover"]["session"], input["discover"]["company_url"] = obj.loginDiscover(company_name)
	input["kable"]["session"], input["kable"]["company_url"] = obj.loginKable(company_name)
	input["zauba"]["company_url"] = obj.serachZauba(company_name)
	print input
	obj.getKeyPeople(input)
	