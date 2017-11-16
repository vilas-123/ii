from common.get_proxy import GetProxyClass
from tatabot.telegram_alarm.telegram_alarm import TelegramAlarm
import requests
import json

class InsideViewApi(object):
	def __init__(self):
		# self.access_token = "lkYkrcGKHq6A9TcFe8fOfBSCuTnmrSDG+It3JBesR1E3ssCd0us7wgXEEu4zGDxTAkRE1UUZMzqmyDFtP2LzaRKaJczYpwq5r9L33fUpvqYAfAIWMaPAUV0Jp2O2WVyqxNsX/jxJjk/Qu5KzlZ8R/ZJZZ4t4mD9QtgDwqL/hpnQ=.eyJmZWF0dXJlcyI6IntcIk9yaWdpblwiOlwiY2hyb21lLWV4dGVuc2lvbjovL2ZoYmpnYmlmbGluamJkZ2dlaGNkZGNibmNkZGRvbW9wXCIsXCJpcEFkZHJlc3NcIjpcIjE3Mi4xOS4yLjM0XCJ9IiwiY2xpZW50SWQiOiJmYWxhN2VvNGZtMGxmNWdjNGcycSIsImdyYW50VHlwZSI6ImNyZWQiLCJ0dGwiOiIxMjA5NjAwIiwiaWF0IjoiMTQ5NDcwNTEyNyIsImp0aSI6Ijc0NjAyMTI3LWY1NTEtNGM2ZS05ZTM1LTllOTZjNzFjOGU2OCJ9"
		self.headers = headers = {
			'accessToken' : 'SMijj1xAnXCJ+IJA+M9sI8CTNRKY5gzlHQVpkpK367V91ftIKKGKI+nG+8XqWA0rRGcirniXwCvLx0y/a9lXj9wLZGD+pDBj11abLawhtZeZvCeLBghBK7q5BCPgJYekZ53XZ3vDqotALOtui/bYQbHVwF9gtaDestH+O9/hMBE=.eyJmZWF0dXJlcyI6IntcIk9yaWdpblwiOlwiY2hyb21lLWV4dGVuc2lvbjovL2ZoYmpnYmlmbGluamJkZ2dlaGNkZGNibmNkZGRvbW9wXCIsXCJpcEFkZHJlc3NcIjpcIjE3Mi4xOS40LjE2N1wifSIsImNsaWVudElkIjoiMWExa3RmMTBicGt2NWowcWUzM20iLCJncmFudFR5cGUiOiJjcmVkIiwidHRsIjoiMTIwOTYwMCIsImlhdCI6IjE0OTc2MDc0NzIiLCJqdGkiOiI4ZGRlYmY4Ni1hN2Y3LTRiYTQtYTdiNi0zMzMxZDhhZmI0Y2QifQ==',
			'Accept' : 'application/json',
			'Content-Type' : 'application/x-www-form-urlencoded'
		}
		self.proxy_dict = GetProxyClass().getProxy()
		self.telegram_alarm = TelegramAlarm()

	def telegramAlert(self,error):
		error_dict = {"worker_name" : "iv_api.py", "error_desc" : str(error)}
		if self.config["production_server"] : self.telegram_alarm.telegramAlert(error_dict)
	
	def getDetails(self, company_name):
		params = {
			'name' : company_name,
			'resultsPerPage' : 10
				}
		params_target = {
			'companyName' : company_name
		}
		response = requests.get('https://api.insideview.com/api/v1/companies', headers = self.headers, params = params, proxies = self.proxy_dict)
		resp_json = response.json()
		# if resp_json:
		# 	total_results = resp_json['totalResults']
		# print json.dumps(resp_json, indent = 4)
		
		response_target = requests.post('https://api.insideview.com/api/v1/target/companies/', headers = self.headers, params = params_target, proxies = self.proxy_dict)
		resp_json_target = response_target.json()
		# print json.dumps(resp_json_target, indent = 4)
		
		return resp_json, resp_json_target
		
	def getDetails_byid(self, company_id):
		response = requests.get('https://api.insideview.com/api/v1/company/' + str(company_id), headers = self.headers, proxies = self.proxy_dict)
		resp_json = response.json()
		# print json.dumps(resp_json, indent = 4)
		# raw_input('?/')
	
	def getDetails_byid_Target(self, target_company_id):
		response = requests.get('https://api.insideview.com/api/v1/target/companies/' + str(target_company_id), headers = self.headers, proxies = self.proxy_dict)
		# print response.url
		resp_json = response.json()
		print json.dumps(resp_json, indent = 4)

	def getFamilyTree(self, company_id):
		response = requests.get('https://api.insideview.com/api/v1/company/' + str(company_id) + '/familyTree', headers = self.headers, proxies = self.proxy_dict)
		resp_json = response.json()
		# raw_input('?/')
		# print json.dumps(resp_json, indent = 4)
		return resp_json
	
	def getKeyPeople(self, company_id):
		response = requests.get('https://api.insideview.com/api/v1/target/company/' + str(company_id) + '/contacts', headers = self.headers, proxies = self.proxy_dict)
		resp_json = response.json()
		# raw_input('?/')
		# print json.dumps(resp_json, indent = 4)
		
	def getPeopleDetails(self, contact_id):
		response = requests.get('https://api.insideview.com/api/v1/target/contact/' + str(contact_id) , headers = self.headers, proxies = self.proxy_dict)
		resp_json = response.json()
		print json.dumps(resp_json, indent = 4)
	
	def getPeopleDetails_pid(self, people_id):
		response = requests.get('https://api.insideview.com/api/v1/people/' + str(people_id) , headers = self.headers,proxies = self.proxy_dict)
		resp_json = response.json()
		# raw_input('?/')
		# print json.dumps(resp_json, indent = 4)
	
	def getPeopleDetails_cid(self, contact_id):
		response = requests.get('https://api.insideview.com/api/v1/contact/' + str(contact_id) , headers = self.headers,proxies = self.proxy_dict)
		resp_json = response.json()
		# raw_input('?/')
		# print json.dumps(resp_json, indent = 4)
	
	def getCompetitors(self, target_company_id):
		response = requests.get('https://api.insideview.com/api/v1/target/companies/' + str(target_company_id) + '/competitors', headers = self.headers,proxies = self.proxy_dict)
		resp_json = response.json()
		# raw_input('?/')
		# print json.dumps(resp_json, indent = 4)

	def getNews(self, target_company_id):
		response = requests.get('https://api.insideview.com/api/v1/target/companies/' + str(target_company_id) + '/insights/news', headers = self.headers, proxies = self.proxy_dict)
		resp_json = response.json()
		# # raw_input('?/')
		# print json.dumps(resp_json, indent = 4)
		return resp_json
	
	def getArticles(self, article_id):
		response = requests.post('https://api.insideview.com/api/v1/target/companies/insights/news/?articleIds=' + str(article_id), headers = self.headers, proxies = self.proxy_dict)
		resp_json = response.json()
		# raw_input('?/')
		# print json.dumps(resp_json, indent = 4)
	
if __name__ == '__main__':
	obj = InsideViewApi()
	resp_json, resp_json_target = obj.getDetails('oracle corporation')
	print resp_json, "\n\n\n\n", resp_json_target
	# obj.getDetails_byid(814073)
	# obj.getFamilyTree(724468)
	# obj.getDetails_byid_Target('Zn1UXPEPaVnux-1ZvWfC8LAQBcYENXbse-cP7cnEV-F522Ojy41BtHZ9fupBDDsL')
	# obj.getKeyPeople(724468)
	# obj.getPeopleDetails('e2qh6WCOppsTRZmEEL5iWFByjx08nxJD7m2x2qpfxoGR0bqMhxMZDhg09dkssIGX')
	# obj.getPeopleDetails_pid('8wMx4Y34ftxMHPbzpJWXLPmc7_C3NeZineQL7FpXEVvHL29pK3tIWrs4PbCOgiPx')
	# obj.getCompetitors('Zn1UXPEPaVnux-1ZvWfC8LAQBcYENXbse-cP7cnEV-F522Ojy41BtHZ9fupBDDsL')
	# print obj.getNews("c_0RasrFzs8R_1nKP7bpQ9H_UVg12hy5VnC69DkSB_mWwXYREuZaiReA638Muizy")
