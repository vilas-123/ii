import re
import json
import gearman
import traceback
import urllib
from copy import deepcopy
from pprint import pprint
from pymongo import MongoClient
from unidecode import unidecode
from helper.cleaner import Cleaner
from common.get_proxy import GetProxyClass
from helper.country_abbr import nameChanger
from common.network_IO_requests import Helper
from common.mongo_get_store import MongoGetStore
from tatabot.telegram_alarm.telegram_alarm import TelegramAlarm

class DiscoverLogin(Helper):

	def __init__(self):
		super(DiscoverLogin, self).__init__()
		with open("web/config.json") as filename:
			self.config = json.load(filename)
		with open("./common/worker_name.config") as worker_names:
			self.worker_names = json.load(worker_names)
		with open("./common/empty_comp_dict.json") as f:
			self.empty_comp_dict = json.load(f)
		if self.config["mongo_security_flag"]:
			self.mongo_obj = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
		else:
			self.mongo_obj = MongoClient()
		self.discover_collection = self.mongo_obj["tata_crawlers_data"]["discover"]
		self.proxy_dict = GetProxyClass().getProxy()
		self.mongo_getstore_obj = MongoGetStore()
		self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
		self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
		self.gm_worker.register_task(str(self.config["discover_login"]),self.run)
		self.telegram_alarm = TelegramAlarm()

	def telegramAlert(self,error):
		error_dict = {"worker_name" : str(self.config["discover_login"]), "error_desc" : str(error)}
		if self.config["production_server"] : self.telegram_alarm.telegramAlert(error_dict)


	def storeInMongo(self,company_data,timestamp):
		try:
			data_to_mongo = {
				"operation" : "storeNameResolution",
				"collection_name" : "nameresolution_fizzle" ,
				"SFAccounts_Name" :  company_data["SFAccounts_Name"],
				"SFAccounts_Id" : company_data["SFAccounts_Id"],
				"crawl_timestamp" : str(timestamp),
				"source_name" : "discover"
			}
			stored_data = json.loads(self.gm_client.submit_job('mongo_writer', json.dumps(data_to_mongo),background = False).result)
			if not stored_data:
				print ("FAILED TO SAVE IN MONGO")
		except Exception:
			print traceback.format_exc()

	def run(self, gearman_job, job):
		print "Inside DiscoverLogin"
		data = json.loads(job.data)
		companies_list = data["companies_list"]
		print "\ncompany_list: ", map(lambda x:x["SFAccounts_Name"],companies_list)
		output = {}
		try:
			for company_entity in companies_list:
				print "Getting search results:", company_entity["SFAccounts_Name"]
				discover_results = []
				for company_name in company_entity["search_names"]:
					print "\tSearch term: ", company_name
					discover_results.extend(self.discoverCall(company_name,company_entity,data))

				intermediate_results = {i["site_link"]["discover"]:i for i in discover_results}.values()
				intermediate_results = sorted(intermediate_results, key=lambda x: (-x["revenue"],len(x['company_name']),x["company_name"]))
				if company_entity["SFAccounts_Name"] not in output:
					output[company_entity["SFAccounts_Name"]] = intermediate_results
					self.mongo_getstore_obj.save_crawlers_search("discover", company_entity["SFAccounts_Name"], intermediate_results)
			print "printing first 5 search results..."
			pprint({key: map(lambda x:(x["company_name"],x["city"],x["country"]),values[:5]) for key, values in output.items()})
		except Exception as e:
			print "Error in discover :: ", traceback.format_exc()
			self.telegramAlert(e)
		data["search_resources"]["discover"] = output
		data["crawler_name"] = "discover"
		self.gm_client.submit_job(str(self.worker_names["search_list_accumulator"]), json.dumps(data), background= True)
		print "Data sent"
		print "------"*20
		return json.dumps({})

	def discoverCall(self,company_name,company_entity,data):
		output = []
		try:
			company_name = company_name.lower()
			discover_link = "https://go.discoverydb.com/eui/api/rest/search/quicksearch?{}".format(urllib.urlencode({"searchString":company_name}))
			_, status_code, result_dict = self.requestHandler("discover", discover_link, timeout=15, type_json=True,session_obj_needed=True)
			if status_code != 200:
				print "Session Expired..", status_code
				self.storeInMongo(company_entity,data.get("timestamp",""))


			if status_code == 200 and result_dict and result_dict.get("_embedded",{}).get("quickSearchResultList",[]):
				company_search = filter(lambda x:x.get("entityType","")=="COMPANY" and x.get("id",0), result_dict["_embedded"]["quickSearchResultList"])
				output = self.searchResult(company_search, company_name,company_entity,data)
			else:
				print "Session Expired..", status_code
		except Exception:
			print "Error in discoverCall :",traceback.format_exc()
		return output

	def searchResult(self,result_dict, company_name,company_entity,data):
		cln_obj = Cleaner()
		output = []
		discover_data_link = "https://go.discoverydb.com/eui/api/rest/companies/{}"
		for each in result_dict:
			try:
				if self.gramMatch(company_name, each["displayName"]):
					details = deepcopy(self.empty_comp_dict)
					mongodata = self.discover_collection.find_one({"discover_id":str(each["id"])})
					company_info = mongodata.get("raw_data",{}).get("main_data",{}) if mongodata else {}
					if not company_info:
						print "getting data.. ", each["displayName"]

						_, status_code, response = self.requestHandler("discover", discover_data_link.format(str(each["id"])), timeout=15, type_json=True,session_obj_needed=True)
						if status_code != 200:
							print "Session Expired..", status_code
							self.storeInMongo(company_entity,data.get("timestamp",""))

						if status_code == 200 and response:
							company_info = response
							self.gm_client.submit_job("save_raw_data_discover", json.dumps({"raw_data":company_info, "link":discover_data_link.format(str(each["id"]))}), background= True)
						else:
							print "Session Expired..", status_code
					company_info = dict(filter(lambda x:x[1],company_info.items()))
					if company_info:
						details["search_term"] = company_name
						details["company_url"] = str(company_info.get("websiteUrl","").encode("utf-8"))
						details["stripped_url"] = self.transformURL(str(details["company_url"]))
						details["address"] = self.extractAddress(company_info["location"]).strip()
						details["city"] = str(unidecode(company_info["location"]["city"])).strip().lower()
						details["country"] = str(company_info["location"]["countryName"]).strip().lower()
						details["company_name"] = str(company_info["fullName"]).strip().lower()
						details["stripped_name"] = cln_obj.synonymsMatch(str(details["company_name"]), True)
						details["stripped_country"] = nameChanger(details["country"])
						details["revenue"] = float(company_info.get("revenue",0))
						if company_info.get("twitterHandle","") and not company_info["twitterHandle"].strip().lower().startswith("locked"):
							details["social_media_links"]["twitter"] = company_info["twitterHandle"].strip().lower()
						if company_info.get("linkedInUrl","") and not company_info["linkedInUrl"].strip().lower().startswith("locked"):
							details["social_media_links"]["linkedin"] = company_info["linkedInUrl"].strip().lower()
						if each["_links"]["self"]["href"] and str(each["_links"]["self"]["href"]) not in map(lambda x:x["site_link"]["discover"], output):
							details["site_link"]["discover"] = str(each["_links"]["self"]["href"])
							output.append(details)
			except Exception as e:
				print "Error in searchResult:\n", traceback.format_exc(),e
		return output

	def extractAddress(self,address):
		resp = ""
		try:
			if address.get("stateProvinceRegion",""):
				resp = ", ".join([address["streetAddress1"],address["city"],address["stateProvinceRegion"],address["countryName"]])
			else:
				resp = ", ".join([address["streetAddress1"],address["city"],address["countryName"]])
			resp.encode("utf-8")
			try:
				resp = str(resp).strip().lower()
			except UnicodeEncodeError:
				resp = unidecode(resp)
		except Exception as e:
			print "Error in extractAddress: ", e
		return resp

	def transformURL(self, url):
		corrected_url = url
		if url:
			regexp = re.compile(r'(?:https?://)?(?:www\.)?(.+)')
			match = re.search(regexp,url)
			if match:
				corrected_url = match.group(1).rstrip('/')
		return corrected_url

	def gramMatch(self, company_name, search_result):
		flag = False
		company_name = company_name.strip().lower()
		cleaned_company_name = re.sub(' +',' ', re.sub('[^A-Za-z0-9 -&]', '', company_name))
		pattern = r'\b' + re.escape(company_name) + r'\b'
		cleaned_pattern = r'(\b|\s)' + re.escape(cleaned_company_name) + r'(\b|\s)'
		if re.search(pattern,search_result, re.IGNORECASE) or re.search(cleaned_pattern,re.sub(' +',' ', re.sub('[^A-Za-z0-9 -&]', '', search_result)), re.IGNORECASE):
			flag = True
		return flag

if __name__ == '__main__':
	disco_object = DiscoverLogin()
	disco_object.gm_worker.work()
