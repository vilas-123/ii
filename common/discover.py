import requests
import json
from helper.cleaner import Cleaner
import re
from helper.country_abbr import nameChanger
from common.get_proxy import GetProxyClass
import gearman
import pickle
import traceback
import sys
from copy import deepcopy
from tatabot.telegram_alarm.telegram_alarm import TelegramAlarm

class DiscoverLogin(object):
	
	def __init__(self):
		
		with open("web/config.json") as filename:
			self.config = json.load(filename)
		with open("./common/worker_name.config") as worker_names:
			self.worker_names = json.load(worker_names)
		self.proxy_dict = GetProxyClass().getProxy()
		self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
		self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
		self.gm_worker.register_task(str(self.config["discover_login"]),self.run)
		self.telegram_alarm = TelegramAlarm()
		
	def telegramAlert(self,error):
		error_dict = {"worker_name" : str(self.config["discover_login"]), "error_desc" : str(error)}
		if self.config["production_server"] : self.telegram_alarm.telegramAlert(error_dict)
	
	def run(self, gearman_job, job):
		print "Inside DiscoverLogin"
		data = json.loads(job.data)
		output = deepcopy(data["results"])
		try:
			if not output:
				print "Data from worker to Discover Login"
				request_obj = pickle.loads(data["req_objects"]["req_obj_discover"])
				company_name_list = data["company_name"]
				for company_name in company_name_list:
					output.extend(self.discoverCall(request_obj,company_name))
		except Exception as e:
			print "Error in discover :: ", traceback.format_exc()
			self.telegramAlert(e)
		print "Data send!!!!"
		data["search_resources"]["discover"] = output
		
		self.gm_client.submit_job(str(self.worker_names["search_list_accumulator"]), json.dumps(data), background= True)
		
		return json.dumps({})
		
		
	
	def discoverCall(self,session,company_name):
		output = []
		result = ""
		try:
			company_name = company_name.lower()
			search_string = str("%2525 ".join(company_name.split())+"%2525").lower()
			# result = session.get("https://go.discoverydb.com/eui/api/rest/search/quicksearch?searchString={}".format(search_string), proxies = self.proxy_dict)
			if result and result.status_code == 200:
				result_dict = json.loads(result.text)
				
				if "_embedded" in result_dict.keys():
					result_dict = result_dict["_embedded"]["quickSearchResultList"]
					output = self.searchResult(session, result_dict, company_name)
		except Exception:
			print "Error in discoverCall :",traceback.format_exc()
		return output
	
	def searchResult(self,session,result_dict, company_name):
		cln_obj = Cleaner()
		output = []
		for each in result_dict:
			disp_name = re.sub(r'[^A-Za-z]'," ",each["displayName"])
			disp_name = " ".join(disp_name.split()).lower()
			if each["entityType"] == 'COMPANY' and any(map(lambda x: x in company_name, disp_name.split())):
				details = {}
				details["stripped_url"]= ""
				details["site_link"] = str(each["_links"]["self"]["href"])
				company_info = session.get(details["site_link"], proxies = self.proxy_dict).json()
				details["company_url"] = str(company_info["websiteUrl"].encode("utf-8"))
				details["stripped_url"] = self.transformURL(str(company_info["websiteUrl"]))
				details["address"] = str(self.extractAddress(company_info["location"])).lower()
				details["city"] = str(company_info["location"]["city"]).lower()
				details["country"] = str(company_info["location"]["countryName"]).lower()
				details["company_name"] = str(each["displayName"]).lower()
				details["stripped_name"] = cln_obj.synonymsMatch(str(each["displayName"]), True)
				details["stripped_country"] = nameChanger(details["country"])
				details["ticker"] = ""
				output.append(details)
		return output
	
	def extractAddress(self,address):
		if "stateProvinceRegion" in address.keys():
			address = ", ".join([address["streetAddress1"],address["city"],address["stateProvinceRegion"],address["countryName"]])
		else:
			address = ", ".join([address["streetAddress1"],address["city"],address["countryName"]])
		return address.encode("utf-8")
	
	def transformURL(self, url):
		corrected_url = url
		if url:
			regexp = re.compile(r'(?:https?://)?(?:www\.)?(.+)')
			match = re.search(regexp,url)
			if match: 
				corrected_url = match.group(1).rstrip('/')
		return corrected_url

if __name__ == '__main__':
	
	disco_object = DiscoverLogin()
	disco_object.gm_worker.work()
	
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
	
	
